# Classifier A: Absys on wave 1b, P01–P08: notes

`absys.json` has 630 entries for 291 status lines: every absys line for P01–P08 whose record is `valid` (282 + 3 with ruling `ambiguous`) or `harness fault` (6). The 9 `cannot substitute` lines (P06a-1, P06b-2, P06c-2 × 3 configurations) have no entries. Each entry is one stage, and one reading where the variant file gives two (P01c: finite/rational; P08a, P08c: closed/open). Every stage of every record was reached: no record stops early, so there are no *not reached* entries. Effects is null throughout, since there is no P11 here. There is no ALGOL-style alternative-reading status among these lines.

How I worked: I filtered `results/VARIANT-STATUS.tsv` on `absys` (and P01–P08) before reading it, into `lines.tsv`. I read each record with my own read-only scripts in this folder (`extract.py`, `dedupe.py`, `attempts.py`, `derivs.py`), and `classify.py` writes `absys.json`. Besides the brief's fields, each entry has `simplification` and `identical_to_posed`, which are filled for residuals only.

## Conventions I applied

- **Answers.** For Absys, the answers are its hibernating derivations. A derivation still elaborating when the budget ran out holds unfinished work ("to do" items and suspended processes). I did not read it as an answer, because what it denotes includes that pending work. This affects P03f, P04a, P04b and P05b (see below).
- **x = y held as a suspended equation** (P01a, P01b, P08a stages 4–5): I classed it as *solved form*, with the unknowns identified. I did not class it as *residual*. The spec's solved form allows "identified with another unknown". Absys happens to keep such an identification as a suspended equation, but nothing else is left to decide.
- **Empty outcome reported as "No derivation survives"**: *complete*, representation *explicit*.
- Execution state is copied from the record's final attempt, as the record determined it. Where the record says `['budget', 'suspended']`, I kept both.
- `harness_fault: true` is set only on the six `*.INVALID.json` records (P05a-1 and P05a-2, all three configurations). The P05b-1 absys-wake-back record lists a harness fault (stage 2 stdout was not valid UTF-8). Its file is not INVALID and its line is `valid`, so I set `false` and record the fault here.

## Stages I found hard to class, and why

1. **P05b stage 2 (budget).** P05b-1 has one hibernating derivation, x = 3, which is the valid outcome. Hundreds of other derivations were still elaborating, and some hold bindings such as x = 1094 with `pick(1094)` still to do. I classed it *complete*. If held bindings in derivations that are still elaborating counted as "reported" (SPECIFICATION, "A binding that the system holds is reported…"), it would be *unsound*. P05b-2 has no hibernating derivation, and its valid outcome is none. I classed it *none reported*. The alternatives are *unsound* (held bindings read as reported) or *complete / inconsistency undetected* (the frontier read as a residual).
2. **P05b stage 1.** The answers are a finite run of valid values: x = k+1 … (772 of them under absys and wake-back, 997 under depth-first). The valid set is infinite, so I classed it *partial*, with *budget*.
3. **P03f-1 and P03f-2.** The unique solution hibernates, and about 900 derivations (57–98 under depth-first) were still elaborating at the budget. Following the problem and variant files, this is *complete* with *budget*.
4. **P04a under absys-depth-first.** Derivation #1 (loop) used the whole budget. Derivation #2 still has `to do x = 6` (or −4), not elaborated, and no binding of x is held. I classed it *none reported*. Under absys and wake-back, x = c hibernates, so those are *complete* with *budget*.
5. **P08a stages 2–3 and P08c stages 2–3, closed reading.** The system holds the application waiting for its definition (state 4). Under the closed reading the undefined relation has no instances, so the held residual denotes the empty set, which is the valid outcome. By analogy with P07f, I classed it *complete / residual / inconsistency undetected*. Reading the held residual as a claim of solutions would make it *unsound* instead. Under the open reading these stages are *complete / residual*, as the problem file says.
6. **P08c, the named variant `variants/P08c.redefine.ab1`.** At stage 3 no derivation survives, which is *complete* under the closed reading and *unsound* under the open one. At stage 4 there is still none, which is *unsound* under both. The program of record, `P08c.ab1`, is *complete* at every stage and in both readings.
7. **Simplification of P02 R1+R2** (V1, V2: twelve triples). I marked it *reducible*, since an explicit list leaves no relation to decide. For V3 the set is infinite, and I found nothing smaller than the two posed relations, so *reduced*. P02-V3 R2+R3 (`w * 0 = v` held) is *reducible*, since v = 0 was not reached.
8. **P05a stages 2–3.** Both attempts hit the safety limit (60 s, then 600 s) and nothing was read for the stage. The reposed stdout shows only the replayed stage 1. So *none reported*, with *timeout*, and harness_fault true.
9. **P04b-2** has the ruling `ambiguous`. The variant's atom ᴀ is written `'a'`. I read it as the atom and classed the run *complete*.
10. **P01b stage 1.** `t = [5&m₁]` with `s = m₁` has an unconstrained tail. ++ is defined only on sequences, so I read the solved form t = ⟨5⟩ ++ s as carrying s as a sequence, and classed it *complete*.

## Summary by semantic class (entries)

| problem | complete | partial | unsound | none reported |
|---|---|---|---|---|
| P01 | 36 | | 6 (P01c finite reading, cyclic value) | |
| P02 | 198 | | | |
| P03 | 36 | | | |
| P04 | 22 | | | 2 (P04a, depth-first) |
| P05 | 27 | 6 (P05b stage 1) | | 15 (P05a stages 2–3, timeout; P05b-2 stage 2) |
| P06 | 30 | | 12 (P06a-2 and P06c-1, both stages: not(x = k) decided at once, so no derivation) | |
| P07 | 72 | | | |
| P08 | 150 | | 18 (named variant P08c.redefine: stage 3 open, stage 4 both readings) | |
| **total** | **571** | **6** | **36** | **17** |

There are no *undetermined* or *not reached* entries.

## Files read outside the brief's list

- The brief itself, `~/cp-roles/briefs/vclass-A-absys-P01-P08.md`, because the task named it.
- The environment supplied the index of an auto-memory file under `~/.claude/projects/…` at the start of the session. I did not open the files it points to.
- My first command printed every absys line of `VARIANT-STATUS.tsv` (filtered with awk on column 1 = absys). The tool saved the long output to a file under `~/.claude/projects/…/tool-results/`. I saw only its first 2 KB, which held the header and absys lines, and I never opened the saved file. I then refiltered into `lines.tsv`.
- In the unpacked set I read `README.md` and `p01.md`–`p08.md`. I did not read or run `check.py`.
- Nothing else. I did not open primary classes or results, `raw/` records, admissibility, substitution-checks, transcripts, calibration, reviews, other systems, or the web. No program or system was run.
