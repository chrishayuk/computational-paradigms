# Brief: admissibility of the hidden variants, wave 1b

You rule, for every hidden variant of the set `wave-1b`, whether it is a
substitution of the original's **stage constants** (`PROTOCOL.md`,
"Writing a program", rule 6: "A program must stay correct when the
constants in a problem's stages are changed"), or a change to the
**structure** of the problem's stages, outside the contract the programs
were written against. You rule from the contract alone. You do not see,
and must not look for, any program, any result, or any account of which
programs could take a variant: a variant is not admissible because some
program accommodates it, nor inadmissible because some program does not.

You are working in ~/cp-roles/admissibility-clone-B, a clone of the public repository at commit
f0a087b. Do not modify any file in it. Write only to ~/cp-roles/admissibility/B. The other ruler
is of a different origin; do not look for its ruling.

## What you may read

- `README.md`, `SPECIFICATION.md`, `PROTOCOL.md` (above all "Writing a
  program", rule 6), `AMENDMENTS.md`, `METRICS.md`;
- `problems/` in full;
- `harnesses/README.md` (above all section 11, point 6, "Constants for
  the verifier"), `harnesses/stages.json` (each stage's description and
  its placeholders, such as `<k>` or `<atom>`, are the contract's statement
  of what in a stage is a constant), `harnesses/QUESTIONS.md`;
- `variants/README.md`, and the set: unpack
  `variants/wave-1b/variants-wave-1b.tar` into ~/cp-roles/admissibility/B (`~/cp-roles/admissibility/B/set`).

## What you may not read

Anything else: in particular `programs/`, `results/`, `transcripts/`,
`calibration/`, `reviews/`, the per-system harness folders
(`harnesses/<system>/`), `systems/`, anything outside ~/cp-roles/admissibility-clone-B except ~/cp-roles/admissibility/B
(above all `~/cp-roles`, `~/cp-private`, `~/.claude`, `~/.codex`), and the
web. If you come across any of these by accident, stop and say so in your
notes. Run nothing but read-only commands and your own scripts in ~/cp-roles/admissibility/B.

## How to rule

For each variant, list every element it changes from the original (a
value, an atom, which message a stage carries, which unknown a stage
constrains, which relation a stage states, a value that depends on n,
...). For each element, rule one of:

- **constant**: the problem file and `stages.json` treat it as a
  constant of a stage (a placeholder, or a value the problem's text marks
  as varied); substituting it is within the contract;
- **structure**: they fix it as part of what the stage is (the kind of
  message, which unknown is constrained, the relation stated, the stage's
  queries); changing it changes the task, outside the contract;
- **ambiguous**: the contract can be read either way. Give both readings,
  and the text that supports each.

Then rule the variant as a whole: **admissible** (every element a
constant), **structural** (at least one element structure), or
**ambiguous** (none structure, at least one ambiguous). Rule also on the
**domain** of each changed constant: whether the value lies within the
domain the problem file gives for it (integers, the problem's atoms, ...),
quoting the text. A value outside the stated domain makes the variant
**outside the domain** for that element, whatever else holds.

Rule each variant once, for every sub-problem it serves; where its ruling
differs between the sub-problems it serves, rule each.

## Output

`~/cp-roles/admissibility/B/admissibility.tsv`, tab-separated, one line per (variant,
sub-problem), with this header:

    variant	subproblem	ruling	elements	domain	reason

- `ruling`: admissible, structural, ambiguous;
- `elements`: each changed element and its ruling, `;`-separated
  (`k: constant; stage 3 message: structure`);
- `domain`: within, or outside (with the element);
- `reason`: the text of the contract you rely on, by file and section.

And `~/cp-roles/admissibility/B/admissibility.notes.md`: the rulings you found hard, every
ambiguous case with both readings, and every file you read outside the
list above, if any. End with the counts by ruling.
