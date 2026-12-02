#!/usr/bin/env bash
# Extract the WinZip self-extractor payload (_winzip_ section) without executing anything.
set -euo pipefail
EXE="${1:?exe path}"; OUT="${2:?output dir}"
unzip -q -o "$EXE" -d "$OUT" || [ $? -eq 1 ]   # rc 1 = warning (SFX stub prefix)
