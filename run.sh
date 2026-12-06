#!/usr/bin/env bash
# Local preview for the Mautic page export (index.html + index.css).
set -euo pipefail
cd "$(dirname "$0")"

help() {
  cat <<'EOF'
Usage: ./run.sh <command>

  preview   build from page.yaml, then open preview.html
  build     build index.html + preview.html from page.yaml
  help      this list

Edit page.yaml (text) and index.css (look); paste index.html + index.css into Mautic. See README.md.
EOF
}

build() {
  python3 -I src/build.py
}

case "${1:-help}" in
  preview) build; xdg-open preview.html >/dev/null 2>&1 & ;;
  build)   build ;;
  *)       help ;;
esac
