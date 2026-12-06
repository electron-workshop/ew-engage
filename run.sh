#!/usr/bin/env bash
# Builds the Mautic page from page.yaml into _build/.
set -euo pipefail
cd "$(dirname "$0")"

help() {
  cat <<'H'
Usage: ./run.sh <command>

  build     build _build/ (index.html, index.css, preview.html) from page.yaml + src/
  open      build, then open _build/preview.html
  help      this list

Text: page.yaml. Look: src/index.css. Paste _build/index.{html,css} into Mautic. See README.md.
H
}

build() { python3 -I src/build.py; }

case "${1:-help}" in
  build) build ;;
  open)  build; xdg-open _build/preview.html >/dev/null 2>&1 & ;;
  *)     help ;;
esac
