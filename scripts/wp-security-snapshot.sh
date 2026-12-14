#!/usr/bin/env bash
# Read-only WordPress security inventory using WP-CLI.
# Usage: ./wp-security-snapshot.sh /absolute/path/to/wordpress
# Run as the site's Unix account. Do not run as root.

set -u
set -o pipefail

usage() {
  printf 'Usage: %s /absolute/path/to/wordpress\n' "${0##*/}" >&2
}

if [ "$#" -ne 1 ]; then
  usage
  exit 2
fi

WP_ROOT=$1
if [ ! -d "$WP_ROOT" ]; then
  printf 'Error: directory not found: %s\n' "$WP_ROOT" >&2
  exit 2
fi

if [ "$(id -u)" -eq 0 ]; then
  printf 'Error: run as the website Unix account, not root.\n' >&2
  exit 2
fi

if ! command -v wp >/dev/null 2>&1; then
  printf 'Error: WP-CLI (wp) is not in PATH.\n' >&2
  exit 2
fi

printf 'WordPress security snapshot (read-only)\n'
printf 'Site path: %s\n' "$WP_ROOT"
printf 'Date (UTC): %s\n' "$(date -u '+%Y-%m-%d %H:%M:%S UTC')"
printf '%s\n' 'Do not publish this inventory without reviewing sensitive context.'

failures=0
run_check() {
  printf '\n== %s ==\n' "$1"
  shift
  if wp --path="$WP_ROOT" --skip-plugins --skip-themes "$@"; then
    printf '%s\n' '[completed]'
  else
    code=$?
    printf '[needs review: command exited %s]\n' "$code" >&2
    failures=$((failures + 1))
  fi
}

run_check 'WordPress version' core version
run_check 'Core integrity checksums' core verify-checksums
run_check 'Plugin inventory and update status' plugin list --fields=name,status,version,update,auto_update --format=table
run_check 'Theme inventory and update status' theme list --fields=name,status,version,update --format=table
run_check 'Plugin checksums (WordPress.org coverage only)' plugin verify-checksums --all
run_check 'Scheduled events' cron event list --fields=hook,next_run_relative,recurrence --format=table

printf '\nFinished. Commands requiring review: %s\n' "$failures"
printf '%s\n' 'Checksum warnings are not conclusive evidence of malware.'
printf '%s\n' 'Premium/custom plugins may not have public checksums.'
printf '%s\n' 'Skipping plugins/themes may omit some runtime-specific details.'

if [ "$failures" -gt 0 ]; then
  exit 1
fi
