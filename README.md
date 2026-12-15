# WordPress Security Operations Checklist

A practical, vendor-neutral resource for reviewing WordPress security controls without confusing plugin features with infrastructure security or incident-response readiness.

Designed for WordPress and WooCommerce site owners, agencies, and operations teams. Maintained as a public engineering reference by **Olvy**.

## What this repository provides

- [`CHECKLIST.md`](CHECKLIST.md): a reusable deployment and verification checklist.
- [`GETTING_STARTED.md`](GETTING_STARTED.md): step-by-step installation and usage instructions.
- [`TESTING.md`](TESTING.md): sanitized project validation records and release checks.
- [`scripts/wp-security-snapshot.sh`](scripts/wp-security-snapshot.sh): a diagnostic-only WP-CLI snapshot of core/plugin/theme versions, available updates, checksums, and scheduled tasks.

The snapshot script does **not** make WordPress changes, disable plugins, update software, or run malware cleanup. It does contact WordPress.org for some checks and should be used with the website owner's authorization. Its output may reveal installed components and versions; do not publish customer reports without review.

## Getting started

See the [Getting Started guide](GETTING_STARTED.md) for a step-by-step walkthrough covering prerequisites, WP-CLI installation, running the snapshot, interpreting exit codes, configuring justified exceptions, and saving private reports.

## Prerequisites

The snapshot requires Bash, Python 3, PHP CLI, WP-CLI, and a Unix account that can access the WordPress installation and its database. The PHP CLI used by WP-CLI may differ from the PHP version used by the web server; check it with `wp --info`.

If WP-CLI is not installed, follow the [official WP-CLI installation guide](https://make.wordpress.org/cli/handbook/guides/installing/). Use its instructions to download and verify the official PHAR or select an appropriate package-manager or per-user installation method. A typical system-wide PHAR installation is:

```bash
curl -O https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar

# Verify the PHAR using the official WP-CLI instructions before executing it.
php wp-cli.phar --info

chmod +x wp-cli.phar
sudo mv wp-cli.phar /usr/local/bin/wp

wp --info
wp cli version
```

The `sudo mv` command requires administrator privileges. If you do not have them, use the per-user or package-manager method in the official guide. Ensure `wp` is available in the website Unix account's `PATH`. Run the snapshot as that account, never as root.

## Quick start

1. Copy `CHECKLIST.md` into the site's change record and assign owners to the controls.
2. Test security changes in staging, including checkout, payment callbacks, and login recovery.
3. Run the snapshot as the WordPress site's Unix account, **not as root**:

```bash
chmod +x scripts/wp-security-snapshot.sh
./scripts/wp-security-snapshot.sh /var/www/example.com/public
```

The argument is the absolute directory containing `wp-config.php` or the appropriate WordPress root; modify it for your installation. Python 3 (standard library only), Bash and WP-CLI must already be installed. WP-CLI must be able to access the website's database.

### Diagnostic options

```bash
./scripts/wp-security-snapshot.sh --help
./scripts/wp-security-snapshot.sh --version
./scripts/wp-security-snapshot.sh /var/www/example.com/public --format=json
./scripts/wp-security-snapshot.sh /var/www/example.com/public \
  --exclude-checksums=custom-plugin \
  --exclude-updates=frozen-plugin --timeout=120
```

Keep site-specific exceptions in local operational records. Checksum exceptions are not verified; update exceptions suppress only actionable update alerts. Both remain visible in inventory. Unknown exclusion names cause an incomplete result. Review exclusions regularly.

Each regular plugin is checked separately, including inactive plugins. Must-use plugins and drop-ins are listed but not checksum-verified by this version. WordPress.org coverage is limited; a skipped check is not a pass. Update availability depends on WP-CLI and WordPress update metadata and may be stale or incomplete for proprietary plugins.

Exit codes: `0` no actionable findings among completed checks (not a security guarantee); `1` findings requiring review; `2` invalid arguments, incomplete verification or execution errors. Incomplete checks take precedence over findings. JSON reports use schema version 1 and include raw command output; invocation errors are sent to stderr. Timeout is per command, not the entire scan. Reports contain sensitive inventory and paths.

WP-CLI can load site configuration and must-use plugins even with `--skip-plugins --skip-themes`; WordPress update queries may refresh caches. Run only on trusted, authorized installations, as the site account. This is diagnostic-only, not a forensic isolation tool.

### Development checks

```bash
bash -n scripts/wp-security-snapshot.sh
shellcheck scripts/wp-security-snapshot.sh
python3 -B -m unittest discover -s tests -v
```


### Saving private operational reports

Text is the default output for interactive use. Use `--format=json` for machine-readable reports. The script does not automatically create log files.

Run from the repository directory, as the site's Unix account. Choose a trusted report directory outside the web root and outside any Git working tree. Restrict its permissions before writing reports.

```bash
umask 077
report_dir="$HOME/security-reports"
mkdir -p -- "$report_dir" && chmod 700 -- "$report_dir"
```

Save a timestamped text report and display it in the terminal (Bash):

```bash
(
  umask 077
  set -o pipefail
  report=$(mktemp "$report_dir/snapshot-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX.log") || exit 2
  bash scripts/wp-security-snapshot.sh /var/www/example.com/public 2>&1 | tee "$report"
  codes=("${PIPESTATUS[@]}")
  printf 'Snapshot exit code: %s\nLog write exit code: %s\nReport: %s\n' \
    "${codes[0]}" "${codes[1]}" "$report"
  if (( codes[1] != 0 )); then exit 2; fi
  exit "${codes[0]}"
)
```

Alternatively, save a JSON report, with stderr stored separately so it cannot corrupt the JSON document:

```bash
(
  umask 077
  report=$(mktemp "$report_dir/snapshot-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX.json") || exit 2
  bash scripts/wp-security-snapshot.sh /var/www/example.com/public --format=json \
    > "$report" 2> "$report.stderr"
  code=$?
  printf 'Snapshot exit code: %s\nReport: %s\n' "$code" "$report"
  python3 -m json.tool "$report" > /dev/null || exit 2
  exit "$code"
)
```

Replace the example path with the actual WordPress root and add locally approved exclusion options if needed. Exit codes `1` and `2` must be reviewed rather than discarded. A JSON syntax check alone does not establish a successful scan. Invalid arguments or other invocation failures may leave an empty or incomplete report; consult the separate stderr file.

Keep reports and approved exceptions private, restrict access and protect backups. Establish a retention policy appropriate to your organization (for example, 90 days for routine reports, longer for incident evidence where required). This release does not implement automatic scheduling, retention or log rotation. Do not commit raw reports or site-specific configuration to GitHub.

See [`TESTING.md`](TESTING.md) for sanitized project validation records.

## How to interpret results

- A checksum mismatch is a finding requiring investigation, not automatic proof of malware.
- Premium and custom plugins may not have WordPress.org checksums.
- Plugin update availability does not necessarily mean a release is compatible with every theme or integration; test first.
- The snapshot covers only a subset of security. It does not evaluate SSH, firewall policies, TLS settings, backups, user MFA enforcement, or application business logic.
- Because the script asks WP-CLI to skip plugins/themes, some plugin-provided runtime data may not appear in command output.

## Security model

Think in layers: edge filtering, origin/network security, Linux/PHP hardening, WordPress access controls, vulnerability monitoring, backups, and a documented incident response process.

Never rely on a plugin as a substitute for server maintenance or assume a high number of blocked requests demonstrates comprehensive security.

## Further reading

Olvy's comparison of five tools: [Best WordPress Security Plugins for Serious Sites](https://olvy.net/blog/best-wordpress-security-plugins/).

Official reference docs:

- [WP-CLI plugin list](https://developer.wordpress.org/cli/commands/plugin/list/)
- [WP-CLI core checksums](https://developer.wordpress.org/cli/commands/core/verify-checksums/)
- [WP-CLI plugin checksums](https://developer.wordpress.org/cli/commands/plugin/verify-checksums/)

## Scope and contributions

This repository is a checklist and a diagnostic aid, **not a security scanner, compliance certification, or guarantee of safety**. Production changes require local review and authorization.

Contributions that improve accuracy, portability, or verification guidance are welcome. Do not include production credentials, client names, proprietary logs, or personal data in issues or pull requests.

**License:** [MIT License](LICENSE) — Copyright © 2026 Olvy s. r. o.
