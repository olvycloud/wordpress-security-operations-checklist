# Validation log

This document records confirmed validation of the toolkit, not the security status of any website. Production reports, hostnames, installation paths, component versions, client details, and site-specific exceptions must remain private.

## v0.2.1 — documentation-only patch (release candidate)

This patch corrects the release validation record and updates the reported script version. It does not change diagnostic behavior.

### 2026-12-15 — Documentation correction

- Corrected the validation log to remove obsolete statements that v0.2.0 release validation and publication were still pending.
- Confirmed the v0.2.0 tag, GitHub pre-release, successful release workflow, and final main-branch CI.
- No production diagnostic behavior changed; the v0.2.0 production text and JSON validation results remain applicable.
- v0.2.1 release publication and its final CI validation are pending.

## v0.2.0 — published as a pre-release on 2026-12-15

### 2026-12-14 — Initial production validation

Environment: Linux, authorized production WordPress installation, site Unix account.

| Check | Result |
| --- | --- |
| WordPress version and installation checks | PASS |
| WordPress core checksum verification | PASS |
| Plugin and theme inventory | PASS |
| Scheduled event inventory | PASS |
| Individual regular-plugin checksum verification | PASS |
| Explicit checksum exclusions | PASS |
| Independent update exclusions | PASS |
| Diagnostic summary and reported exit code | PASS |
| Human-readable inventory tables | PASS |
| Standalone JSON report and actual process exit code | PASS (2026-12-15) |
| Latest human-readable summary and plugin integrity table on production | PASS (2026-12-15) |

The production scan returned no actionable findings among the completed checks, with explicit exceptions. This does not imply full security coverage or verification of excluded components. The final formatting improvements were subsequently validated in a production scan on 2026-12-15. The scan returned `NO_ACTIONABLE_FINDINGS` with process exit code 0; two operator-approved plugin checksum exclusions were applied. This is a limited operational test, not a comprehensive security assessment.

### 2026-12-14 — Automated validation

Development revision `f7e5214`: both branch-push and pull-request Diagnostics CI runs completed successfully.

- [Branch CI run](https://github.com/olvycloud/wordpress-security-operations-checklist/actions/runs/49314811073)
- [Pull request CI run](https://github.com/olvycloud/wordpress-security-operations-checklist/actions/runs/49314825901)

CI covers Bash syntax, ShellCheck, mocked Python unit tests, and CLI smoke tests. Mocked tests do not establish compatibility with every WP-CLI or WordPress installation.

### 2026-12-15 — Final report-format validation

- Latest human-readable production report, including the plugin integrity table and summary: PASS.
- Production diagnostic process exit code: `0`.
- Standalone JSON report generated successfully: PASS.
- Actual JSON-mode diagnostic process exit code: `0`.
- JSON syntax validation with `python3 -m json.tool`: PASS (exit code `0`).
- JSON summary agreed with the text report: 23 regular plugins, 21 checksum-verified, 2 explicitly excluded, no actionable updates, and no reported findings.
- Separate stderr log was empty; report files were stored with owner-only permissions.

These checks validate report generation and the tested installation only. They do not establish comprehensive security or compatibility with all WordPress environments.

### 2026-12-15 — Release validation and publication

- Final release-candidate CI passed on the merged `main` branch.
- The one-time publishing workflow repeated Bash syntax validation, ShellCheck, all 14 Python unit tests, and CLI smoke tests successfully.
- Annotated tag `v0.2.0` was created and verified to point to commit `1aab6eb`.
- GitHub pre-release was published successfully: [v0.2.0 release](https://github.com/olvycloud/wordpress-security-operations-checklist/releases/tag/v0.2.0).
- The temporary one-time publishing workflow was removed from `main`; the permanent Diagnostics CI workflow remains enabled.

Final main-branch CI:
- [Diagnostics CI after release publication](https://github.com/olvycloud/wordpress-security-operations-checklist/actions/runs/49632139630).

The release remains a pre-release intended for evaluation and feedback. Production validation was performed on one authorized WordPress installation; broader compatibility across different WordPress, WP-CLI, PHP, multisite, and premium-plugin environments has not been established.

## v0.1.0

Initial public preview. Subsequently exercised on a production WordPress installation, including core checksum verification, inventory collection and plugin checksum discrepancy reporting. This was limited validation, not a comprehensive compatibility test.

## Recording future validation

Record the date, release or commit, broad environment, checks performed, confirmed results, and remaining limitations. Link public CI runs where available. Do not copy raw operational reports into this repository, issues, or pull requests. A skipped or excluded check must not be recorded as verified.
