#!/bin/sh
# Runs the harness's check (executes nothing) on every substituted program.
OUT=variants/wave-1b/substitutions/swi-prolog
REPO=.
mkdir -p "$OUT/check"
: > "$OUT/check/exit-codes.tsv"
while read cfg path; do
  log="$OUT/check/$(echo "$path" | tr '/' '_').txt"
  container run --rm --platform linux/amd64 --volume "$REPO":/work --volume "$OUT":/out \
    --workdir /work cp-agent-swi-prolog:spec-1.0 harnesses/swi-prolog/check "$cfg" "/out/$path" \
    > "$log" 2>&1
  printf '%s\t%s\t%s\n' "$cfg" "$path" "$?" >> "$OUT/check/exit-codes.tsv"
done < "$OUT/tools/written.txt"
echo done
