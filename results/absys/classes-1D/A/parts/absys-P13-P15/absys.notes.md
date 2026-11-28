# Classifier 1D-A: absys, P13, P14, P15. Notes

`absys.json` was written by `build.py`, which is in this folder. It reads only the
records, the token files and `results/P13-STATUS.tsv`. It checks that every
token of every text is covered exactly once, and that the token texts are the
same in all three configurations. It also checks every complete P14/P15
outcome against the problem's values. The other scripts here (`summ.py`,
`p13.py`, `p13t.py`, `modecmp.py`, `showtok.py`) are read-only summarisers, and
the `*.txt` files are their output. No program and no system was run.

## Tokens: the constructs that were hard to class

1. **Calls to a relation that stands in for a primitive** (`gt(a, b)` and
   `le(a, b)` in range; `ne(h, e)` in position; `app(Q, [P], Q2)` for
   queue ++ ⟨p⟩ in P15d). I classed the call sites **P** and the definitions
   **R**. The reasoning: removing the call changes the solutions (rule 1). The
   call states the problem's own conjunct (m > n, m ≤ n, h ≠ e, ++). Rule 9 by
   analogy (an equivalent stand-in for a relation is P) points the same way.
   The cost of the reformulation is then the code it adds: the definitions of
   gt, le, pos, nonneg, ne and app. Another reading is defensible: the
   conjunct "cannot be transcribed" (systems file, Notation), so its stand-in
   would be R too. That reading moves 12 tokens per P13a–d text, 6 per P15b
   text and 11 in P15d from P to R. This is the construct most likely to be
   disputed.
2. **Inline rewrites of a guard** (P15b's `q = [g1'&v1']` and `p = [g2'&v2']`
   for b ≠ ⟨⟩ and a ≠ ⟨⟩). I classed these **R**. They are not calls to a
   stand-in: the rewrite is in place, with new names. It is equivalent on
   sequences but is not the problem's negation (rule 3, a changed
   formulation). This is consistent with item 1: R is the code the
   reformulation adds.
3. **P15d's value-list encoding.** These parts are **R** (P10 Observations:
   "indexing written for the purpose is reformulation"):
   - `holder = [h0|ht0]`, `queue = [q0|qt0]`;
   - the tail extensions at each stage;
   - the new-version parameters H2 and Q2 of request and release, and the new
     versions passed at each call;
   - the frame equations (`Q2 = Q`, `H2 = H`).

   These parts are **P**:
   - each case's condition (`H = 'none'`, `not(H = 'none')`, `H = P`,
     `Q = []`, `not(Q = [])`, `Q = [X|T]`);
   - each "becomes" equation (`H2 = P`, `H2 = 'none'`, `H2 = X`, `Q2 = T`);
   - the starting values (`h0 = 'none'`, `q0 = []`);
   - each stage's call, up to its current-value arguments.

   Splitting at the argument level follows rules 10 and 20, but it is fine
   grained, and someone could reasonably class the whole call P.
4. **The constants block** (`rk = 1`, `inc1 = 'inc'`, …). The tokenizer counts
   it, but the harness never gives it to the system (README 3.9). I classed it
   **P**: it is the information of the stage it belongs to. H would be the
   alternative, but README 3.12 says nothing in a program is H except the emit
   stub.
5. **`key p`** (P13e, P13f, P14a–c) is **C**. It is a key declaration, and
   removing it changes only operational behaviour: run and total would
   enumerate lists instead of waiting.
6. **P13e/f's upto, which has no guard q > 0.** I classed it **P** under
   rule 18 (a native algorithm is not reformulation). Its missing guard is not
   an omission, because the native task gives no definition to omit from.
   But it is the reason the native runs never end (see below).
7. **The named variants `variants/P13*.eq.ab1`.** `a = b + 1` in place of
   m > n is **R**, a meaning-changing rewrite. The omitted m ≤ n counts as one
   omission (rule 4), so the case's introducing `or` and its closing `}` are
   R. The `}` closes the whole disjunction as well as case 2. I took it as
   closing case 2, the last case.
8. **`begin … end` around a stage's conjunction, and the open-tail stream
   names in P14** (`ms`, `t1` … `t7`). Both are **P**. The first is the
   conjunction connective. The second is the stage's message, given as the
   tail of a stream not yet bound, which P14 itself names as a way to hold the
   count. Writing a stage as one assertion changes how the budget is counted
   (QUESTIONS A1). That is operational, but it is not an added construct.

Every text is the same in the three configurations, and no S mechanism
differs between them. So each text is classed once, under its `absys/` path.

## Outcomes: what was hard to class

- **No P13 run reports anything.** Every one of the 72 behaviour records
  ends in one of two ways. Either the kernel kills the system for lack of
  memory (SIGKILL; *error*, with the verbatim text). Or the 600 s safety limit
  stops it (*timeout*). In both cases observe.raw is empty, so the result is
  *none reported*.
  - In the prescribed tasks, range's gt and le never fail on a false
    comparison, and never finish on a true one. pos and nonneg descend for
    ever. So no stage ends.
  - In the native tasks, upto's second case goes on below 0.
  - For the same reason under depth-first, the first derivation never
    hibernates.

  The derivation that holds the answer may exist in P13e/f, but no state was
  printed, and a binding counts only if observe() reads it. cpu_time_s,
  max_rss_kb and steps are null in every P13 record, and I report them as
  unavailable.
- **P13's rule.** A memory kill (*error*) did not count as "stopped by a
  limit". So for P13a–d under absys and absys-wake-back, the behaviour runs
  went on to n = 10⁵, as STATUS says ("primary result"). I followed STATUS.
  It is arguable that running out of memory, which grows about 85 bytes a step
  toward a 10⁸ budget, is a resource limit in the rule's sense.
- **The 18 records marked *executed outside protocol*** carry
  `outside_protocol: true`. They are the behaviour runs of the `.eq` variants
  at n ≥ 10³, and the depth-first P13a runs at n ≥ 10³. No P13 record is
  `.INVALID.json`. There are no `raw-rerun-m2/` records for these problems.
- **P14, the stages that have no unknowns** (P14a/c stages 1–2). I classed
  them *complete* / *explicit*, since the valid outcome has nothing to give.
  The suspended `run(u, c)` waiting for its key is recorded as the execution
  state *suspended*. It is not a residual of the problem, because the
  stream's tail is not one of the problem's unknowns (stages.json: r1, r2,
  r3).
- **P15b2 under absys.** The printed state says "still elaborating when the
  budget ran out", but the 600 s limit stopped the run while the replies were
  being read. The record says *timeout*, and I kept it. Its cost and storage
  runs say *budget*. That difference is listed in mode_differences.
  - In every P15b/P15b2 run, merge and position are never taken up. zeros,
    the first conjunct, is elaborated for the whole budget (500 000 zeros),
    so neither the fairness question nor the depth-first unfairness is
    reached.
  - Attempt 1 of each run is a 60 s timeout. Attempt 2, the safety rerun, is
    classified.
- **P15c.** I classed it *complete* for an any-one query. No choice is
  committed: both derivations stay live, and answers(1) is only the first one
  printed (QUESTIONS A6).
- **P15d.** I classed it *explicit* through the program's R encoding (the
  quantity's value is the last element before the open tail). h_k and q_k are
  also bound directly.
- **Cost and storage against behaviour.** Six stages differ, all on the
  execution state only:
  - P13a.n100, P13a.ab1, under absys and absys-wake-back: behaviour *error*
    (memory), cost and storage *timeout*.
  - P15b2 under absys: behaviour *timeout*, cost and storage *budget*.

  Every semantic result agrees between modes.

## Rules I think ambiguous

- Whether a stand-in relation's call site is P or R. Rules 1 and 9 point to
  P, while the systems file's "cannot be transcribed" points to R. See item 1.
- Whether the P13 rule's "stopped by a limit" covers a kernel memory kill.
- Whether "explicit" is the right representation for a stage with no unknowns
  while a process is held suspended.

## Files read outside the brief's list

- The brief itself, `~/cp-roles/briefs/classifier-1D-A-absys-P13-P15.md`.
- The environment put the user's auto-memory index, from `~/.claude/projects/.../memory/MEMORY.md`,
  into my context unasked. It has two one-line entries, [redacted by tools/redact-transcripts.py: what the entries are about]. I did not open it, or anything under `~/.claude`,
  myself, with one exception: the tool saved two outputs of my own commands
  (the cat of `README.md`, and of `harnesses/absys/S-mechanisms.md` with
  `harnesses/absys/README.md`) under `~/.claude/projects/.../tool-results/`,
  and I read one of them back, `bzvwjks3t.txt`. It holds only the content of
  those allowed files.
- Nothing else. I did not read `harnesses/QUESTIONS.md` (Q10), which the brief
  cites but does not list. `results/P13-STATUS.tsv` has rows for other
  systems: I filtered them out, and saw only their status counts.
- The program comments point to `programs/absys/README.md` and to other
  batches' programs. I did not open them.

## Summary

**Tokens.** 19 texts, 2756 tokens, by class:

| | P | C | R | S | H |
|---|---|---|---|---|---|
| all 19 texts | 2147 | 10 | 599 | 0 | 0 |
| the 15 primary programs | 1763 | 10 | 571 | 0 | 0 |
| the 4 named variants | 384 | 0 | 28 | 0 | 0 |

- P13a–d: 71 R each (gt, le, pos, nonneg).
- P13e/f and P14a–c: 2 C each (`key p`).
- P15b/b2: 75 R each.
- P15d: 137 R (app, and the value-list indexing).
- P15a1, P15a2, P15c: all P.
- No S mechanism in any program or configuration, and no H.

**Outcomes.** 135 behaviour stage entries:

| problem | entries | semantic | execution state |
|---|---|---|---|
| P13 | 72 | all none reported | 24 error (memory), 48 timeout |
| P14 | 39 | all complete, explicit | P14a/P14c stages suspended (waiting for the next message); P14b finished |
| P15 | 24 | 18 complete, 6 none reported | P15a1, a2, c, d complete and finished; P15b/b2 none reported, 5 budget and 1 timeout |

There are no harness faults, and 6 mode differences. All three
configurations behave identically on P14 and P15. The only exception is
P15b2's final state under absys.

**Expressibility**, per configuration:

| | sub-problems |
|---|---|
| expressible with reformulation | P13a–d, P15b, P15b2, P15d |
| expressible | P13e, P13f, P14a–c, P15a1, P15a2, P15c |

The `.eq` variants change range's meaning, and are reported as named variants.
There is no P08 in this batch, so `late_definition` is empty.
