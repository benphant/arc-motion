#!/bin/bash
# Compile the V3 renderer once and run the two supplied end shots by default.
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
FFMPEG="${FFMPEG:-ffmpeg}"
case "${1:-sample}" in
  sample) ids=(0 1); opt=(--ending) ;;
  beijing) ids=(0); opt=(--full) ;;
  rongshui) ids=(1); opt=(--full) ;;
  both) ids=(0 1); opt=(--full) ;;
  *) echo 'Use bash build.sh [sample|beijing|rongshui|both]' >&2; exit 2 ;;
esac
mkdir -p qa plates z
clang++ -std=c++17 -O3 -fobjc-arc -framework Foundation -framework Metal -dynamiclib src/render.mm -o src/render.dylib
for i in "${ids[@]}"; do
    "$PYTHON" src/export.py "$i" "$FFMPEG" "${opt[@]}"
done
