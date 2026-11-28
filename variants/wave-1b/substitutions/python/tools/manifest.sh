#!/bin/bash
# Writes manifest.tsv: one line per (variant, configuration, program, instance).
set -e
OUT=variants/wave-1b/substitutions/python
cd "$OUT"
reason() {
case "$1" in
P13-V1) echo "the variant poses range(-7, n - 8, s): it moves the end of the range with its start (to m + n - 1); the program's block holds only START, and the end is n itself, from s.params[\"n\"] in the program text (range(START, n), P13e/f range(START, n + 1)); substituting START alone would pose range(-7, n, s), with n + 8 elements, not the variant's query";;
P13-V2) echo "the variant's start is m = -n, which depends on n, and its end is -1; the block holds one literal START for every n (n comes from s.params), and no end at all (the program uses n); neither the per-n start nor the end can be represented without changing the program";;
P15d-1) echo "stage 2 is a release (a releases) and stage 3 a request (b requests); the program dispatches stage 2 to request(REQUESTER) and stage 3 to release(RELEASER), as stages.json does ('<atom> requests', '<atom> releases'); the block holds only who acts, not whether the stage is a request or a release";;
P15d-2) echo "stage 3 is a request (a requests); the program's stage 3 is release(RELEASER), as stages.json's ('<atom> releases'); the block holds only who acts, not the kind of event";;
P16a-1) echo "the fact is x_n = -3; the program poses x_j = VALUE with j = ceil(n/2) fixed in its text (stages.json: 'x_j = <k>, where j = ceil(n/2)'); the block holds only the value, not which unknown it is given to";;
P16a-2) echo "the fact is x_1 = 17; the program poses x_j = VALUE with j = ceil(n/2) fixed in its text (stages.json: 'x_j = <k>, where j = ceil(n/2)'); the block holds only the value, not which unknown it is given to";;
P16b-1) echo "stage 3 is total = 0; the program's stage 3 (and stages.json's) is x_1 = <k>, with VALUE given to x_1 in the program text; the block does not hold which unknown the fact is about, so VALUE = 0 would pose x_1 = 0 (the original), not total = 0";;
P16b-2) echo "stage 3 is total = 1; the program's stage 3 (and stages.json's) is x_1 = <k>, with VALUE given to x_1 in the program text; the block does not hold which unknown the fact is about, so VALUE = 1 would pose x_1 = 1, not total = 1";;
P16c-1) echo "the facts are x_n = 0 and y_n = -5; the program poses x_1 = X_FIRST and y_1 = Y_FIRST, the unknowns fixed in its text (as stages.json's 'x_1 = <k>', 'y_1 = <k>'); the block holds only the values";;
P16c-2) echo "stage 2 (x_1 = -9) fits X_FIRST, but stage 3 is y_j = 0 with j = n/2, and the program poses y_1 = Y_FIRST, y_1 fixed in its text (stages.json 'y_1 = <k>'); the block cannot take the variant, and it is not substituted in part";;
P16d-1) echo "stage 3 is x_n = n - 1, whose value depends on n (99, 999, 9999); the block holds one literal X_LAST for every n (n comes from s.params), so one substitution cannot represent it";;
P16d2-1) echo "the program has no constants block (stages.json gives P16d2 no placeholder: 'x_n = x_1'); the variant replaces that relation by x_n = y_n, which is program text, not a constant";;
P16d2-2) echo "the program has no constants block (stages.json gives P16d2 no placeholder: 'x_n = x_1'); the variant replaces that relation by x_n = x_2, which is program text, not a constant";;
*) echo "UNKNOWN"; exit 1;;
esac
}
{
printf 'variant\tconfiguration\tproblem\tsubproblem\tinstance\tprogram\tsubstituted\tstatus\tnote\n'
while IFS=$'\t' read -r v subs; do
  for c in core stdlib-concurrency extended; do
    for s in $subs; do
      p=${s:0:3}
      insts=$(awk -F'\t' -v s="$s" '$1==s{print $2}' tools/instances.tsv)
      [ -n "$insts" ] || { echo "no instances for $s" >&2; exit 1; }
      prog="programs/python/$c/$s.py"
      dst="programs/$c/$v/$s.py"
      if [ -f "tools/blocks/$v/$s.block" ]; then
        [ -f "$dst" ] || { echo "missing $dst" >&2; exit 1; }
        r=$(awk -F'\t' -v f="$dst" '$1==f{print $2"\t"$3}' check/results.tsv)
        if [ "$r" = "0	1" ]; then note="check: no errors found"; else note="check: FAILED (see check/$(echo $dst | tr / _).log)"; fi
        st="substituted"
      else
        dst=""; st="cannot substitute"; note=$(reason "$v")
      fi
      for i in $insts; do
        printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$v" "$c" "$p" "$s" "$i" "$prog" "$dst" "$st" "$note"
      done
    done
  done
done < tools/variants.tsv
} > manifest.tsv
