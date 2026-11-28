#!/bin/bash
# For every block tools/blocks/<variant>/<sub>.block, and every configuration,
# copy programs/python/<conf>/<sub>.py with the lines from the one containing
# "CONSTANTS BEGIN" to the one containing "CONSTANTS END" replaced by the block.
# Checks: the original's block, with values removed, has the same shape as the
# new block; and outside the block the output is byte-identical to the original.
set -e
OUT=variants/wave-1b/substitutions/python
SRC=./programs/python
shape() { sed -E 's/^([A-Z0-9_]+) = .*/\1 =/; s/^(    [0-9]+): .*/\1:/'; }
block() { awk '/CONSTANTS BEGIN/{p=1} p{print} /CONSTANTS END/{p=0}' "$1"; }
outside() { awk '/CONSTANTS BEGIN/{p=1} !p{print} /CONSTANTS END/{p=0}' "$1"; }
for bf in "$OUT"/tools/blocks/*/*.block; do
  v=$(basename "$(dirname "$bf")"); s=$(basename "$bf" .block)
  for c in core stdlib-concurrency extended; do
    src="$SRC/$c/$s.py"; dst="$OUT/programs/$c/$v/$s.py"
    [ "$(grep -c 'CONSTANTS BEGIN' "$src")" = 1 ] || { echo "NO/MULTI BLOCK $src"; exit 1; }
    [ "$(grep -c 'CONSTANTS END' "$src")" = 1 ] || { echo "NO/MULTI END $src"; exit 1; }
    if ! diff <(block "$src" | shape) <(shape < "$bf") >/dev/null; then echo "SHAPE MISMATCH $v $c $s"; exit 1; fi
    mkdir -p "$(dirname "$dst")"
    awk -v bf="$bf" '
      /CONSTANTS BEGIN/ { while ((getline l < bf) > 0) print l; skip=1; next }
      skip && /CONSTANTS END/ { skip=0; next }
      !skip { print }' "$src" > "$dst"
    cmp -s <(outside "$src") <(outside "$dst") || { echo "OUTSIDE DIFFERS $dst"; exit 1; }
    cmp -s <(block "$dst") "$bf" || { echo "BLOCK NOT AS WRITTEN $dst"; exit 1; }
    [ "$(wc -l < "$src")" = "$(wc -l < "$dst")" ] || echo "LINE COUNT CHANGED $dst"
    echo "$v	$c	$s"
  done
done
