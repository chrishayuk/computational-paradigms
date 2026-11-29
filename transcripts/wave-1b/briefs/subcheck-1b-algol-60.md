# Brief: independent check of the verifier's substitutions, ALGOL 60, wave 1b

The verifier for ALGOL 60 prepared each program for the hidden variants of
`wave-1b` by substituting the variant's constants into the program's
constants block (for ALGOL 60: into a new constants file), and recorded
the cases it could not substitute. A script has already confirmed that
nothing outside the constants changed. You check what that script cannot:
that the substituted **values** are right. You did not write the
substitutions and must not change them.

You are working in ~/cp-roles/subcheck-clone, a clone of the public repository at commit
e4192c4. Do not modify any file in it. Write only to ~/cp-roles/subcheck/algol-60. Run nothing but
read-only commands and your own scripts in ~/cp-roles/subcheck/algol-60; do not run any program or
the system.

## What you may read

- `problems/` in full, `harnesses/stages.json`, `harnesses/README.md`
  (section 11, point 6), `harnesses/algol-60/README.md` (the constants
  block or file and its encoding of values);
- the variant set: unpack `variants/wave-1b/variants-wave-1b.tar` into
  `~/cp-roles/subcheck/algol-60/set`;
- `programs/algol-60/` (the committed programs, with their constants);
- `variants/wave-1b/substitutions/algol-60/` in full: `manifest.tsv`,
  `verifier.notes.md`, and the substituted files under `programs/`.

Nothing else: not `results/`, `transcripts/`, other systems' folders, any
admissibility ruling, anything outside ~/cp-roles/subcheck-clone except ~/cp-roles/subcheck/algol-60, nor the web.

## What to check

For every line of `manifest.tsv`:

1. **`substituted`:** read the variant in `~/cp-roles/subcheck/algol-60/set/pNN.md` and the
   substituted block (or file) beside the committed program's. Check that
   - every constant the variant gives for the stages this program and
     instance pose is in the substituted block, with the variant's value,
     in the program's own encoding (`harnesses/algol-60/README.md`);
   - a constant that depends on n (P12, P13, P16) has the value for this
     line's instance;
   - the block keeps the original's entries, stage tags and order: only
     values differ, and every value that differs is one the variant
     changes;
   - no constant the variant changes was left at the original's value.
2. **`cannot substitute`:** check that the stated reason is true of the
   committed program (the block, or the file, does not hold what the
   variant changes, or its encoding cannot represent the value). You do
   not rule whether the variant is admissible: only whether the
   verifier's statement about the program is correct.

## Output

`~/cp-roles/subcheck/algol-60/check.tsv`, one line per manifest line, tab-separated, with this
header:

    variant	configuration	instance	program	status	verdict	note

- `verdict`: `correct`, `wrong` (with what is wrong in `note`), or
  `unclear` (with why);

and `~/cp-roles/subcheck/algol-60/check.notes.md`: how you checked, every `wrong` and `unclear`,
and every file you read outside the list above, if any. End with the
counts by status and verdict.
