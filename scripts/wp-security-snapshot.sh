#!/usr/bin/env bash
# Read-only diagnostic entry point. Run as the site's Unix account.
set -u
if ! command -v python3 >/dev/null 2>&1; then
  printf '%s\n' 'Error: Python 3 is required.' >&2
  exit 2
fi
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd) || exit 2
exec python3 -B "$script_dir/wp_security_snapshot.py" "$@"
