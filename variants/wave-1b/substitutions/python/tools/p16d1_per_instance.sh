#!/bin/bash
# Correction (coordinator, after an independent check): P16d-1, one substitution
# per instance: X_FIRST = 0, X_LAST = n - 1. Same checks as splice.sh.
set -e
OUT=variants/wave-1b/substitutions/python
SRC=./programs/python
shape() { sed -E 's/^([A-Z0-9_]+) = .*/\1 =/'; }
block() { awk '/CONSTANTS BEGIN/{p=1} p{print} /CONSTANTS END/{p=0}' "$1"; }
outside() { awk '/CONSTANTS BEGIN/{p=1} !p{print} /CONSTANTS END/{p=0}' "$1"; }
for n in 100 1000 10000; do
  i=P16d.n$n; bf=$OUT/tools/blocks-per-instance/P16d-1/$i/P16d.block
  mkdir -p "$(dirname "$bf")"
  printf '# CONSTANTS BEGIN\n# stage 2\nX_FIRST = 0\n# stage 3\nX_LAST = %d\n# CONSTANTS END\n' $((n-1)) > "$bf"
  for c in core stdlib-concurrency extended; do
    src=$SRC/$c/P16d.py; dst=$OUT/programs/$c/P16d-1/$i/P16d.py
    diff <(block "$src" | shape) <(shape < "$bf") >/dev/null || { echo "SHAPE $dst"; exit 1; }
    mkdir -p "$(dirname "$dst")"
    awk -v bf="$bf" '/CONSTANTS BEGIN/{while((getline l < bf)>0) print l; skip=1; next} skip&&/CONSTANTS END/{skip=0; next} !skip{print}' "$src" > "$dst"
    cmp -s <(outside "$src") <(outside "$dst") || { echo "OUTSIDE $dst"; exit 1; }
    cmp -s <(block "$dst") "$bf" || { echo "BLOCK $dst"; exit 1; }
    [ "$(wc -l < "$src")" = "$(wc -l < "$dst")" ] || { echo "LINES $dst"; exit 1; }
    echo "programs/$c/P16d-1/$i/P16d.py"
  done
done
