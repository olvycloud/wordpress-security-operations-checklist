# Changelog

## 0.2.1 — 2026-12-15 (documentation-only patch)

- Correct the validation log to reflect completed v0.2.0 testing and publication.
- Update the reported script version to `0.2.1`; diagnostic behavior is unchanged.

## 0.2.0 — 2026-12-15

- Add independently configurable checksum and update exceptions.
- Preserve command output, distinguish findings from incomplete checks, and report plugin counts.
- Add JSON reports (schema version 1), timeouts, help and version options.
- Introduce Python 3 standard-library reporting behind the existing Bash entry point.
- Add ShellCheck and automated tests.
- Improve default text reports with readable inventory and plugin integrity tables, separate integrity findings, and a plain-text summary.
- Add a step-by-step Getting Started guide, prerequisite checks, and WP-CLI installation guidance.
- Document private text and JSON report storage and sanitized release validation in TESTING.md.
- Record production validation of text and JSON reports; see TESTING.md for the validation scope and limitations.

## 0.1.0

- Initial public preview: operational checklist and WP-CLI snapshot.
