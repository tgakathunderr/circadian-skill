#!/usr/bin/env bash
# Independently grade a day's first and final attempts: verify_day.sh K
K="$1"; E="$(cd "$(dirname "$0")" && pwd)"; R="$E/runs/circadian"; T="$E/runs/verify/day$K"
rm -rf "$T"; mkdir -p "$T/first" "$T/final"
for f in "$R"/day$K/*.a1.py; do b=$(basename "$f" .a1.py); cp "$f" "$T/first/$b.py"; cp "$R/day$K/$b.py" "$T/final/$b.py"; done
cd "$E/world/public"
echo "first try: $(C:/Python314/python.exe grade.py score day$K "$T/first" | tail -1)"
echo "final:     $(C:/Python314/python.exe grade.py score day$K "$T/final" | tail -1)"
