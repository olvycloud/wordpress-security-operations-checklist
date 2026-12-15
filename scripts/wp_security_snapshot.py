#!/usr/bin/env python3
"""Read-only WordPress diagnostic reporting. No third-party Python packages."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

VERSION = "0.2.1"
REGULAR = {"active", "inactive", "active-network"}
SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\Z")
DISCREPANCIES = {"Checksum does not match", "File was added",
                 "File is missing", "File doesn't verify against checksum"}


def exclusions(value):
    names = value.split(",")
    if any(not SLUG.fullmatch(name) for name in names):
        raise argparse.ArgumentTypeError("expected comma-separated plugin slugs")
    return set(names)


def positive_int(value):
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected a positive integer") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


def run_wp(root, timeout, *args):
    command = ["wp", "--path=" + str(root), "--skip-plugins",
               "--skip-themes", "--no-color", *args]
    try:
        result = subprocess.run(command, capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=timeout,
                                check=False, env={**os.environ, "LC_ALL": "C"})
        return {"exit_code": result.returncode, "stdout": result.stdout,
                "stderr": result.stderr, "execution_error": None}
    except subprocess.TimeoutExpired as exc:
        def decode(value):
            return value.decode("utf-8", "replace") if isinstance(value, bytes) else value or ""
        return {"exit_code": None, "stdout": decode(exc.stdout),
                "stderr": decode(exc.stderr), "execution_error": "timeout"}
    except OSError as exc:
        return {"exit_code": None, "stdout": "", "stderr": "",
                "execution_error": str(exc)}


def rows_from(result, fields):
    if result["execution_error"] or result["exit_code"] != 0:
        raise ValueError("WP-CLI command failed")
    rows = json.loads(result["stdout"])
    if not isinstance(rows, list) or any(
        not isinstance(row, dict) or not fields.issubset(row) for row in rows
    ):
        raise ValueError("unexpected WP-CLI JSON structure")
    return rows


def core_status(result):
    if result["execution_error"]:
        return "ERROR"
    message = result["stdout"] + "\n" + result["stderr"]
    if re.search(r"File (?:doesn't verify against checksum|does not exist):", message):
        return "FAIL"
    if result["exit_code"] == 0 and "Success:" in message:
        return "WARN" if "Warning:" in message else "PASS"
    return "ERROR"


def plugin_status(result, name):
    """Only claim a pass when WP-CLI explicitly verifies this one plugin."""
    if result["execution_error"]:
        return "ERROR"
    stdout = result["stdout"].strip()
    message = stdout + "\n" + result["stderr"]
    # WP-CLI emits JSON only if there are findings; success may be plain text.
    if stdout.startswith("["):
        try:
            rows = json.loads(stdout)
        except ValueError:
            return "ERROR"
        if not isinstance(rows, list) or any(
            not isinstance(row, dict) or row.get("plugin_name") != name
            or not isinstance(row.get("file"), str)
            or not isinstance(row.get("message"), str) for row in rows
        ):
            return "ERROR"
        if any(row["message"] in DISCREPANCIES for row in rows):
            return "FAIL"
        if rows:
            return "WARN"
    if re.search(r"Could not retrieve (?:the )?(?:checksums|version)\b", message, re.I):
        # A skipped verification is incomplete, regardless of the exit code.
        return "UNVERIFIED"
    if result["exit_code"] == 0 and re.search(
        r"Success: Verified 1 of 1 plugins?\.", message
    ):
        return "WARN" if "Warning:" in message else "PASS"
    return "ERROR"


def make_report(root, timeout, checksum_exclusions, update_exclusions):
    report = {
        "schema_version": 1, "script_version": VERSION,
        "site_path": str(root), "date_utc": datetime.now(timezone.utc).isoformat(),
        "checks": {}, "plugins": [], "themes": [], "cron_events": [],
        "plugin_integrity": [], "exception_errors": [],
        "requested_exclusions": {"checksums": sorted(checksum_exclusions),
                                 "updates": sorted(update_exclusions)},
    }
    checks = report["checks"]

    def check(key, args, fields=None):
        result = run_wp(root, timeout, *args)
        result["status"] = "ERROR" if result["execution_error"] or result["exit_code"] != 0 else "PASS"
        checks[key] = result
        if fields is not None:
            try:
                return rows_from(result, fields)
            except ValueError as exc:
                result["status"] = "ERROR"
                result["parse_error"] = str(exc)
                return []
        return result

    check("wordpress_version", ("core", "version"))
    core = check("core_integrity", ("core", "verify-checksums"))
    core["status"] = core_status(core)
    check("installation", ("core", "is-installed"))
    plugins = check("plugin_inventory", ("plugin", "list",
                    "--fields=name,status,version,update,auto_update", "--format=json"),
                    {"name", "status", "version", "update", "auto_update"})
    themes = check("theme_inventory", ("theme", "list",
                   "--fields=name,status,version,update", "--format=json"),
                   {"name", "status", "version", "update"})
    cron = check("scheduled_events", ("cron", "event", "list",
                 "--fields=hook,next_run_relative,recurrence", "--format=json"),
                 {"hook", "next_run_relative", "recurrence"})
    report.update(plugins=plugins, themes=themes, cron_events=cron)

    regular = [p for p in plugins if p["status"] in REGULAR]
    names = {p["name"] for p in regular}
    if checks["plugin_inventory"]["status"] == "PASS":
        for kind, requested in (("checksum", checksum_exclusions), ("update", update_exclusions)):
            for name in sorted(requested - names):
                report["exception_errors"].append(f"Unknown regular plugin in {kind} exclusions: {name}")

    for plugin in regular:
        name = plugin["name"]
        if name in checksum_exclusions:
            result = {"status": "EXCLUDED", "reason": "operator-requested checksum exception"}
        elif not isinstance(name, str) or not SLUG.fullmatch(name):
            result = {"status": "ERROR", "reason": "unsupported plugin slug"}
        else:
            result = run_wp(root, timeout, "plugin", "verify-checksums", name, "--format=json")
            result["status"] = plugin_status(result, name)
        report["plugin_integrity"].append({"name": name, **result})

    updates = [p["name"] for p in regular if p["update"] == "available"]
    accepted = sorted(set(updates) & update_exclusions)
    actionable = sorted(set(updates) - update_exclusions)
    theme_updates = [t["name"] for t in themes if t["update"] == "available"]
    integrity = Counter(p["status"] for p in report["plugin_integrity"])
    statuses = [c["status"] for c in checks.values()] + list(integrity)
    # MU plugins and drop-ins are inventory-only, not claimed as verified.
    other = [p["name"] for p in plugins if p["status"] not in REGULAR]
    incomplete = any(s in {"ERROR", "UNVERIFIED"} for s in statuses)
    findings = any(s in {"WARN", "FAIL"} for s in statuses) or bool(actionable or theme_updates)
    if report["exception_errors"] or incomplete:
        exit_code = 2
    elif findings:
        exit_code = 1
    else:
        exit_code = 0
    report["summary"] = {
        "regular_plugins": len(regular),
        "active_plugins": sum(p["status"] in {"active", "active-network"} for p in regular),
        "inactive_plugins": sum(p["status"] == "inactive" for p in regular),
        "inventory_only_plugins": other,
        "plugin_updates_available": sorted(updates),
        "accepted_update_exceptions": accepted,
        "actionable_plugin_updates": actionable,
        "theme_updates_available": sorted(theme_updates),
        "plugin_integrity": {s: integrity[s] for s in
                             ("PASS", "WARN", "FAIL", "UNVERIFIED", "ERROR", "EXCLUDED")},
        "scheduled_events": len(cron),
        "findings_present": findings,
        "status": {0: "NO_ACTIONABLE_FINDINGS", 1: "REVIEW_REQUIRED", 2: "INCOMPLETE"}[exit_code],
        "exit_code": exit_code,
    }
    return report


INVENTORY_TABLES = {
    "plugin_inventory": ("plugins", ("name", "status", "version", "update", "auto_update")),
    "theme_inventory": ("themes", ("name", "status", "version", "update")),
    "scheduled_events": ("cron_events", ("hook", "next_run_relative", "recurrence")),
}


def text_cell(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value).lower()
    # Keep terminal control characters out of inventory cells.
    return "".join(char if char.isprintable() else repr(char)[1:-1]
                   for char in str(value))


def print_table(rows, fields):
    if not rows:
        print("(no entries)")
        return
    cells = [[text_cell(row[field]) for field in fields] for row in rows]
    widths = [max(len(field), *(len(row[i]) for row in cells))
              for i, field in enumerate(fields)]
    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"
    def line(values):
        return "| " + " | ".join(value.ljust(width) for value, width in zip(values, widths)) + " |"
    print(border)
    print(line(fields))
    print(border)
    for row in cells:
        print(line(row))
    print(border)


INTEGRITY_DETAILS = {
    "PASS": "Checksums verified",
    "WARN": "Review warnings",
    "FAIL": "Integrity discrepancies",
    "UNVERIFIED": "Verification incomplete",
    "ERROR": "Diagnostic error",
    "EXCLUDED": "Operator-requested exception",
}


def integrity_findings(result):
    """Render structured file findings, falling back to original command output."""
    stdout = result.get("stdout", "").strip()
    if stdout.startswith("["):
        try:
            rows = json.loads(stdout)
        except ValueError:
            rows = None
        if isinstance(rows, list) and rows and all(
            isinstance(row, dict)
            and row.get("plugin_name") == result["name"]
            and isinstance(row.get("file"), str)
            and isinstance(row.get("message"), str)
            for row in rows
        ):
            yield from (f"{row['file']}: {row['message']}" for row in rows)
            stdout = ""
    if stdout:
        yield from stdout.splitlines()
    for key in ("stderr", "execution_error", "reason"):
        if result.get(key):
            yield from result[key].rstrip().splitlines()


def print_plugin_integrity(results):
    print("\n== Plugin integrity ==")
    print_table(
        [{"Plugin": result["name"], "Status": result["status"],
          "Details": INTEGRITY_DETAILS.get(result["status"], "Review required")}
         for result in results],
        ("Plugin", "Status", "Details"),
    )
    # Keep unexpected diagnostics even if the command reported success.
    findings = [result for result in results
                if result["status"] not in {"PASS", "EXCLUDED"}
                or result.get("stderr", "").strip()]
    if findings:
        print("\n== Plugin integrity findings ==")
        for result in findings:
            print(f"[{result['status']}] {text_cell(result['name'])}")
            details = list(integrity_findings(result))
            for line in details or ["No further diagnostic output."]:
                print("  " + text_cell(line))


def print_summary(summary):
    def names(values):
        return ", ".join(text_cell(value) for value in values) if values else "none"

    metrics = [
        ("Regular plugins", summary["regular_plugins"]),
        ("Active plugins", summary["active_plugins"]),
        ("Inactive plugins", summary["inactive_plugins"]),
        ("Inventory-only plugins", names(summary["inventory_only_plugins"])),
        ("Available plugin updates", names(summary["plugin_updates_available"])),
        ("Accepted update exceptions", names(summary["accepted_update_exceptions"])),
        ("Actionable plugin updates", names(summary["actionable_plugin_updates"])),
        ("Available theme updates", names(summary["theme_updates_available"])),
        ("Scheduled events", summary["scheduled_events"]),
    ]
    metrics.extend((f"Plugin integrity {status}", count)
                   for status, count in summary["plugin_integrity"].items())
    metrics.extend([
        ("Findings present", "yes" if summary["findings_present"] else "no"),
        ("Overall status", summary["status"]),
        ("Exit code", summary["exit_code"]),
    ])
    width = max(len(label) for label, _ in metrics)
    for label, value in metrics:
        print(f"{label:<{width}} : {value}")


def print_text(report):
    print("WordPress security snapshot (read-only)")
    print("Version:", report["script_version"])
    print("Site path:", report["site_path"])
    print("Date (UTC):", report["date_utc"])
    print("Do not publish this inventory without reviewing sensitive context.")
    for name, result in report["checks"].items():
        print(f"\n== {name} [{result['status']}] ==")
        table = INVENTORY_TABLES.get(name)
        if table and result["status"] == "PASS":
            row_key, fields = table
            print_table(report[row_key], fields)
        elif result.get("stdout"):
            print(result["stdout"].rstrip())
        for key in ("stderr", "execution_error", "parse_error"):
            if result.get(key):
                print(result[key].rstrip())
    print_plugin_integrity(report["plugin_integrity"])
    for message in report["exception_errors"]:
        print("Error:", message)
    print("\n== Summary ==")
    print_summary(report["summary"])
    print("Checksum discrepancies are not proof of malware.")
    print("Exclusions, MU plugins and drop-ins are not verified; no security guarantee.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="absolute WordPress root")
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--exclude-checksums", type=exclusions, default=set(), metavar="SLUGS")
    parser.add_argument("--exclude-updates", type=exclusions, default=set(), metavar="SLUGS")
    parser.add_argument("--timeout", type=positive_int, default=120, help="seconds per WP-CLI command")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("run as the website Unix account, not root")
    if not args.path.is_absolute() or not args.path.is_dir():
        parser.error("path must be an existing absolute directory")
    if not (args.path / "wp-load.php").is_file() or not (args.path / "wp-includes/version.php").is_file():
        parser.error("path does not appear to be a WordPress root")
    if shutil.which("wp") is None:
        parser.error("WP-CLI (wp) is not in PATH")
    report = make_report(args.path, args.timeout, args.exclude_checksums, args.exclude_updates)
    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print_text(report)
    return report["summary"]["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
