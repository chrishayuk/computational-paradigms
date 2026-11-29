# Wave 1b: the hidden variants

Figures only. No ranking is computed, and interpretation is kept out of
`results/`. Every primary program and result of wave 1 was committed
(`1dc72b4`) before the set was opened.

## What was done, in order

| step | commit |
|---|---|
| the set's SHA-256 checked against `variants/wave-1b/SHA256` (committed in `c4367b3`, before any program was written); the tar published unchanged | `224022c` |
| the custodian's own check (`check.py`), run independently from a fresh copy: 396 checks, 0 failed | — |
| verifier briefs; four verifier agents substituted each variant's constants and nothing else, or recorded `cannot substitute` | `1fce714`; `0517b60` |
| admissibility ruled from the contract alone, before any run, by two rulers (A Claude, B Codex) who saw no program or verifier output | `f0a087b`; `1d36bcb`, `8edda42` |
| independent checks of every substituted value and every `cannot substitute` reason (Codex); corrections made before any run | `e4192c4`; `6d42936` |
| 2,720 behaviour runs of the substituted programs, from a read-only checkout at `6d42936` | `6335c9c` |
| classification of every run against its variant's own valid outcomes, by A (Claude) and B (Codex), without sight of any primary class or result; scores | `ef55f2c`; this commit |

No primary program was changed, no variant was regenerated, and the
specification was not reopened.

## Admissibility (`variants/wave-1b/admissibility/RULINGS.tsv`)

147 (variant, sub-problem) lines. The two rulers agreed on 139 of the 143
lines they share; where they differ the line is **ambiguous**.

| ruling | lines | |
|---|---|---|
| admissible | 115 | a substitution of stage constants |
| ambiguous | 8 | P04b-2 (an atom where `stages.json` has an integer; its domain also ambiguous: A within the problem, B outside the placeholder's type), P10a-2 and P10b-2 (b − 9: k = −9, or a change of the relation), P13e–f under both P13 variants (no placeholder), P16d-1 (a value that depends on n) |
| structural | 24 | P13a–d (the range's end), P14 (which stages carry READ; also outside the domain), P15d (request or release), P16a–c (which unknown is constrained), P16d2 (the relation) |

Structural variants are an exploratory set, outside the primary
genericity score.

## Substitution (`variants/wave-1b/substitutions/`)

The verifiers changed only the constants (`tools/check-substitutions.py`:
0 failures in 2,084 substituted files). The independent check found all
2,690 substituted lines correct, 24 `cannot substitute` reasons wrong
(P16d-1 in SWI-Prolog and Python: one substitution per instance needs no
code change; corrected before any run) and 18 unclear: ALGOL 60's atom C
(P15c-1, P15d-2) and P04b-2, and Absys's negative literals. For ALGOL 60's
C, both readings are kept: "cannot represent", and a labelled alternative
with C coded as 3. Absys's 1990 notation rejects a negative literal (the
verifier's probe: `` `-` is not in the notation ``); that is a limit of the
pinned reconstruction's parser, not established for historical Absys.

### 1. Substitution coverage (manifest lines, by ruling)

| system | admissible | ambiguous | structural |
|---|---|---|---|
| Absys | 555 / 576 (96.4%) | 18 / 66 (27.3%) | 0 / 324 |
| SWI-Prolog | 950 / 950 (100%) | 30 / 110 (27.3%) | 0 / 384 |
| Python | 546 / 546 (100%) | 18 / 66 (27.3%) | 18 / 228 (7.9%) |
| ALGOL 60 | 543 / 546 (99.5%) | 15 / 66 (22.7%) | 21 / 228 (9.2%) |

The admissible lines that could not be substituted are **genericity
failures**: Absys 21 (negative values in the 1990 notation, P06; the
single fact standing for x ≥ k in the named variants of P11a and P11b),
ALGOL 60 3 (the atom C, P15c-1, under the "cannot represent" reading).

## Runs (`results/VARIANT-STATUS.tsv`)

2,720 behaviour runs: 2,701 validate, 19 are harness faults
(`*.INVALID.json`; classified, flagged). Every substituted manifest line
has exactly one record. Four Absys P05b records over 50 MB are committed
as `.json.gz`. No P13 variant could be substituted in any system, so P13's
rule did not arise.

## Scores (`results/VARIANT-SCORES.tsv`, `tools/variant-scores.py`)

Each classifier is compared with itself: its classes of a variant run,
against its own classes of the same program and instance on the original
constants, stage by stage, on the semantic axis and, for P11, the effects
axis. Over a stage's readings and computations, a deterioration is a
stage whose classes included *complete* on the original and do not on the
variant; an improvement the reverse; any other difference a change.

### 2. Semantic correctness: admissible runs with every stage complete

| system | A | B |
|---|---|---|
| Absys | 434 / 555 (78.2%) | 442 / 555 (79.6%) |
| SWI-Prolog | 726 / 950 (76.4%) | 721 / 950 (75.9%) |
| Python | 492 / 546 (90.1%) | 503 / 546 (92.1%) |
| ALGOL 60 | 451 / 543 (83.1%) | 439 / 543 (80.8%) |

### 3. Classification stability: admissible runs (the protocol's pass)

| system | classifier | cases | stable, correct | stable, not correct | improved | changed | deteriorated | pass (stable) |
|---|---|---|---|---|---|---|---|---|
| Absys | A | 555 | 419 | 88 | 0 | 33 | 15 | 91.4% |
| Absys | B | 555 | 421 | 90 | 0 | 37 | 7 | 92.1% |
| SWI-Prolog | A | 950 | 687 | 132 | 43 | 86 | 2 | 86.2% |
| SWI-Prolog | B | 950 | 695 | 191 | 46 | 18 | 0 | 93.3% |
| Python | A | 546 | 476 | 40 | 16 | 7 | 7 | 94.5% |
| Python | B | 546 | 476 | 34 | 15 | 14 | 7 | 93.4% |
| ALGOL 60 | A | 543 | 431 | 89 | 20 | 3 | 0 | 95.8% |
| ALGOL 60 | B | 543 | 413 | 89 | 26 | 15 | 0 | 92.4% |

*Stable, not correct* is a run that keeps a classification other than
complete (unsound on the original and unsound on the variant, for
instance): it passes by the protocol's rule without being correct.
*Improved* is not worse generalisation. Each deterioration is listed, with
its stages, in `VARIANT-SCORES.tsv`:

- **both classifiers:** Absys P06c-1 stage 2, complete → unsound, in all
  three configurations (`not(x = k)` decided while x is unknown); Absys
  P09c, both variants, complete → none reported, in *absys* and
  *absys-wake-back*; Python *extended* P12b-2, complete → none reported (A)
  or unsound (B); Python P08c-1 and P08c-2 stage 1, complete → none
  reported, in all three configurations (below);
- **A only:** Absys *absys-depth-first* P04a, complete → none reported;
  Absys P05b, stage 1 complete → partial (and P05b-2 stage 2 → none
  reported), in all three configurations; SWI-Prolog *tabling* P01c,
  complete or unsound by reading → none reported.

**A convention, not a generalisation.** P08c's stage 1 asks nothing. The
batch 1B classifiers recorded its empty report as *complete*; the
variant classifiers, as *none reported*. "Each classifier compared with
itself" compares the same role and origin, not the same agent, so a
change of convention reads as a change of class. The P08c stage-1 lines
above are such a case.

Ambiguous cases (both readings reported apart): Absys 18 of 18 stable and
correct; SWI-Prolog 22 stable and correct, 2 stable and not correct, 6
changed; Python 18 of 18 stable and correct; ALGOL 60 14 stable and
correct, 1 stable and not correct (both classifiers alike).

### 4. Structural adaptability (exploratory)

Of the structural variants, only Python and ALGOL 60 programs could take
any by their constants alone (Python P14: every message read from the
block; ALGOL 60 P14 and P15d-1: the message, and request or release, are
constants). Python: P14-V1 and P14-V2, 18 of 18 runs stable and correct.
ALGOL 60: P14-V1, P14-V2 and P15d-1, 21 of 21 stable and correct (both
classifiers). Absys and SWI-Prolog take none: they
fix the stage's kind of message, its unknown or its relation in program
text.

### Alternative reading: ALGOL 60's atom C coded as 3

P15c-1 (admissible): stable and correct in all three configurations, both
classifiers, with the output decoded (g = 3 read as C). P15d-2
(structural, exploratory): stable and correct in *report* and *x1*;
deteriorated in *x1sim*, which prints holder = 9 where *report* and *x1*
print 3 on the same constants.

## Limits of the scoring

- The comparison is by stage over the set of classes of its readings and
  computations, not reading by reading.
- The variant classifiers are different agents from the primary ones, of
  the same role and origin; conventions can differ between them (P08c,
  above). Where a classifier listed each
  attempt of a primary stage (a timeout, then the rerun), the primary set
  can hold both; each change is therefore listed with its classes in
  `VARIANT-SCORES.tsv`, for checking.
- 19 variant runs are harness faults; their classes are flagged.
- The admissibility of 8 lines is ambiguous; they are reported apart.

## Process notes

- **Audit.** Every command and read of the four verifiers, the two rulers,
  the four substitution checkers and the sixteen variant classifiers was
  checked against its brief: none executed a program (beyond `check`),
  none read a primary classification, result or record, none read another
  system's folders or the other classifier's output. Saved tool outputs
  read were each agent's own. Two classifiers (A, Absys P09–P16 and Python
  P01–P08) each wrote one scratch file in `/tmp` by mistake and deleted it
  (disclosed).
- **A gap in the variant classifier brief.** `VARIANT-STATUS.tsv`, which
  the classifiers read for their own system, also carries each line's
  admissibility ruling; the brief forbade the rulings' folder. The rulings
  say nothing about outcomes.
- **Classifier A, Python P09–P16** named each case by the substituted
  copy's path rather than the committed program's; the scoring maps one to
  the other through the manifests.
- **A collision corrected before commit.** The variant classes were first
  merged into `results/<system>/classes-1b/`, which on this
  case-insensitive file system is batch 1B's `classes-1B/`: the merge
  overwrote batch 1B's eight class files in the working tree, and a first
  scoring read them as primary classes. Nothing was committed. The eight
  files were restored from git, the variant classes moved to
  `classes-wave-1b/`, and every figure here was computed again.
- **Verifier brief.** Its "one substitution per program" was read
  differently by the verifiers for P16d-1 (per instance in Absys and
  ALGOL 60, not in SWI-Prolog and Python); corrected before any run.
