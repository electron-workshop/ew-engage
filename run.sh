#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

case "${1:-help}" in
  build) python3 -I src/build.py ;;
  open)  python3 -I src/build.py && xdg-open _build/index.html >/dev/null 2>&1 & ;;
  *)     cat <<'H'
Usage: ./run.sh <command>

  build   build _build/index.html from src/
  open    build, then open it

Edit src/page.yaml. Details: README.md.
H
  ;;
esac
