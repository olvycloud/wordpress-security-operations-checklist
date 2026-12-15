import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import wp_security_snapshot as snapshot


def response(stdout="", stderr="", code=0, error=None):
    return dict(stdout=stdout, stderr=stderr, exit_code=code, execution_error=error)


class Diagnostics(unittest.TestCase):
    def test_version(self):
        self.assertEqual(snapshot.VERSION, "0.2.1")

    def test_pass(self):
        self.assertEqual(snapshot.plugin_status(response("Success: Verified 1 of 1 plugins."), "example"), "PASS")

    def test_mismatch(self):
        self.assertEqual(snapshot.plugin_status(response(
            '[{"plugin_name":"example","file":"x.php","message":"Checksum does not match"}]',
            "Error: No plugins verified.", 1), "example"), "FAIL")

    def test_added_file(self):
        self.assertEqual(snapshot.plugin_status(response(
            '[{"plugin_name":"example","file":"x.php","message":"File was added"}]', code=1), "example"), "FAIL")

    def test_unavailable(self):
        self.assertEqual(snapshot.plugin_status(response(
            stderr="Warning: Could not retrieve the checksums for version 1 of plugin example, skipping.", code=1), "example"), "UNVERIFIED")

    def test_timeout(self):
        self.assertEqual(snapshot.plugin_status(response(error="timeout"), "example"), "ERROR")

    def test_unexpected_output(self):
        self.assertEqual(snapshot.plugin_status(response("unexpected"), "example"), "ERROR")

    def test_malformed_json(self):
        self.assertEqual(snapshot.plugin_status(response("[invalid", code=1), "example"), "ERROR")

    def test_core_mismatch(self):
        self.assertEqual(snapshot.core_status(response(stderr="Warning: File doesn't verify against checksum: wp-load.php", code=1)), "FAIL")

    def test_invalid_slug(self):
        with self.assertRaises(snapshot.argparse.ArgumentTypeError):
            snapshot.exclusions("--all")

    def test_inventory_text_table(self):
        import io
        from contextlib import redirect_stdout
        stream = io.StringIO()
        with redirect_stdout(stream):
            snapshot.print_table(
                [{"name": "example", "status": "active", "update": False}],
                ("name", "status", "update"))
        output = stream.getvalue()
        self.assertIn("| name", output)
        self.assertIn("| example", output)
        self.assertIn("false", output)
        self.assertNotIn('{"name":', output)

    def test_empty_inventory_text_table(self):
        import io
        from contextlib import redirect_stdout
        stream = io.StringIO()
        with redirect_stdout(stream):
            snapshot.print_table([], ("name",))
        self.assertEqual(stream.getvalue(), "(no entries)\n")

    def test_plugin_integrity_table(self):
        import io
        from contextlib import redirect_stdout
        results = [
            dict(name="normal", status="PASS", **response("Success: Verified 1 of 1 plugins.")),
            dict(name="custom", status="EXCLUDED", reason="operator-requested checksum exception"),
        ]
        stream = io.StringIO()
        with redirect_stdout(stream):
            snapshot.print_plugin_integrity(results)
        output = stream.getvalue()
        self.assertIn("| normal", output)
        self.assertIn("Checksums verified", output)
        self.assertIn("Operator-requested exception", output)
        self.assertNotIn("Success: Verified", output)
        self.assertNotIn("Plugin integrity findings", output)

    def test_plugin_integrity_findings(self):
        import io
        from contextlib import redirect_stdout
        results = [
            dict(name="modified", status="FAIL", **response(
                '[{"plugin_name":"modified","file":"x.php","message":"Checksum does not match"}]',
                "Error: No plugins verified.", 1)),
            dict(name="premium", status="UNVERIFIED", **response(
                stderr="Warning: Could not retrieve checksums", code=1)),
            dict(name="broken", status="ERROR", **response(error="timeout")),
            dict(name="odd", status="WARN", **response("[invalid", code=1)),
            dict(name="noisy", status="PASS", **response(
                "Success: Verified 1 of 1 plugins.", "Unexpected diagnostic")),
        ]
        stream = io.StringIO()
        with redirect_stdout(stream):
            snapshot.print_plugin_integrity(results)
        output = stream.getvalue()
        self.assertIn("Plugin integrity findings", output)
        self.assertIn("[FAIL] modified", output)
        self.assertIn("x.php: Checksum does not match", output)
        self.assertIn("Error: No plugins verified.", output)
        self.assertIn("[UNVERIFIED] premium", output)
        self.assertIn("Could not retrieve checksums", output)
        self.assertIn("[ERROR] broken", output)
        self.assertIn("timeout", output)
        self.assertIn("[invalid", output)
        self.assertIn("Unexpected diagnostic", output)
        self.assertNotIn('"plugin_name"', output)

    def test_report(self):
        import json
        plugins = [
            dict(name="custom", status="active", version="1", update="available", auto_update="off"),
            dict(name="normal", status="inactive", version="1", update="none", auto_update="off"),
            dict(name="object-cache.php", status="dropin", version="", update=False, auto_update="off"),
        ]
        def fake(root, timeout, *args):
            if args[:2] == ("plugin", "list"):
                return response(json.dumps(plugins))
            if args[:2] in (("theme", "list"), ("cron", "event")):
                return response("[]")
            if args[:2] == ("plugin", "verify-checksums"):
                self.assertEqual(args[2], "normal")
                return response("Success: Verified 1 of 1 plugins.")
            return response("Success: OK")
        with patch.object(snapshot, "run_wp", side_effect=fake):
            report = snapshot.make_report(Path("/example"), 120, {"custom"}, {"custom"})
            self.assertEqual(report["summary"]["exit_code"], 0)
            self.assertEqual(report["summary"]["plugin_integrity"]["EXCLUDED"], 1)
            self.assertEqual(report["summary"]["accepted_update_exceptions"], ["custom"])
            self.assertEqual(report["summary"]["inventory_only_plugins"], ["object-cache.php"])
            import io
            from contextlib import redirect_stdout
            stream = io.StringIO()
            with redirect_stdout(stream):
                snapshot.print_summary(report["summary"])
            output = stream.getvalue()
            lines = dict(line.split(" : ", 1) for line in output.splitlines())
            lines = {label.rstrip(): value for label, value in lines.items()}
            self.assertEqual(lines["Overall status"], "NO_ACTIONABLE_FINDINGS")
            self.assertEqual(lines["Exit code"], "0")
            self.assertEqual(lines["Plugin integrity EXCLUDED"], "1")
            self.assertEqual(lines["Accepted update exceptions"], "custom")
            self.assertEqual(lines["Actionable plugin updates"], "none")
            self.assertNotIn('"regular_plugins"', output)
            report = snapshot.make_report(Path("/example"), 120, {"custom"}, set())
            self.assertEqual(report["summary"]["exit_code"], 1)
            report = snapshot.make_report(Path("/example"), 120, {"custom", "typo"}, {"custom"})
            self.assertEqual(report["summary"]["exit_code"], 2)


if __name__ == "__main__":
    unittest.main()
