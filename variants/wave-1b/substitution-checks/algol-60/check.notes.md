# Independent substitution check: ALGOL 60, wave 1b

Checked all 840 data lines of the supplied manifest, in its original order.
The result is 831 `correct`, no `wrong`, and 9 `unclear`. All 579
`substituted` entries are correct. Of the 261 `cannot substitute` entries,
252 have confirmed reasons and 9 have encoding ambiguities described below.
This check makes no admissibility ruling.

## Method

The source tree was read at
`.`; all writes were confined to
`variants/wave-1b/substitution-checks/algol-60`. The supplied tar was
unpacked into `set/`. No committed or substituted file was edited. No ALGOL
program, harness, system, verifier generator, or variant checker was run.
Only read-only inspection commands, the explicitly requested archive
extraction, and independently written Python inspection scripts were used.

I read `set/p01.md` through `set/p16.md` and transcribed the variant inputs
into `audit.py`, independently of the verifier's substitution generator.
I read the original `.constants` files and `CONSTANTS` comments of all 291
distinct programs named in the manifest, and all 543 distinct substituted
constants files. Each manifest row was checked separately, including rows
that share a file. The normalized constants comments agree across report,
x1 and x1sim for each program name; normalization removes reserved-word
underlining only. `audit.reads.txt` records the script's source-file reads.

For every substituted row, the script:

- Uses `harnesses/stages.json` to identify the instance, n, stage numbers,
  and relation order, and checks its agreement with the manifest.
- Encodes the entire expected constants file from the variant and the
  committed program's declared layout. It compares every integer with the
  supplied file, retaining sequence and fact order. Thus it checks changed
  values, missed substitutions, and unwanted changes to unchanged values.
- Separately compares the original and substituted stage-tag sequences,
  entry counts and entry order. Sequence lengths and fact counts are
  encoded values and change when the variant changes their contents.
- Retains the unchanged pick facts, P06e closed world and P08c base-case
  constants. Signed values are compared as integers.

Specific encoding checks included P02b's stage placement in all six
orders; P07a's fixed file order despite the instance's relation order;
P03/P06's two lengths before their elements; P15a's length and elements
for each sequence in succession; empty sequences as length zero; P06e's
documented atom codes; P10's subtraction by 9 as the additive constant
−9; and P14/P15d's message-kind codes.

P12 facts were expanded independently at n=8,12,16, for both answer modes,
using L=1 and R=2. This includes the empty fact, the half-length formula,
and P12b-2's full fact of length n+1. P16d-1 was checked at n=100,1000,10000
against stage 2 value 0 and stage 3 values 99,999,9999. P16d-2 requires
stage 2 value 4 and stage 3 value 3 at every size. All match.

For refusal entries, I inspected the original declarations and relevant
input and stage-construction code, with static assertions checked in all
three configurations. P13a–d expose only the lower range endpoint; the
upper endpoint is the harness's n rather than the variant's n−8 or −1.
P13e/f build 1..n directly and have no constants file. P16a fixes its
target index at ceil(n/2), P16b fixes its final fact on x1, and P16c fixes
its facts on x1/y1; the variants change those targets, which are absent
from the constants files. P16d2 has no constants file and constructs its
last equality on x_n and x1 directly. These reasons hold at every listed
size and order; no equivalent relation or partial substitution was used
to replace the information the variant actually poses.

## Wrong entries

None.

## Unclear entries

These are encoding questions about the committed programs, not questions
about variant admissibility. No alternate constants files were written.

### P04b-2: 3 entries

The local `CONSTANTS` comment calls k “the integer of the alternative
x = k”, and the answer printer prints that integer without an atom tag.
That supports the verifier's reading. However,
`programs/algol-60/README.md` says at lines 430–431 that the atom A is code
1, and at lines 691–694 that values use integers with an atom represented
by its code. P04b's assignment and output code does not distinguish the
integer 1 from atom code 1. The permitted documentation does not
unambiguously state whether that general coding convention applies to
this scalar constant. Consequently I cannot confirm the claim that the
encoding has no atom representation. Being byte-identical to the
original file alone does not settle its interpretation.

| variant | configuration | instance | program |
|---|---|---|---|
| P04b-2 | report | P04b | programs/algol-60/report/P04b.alg |
| P04b-2 | x1 | P04b | programs/algol-60/x1/P04b.a60 |
| P04b-2 | x1sim | P04b | programs/algol-60/x1sim/P04b.a60 |

### P15c-1 and P15d-2: 6 entries

Both local comments describe atom codes and give A=1 and B=2, but provide
no code for C. They do not explicitly say that these are the only
representable atoms. P15c passes integer p/q through grant and prints the
selected code generically. P15d likewise stores p in holder or the queue,
compares codes, and prints them generically; 0 is reserved for none.
Neither program restricts atom codes to 1 and 2.

Thus a fresh code such as C=3 fits the data representation without code
changes. The broader program README also says that atoms use integer
codes (lines 1625–1626). On the other hand, the supplied mapping does not
actually assign C a code or state an extension rule in these local
comments. The verifier's assertion that C has no assigned code is true;
its stronger conclusion that the encoding cannot represent C depends on
whether that mapping is closed. The permitted documentation does not
resolve that distinction, so these refusals are `unclear`.

| variant | configuration | instance | program |
|---|---|---|---|
| P15c-1 | report | P15c | programs/algol-60/report/P15c.alg |
| P15c-1 | x1 | P15c | programs/algol-60/x1/P15c.a60 |
| P15c-1 | x1sim | P15c | programs/algol-60/x1sim/P15c.a60 |
| P15d-2 | report | P15d | programs/algol-60/report/P15d.alg |
| P15d-2 | x1 | P15d | programs/algol-60/x1/P15d.a60 |
| P15d-2 | x1sim | P15d | programs/algol-60/x1sim/P15d.a60 |

## Reading scope

No task-source file outside the named permitted files/directories was
read. There were two over-reads of restricted portions of permitted
files during the initial guidance read:

- `harnesses/algol-60/README.md` was read in full, beyond the constants-file
  contract and value encoding portions authorized in the brief.
- `harnesses/README.md` was read from the section 11 heading through the
  section 12 heading, including points 1–5 and 7, beyond authorized point 6.

No results, transcripts, other systems' folders, admissibility rulings,
git metadata, or web sources were read. References to such files inside
permitted documents were not followed. The extracted `check.py` and
compiled checker were neither read nor run; the verifier's `make.py` was
not read or run. Scripts and reports created for this check are inside
the authorized output workspace.

## Counts by status and verdict

| manifest status | correct | wrong | unclear | total |
|---|---:|---:|---:|---:|
| substituted | 579 | 0 | 0 | 579 |
| cannot substitute | 252 | 0 | 9 | 261 |
| total | 831 | 0 | 9 | 840 |
