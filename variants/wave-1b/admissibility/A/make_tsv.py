#!/usr/bin/env python3
"""Writes admissibility.tsv from the rulings below (ruler A, wave-1b)."""
import collections, os

OUT = os.path.dirname(os.path.abspath(__file__))

SJ = "harnesses/stages.json"
R6 = "PROTOCOL.md, Writing a program, rule 6 (constants may change; 'a variant's outcomes need not have the same classes as the original's')"
Q1 = "harnesses/QUESTIONS.md Q1 (placeholders <k>/<atom>/<seq>/<facts> are the constants; sizes n, j = ceil(n/2), m = n/4 are structure)"

rows = []
def r(v, sp, ruling, elements, domain, reason):
    rows.append((v, sp, ruling, elements, domain, reason))

# ---------- P01
for v, el in [("P01a-1", "stage 3 value of z (2 -> -13): constant"),
              ("P01a-2", "stage 3 value of z (2 -> 41): constant")]:
    r(v, "P01a", "admissible", el, "within (integer; SPECIFICATION.md Values)",
      f"{SJ} P01a stage 3 'z = <k>'; {R6}")
r("P01b-1", "P01b", "admissible", "stage 1 sequence (<1,2> -> <5>): constant; stage 2 sequence (<3> -> <7,8>): constant",
  "within (sequences of integers; SPECIFICATION.md Values: 'finite sequences of values')",
  f"{SJ} P01b 'conc(<seq>, s, t)', 's = <seq>'; <seq> is 'a sequence of values' (stages.json about), so its length is part of the constant; {R6}")
r("P01b-2", "P01b", "admissible", "stage 1 sequence (<1,2> -> <4,-1,9>): constant; stage 2 sequence (<3> -> <>): constant",
  "within (<> is a finite sequence; SPECIFICATION.md Values)",
  f"{SJ} P01b '<seq>' placeholders; {R6}")
for v, el in [("P01c-1", "query sequence (<1> -> <3,4>): constant"), ("P01c-2", "query sequence (<1> -> <-2>): constant")]:
    r(v, "P01c", "admissible", el, "within (sequence of integers)", f"{SJ} P01c 'x = <seq> ++ x'; both readings kept (problems/01 lines 36-45); {R6}")

# ---------- P02
p02 = {"P02-V1": "A (16 -> 12): constant; B (10 -> 5): constant; C (12 -> 2): constant",
       "P02-V2": "A (16 -> 20): constant; B (10 -> 7): constant; C (12 -> 10): constant",
       "P02-V3": "A (16 -> 0): constant; B (10 -> 1): constant; C (12 -> 1): constant"}
for v, el in p02.items():
    for sp in ["P02a", "P02b", "P02c"]:
        r(v, sp, "admissible", el + "; R2 (no constant) unchanged; order of relations unchanged",
          "within (integers; problems/02 line 7 'All unknowns are integers')",
          f"{SJ} {sp}: 'R1: u + v = <k>', 'R3: u + <k> = <k>' (P02b/P02c by reference to R1-R3); {R6} ('a consistent stage inconsistent', V2; finite to infinite, V3)")

# ---------- P03
p03 = [("P03a-1", "P03a", "both input sequences (<1,2>,<3> -> <>,<7,-2>): constant"),
       ("P03a-2", "P03a", "both input sequences (-> <4,4,9>,<>): constant"),
       ("P03b-1", "P03b", "third argument (<1,2> -> <5,6,7>): constant"),
       ("P03b-2", "P03b", "third argument (<1,2> -> <>): constant"),
       ("P03c-1", "P03c", "first and third arguments (<1>,<1,2,3> -> <2>,<1,2,3>): constant"),
       ("P03c-2", "P03c", "first and third arguments (-> <8,9>,<8,9>): constant"),
       ("P03d-1", "P03d", "second and third arguments (<3>,<1,2,3> -> <2,3>,<1,2,3>): constant"),
       ("P03d-2", "P03d", "second and third arguments (-> <1>,<1,2,3>): constant"),
       ("P03e-1", "P03e", "first argument (<1,2,3> -> <6,-1,6,0>): constant"),
       ("P03e-2", "P03e", "first argument (<1,2,3> -> <>): constant"),
       ("P03f-1", "P03f", "second argument (<1,2,3> -> <9>): constant"),
       ("P03f-2", "P03f", "second argument (<1,2,3> -> <2,7,7,5,1>): constant")]
for v, sp, el in p03:
    r(v, sp, "admissible", el + "; which arguments are unknown unchanged",
      "within (finite sequences of integers)",
      f"{SJ} {sp} query with <seq> in the known places and the same unknowns; {R6}")

# ---------- P04
r("P04a-1", "P04a", "admissible", "value in the disjunct (1 -> 6): constant", "within (integer)", f"{SJ} P04a 'loop(x) or x = <k>'; {R6}")
r("P04a-2", "P04a", "admissible", "value in the disjunct (1 -> -4): constant", "within (integer)", f"{SJ} P04a 'loop(x) or x = <k>'; {R6}")
r("P04b-1", "P04b", "admissible", "value in the disjunct (1 -> 0): constant", "within (integer)", f"{SJ} P04b 'x = <k> or loop(x)'; {R6}")
r("P04b-2", "P04b", "ambiguous", "value in the disjunct (1 -> atom 'a): ambiguous (an integer placeholder <k> filled with an atom)",
  "within (problems/04 gives x no domain; SPECIFICATION.md Values and names: 'An unknown ranges over all values unless its problem says otherwise'); but outside the type stages.json gives the placeholder (<k>, 'an integer')",
  f"{SJ} P04b 'x = <k>' and about: '<k> for an integer' (structure reading: the kind of constant is fixed) vs SPECIFICATION.md Values and names, problems/04 line 15 (A is an atom of the problem) (constant reading); see notes")
r("P04c-1", "P04c", "admissible", "ground sequence (<a,a> -> <a,a,a,a,a>): constant", "within (sequence of the problem's atom)", f"{SJ} P04c 'alist(<seq>)'; {R6}")
r("P04c-2", "P04c", "admissible", "ground sequence (<a,a> -> <a,0,a>): constant", "within (<seq> is 'a sequence of values'; 0 and 'a are values)", f"{SJ} P04c 'alist(<seq>)'; {R6} (true becomes false)")
r("P04e-1", "P04e", "admissible", "ground sequence (<a,a> -> seven a's): constant", "within", f"{SJ} P04e 'alist(<seq>)'; {R6}")
r("P04e-2", "P04e", "admissible", "ground sequence (<a,a> -> <a,a,a,0>): constant", "within (sequence of values)", f"{SJ} P04e 'alist(<seq>)'; {R6}")

# ---------- P05
p05 = [("P05a-1", "P05a", "stage 2 bound (1 -> 0): constant; stage 3 excluded value (2 -> 3): constant"),
       ("P05a-2", "P05a", "stage 2 bound (1 -> 2): constant; stage 3 excluded value (2 -> 1): constant"),
       ("P05b-1", "P05b", "stage 1 bound (1 -> 2): constant"),
       ("P05b-2", "P05b", "stage 1 bound (1 -> 3): constant"),
       ("P05c-1", "P05c", "stage 2 value (4 -> 2): constant; stage 3 value (3 -> 3, unchanged)"),
       ("P05c-2", "P05c", "stage 2 value (4 -> 0): constant; stage 3 value (3 -> 1): constant")]
for v, sp, el in p05:
    r(v, sp, "admissible", el + "; pick's facts unchanged",
      "within (integers; SPECIFICATION.md Arithmetic and comparison: comparisons hold only of integers)",
      f"{SJ} {sp} 'x > <k>', 'x != <k>', 'x = <k>'; {R6}")

# ---------- P06
p06 = [("P06a-1", "P06a", "stage 1 excluded value (1 -> -3): constant; stage 2 value (2 -> -3): constant"),
       ("P06a-2", "P06a", "stage 1 excluded value (1 -> 0): constant; stage 2 value (2 -> 5): constant"),
       ("P06b-1", "P06b", "stage 1 value (2 -> 4): constant; stage 2 excluded value (1 -> 4): constant"),
       ("P06b-2", "P06b", "stage 1 value (2 -> -1): constant; stage 2 excluded value (1 -> 7): constant"),
       ("P06c-1", "P06c", "stage 1 excluded value (1 -> 8): constant; stage 2 value (1 -> 3): constant"),
       ("P06c-2", "P06c", "stage 1 excluded value (1 -> -2): constant; stage 2 value (1 -> -2): constant")]
for v, sp, el in p06:
    r(v, sp, "admissible", el, "within (integers; x ranges over all values, problems/06 lines 15, 79-81)",
      f"{SJ} {sp} 'not (x = <k>)', 'x = <k>'; {R6}")
r("P06d-1", "P06d", "admissible", "s1 (<1,2,3,4> -> <5,3,5,8,1>): constant; s2 (<2,4,6> -> <1,5>): constant", "within (sequences of integers)", f"{SJ} P06d 'setdiff(<seq>, <seq>, d)'; {R6}")
r("P06d-2", "P06d", "admissible", "s1 (-> <2,4>): constant; s2 (-> <4,2,9>): constant", "within (sequences of integers)", f"{SJ} P06d 'setdiff(<seq>, <seq>, d)'; {R6}")
for v, sp, a in [("P06e1-1", "P06e1", "brown -> smith"), ("P06e1-2", "P06e1", "brown -> c101"),
                 ("P06e2-1", "P06e2", "smith -> brown"), ("P06e2-2", "P06e2", "smith -> c301")]:
    r(v, sp, "admissible", f"query atom ({a}): constant; closed world unchanged",
      "within (an atom of the problem, problems/06 lines 58-60)",
      f"{SJ} {sp} 'nonmajor(<atom>)'; {R6} (true/false may swap)")

# ---------- P07
p07 = [("P07a-1", "P07a", "three right-hand sides (12,7,3 -> -4,6,10): constant"),
       ("P07a-2", "P07a", "three right-hand sides (-> 20,20,-5): constant"),
       ("P07b-1", "P07b", "two right-hand sides (10,4 -> 3,-9): constant"),
       ("P07b-2", "P07b", "two right-hand sides (10,4 -> 10,3): constant"),
       ("P07c-1", "P07c", "right-hand side (10 -> -6): constant"),
       ("P07c-2", "P07c", "right-hand side (10 -> 0): constant"),
       ("P07d-1", "P07d", "u (2 -> -3): constant; v (14 -> 12): constant"),
       ("P07d-2", "P07d", "u (2 -> 0): constant; v (14 -> 0): constant"),
       ("P07e-1", "P07e", "u (2 -> 5): constant; v (15 -> -35): constant"),
       ("P07e-2", "P07e", "u (2 -> 0): constant; v (15 -> 4): constant"),
       ("P07f-1", "P07f", "two right-hand sides (10,11 -> -3,4): constant"),
       ("P07f-2", "P07f", "two right-hand sides (10,11 -> 7,7): constant"),
       ("P07g-1", "P07g", "right-hand side (9 -> 0): constant"),
       ("P07g-2", "P07g", "right-hand side (9 -> 50): constant")]
for v, sp, el in p07:
    r(v, sp, "admissible", el + "; relations, unknowns and order unchanged",
      "within (integers; problems/07 line 6 'All unknowns are integers')",
      f"{SJ} {sp} (every right-hand side and given value is <k>); {R6}")

# ---------- P08
r("P08a-1", "P08a", "admissible", "stage 6 prefix (<42> -> <-8>): constant; stages 1-5 unchanged", "within (sequence of integers)", f"{SJ} P08a stage 6 'b = <seq> ++ c'; {R6}")
r("P08a-2", "P08a", "admissible", "stage 6 prefix (<42> -> <3,4>): constant; stages 1-5 unchanged", "within (sequence of integers)", f"{SJ} P08a stage 6 'b = <seq> ++ c' (<seq> has no fixed length); {R6} (stage 6 becomes inconsistent)")
r("P08c-1", "P08c", "admissible", "stage 2 sequence (<1,2> -> <7,-3,7>): constant; stage 3 case 1 unchanged", "within (sequence of integers)", f"{SJ} P08c stage 2 'rev(<seq>, b)'; {R6}")
r("P08c-2", "P08c", "admissible", "stage 2 sequence (<1,2> -> <5>): constant; stage 3 case 1 unchanged", "within (sequence of integers)", f"{SJ} P08c stage 2 'rev(<seq>, b)'; {R6}")

# ---------- P09
r("P09a-1", "P09a", "admissible", "B's sequence (<1,2,3> -> <4,-4>): constant", "within", f"{SJ} P09a 'B: rev(<seq>, b)'; {R6}")
r("P09a-2", "P09a", "admissible", "B's sequence (<1,2,3> -> <0,0,9,1>): constant", "within", f"{SJ} P09a 'B: rev(<seq>, b)'; {R6}")
r("P09b-1", "P09b", "admissible", "A's two values (1,2 -> 5,5): constant; B's value (3 -> -2): constant", "within (integers)", f"{SJ} P09b 'A: x = <k> and x = <k>; B: y = <k>'; {R6} (A becomes consistent; see notes)")
r("P09b-2", "P09b", "admissible", "A's two values (1,2 -> 0,-1): constant; B's value (3 -> 8): constant", "within (integers)", f"{SJ} P09b; {R6}")
r("P09c-1", "P09c", "admissible", "gen's start (1 -> -1): constant; gen's bound 5 unchanged", "within (integer; gen's cases compare n with 5)", f"{SJ} P09c 'gen(<k>, s)'; {R6}")
r("P09c-2", "P09c", "admissible", "gen's start (1 -> 4): constant", "within (integer)", f"{SJ} P09c 'gen(<k>, s)'; {R6} (one solution becomes none)")
r("P09d-1", "P09d", "admissible", "genu's start (1 -> -5): constant; both readings kept", "within (integer)", f"{SJ} P09d 'genu(<k>, s)'; {R6}")
r("P09d-2", "P09d", "admissible", "genu's start (1 -> 10): constant; both readings kept", "within (integer)", f"{SJ} P09d 'genu(<k>, s)'; {R6}")
r("P09e-1", "P09e", "admissible", "first offset (1 -> 3): constant; second offset (1 -> 3): constant", "within (integers)", f"{SJ} P09e 'x = y + <k> and y = x - <k>' (two separate placeholders); {R6}")
r("P09e-2", "P09e", "admissible", "first offset (1 -> 1, unchanged); second offset (1 -> 2): constant", "within (integers)", f"{SJ} P09e 'x = y + <k> and y = x - <k>': two placeholders, not one constant written twice; {R6} (infinite becomes none; see notes)")

# ---------- P10
r("P10a-1", "P10a", "admissible", "stage 1 value (10 -> -4): constant; stage 2 increment (5 -> 12): constant; stage 3 value (7 -> 0): constant", "within (integers)", f"{SJ} P10a 'b becomes <k>', 'b becomes b + <k>'; {R6}")
r("P10a-2", "P10a", "ambiguous", "stage 1 value (10 -> 3): constant; stage 2 'b + 5' -> 'b - 9': ambiguous (as <k> = -9 a constant; as a change of the primitive from + to - a change of the relation stated); stage 3 value (7 -> 25): constant",
  "within (integers; -9 is an integer)",
  f"{SJ} P10a stage 2 'b becomes b + <k>' (+ fixed, <k> an integer) vs SPECIFICATION.md Arithmetic (+ and - are distinct primitive relations); b - 9 = b + (-9) gives the same valid outcomes; see notes")
r("P10b-1", "P10b", "admissible", "coefficient (2 -> 3): constant; stages 2-4 values (10,5,7 -> -4,12,0): constant", "within (integers)", f"{SJ} P10b 'd = <k> * b', P10a stages by reference; {R6}")
r("P10b-2", "P10b", "ambiguous", "coefficient (2 -> -1): constant; stage 2 value (10 -> 3): constant; stage 3 'b + 5' -> 'b - 9': ambiguous (as P10a-2); stage 4 value (7 -> 25): constant",
  "within (integers)", f"{SJ} P10b stage 3 'P10a stage 2: b becomes b + <k>' vs SPECIFICATION.md Arithmetic; see notes (as P10a-2)")
r("P10c-1", "P10c", "admissible", "b's values and increment (10,5,7 -> 6,1,-2): constant; coefficient (2 -> 3): constant", "within (integers)", f"{SJ} P10c 'b becomes <k>', 'd becomes <k> * b', 'b becomes b + <k>'; {R6}")
r("P10c-2", "P10c", "admissible", "b's values and increment (10,5,7 -> -5,20,4): constant; coefficient (2 -> 2, unchanged)", "within (integers)", f"{SJ} P10c; {R6}")
r("P10d-1", "P10d", "admissible", "stage 2 bound, and so the relation stage 3 withdraws (1 -> 5): constant", "within (integer)", f"{SJ} P10d stage 2 'x > <k>', stage 3 'withdraw the relation of stage 2'; {R6}")
r("P10d-2", "P10d", "admissible", "stage 2 bound (1 -> 2): constant", "within (integer)", f"{SJ} P10d stage 2 'x > <k>'; {R6}")

# ---------- P11
p11 = [("P11a-1", "P11a", "test bound (2 -> 3): constant"), ("P11a-2", "P11a", "test bound (2 -> 4): constant"),
       ("P11b-1", "P11b", "test bound (2 -> 1): constant"), ("P11b-2", "P11b", "test bound (2 -> 3): constant"),
       ("P11c-1", "P11c", "stage 2 excluded value (1 -> 3): constant"), ("P11c-2", "P11c", "stage 2 excluded value (1 -> 2): constant"),
       ("P11d-1", "P11d", "stage 3 excluded value (1 -> 2): constant"), ("P11d-2", "P11d", "stage 3 excluded value (1 -> 3): constant")]
for v, sp, el in p11:
    r(v, sp, "admissible", el + "; order of conjuncts, commit stage and pick unchanged", "within (integer)",
      f"{SJ} {sp} ('x >= <k>' / 'x != <k>'; commit stage unchanged); {R6}")

# ---------- P12
p12 = [("P12a-1", "P12a", "accept facts (<R> and L^n -> <> and R L^(n-1)): constant; dependence on n (L^n -> R L^(n-1)): constant"),
       ("P12a-2", "P12a", "accept facts (-> L^(n/2) R^(n/2) and <R,R>): constant; dependence on n (h = n/2): constant"),
       ("P12b-1", "P12b", "accept facts (<R> -> <L,R>): constant"),
       ("P12b-2", "P12b", "accept facts (<R> -> R^(n+1)): constant; dependence on n: constant"),
       ("P12c-1", "P12c", "accept facts (R^n -> R^(n-1) L): constant; dependence on n: constant"),
       ("P12c-2", "P12c", "accept facts (R^n -> R^(n-1)): constant; dependence on n: constant"),
       ("P12d-1", "P12d", "accept facts (L^n -> L^(n-1) R): constant; dependence on n: constant"),
       ("P12d-2", "P12d", "accept facts (L^n -> L^(n-1)): constant; dependence on n: constant")]
for v, sp, el in p12:
    dom = "within (facts of sequences over the problem's atoms L and R; problems/12 states no domain for accept's facts)"
    if v == "P12b-2":
        dom = "within (R^(n+1) is a sequence of the problem's atoms; accept has no stated length bound, only choice's candidates are bounded by n)"
    r(v, sp, "admissible", el + "; choice, n, conjunct order, answer modes unchanged; where the solutions lie (a consequence of the facts): constant",
      dom,
      f"{SJ} {sp} '... with {sp}'s accept <facts>' and P12 note 'the facts depend on n, and the program holds them'; problems/12 lines 34-39 (accept given per query); line 41 (positions 'for reference only, and not as valid outcomes'); {R6}; see notes")

# ---------- P13
for v, start, end, dep in [("P13-V1", "1 -> -7", "n -> n - 8", "none"), ("P13-V2", "1 -> -n", "n -> -1", "start depends on n")]:
    depel = "; start as a function of n: ambiguous" if v == "P13-V2" else ""
    for sp in ["P13a", "P13b", "P13c", "P13d"]:
        r(v, sp, "structural",
          f"range start ({start}): constant{depel}; range end, the second argument ({end}): structure",
          "within (integers)",
          f"{SJ} {sp} 'range(<k>, n, s)': only the first argument is a placeholder, the second is the size n; {Q1}; stages.json about 'Sizes n ... are structure, not constants'; see notes")
    for sp in ["P13e", "P13f"]:
        r(v, sp, "ambiguous",
          f"values of the native sequence (<1..n> -> <{'-7..n-8' if v=='P13-V1' else '-n..-1'}>, count n kept): ambiguous{depel}",
          "within (integers)",
          f"{SJ} {sp} 'native: build the sequence of n integers' has no placeholder, and problems/13 lines 16-18, 79-80 fix <1,...,n> (structure reading) vs harnesses/README.md 11.6 listing only P04d, P04f, P08b as without constants, so P13e/f share P13a's start constant (constant reading); see notes")

# ---------- P14
for v in ["P14-V1", "P14-V2"]:
    if v == "P14-V1":
        a = ("stage 1 message (INC -> READ(r1)): structure; stage 3 message (READ(r1) -> INC): structure; "
             "unknown decided at stage 1 instead of 3: structure; stages 2, 4 INC, stage 5 READ(r2) unchanged")
        c = a + "; stage 6 message (INC -> READ(r3)): structure; stage 7 message (READ(r3) -> INC): structure"
        dom = "outside (stage 1 message: READ(r1) in an <atom> place; READ(r) is a message with an unknown, not an atom)"
        domc = "outside (stage 1 and stage 6 messages: READ(...) in <atom> places)"
    else:
        a = ("stage 2 message (INC -> READ(r1)): structure; stage 3 message (READ(r1) -> READ(r2)): structure (which unknown it constrains); "
             "stage 5 message (READ(r2) -> INC): structure; stages 1, 4 INC unchanged")
        c = a + "; stages 6 INC, 7 READ(r3) unchanged"
        dom = "outside (stage 2 message: READ(r1) in an <atom> place)"
        domc = dom
    reason = f"{SJ} P14a stages 1, 2, 4 'message <atom>' and stages 3, 5 'message READ(r1)', 'message READ(r2)' (READ stages carry no placeholder); problems/14 lines 28-34"
    r(v, "P14a", "structural", a, dom, reason)
    r(v, "P14b", "structural", "the sequence's messages, as P14a's: " + a.replace("stage ", "position "), dom.replace("stage", "position"),
      f"{SJ} P14b 'the counter receives the messages of P14a as one sequence' (P14b inherits P14a's structure); problems/14 lines 38-39")
    r(v, "P14c", "structural", c, domc, reason + f"; {SJ} P14c stage 6 'message <atom>', stage 7 'message READ(r3)'")

# ---------- P15
for v, el in [("P15a-1", "both sequences (<1,2>,<3,4> -> <5>,<6,7,8>): constant"), ("P15a-2", "both sequences (-> <7,3>,<>): constant")]:
    for sp in ["P15a1", "P15a2"]:
        r(v, sp, "admissible", el + "; answer mode unchanged", "within (sequences of integers)", f"{SJ} {sp} 'merge(<seq>, <seq>, m)'; {R6}")
for v, el in [("P15b-1", "merge's finite sequence (<9> -> <-6>): constant; position's element (9 -> -6): constant"),
              ("P15b-2", "merge's finite sequence (<9> -> <0>): constant; position's element (9 -> 0): constant")]:
    for sp in ["P15b", "P15b2"]:
        r(v, sp, "admissible", el + "; zeros, argument order, reading unchanged", "within (integers)",
          f"{SJ} {sp} 'zeros(z) and merge(z, <seq>, m) and position(<k>, m, i)'; {R6}" + ("; see notes (fairness no longer needed)" if v == "P15b-2" else ""))
r("P15c-1", "P15c", "admissible", "requesters (a,b -> b,c): constant", "within (atoms; grant's p, q range over all values; c is not named in problems/15, which fixes no set of atoms)", f"{SJ} P15c 'grant(<atom>, <atom>, g)'; {R6}")
r("P15c-2", "P15c", "admissible", "requesters (a,b -> a,a): constant", "within (atoms of the problem)", f"{SJ} P15c 'grant(<atom>, <atom>, g)'; {R6} (two outcomes become one)")
r("P15d-1", "P15d", "structural", "stage 1 requester (a -> a, unchanged); stage 2 event (b requests -> a releases): structure; stage 3 event (a releases -> b requests): structure",
  "within (atoms a, b)", f"{SJ} P15d stages 1, 2 '<atom> requests', stage 3 '<atom> releases': the atom is the placeholder, the kind of event is fixed; problems/15 lines 65-77")
r("P15d-2", "P15d", "structural", "stage 1 requester (a -> c): constant; stage 2 requester (b -> b, unchanged); stage 3 event (a releases -> a requests): structure",
  "within (atoms; c not named in problems/15)", f"{SJ} P15d stage 3 '<atom> releases'; problems/15 lines 65-77")

# ---------- P16
r("P16a-1", "P16a", "structural", "stage 2 unknown (x_j, j = ceil(n/2) -> x_n): structure; stage 2 value (0 -> -3): constant", "within (integer; problems/16 line 17 'All unknowns are integers')",
  f"{SJ} P16a stage 2 'x_j = <k>, where j = ceil(n/2)'; {Q1}")
r("P16a-2", "P16a", "structural", "stage 2 unknown (x_j -> x_1): structure; stage 2 value (0 -> 17): constant", "within (integer)", f"{SJ} P16a stage 2 'x_j = <k>, where j = ceil(n/2)'; {Q1}")
r("P16b-1", "P16b", "structural", "stage 3 unknown (x_1 -> total): structure; stage 3 value (0 -> 0, unchanged)", "within (integer)", f"{SJ} P16b stage 3 'x_1 = <k>'; problems/16 line 58")
r("P16b-2", "P16b", "structural", "stage 3 unknown (x_1 -> total): structure; stage 3 value (0 -> 1): constant", "within (integer)", f"{SJ} P16b stage 3 'x_1 = <k>'; problems/16 line 58")
r("P16c-1", "P16c", "structural", "stage 2 unknown (x_1 -> x_n): structure; stage 2 value (0 -> 0, unchanged); stage 3 unknown (y_1 -> y_n): structure; stage 3 value (5 -> -5): constant", "within (integers)", f"{SJ} P16c stages 2, 3 'x_1 = <k>', 'y_1 = <k>'")
r("P16c-2", "P16c", "structural", "stage 2 value (0 -> -9): constant; stage 3 unknown (y_1 -> y_j, j = n/2): structure; stage 3 value (5 -> 0): constant", "within (integers)", f"{SJ} P16c stage 3 'y_1 = <k>'")
r("P16d-1", "P16d", "ambiguous", "stage 2 value (0 -> 0, unchanged); stage 3 value (0 -> n - 1): constant as a value, ambiguous as a value that depends on n", "within (integers at every n)",
  f"{SJ} P16d stage 3 'x_n = <k>' (the value is a placeholder) vs {Q1} and stages.json P12 note (only P12's facts are said to depend on n); see notes")
r("P16d-2", "P16d", "admissible", "stage 2 value (0 -> 4): constant; stage 3 value (0 -> 3): constant", "within (integers)", f"{SJ} P16d 'x_1 = <k>', 'x_n = <k>'; {R6}")
r("P16d2-1", "P16d2", "structural", "last stage relation (x_n = x_1 -> x_n = y_n): structure (which unknowns it relates; no placeholder)", "n/a (no constant: the stage has none)",
  f"{SJ} P16d2 stage 2 'x_n = x_1' (no placeholder); problems/16 lines 88-91")
r("P16d2-2", "P16d2", "structural", "last stage relation (x_n = x_1 -> x_n = x_2): structure (which unknowns it relates; no placeholder)", "n/a (no constant: the stage has none)",
  f"{SJ} P16d2 stage 2 'x_n = x_1' (no placeholder); problems/16 lines 88-91")

with open(os.path.join(OUT, "admissibility.tsv"), "w") as f:
    f.write("variant\tsubproblem\truling\telements\tdomain\treason\n")
    for row in rows:
        assert all("\t" not in c and "\n" not in c for c in row)
        f.write("\t".join(row) + "\n")

by_row = collections.Counter(x[2] for x in rows)
variants = collections.OrderedDict()
for x in rows:
    variants.setdefault(x[0], set()).add(x[2])
by_var = collections.Counter("/".join(sorted(s)) for s in variants.values())
outside = [x[0] + " " + x[1] for x in rows if x[4].startswith("outside")]
print("rows", len(rows), dict(by_row))
print("variants", len(variants), dict(by_var))
print("outside", outside)
