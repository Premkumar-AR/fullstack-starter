#!/usr/bin/env bash
# Initialize a fresh project. Python shares the implementation with PowerShell.
set -euo pipefail
scripts_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
for python_cmd in python3 python; do
  if command -v "$python_cmd" >/dev/null && "$python_cmd" -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1; then
    exec "$python_cmd" "$scripts_dir/init-project.py" "$@"
  fi
done
echo "Python 3.9 or newer is required for initialization." >&2
exit 1
