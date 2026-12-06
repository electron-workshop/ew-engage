#!/usr/bin/env bash
# Local preview for the Muatic page export (index.html + index.css).
set -euo pipefail
cd "$(dirname "$0")"

help() {
  cat <<'EOF'
Usage: ./run.sh <command>

  preview   build preview.html (index.html + index.css) and open it
  build     build preview.html only
  help      this list

Edit index.html / index.css; paste them back into Muatic when done. See README.md.
EOF
}

build() {
  {
    printf '<!doctype html>\n<html lang="en"><head><meta charset="UTF-8">\n'
    printf '<link rel="stylesheet" href="index.css">\n</head>\n'
    cat index.html
    printf '\n</html>\n'
  } > preview.html
  echo "built preview.html"
}

case "${1:-help}" in
  preview) build; xdg-open preview.html >/dev/null 2>&1 & ;;
  build)   build ;;
  *)       help ;;
esac
