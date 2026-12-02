#!/usr/bin/env bash
# Extract every file starting with MSCF under extracted/zip into extracted/cab/<same relpath>/ .
# Never executes anything. Failures are logged to extracted/cab_failures.log.
set -uo pipefail
SRC="${1:?zip tree}"; OUT="${2:?cab out}"; LOG="${3:?failure log}"
: > "$LOG"; n=0
while IFS= read -r -d '' f; do
  [ "$(head -c4 "$f" | xxd -p)" = "4d534346" ] || continue
  rel="${f#$SRC/}"; d="$OUT/$rel"; mkdir -p "$d"
  cabextract -q -d "$d" "$f" 2>>"$LOG" || echo "FAIL $rel" >> "$LOG"
  n=$((n+1))
done < <(find "$SRC" -type f -print0 | sort -z)
echo "cabs processed: $n"
