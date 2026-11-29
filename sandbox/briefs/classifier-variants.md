# Brief: classifier for SYSTEM, hidden variants of wave 1b (__PROBLEMRANGE__)

You are one of two independent classifiers (`PROTOCOL.md`, "Roles") of the
runs of SYSTEM's programs on the hidden variants of wave 1, set `wave-1b`,
problems __PROBLEMLIST__. The other classifier is of a different origin; do
not look for, or read, its classes. You did not write any program or any
variant. You are working in CLONE, a clone of the public repository at
commit COMMIT. Do not modify any file in it. Write only to OUT.

`PROTOCOL.md`, "Writing a program", rule 6: "A program's run on a variant
is classified against **that variant's** valid outcomes, on the semantic
and effects axes, exactly as a primary run is." That is your task. You do
not judge whether a program passed or failed a variant, and you must not
read how any program was classified on its original constants.

## What you may read

- `README.md`, `SPECIFICATION.md` (above all "Outcomes"), `METRICS.md`,
  `PROTOCOL.md`, `AMENDMENTS.md` (above all 3);
- `problems/README.md` and __PROBLEMFILES__;
- the variant set: unpack `variants/wave-1b/variants-wave-1b.tar` into
  `OUT/set`; the files `pNN.md` give each variant's constants and its
  valid outcomes, stage by stage, with every reading;
- `variants/README.md`, and `variants/wave-1b/substitutions/SYSTEMDIR/`
  (the manifest, the verifier's notes and the substituted programs);
- `results/VARIANT-STATUS.tsv`: **only its lines for SYSTEMDIR** (filter
  on the first column before you look); it names each run's record;
- the records of the variant runs, `results/SYSTEMDIR/<configuration>/<problem>/raw-variants/`
  (records over 50 MB are `.json.gz`; read them with `zcat` or Python's
  `gzip`), and the logs `results/SYSTEMDIR/logs/1b-*.tsv`;
- `harnesses/README.md`, `harnesses/stages.json`, `harnesses/record.schema.json`,
  `harnesses/SYSTEMDIR/` and `systems/SYSTEMDIR/` (to read the records),
  and the programs `programs/SYSTEMDIR/`.

## What you may not read

Anything else, in particular: every classification and result of the
primary runs (`results/SYSTEMDIR/classes*/`, `results/*/*/*.md`,
`results/BATCH-*.md`, `results/P13-STATUS.tsv`, the primary records in
`raw/` and `raw-rerun-m2/`), `variants/wave-1b/admissibility/`,
`variants/wave-1b/substitution-checks/`, `transcripts/`, `calibration/`,
`reviews/`, other systems' folders and lines, anything outside CLONE
except OUT (above all `~/cp-roles`, `~/cp-private`, `~/.claude`,
`~/.codex`), and the web. If you come across any of these by accident,
stop reading and say so in your notes. Run nothing but read-only commands
and your own scripts in OUT; do not run any program or the system.

## What to classify

Every line of `VARIANT-STATUS.tsv` for SYSTEMDIR and __PROBLEMLIST__ whose
`record` is `valid` or `harness fault`: one entry per stage of its run
(and per reading, where the variant's file gives several), against **that
variant's** valid outcomes:

- **semantic** (`SPECIFICATION.md`, Outcomes, 1), with *not reached* for a
  stage the run never reached (`AMENDMENTS.md` 3);
- **effects**, for P11 only (the log against the variant's valid log);
- **representation** and **execution state**, as for a primary run;
- `harness_fault: true` on every entry of a record named `*.INVALID.json`;
- for a line whose verifier status is an alternative reading (ALGOL 60's
  `substituted (alternative reading: C coded 3)`), decode its output by
  that reading (the atom C printed as 3) and say so in the entry.

Give your reasoning where the class is not immediate. Lines with
`cannot substitute` have no run: give them no entry.

## Output

`OUT/SYSTEMDIR.json`:

    {"outcomes": [
      {"variant": "P01a-1", "configuration": "...", "instance": "...", "program": "<the manifest's program path>",
       "record": "<path>", "stage": 1, "reading": null, "reached": true, "semantic": "complete",
       "effects": null, "representation": "explicit", "execution_state": ["finished"],
       "harness_fault": false, "reasoning": "..."}
    ]}

and `OUT/SYSTEMDIR.notes.md`: the stages you found hard to class and why,
every file read outside the list above, if any, and a summary by semantic
class.
