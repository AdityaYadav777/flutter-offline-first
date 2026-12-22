#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

if command -v python3 >/dev/null 2>&1; then
  exec python3 "$ROOT/install.py" "$@"
fi
if command -v python >/dev/null 2>&1; then
  exec python "$ROOT/install.py" "$@"
fi

echo "Python 3.9+ is required. Or run: npx flutter-offline-skill" >&2
exit 1
