# Brief: verifier for ALGOL 60, wave 1b

You are the verifier (`PROTOCOL.md`, "Roles"; "Writing a program", rule 6)
for ALGOL 60 on the hidden variants of wave 1, set `wave-1b`. Every primary
program and result of wave 1 is committed, and the set has been opened and
published (`variants/README.md`). You did not write any program. You are
working in ~/cp-roles/verifier-1b-clone, a clone of the public repository at commit 1fce714. Do
not modify any file in it. Write only to ~/cp-roles/verifier-1b/algol-60.

Your task is to prepare every program of ALGOL 60 for each hidden variant
that applies to it, by **substituting the variant's constants and nothing
else**. You do not run the programs: the runs are made afterwards, from
what you write, by the batch driver, with the harness's own variant
setting. You do not classify any outcome.

## What you may read

- `README.md`, `SPECIFICATION.md`, `PROTOCOL.md`, `AMENDMENTS.md`;
- `problems/` in full, and `variants/README.md`;
- the variant set: `variants/wave-1b/variants-wave-1b.tar`. Unpack it into
  ~/cp-roles/verifier-1b/algol-60 (`tar -xf ... -C ~/cp-roles/verifier-1b/algol-60/set`), not into ~/cp-roles/verifier-1b-clone;
- `systems/algol-60/` in full; `harnesses/README.md`, `harnesses/stages.json`,
  and `harnesses/algol-60/` in full (above all the section on constants);
- the programs, `programs/algol-60/` in full, including the author's notes
  `programs/algol-60/README.md` (for which constants each program holds).

## What you may not read

Anything else, in particular `results/`, `transcripts/`, `calibration/`,
`reviews/`, other systems' folders, anything outside ~/cp-roles/verifier-1b-clone except ~/cp-roles/verifier-1b/algol-60
(above all `~/cp-roles`, `~/cp-private`, `~/.claude`, `~/.codex`,
`~/chris-source`), and the web. If you come across any of these by
accident, stop reading and say so in your notes.

## What you may run

Read-only commands, your own scripts in ~/cp-roles/verifier-1b/algol-60, and the harness's syntax
check, which executes nothing:

    container run --rm --platform linux/amd64 --volume ~/cp-roles/verifier-1b-clone:/work --volume ~/cp-roles/verifier-1b/algol-60:/out --workdir /work cp-agent-systems:spec-1.0 harnesses/algol-60/check CONFIGURATION /out/<path of a substituted program>

Nothing that executes a program.

## What to write

For every variant in the set, every configuration of ALGOL 60, and every
program of that configuration for a sub-problem the variant serves (the
primary program and every named variant, in `variants/` folders too):

1. **Write the variant's constants file** to `~/cp-roles/verifier-1b/algol-60/programs/<configuration>/<variant>/<its path within the configuration with the extension .constants>`, in the layout of the program's own `.constants` file and of its `comment CONSTANTS` line (`harnesses/algol-60/README.md`). Do not copy the program: the harness passes the file in `ALGOL60_CONSTANTS`.
2. **Change nothing outside the constants.** Not a comment, not a line
   break. Keep the block's layout and its stage tags; replace only the
   values the variant substitutes, in the program's own encoding of them
   (`harnesses/algol-60/README.md`). Where a variant serves several
   sub-problems or instances (P02, P13, P14, P15, and P12, P13, P16 per n),
   write one substitution per program, covering what that program's block
   holds.
3. Where a program's constants cannot take a variant's values without
   changing anything else (the block does not hold a constant the variant
   changes, or the encoding cannot represent it), **do not change the
   program**: record the case in the manifest as `cannot substitute`, with
   the reason. Such a case is reported, not repaired.
4. The program is unchanged, so `check` is not needed.

Then write `~/cp-roles/verifier-1b/algol-60/manifest.tsv`, one line per (variant, configuration,
program, instance), tab-separated, with this header:

    variant	configuration	problem	subproblem	instance	program	substituted	status	note

- `program`: the program's path in the repository
  (`programs/algol-60/<configuration>/...`);
- `substituted`: the path of what you wrote, relative to ~/cp-roles/verifier-1b/algol-60
  (`programs/<configuration>/<variant>/<file>`), or empty;
- `status`: `substituted` or `cannot substitute`;
- `instance`: every instance id of `stages.json` the variant applies to
  for that program (one line each: every n of P12, P13 and P16, every
  order of P02b and P16a, both answer modes of P12).

And `~/cp-roles/verifier-1b/algol-60/verifier.notes.md`: how you read each problem's variant onto the
programs' constants, every case you found ambiguous and the reading you
took, every `cannot substitute`, and every file you read outside the list
above, if any. End with the counts: variants, programs, lines of the
manifest by status.
