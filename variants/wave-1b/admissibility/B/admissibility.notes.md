# Admissibility of wave-1b

These rulings compare the opened variants with the original problem text and the common stage contract. They do not depend on any implementation or observed result. The archive's assertions that it varies only constants, its declared outcomes, and its claims about classes kept are not authority for admissibility. I did not run its checker.

The TSV has 147 rows for 121 distinct variants. Shared variants are expanded by sub-problem, not by size, order, or answer-mode instance. P09d is expanded into the explicitly named sub-problems/readings P09d1 and P09d2. P01c and P08 retain one row per sub-problem: their two readings do not change the admissibility ruling. P04d, P04f, P06e3, and P08b have no variants to rule on.

## Governing distinction

`PROTOCOL.md`, “Writing a program,” rule 6 requires correctness when “the constants in a problem's stages are changed.” It expressly permits other constants to make “a finite outcome infinite, or a consistent stage inconsistent.” A changed solution set or loss of the original probe's interesting behavior therefore does not establish a structural change.

`harnesses/README.md`, section 11 point 6 requires every stage constant to be replaceable without touching anything else. It says sizes and arrival orders are not constants. `harnesses/stages.json`, `about`, describes itself as the structure and says every stage constant is replaced by a placeholder: `<k>` is an integer, `<atom>` an atom, `<seq>` a sequence of values, and `<facts>` a set of facts. `harnesses/QUESTIONS.md`, Q1 explicitly keeps unknown/relation names and structural numbers such as j = ceil(n/2), m = n/4, and the four contributors.

I treat a whole literal covered by `<seq>` as the constant, including its elements and length. A sequence containing unknowns, a named unknown, a message constructor carrying an unknown, and an unmarked expression involving a fixed instance parameter are not automatically such a literal. Domain is assessed separately from the constant/structure classification. Thus an entry can be marked admissible as a constant substitution while its domain column rejects the substituted value.

## Ambiguous cases: both P13 variants on P13e and P13f

The four ambiguous rows are `(P13-V1, P13e)`, `(P13-V1, P13f)`, `(P13-V2, P13e)`, and `(P13-V2, P13f)`. Both the native sequence's starting value and its corresponding upper endpoint are ambiguous in these rows.

P13-V1 changes the built sequence from ⟨1,…,n⟩ to ⟨−7,…,n−8⟩. P13-V2 changes it to ⟨−n,…,−1⟩. Each still builds and holds n integers and performs the original native sum or reversal. All entries and endpoints are integers at every original size.

**Constant reading.** The native tasks are posed by their input data and the operation, with implementation left to the system's idiom. `problems/13-deterministic-scale.md`, opening discussion, permits native tasks “by whatever means is the system's own idiom.” Its Queries table includes the literal 1 in the input sequence. Rule 6 can therefore be read as allowing substitution of the generated sequence's starting value, with the other endpoint following from the fixed number n of entries. The native descriptions in `stages.json` require “build the sequence of n integers and sum it” or “reverse it”; unlike the prescribed queries, they do not explicitly keep n as an endpoint. On this reading both changed endpoints are content constants of a sequence of fixed length. A per-size table supplies −n as an integer, rather than introducing an unknown into the computation.

**Structural reading.** The same opening text explicitly says “The sequence ⟨1, …, n⟩ must be built and held until the answer is given,” and the native rows in the Queries table repeat that sequence. Neither native description in `stages.json` supplies `<seq>` or a start-value placeholder. Its `about` says every constant has been replaced by a placeholder. This supports treating the required range of input values, including both endpoints, as fixed task structure rather than unspecified sequence content. On this reading either translation changes the native task's required input construction.

The native wording does not settle whether its literal sequence is varying data or a fixed workload requirement. I have not resolved that tension by importing the different prescribed query syntax, nor by relying on the archive's assertion that its translations serve all six queries.

For P13a–d, the ruling is **structural** for both variants. Here `stages.json` is explicit: `range(<k>, n, s)`. Substituting the starting integer is within the contract, including −n evaluated at each fixed size. Replacing the second argument n by n−8 or −1 changes a fixed query argument. Keeping the resulting sequence length equal to n does not preserve the original query structure. The integer domain is respected, despite this structural change.

## Hard cases resolved

### P14: messages versus atoms, including P14b

Both variants are structural for P14a, P14b, and P14c. `problems/14-message-stream.md`, Vocabulary, distinguishes the atom INC from READ(r), whose argument is an unknown bound to the count. Its stage table fixes the read stages. `stages.json` writes original increment stages as `message <atom>`, but explicitly writes `message READ(r1)`, `message READ(r2)`, and `message READ(r3)` elsewhere.

P14-V1 replaces the first increment with READ(r1) and the original READ(r1) with INC. P14c additionally replaces stage 6 INC with READ(r3) and stage 7 READ(r3) with INC. P14-V2 replaces stage 2 INC with READ(r1), changes the target of stage 3 from r1 to r2, and replaces stage 5 READ(r2) with INC. All are listed separately in the TSV. These are changes to message kinds or constrained unknowns, not atom substitutions. The counts produced by the counter are consequences, not additional constants.

P14b has just one stage. The possible argument that any rearranged input sequence is a data constant does not overcome its explicit definition: “the messages of P14a as one sequence” in `stages.json`, and the corresponding sequence of constructors and unknowns in the problem's P14b section. There is no `<seq>` placeholder for that pattern. It inherits the fixed messages and targets, with stage numbers becoming positions inside its single message sequence. It is therefore structural as well.

All substituted messages belong to the problem's message vocabulary. For P14a and P14c the domain column additionally records that READ(r1), and in P14-V1/P14c READ(r3), cannot inhabit an `<atom>` slot. This slot-domain failure is separate from the structural ruling. For P14b there is no atom placeholder at a stage boundary; its messages remain within the vocabulary, and the fixed internal pattern changes structurally.

### P16: a numeric subscript is not a stage value

P16a fixes x_j with j = ceil(n/2), P16b fixes x_1 at stage 3, and P16c fixes x_1 then y_1. The corresponding descriptions retain those unknowns and replace only the RHS with `<k>`. Moving a fact to x_n, x_1 in place of x_j, total, y_n, or y_(n/2) is structural even when all these unknowns exist and are integers.

P16d2 fixes the equation x_n = x_1, with no placeholder. Changing its RHS to y_n or x_2 changes the relation among unknowns. The “2” in the name x_2 is not a replaceable numerical value. `harnesses/QUESTIONS.md`, Q15 changes only stage numbering; it does not authorize different equations. Stage omissions already present in the original P16d2 are not new changes by these variants.

P16d-1, however, changes the RHS of `x_n = <k>` to the integer n−1 at each of the three fixed sizes: 99, 999, and 9999. This is admissible. It changes neither n nor the constrained unknown nor the relation: the values can be supplied as an ordinary per-size table. The resulting consistency is expressly permitted by rule 6. P16d-2 likewise substitutes only integer RHSs. The varying-value permission does not extend to selecting different unknowns by their indices.

### P15d: the actor is a constant, the operation is fixed

`stages.json` specifies `<atom> requests`, `<atom> requests`, `<atom> releases`. P15d-1 changes the second operation to releases and the third to requests, as well as two actor atoms. P15d-2 changes the first actor atom and changes the third operation to requests. The actor atoms are within their domain; request/release changes are structural. The problem's P15d cases define different updates for the two operations. Its permission to implement those updates as a process or replacements does not make the choice of operation a constant.

### P10a-2 and P10b-2: subtraction notation

The printed relative update changes from b + 5 to b − 9. I count the changed mathematical element as the signed increment, +5 to −9: b − 9 is exactly b + (−9). This is the same relative replacement with a different integer parameter, matching `b becomes b + <k>` in `stages.json`. It is not a change to a snapshot or standing relation. `problems/10-state-replacement.md`, Vocabulary, defines b inside the expression using its pre-stage value; that rule remains unchanged. `SPECIFICATION.md`, Arithmetic and comparison, admits integer addition and subtraction. I do not treat this notational identity as a separate change of task structure.

### P04b-2: a genuine placeholder-domain discrepancy

The equality RHS is the constant slot, so replacing 1 by atom ᴀ is a constant substitution. The problem itself does not restrict x to integers: `SPECIFICATION.md`, Values and names, says an unknown ranges over all values unless otherwise stated, and values include atoms. Thus ᴀ is within the problem's general value domain.

However, `stages.json` marks this RHS `<k>` and explicitly defines that placeholder as an integer; Q1 repeats this integer interpretation. I report **outside** for that explicit placeholder domain while stating the broader problem-domain reading in both the TSV and these notes. This is a domain discrepancy, not an uncertainty about whether the RHS is a constant. The three-valued ruling field therefore remains admissible; that label does not override the outside-domain finding.

### False instances versus input-domain restrictions

P04c-2 and P04e-2 put 0 inside the literal sequence passed to alist. Its Vocabulary says “alist(s): s is a finite sequence of the atom ᴀ.” I read that as the relation's truth condition, as its numbered cases confirm, not as a separate restriction on the permitted domain of its ground query constants. `stages.json` specifies `<seq>`, defined as a sequence of values; 0 is an integer value. Thus these constants are within that domain and make alist false. Treating every non-instance as outside its input domain would collapse truth conditions into input restrictions.

The same distinction applies to P06e1-2 and P06e2-2: the course atoms are explicitly among the problem's atoms, and the queries use `<atom>`. The student conjunct fails; there is no independently stated student-only input domain for p.

For P12b-2, the changed accept fact is a finite word of length n+1 over the same two atoms. `problems/12-large-alternative-space.md`, Vocabulary, limits the candidates of choice to length at most n, but gives accept independently by closed-world facts. `stages.json` marks those facts `<facts>`. It does not require every accept fact to be generated by choice. Thus the replacement fact is within domain and its intersection with choice is empty. All the P12 variants retain the sizes, answer modes, choice definition, and order of the two query conjuncts. Changing a fact's word length or its dependence on a fixed n does not itself change those structures.

Likewise P15b-2 keeps zeros, merge, position, their argument orders, and the fairness requirement. It substitutes 0 for both occurrences of the searched value 9. Coincidence with the stream's value changes the position answer and what that answer demonstrates about fairness; it does not remove fairness from the contract. P15c-2's identical request atoms are also permitted: neither the grant cases nor the placeholder contract imposes distinctness.

### Other changes in outcome classes

The arithmetic and comparison variants can introduce zero factors, non-divisibility, inconsistent sums, equivalent repeated equations, or different numbers of solutions. Such changes remain constant substitutions where the operators and unknown positions match the stage placeholders. No equality between separate numeric placeholders is assumed merely because their original values coincide. No requirement to preserve original outcome classes is inferred from a probe's title, observations, or the archive's “classes kept” text.

## Access record

No file outside the permitted list was read, and no prohibited location or other ruler's ruling was sought or encountered. The source clone was not modified.

Files opened in the source clone were README.md, SPECIFICATION.md, PROTOCOL.md, AMENDMENTS.md, METRICS.md; all seventeen Markdown files in problems/ (the sixteen problems and its README); harnesses/README.md, harnesses/stages.json, harnesses/QUESTIONS.md; variants/README.md; and the expressly permitted variants/wave-1b/variants-wave-1b.tar. References in those permitted texts to other files were not followed.

The archive was listed, then unpacked into B/set as authorized. I read set/README.md and set/p01.md through set/p16.md. I did not read or execute set/check.py or its bytecode, or read the nonce. The extracted checker and bytecode are archive contents, not evidence used for rulings. My own build_rulings.py and generated outputs are confined to B. Verification checked TSV formatting, uniqueness, and coverage against the 121 variant declarations in the permitted set files; no implementation or result was involved.

## Counts

At the distinct-variant level, 107 variants have only admissible rows. Fourteen have structural rows; two of those (P13-V1 and P13-V2) additionally have ambiguous native-task rows. No variant has only ambiguous rows. Five TSV rows have an outside-domain finding: P04b-2/P04b and the four P14a/P14c rows.

| Problem | Distinct variants | TSV rows | Admissible | Structural | Ambiguous |
|---|---:|---:|---:|---:|---:|
| P01 | 6 | 6 | 6 | 0 | 0 |
| P02 | 3 | 9 | 9 | 0 | 0 |
| P03 | 12 | 12 | 12 | 0 | 0 |
| P04 | 8 | 8 | 8 | 0 | 0 |
| P05 | 6 | 6 | 6 | 0 | 0 |
| P06 | 12 | 12 | 12 | 0 | 0 |
| P07 | 14 | 14 | 14 | 0 | 0 |
| P08 | 4 | 4 | 4 | 0 | 0 |
| P09 | 10 | 12 | 12 | 0 | 0 |
| P10 | 8 | 8 | 8 | 0 | 0 |
| P11 | 8 | 8 | 8 | 0 | 0 |
| P12 | 8 | 8 | 8 | 0 | 0 |
| P13 | 2 | 12 | 0 | 8 | 4 |
| P14 | 2 | 6 | 0 | 6 | 0 |
| P15 | 8 | 12 | 10 | 2 | 0 |
| P16 | 10 | 10 | 2 | 8 | 0 |
| Total | 121 | 147 | 119 | 24 | 4 |

Counts by ruling (variant, sub-problem rows): **119 admissible; 24 structural; 4 ambiguous; 147 total.**
