#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

# needs PyYAML: uses .venv if there is one (python3 -m venv .venv && .venv/bin/pip install pyyaml)
PY=python3; [ -x .venv/bin/python ] && PY=.venv/bin/python
OPEN=xdg-open; command -v xdg-open >/dev/null || OPEN=open

case "${1:-help}" in
  build) "$PY" -I src/build.py ;;
  open)  "$PY" -I src/build.py && "$OPEN" _build/preview.html >/dev/null 2>&1 & ;;
  *)     cat <<'H'
Usage: ./run.sh <command>

  build   build _build/ from src/ (index.html, footer.html, preview.html)
  open    build, then open the preview

Edit src/page.yaml. Details: README.md.
H
  ;;
esac
