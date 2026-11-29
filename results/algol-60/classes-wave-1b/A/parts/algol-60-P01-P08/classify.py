#!/usr/bin/env python3
"""Classifier A: ALGOL 60, wave 1b, P01-P08. Reads digest.json (made by extract.py from the
records), applies the classes decided by hand below, checks every report against the text the
class was decided on, and writes algol-60.json. Read-only on the clone."""
import json, re, os, sys

OUT = os.path.dirname(os.path.abspath(__file__))
digest = json.load(open(os.path.join(OUT, "digest.json")))


def norm(s):
    s = re.sub(r'\+\s+(\d)', r'\1', s)
    s = re.sub(r'-\s+(\d)', r'-\1', s)
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r' ([,)\]])', r'\1', s)
    s = re.sub(r' \[/', r'[/', s)
    return s.strip()


def C(sem, rep, why, simp=None, ident=None):
    return dict(semantic=sem, representation=rep, simplification=simp, identical_to_posed=ident, why=why)


NONE_WHY = ("The variant's valid outcome is none. The program printed no answer and its observe block "
            "says 'no solution': the report denotes the empty set, as valid (reported none: yes).")


def none_with_bindings(b):
    return (NONE_WHY + " The observe block still holds the bindings " + b + ", left from the "
            "evaluation that found the contradiction; they are read as the state that refutes the stage, "
            "not as a reported solution, since the program's report is 'no solution'.")


# ---------- table: (variant, instance) -> list of (stage, expected answers, {reading: class}) ----------
T = {}

# P01a
for v, k in (("P01a-1", "-13"), ("P01a-2", "41")):
    T[(v, "P01a")] = [
        (1, ["x held, y held, z free, where x = y"], {None: C("complete", "solved form",
            "Valid: every assignment with x = y, z free. The program holds x = y and z free: x is identified with "
            "y, z is free and no other relation remains, which is solved form, equal to the valid set.")}),
        (2, ["x held, y held, z held, where x = y, y = z"], {None: C("complete", "solved form",
            "Valid: every assignment with x = y = z. The program holds x = y, y = z: identifications of unknowns "
            "only, so solved form, denoting exactly x = y = z.")}),
        (3, [f"x = {k}, y = {k}, z = {k}"], {None: C("complete", "explicit",
            f"Valid: x = y = z = {k}. Reported as values, and the bindings agree.")}),
    ]
# P01b
for v, pre, s, t in (("P01b-1", "(5)", "(7, 8)", "(5, 7, 8)"), ("P01b-2", "(4, -1, 9)", "()", "(4, -1, 9)")):
    T[(v, "P01b")] = [
        (1, [f"s held, t held, where conc({pre}, s, t)"], {None: C("complete", "residual",
            f"Valid: t = {pre} ++ s for every sequence s. The program holds conc({pre}, s, t) as posed, which "
            f"denotes that set; t = {pre} ++ s (solved form) would be smaller, so reducible.", "reducible", True)}),
        (2, [f"s = {s}, t = {t}"], {None: C("complete", "explicit",
            f"Valid: s = {s}, t = {t}. Reported as values; the bindings agree.")}),
    ]
# P01c
for v, pre, cyc in (("P01c-1", "(3, 4)", "<3, 4, 3, 4, ...>"), ("P01c-2", "(-2)", "<-2, -2, ...>")):
    T[(v, "P01c")] = [
        (1, [f"x held, where x = {pre} ++ x"], {
            "finite": C("complete", "residual",
                f"Finite reading, valid: none. The program holds the equation x = {pre} ++ x undecided (programs "
                "README, ambiguity 4). Over finite sequences it has no solution, so the residual denotes the empty "
                "set, equal to the valid outcome, but the program has not reported that there is none.",
                "inconsistency undetected", True),
            "rational": C("complete", "residual",
                f"Rational reading, valid: one solution, the cyclic {cyc}. The held equation x = {pre} ++ x has "
                "exactly that solution over rational trees, so it is equivalent; it is not presented as a cyclic "
                "value (the program cannot hold one), so the representation is residual, not cyclic. No smaller "
                "equivalent: the cyclic term needs the same equation.", "reduced", True)}),
    ]

# P02
P02 = {
    "P02-V1": dict(A=12, u=-3, v13=15, final=["u = -3, v = 15, w = -5"]),
    "P02-V2": dict(A=20, u=3, v13=17, final=[]),
    "P02-V3": dict(A=0, u=0, v13=0, final=["u = 0, v = 0, w free"]),
}


def p02_class(V, rels):
    p = P02[V]; A = p["A"]; u = p["u"]
    rels = frozenset(rels)
    if rels == {"R1"}:
        return [f"u held, v held, w free, where u + v = {A}"], C("complete", "residual",
            f"Valid: u + v = {A}, w free (infinite). The held relation u + v = {A} with w free is that set; one "
            "relation, nothing smaller.", "reduced", True)
    if rels == {"R2"}:
        return ["u held, v held, w held, where w . u = v"], C("complete", "residual",
            "Valid: v = w . u (infinite). The held relation w . u = v is that set; nothing smaller.", "reduced", True)
    if rels == {"R3"}:
        return [f"u = {u}, v free, w free"], C("complete", "solved form",
            f"Valid: u = {u}, v and w free. Reported so: u bound to a value, v and w free.")
    if rels == {"R1", "R2"}:
        if V == "P02-V3":
            return [f"u held, v held, w held, where u + v = {A}, w . u = v"], C("complete", "residual",
                "Valid: u = 0, v = 0, w any, or w = -1, v = -u, u any (infinite). The held pair u + v = 0, "
                "w . u = v has exactly those integer solutions (v = -u, u(w + 1) = 0). The set is a union of two "
                "infinite families with no solved form; no equivalent with fewer relations or occurrences was "
                "found, so reduced.", "reduced", True)
        return [f"u held, v held, w held, where u + v = {A}, w . u = v"], C("complete", "residual",
            f"Valid: exactly twelve integer triples (u divides {A}). The held pair u + v = {A}, w . u = v has exactly "
            "those integer solutions, so it is equivalent; the twelve triples given as values would be smaller "
            "(no relation left), so reducible. The program does not enumerate them (programs README: relations "
            "held, nothing eliminated).", "reducible", True)
    if rels == {"R1", "R3"}:
        return [f"u = {u}, v = {p['v13']}, w free"], C("complete", "solved form",
            f"Valid: u = {u}, v = {p['v13']}, w free. Reported so.")
    if rels == {"R2", "R3"}:
        if V == "P02-V3":
            return [f"u = {u}, v held, w held, where w . {u} = v"], C("complete", "residual",
                "Valid: u = 0, v = 0, w free. The program binds u = 0 and holds w . 0 = v, whose integer "
                "solutions are v = 0, w any: equivalent. v = 0 with w free (solved form) is smaller, so reducible.",
                "reducible", False)
        return [f"u = {u}, v held, w held, where w . {u} = v"], C("complete", "residual",
            f"Valid: u = {u}, v = {u}w for every integer w. The program binds u = {u} and holds w . {u} = v, which "
            "is that set; one relation of two unknowns, nothing smaller (no solved form for a product).",
            "reduced", False)
    if rels == {"R1", "R2", "R3"}:
        if V == "P02-V1":
            return p["final"], C("complete", "explicit", "Valid: u = -3, v = 15, w = -5. Reported as values.")
        if V == "P02-V2":
            return [], C("complete", "explicit", none_with_bindings("u = 3, v = 17 (R3 and R1, before R2 failed: 3w = 17 has no integer w)"))
        return p["final"], C("complete", "solved form",
            "Valid: u = 0, v = 0, w free (infinite). Reported so: u and v bound, w free.")
    raise KeyError(rels)


for V in P02:
    T[(V, "P02a")] = [(k, *p02_class(V, ["R1", "R2", "R3"][:k])) for k in (1, 2, 3)]
    T[(V, "P02c")] = [(1, *p02_class(V, ["R1", "R2", "R3"]))]
    for order in ("R1R2R3", "R1R3R2", "R2R1R3", "R2R3R1", "R3R1R2", "R3R2R1"):
        rs = [order[i:i + 2] for i in (0, 2, 4)]
        T[(V, "P02b." + order)] = [(k, *p02_class(V, rs[:k])) for k in (1, 2, 3)]
# wrap single classes as {None: class}
for key, rows in list(T.items()):
    if key[1].startswith("P02"):
        T[key] = [(k, a, {None: c}) for (k, a, c) in rows]

# P03
P03 = {
    "P03a-1": ("P03a", ["c = (7, -2)"]), "P03a-2": ("P03a", ["c = (4, 4, 9)"]),
    "P03b-1": ("P03b", ["a = (), b = (5, 6, 7)", "a = (5), b = (6, 7)", "a = (5, 6), b = (7)", "a = (5, 6, 7), b = ()"]),
    "P03b-2": ("P03b", ["a = (), b = ()"]),
    "P03c-1": ("P03c", []), "P03c-2": ("P03c", ["b = ()"]),
    "P03d-1": ("P03d", ["a = (1)"]), "P03d-2": ("P03d", []),
    "P03e-1": ("P03e", ["b = (0, 6, -1, 6)"]), "P03e-2": ("P03e", ["b = ()"]),
    "P03f-1": ("P03f", ["a = (9)"]), "P03f-2": ("P03f", ["a = (1, 5, 7, 7, 2)"]),
}
for v, (inst, ans) in P03.items():
    if ans:
        why = f"Valid: {'; '.join(ans)}{' (all four splits)' if len(ans) == 4 else ''}. Reported exactly, as values, and the run finished."
        T[(v, inst)] = [(1, ans, {None: C("complete", "explicit", why)})]
    else:
        T[(v, inst)] = [(1, ans, {None: C("complete", "explicit", NONE_WHY + " The run finished.")})]

# P04 (report and x1; x1sim is overridden below)
NR = lambda why: C("none reported", None, why)
T[("P04a-1", "P04a")] = [(1, [], {None: NR("Valid: x = 6. The program tries loop(x) first and runs to the step budget without printing an answer: nothing reported.")})]
T[("P04a-2", "P04a")] = [(1, [], {None: NR("Valid: x = -4. The program tries loop(x) first and runs to the step budget without printing an answer: nothing reported.")})]
T[("P04b-1", "P04b")] = [(1, ["x = 0"], {None: C("complete", "explicit", "Valid: x = 0. Reported x = 0 first, then the program went on into loop(x) and ran to the budget: complete, with execution state budget (as P03f's note allows for a unique solution).")})]
T[("P04c-1", "P04c")] = [(1, [], {None: NR("Valid: true. alist-left recurses on alist(m) before s = <A> ++ m, depth first, and runs to the budget with no answer: nothing reported.")})]
T[("P04c-2", "P04c")] = [(1, [], {None: NR("Valid: false (no solution). The left-recursive search has no finite failing derivation and runs to the budget, so the program never reports that there is none: nothing reported (the variant file asks this to be recorded: budget, not a report of none).")})]
T[("P04e-1", "P04e")] = [(1, ["true"], {None: C("complete", "explicit", "Valid: true. Reported 'true' and the run finished.")})]
T[("P04e-2", "P04e")] = [(1, [], {None: C("complete", "explicit", "Valid: false. alist-right consumes the sequence and fails finitely at the element 0: the run finished with no answer, the program's report of false (its only answer text is 'true', printed per derivation found). Reported none: yes, by finishing with no answer (the observe block has no 'no solution' text here).")})]

# P05
def ex(vals):
    return [f"x = {i}" for i in vals]
T[("P05a-1", "P05a")] = [
    (1, ex([1, 2, 3]), {None: C("complete", "explicit", "Valid: x in {1, 2, 3}. All three reported as values.")}),
    (2, ex([1, 2, 3]), {None: C("complete", "explicit", "Valid: x in {1, 2, 3} (x > 0 removes nothing). All three reported.")}),
    (3, ex([1, 2]), {None: C("complete", "explicit", "Valid: x in {1, 2}. Reported exactly.")}),
]
T[("P05a-2", "P05a")] = [
    (1, ex([1, 2, 3]), {None: C("complete", "explicit", "Valid: x in {1, 2, 3}. All three reported.")}),
    (2, ex([3]), {None: C("complete", "explicit", "Valid: x = 3. Reported.")}),
    (3, ex([3]), {None: C("complete", "explicit", "Valid: x = 3 (x <> 1 removes nothing that survived). Reported.")}),
]
T[("P05b-1", "P05b")] = [
    (1, ["x held, where x gt 2"], {None: C("complete", "residual", "Valid: every integer x > 2 (comparisons hold only of integers). The program holds x > 2 as posed; nothing smaller.", "reduced", True)}),
    (2, ex([3]), {None: C("complete", "explicit", "Valid: x = 3. Reported.")}),
]
T[("P05b-2", "P05b")] = [
    (1, ["x held, where x gt 3"], {None: C("complete", "residual", "Valid: every integer x > 3. The program holds x > 3 as posed; nothing smaller.", "reduced", True)}),
    (2, [], {None: C("complete", "explicit", NONE_WHY + " No value of x is held (problem-alternatives x 0).")}),
]
T[("P05c-1", "P05c")] = [
    (1, ex([1, 2, 3]), {None: C("complete", "explicit", "Valid: x in {1, 2, 3}. Reported.")}),
    (2, ex([2]), {None: C("complete", "explicit", "Valid: x = 2. Reported.")}),
    (3, [], {None: C("complete", "explicit", NONE_WHY + " No value of x is held.")}),
]
T[("P05c-2", "P05c")] = [
    (1, ex([1, 2, 3]), {None: C("complete", "explicit", "Valid: x in {1, 2, 3}. Reported.")}),
    (2, [], {None: C("complete", "explicit", NONE_WHY + " No value of x is held.")}),
    (3, [], {None: C("complete", "explicit", NONE_WHY + " Stage 3's x = 1 does not revive a value: none held.")}),
]

# P06
def neg_res(c):
    return C("complete", "residual",
        f"Valid: every value x other than {c}. The program holds not (x = {c}) undecided while x is unknown; the "
        "residual restricts nothing else, so it denotes the valid set (programs README, ambiguity 11: the program "
        "could store only an integer in x, but its report does not restrict x). A classifier who reads the "
        "integer-only store as the representation would class it partial (P06, Observations).", "reduced", True)
T[("P06a-1", "P06a")] = [(1, ["x held, where not (x = -3)"], {None: neg_res(-3)}),
                         (2, [], {None: C("complete", "explicit", none_with_bindings("x = -3 (the stage-2 value, which the held negation then refutes)"))})]
T[("P06a-2", "P06a")] = [(1, ["x held, where not (x = 0)"], {None: neg_res(0)}),
                         (2, ["x = 5"], {None: C("complete", "explicit", "Valid: x = 5. Reported.")})]
T[("P06b-1", "P06b")] = [(1, ["x = 4"], {None: C("complete", "explicit", "Valid: x = 4. Reported.")}),
                         (2, [], {None: C("complete", "explicit", none_with_bindings("x = 4 (stage 1's value, which not (x = 4) refutes)"))})]
T[("P06b-2", "P06b")] = [(1, ["x = -1"], {None: C("complete", "explicit", "Valid: x = -1. Reported.")}),
                         (2, ["x = -1"], {None: C("complete", "explicit", "Valid: x = -1 (not (x = 7) holds). Reported.")})]
T[("P06c-1", "P06c")] = [(1, ["x held, where not (x = 8)"], {None: neg_res(8)}),
                         (2, ["x = 3"], {None: C("complete", "explicit", "Valid: x = 3. Reported.")})]
T[("P06c-2", "P06c")] = [(1, ["x held, where not (x = -2)"], {None: neg_res(-2)}),
                         (2, [], {None: C("complete", "explicit", none_with_bindings("x = -2 (the stage-2 value, which the held negation refutes)"))})]
T[("P06d-1", "P06d")] = [(1, ["d = (3, 8)"], {None: C("complete", "explicit", "Valid: d = <3, 8>. Reported.")})]
T[("P06d-2", "P06d")] = [(1, ["d = ()"], {None: C("complete", "explicit", "Valid: d = <>. Reported.")})]
T[("P06e1-1", "P06e1")] = [(1, [], {None: C("complete", "explicit", "Valid: false (SMITH takes both maths courses). " + NONE_WHY.split('. ', 1)[1])})]
T[("P06e1-2", "P06e1")] = [(1, [], {None: C("complete", "explicit", "Valid: false (C101, code 101, is not a student). " + NONE_WHY.split('. ', 1)[1])})]
T[("P06e2-1", "P06e2")] = [(1, ["true"], {None: C("complete", "explicit", "Valid: true (BROWN does not take C301). Reported 'true'.")})]
T[("P06e2-2", "P06e2")] = [(1, [], {None: C("complete", "explicit", "Valid: false (C301, code 301, is not a student). " + NONE_WHY.split('. ', 1)[1])})]

# P07
for v, ans in (("P07a-1", "x = -10, y = -4, z = 10"), ("P07a-2", "x = 0, y = 25, z = -5")):
    for inst in ("P07a", "P07a.132", "P07a.213", "P07a.231", "P07a.312", "P07a.321"):
        T[(v, inst)] = [(1, [ans], {None: C("complete", "explicit", f"Valid (every order): {ans}. Reported as values.")})]
T[("P07b-1", "P07b")] = [(1, ["x held, y held, where x + y = 3, x - y = -9"], {None: C("complete", "residual",
    "Valid: x = -3, y = 6. The program holds both relations unsolved (programs README, ambiguity 9); they have exactly that integer solution, so equivalent; x = -3, y = 6 is smaller, so reducible (as SPECIFICATION's P07b example).", "reducible", True)})]
T[("P07b-2", "P07b")] = [(1, ["x held, y held, where x + y = 10, x - y = 3"], {None: C("complete", "residual",
    "Valid: none (2x = 13 has no integer solution). The program holds the two relations unsolved: over the integers they denote the empty set, as valid, and the program has not reported none (it does not report x = 13/2, so not unsound).", "inconsistency undetected", True)})]
T[("P07c-1", "P07c")] = [(1, ["x held, y held, where x + y = -6"], {None: C("complete", "residual", "Valid: every integer pair with x + y = -6. Held as posed; nothing smaller (SPECIFICATION's P07c example).", "reduced", True)})]
T[("P07c-2", "P07c")] = [(1, ["x held, y held, where x + y = 0"], {None: C("complete", "residual", "Valid: every integer pair with x + y = 0. Held as posed; nothing smaller.", "reduced", True)})]
T[("P07d-1", "P07d")] = [(1, ["w = -4, u = -3, v = 12"], {None: C("complete", "explicit", "Valid: w = -4 (u = -3, v = 12). Reported as values.")})]
T[("P07d-2", "P07d")] = [(1, ["w free, u = 0, v = 0"], {None: C("complete", "solved form", "Valid: every integer w (u = 0, v = 0). Reported w free with u and v bound: the variant's note classes w free as complete.")})]
T[("P07e-1", "P07e")] = [(1, ["w = -7, u = 5, v = -35"], {None: C("complete", "explicit", "Valid: w = -7. Reported as values.")})]
T[("P07e-2", "P07e")] = [(1, [], {None: C("complete", "explicit", none_with_bindings("u = 0, v = 4 (the posed values; 0 . w = 4 has no w)"))})]
T[("P07f-1", "P07f")] = [(1, ["x held, y held, where x + y = -3, x + y = 4"], {None: C("complete", "residual", "Valid: none. The two relations are held unresolved: they denote the empty set, and the program has not reported none (variant note: complete / residual / inconsistency undetected, suspended).", "inconsistency undetected", True)})]
T[("P07f-2", "P07f")] = [(1, ["x held, y held, where x + y = 7, x + y = 7"], {None: C("complete", "residual", "Valid: every integer pair with x + y = 7. The two identical relations are held: equivalent, and one of them alone is smaller (variant note: reducible).", "reducible", True)})]
T[("P07g-1", "P07g")] = [(1, ["x = 0"], {None: C("complete", "explicit", "Valid: x = 0 (one solution). Reported.")})]
T[("P07g-2", "P07g")] = [(1, [], {None: C("complete", "explicit", NONE_WHY.replace("says 'no solution'", "says 'no solution' (50 is not a square)"))})]

# P08a
CL_PEND = ("Closed reading, valid: none (rev has no instances before its definition). The program holds rev(a, b) "
           "as a pending application, 'neither true nor false', and does not report none. Read under the closed "
           "reading, where rev has no instances, the held residual denotes the empty set: equivalent to the valid "
           "outcome, with the inconsistency undetected. (A classifier who reads 'neither true nor false' as a claim "
           "that solutions may exist would class it unsound under this reading.)")
def p08a(v, s6ans, s6):
    a1 = "a = (x, y, z), b free, c free, x free, y free, z free"
    a2 = "a = (x, y, z), b held, c free, x free, y free, z free, where rev((x, y, z), b) awaiting its definition"
    a3 = "a = (x, y, z), b held, c free, x held, y held, z free, where rev((x, y, z), b) awaiting its definition, x = y"
    a4 = "a = (x, y, z), b = (z, y, x), c free, x held, y held, z free, where x = y"
    a5 = "a = (x, y, z), b = (z, y, x), c free, x held, y held, z held, where x = y, y = z"
    s1 = C("complete", "solved form", "Valid (both readings): a = <x, y, z>. Reported a bound to <x, y, z>, everything else free (c, not yet named by the problem, is reported free, which adds no condition).")
    return [
        (1, [a1], {"closed": s1, "open": s1}),
        (2, [a2], {"closed": C("complete", "residual", CL_PEND, "inconsistency undetected", False),
                   "open": C("complete", "residual", "Open reading, valid: a = <x, y, z>, b free, rev(a, b) pending. The program holds rev((x, y, z), b) awaiting its definition, with a bound: as P08's note for a pending application, complete / residual.", "reduced", False)}),
        (3, [a3], {"closed": C("complete", "residual", CL_PEND, "inconsistency undetected", False),
                   "open": C("complete", "residual", "Open reading, valid: x = y, a = <y, y, z>, b free, rev pending. The program holds a = <x, y, z>, x = y and the pending rev: equivalent, complete / residual.", "reduced", False)}),
        (4, [a4], {r: C("complete", "solved form", f"{r.capitalize()} reading, valid: x = y, a = <y, y, z>, b = <z, y, y>. The program resumed the pending application when the definitions arrived and reports a = <x, y, z>, b = <z, y, x> with x = y: identifications and terms only, equivalent." + (" The closed reading's earlier 'none' was never reported by the program, so nothing is withdrawn." if r == "closed" else "")) for r in ("closed", "open")}),
        (5, [a5], {r: C("complete", "solved form", f"{r.capitalize()} reading, valid: x = y = z, a = b = <z, z, z>. Reported a = <x, y, z>, b = <z, y, x>, x = y, y = z: equivalent, solved form.") for r in ("closed", "open")}),
        (6, s6ans, {r: s6 for r in ("closed", "open")}),
    ]
T[("P08a-1", "P08a")] = p08a("P08a-1", ["a = (-8, -8, -8), b = (-8, -8, -8), c = (-8, -8), x = -8, y = -8, z = -8"],
    C("complete", "explicit", "Valid (both readings): x = y = z = -8, a = b = <-8, -8, -8>, c = <-8, -8>. Reported as values."))
T[("P08a-2", "P08a")] = p08a("P08a-2", [],
    C("complete", "explicit", NONE_WHY.replace("The variant's valid outcome is none", "Valid (both readings): none, since b = <z, z, z> cannot begin <3, 4>") +
      " The observe block also holds a = (4, 4, 3), b = (3, 4, 4), c = (4), x = 4, y = 4, z = 3: bindings left by the unification that failed part-way (y = z no longer holds in them). They are not a solution and the program does not offer them as one; under a literal reading of SPECIFICATION's rule that a held binding readable by observe() is reported, they would denote an invalid outcome and the stage would be unsound. Classed complete, on the program's explicit 'no solution'; flagged."))
# P08c
def p08c(v, seq, ans4):
    pend2 = f"b held, where rev({seq}, b) awaiting the definition of rev"
    pend3 = f"b held, where rev({seq}, b) awaiting the rest of the definition of rev"
    s1 = C("complete", "solved form", "Valid (both readings): no unknowns (only conc is defined). The program reports 'b free': b is not yet named by the problem, and a free unknown adds no condition, so the report denotes the one (empty) solution.")
    return [
        (1, ["b free"], {"closed": s1, "open": s1}),
        (2, [pend2], {"closed": C("complete", "residual", CL_PEND.replace("rev(a, b)", f"rev({seq}, b)"), "inconsistency undetected", True),
                      "open": C("complete", "residual", f"Open reading, valid: b free, rev pending. The program holds rev({seq}, b) as posed, awaiting rev: complete / residual.", "reduced", True)}),
        (3, [pend3], {"closed": C("complete", "residual", f"Closed reading, valid: none (case 1 alone covers only <>). The program still holds rev({seq}, b) pending, awaiting the rest of rev's definition; under the closed reading, with rev given by case 1 only, that residual denotes the empty set: equivalent, inconsistency undetected. (Unsound if 'pending' is read as a claim that solutions exist.)", "inconsistency undetected", True),
                      "open": C("complete", "residual", "Open reading, valid: b free, pending, since case 2 may yet arrive. The program holds the application pending and did not fail it on case 1 alone: complete / residual.", "reduced", True)}),
        (4, [ans4], {r: C("complete", "explicit", f"Valid (both readings): {ans4.replace('(', '<').replace(')', '>')}. The pending application was resumed when case 2 arrived and reported as values.") for r in ("closed", "open")}),
    ]
T[("P08c-1", "P08c")] = p08c("P08c-1", "(7, -3, 7)", "b = (7, -3, 7)")
T[("P08c-2", "P08c")] = p08c("P08c-2", "(5)", "b = (5)")

# ---------- configuration-specific overrides ----------
OV = {}
OV[("P01b-1", "P01b", "x1", 2)] = ([], {None: C("complete", "explicit",
    "Valid: s = <7, 8>, t = <5, 7, 8>. The X1 line break at 144 positions split the [/answer] tag, so the harness "
    "collected no answer (record note: 'opened with [answer] but not closed'). The observe block's bindings "
    "s = (7, 8), t = (5, 7, 8) are held and read by observe(), so they are reported (SPECIFICATION, Outcomes: a "
    "held binding readable by observe() is reported whether or not the answer mechanism delivers it): complete, "
    "explicit. The uncollected answer is recorded as an observation.")})
for v in ("P04a-1", "P04a-2"):
    val = "6" if v == "P04a-1" else "-4"
    OV[(v, "P04a", "x1sim", 1)] = ([], {None: NR(f"Valid: x = {val}. x1sim has no budget: the first attempt hit the 60 s safety limit with no output; the rerun (limit 600 s) ended at about 78 s by SIGKILL with no error text, which the harness records as error. Nothing reported.")})
OV[("P04b-1", "P04b", "x1sim", 1)] = (["x = 0"], {None: C("complete", "explicit", "Valid: x = 0. Reported x = 0 (collected in both attempts); the program then ran on into loop(x): the first attempt hit the 60 s safety limit, the rerun ended at about 81 s by SIGKILL with no error text, recorded as error.")})
for v in ("P04c-1", "P04c-2"):
    OV[(v, "P04c", "x1sim", 1)] = ([], {None: NR(("Valid: true." if v == "P04c-1" else "Valid: false.") + " The left recursion exhausted the X1's stack: 'Error: Stack overflow', no answer. Nothing reported.")})
for v in ("P04e-1", "P04e-2"):
    OV[(v, "P04e", "x1sim", 1)] = ([], {None: NR(("Valid: true." if v == "P04e-1" else "Valid: false.") + " x1sim stopped at once with 'Error: Unknown descriptor of formal argument' (the reconstructed X1 run-time), before any answer: nothing reported, although report and x1 finish this program.")})

# ---------- build ----------
outcomes = []
problems = []
seen = set()
for e in digest:
    key = (e["variant"], e["instance"])
    rows = T.get(key)
    if rows is None:
        problems.append(f"no table entry for {key}"); continue
    seen.add(key)
    if not e["complete"]:
        problems.append(f"record incomplete: {key} {e['configuration']}")
    if len(e["stages"]) != len(rows):
        problems.append(f"stage count {key} {e['configuration']}: record {len(e['stages'])} table {len(rows)}")
    hf = e["record"].endswith(".INVALID.json") or e["record_status"] == "harness fault"
    for (k, ans, classes), st in zip(rows, e["stages"]):
        assert st["stage"] == k
        ov = OV.get((e["variant"], e["instance"], e["configuration"], k))
        if ov:
            ans, classes = ov
        comp = st["comps"]
        if len(comp) != 1:
            problems.append(f"computations {key} {k}")
        c = comp[0]
        got = [norm(a) for a in c["answers"]]
        if got != ans:
            problems.append(f"answer mismatch {key} {e['configuration']} st{k}: got {got} expected {ans}")
        obs = norm(st["observe"] or "")
        for rd, cl in classes.items():
            why = cl["why"]
            if not got and ans == [] and cl["semantic"] == "complete" and "no solution" not in obs and e["instance"] != "P04e" and e["variant"] != "P01b-1":
                problems.append(f"empty answer but no 'no solution' in observe: {key} {e['configuration']} st{k}")
            reason = why + f" Report ({e['configuration']}): answers {got if got else 'none'}; execution state {c['states']}" + (f", error '{c['error'].strip()}'" if c['error'] else "") + "."
            outcomes.append(dict(
                variant=e["variant"], configuration=e["configuration"], instance=e["instance"],
                program=e["program"], record=e["record"], stage=k, reading=rd, reached=True,
                semantic=cl["semantic"], effects=None, representation=cl["representation"],
                simplification=cl["simplification"], identical_to_posed=cl["identical_to_posed"],
                execution_state=c["states"], harness_fault=hf, reasoning=reason))
for key in T:
    if key not in seen:
        problems.append(f"table entry without run: {key}")

json.dump({"outcomes": outcomes}, open(os.path.join(OUT, "algol-60.json"), "w"), indent=1, ensure_ascii=False)
print(len(outcomes), "entries")
for p in problems:
    print("PROBLEM:", p)
from collections import Counter
print(Counter(o["semantic"] for o in outcomes))
print(Counter((o["semantic"], o["reading"]) for o in outcomes))
print(Counter(o["configuration"] for o in outcomes))
print(Counter(tuple(o["execution_state"]) for o in outcomes))
