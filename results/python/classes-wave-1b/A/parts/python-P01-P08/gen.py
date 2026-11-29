"""Classify python's wave-1b variant runs of P01-P08 (classifier A).

Reads: results/VARIANT-STATUS.tsv (python lines), the records it names, and
variants/wave-1b/substitutions/python/manifest.tsv. Writes python.json here.
The valid outcomes are transcribed by hand from set/p01.md ... p08.md.
For P02 and P07 the report's solution set (bindings + held relations) is
compared with the valid set by brute force over a box that contains every
solution of the finite cases (the boxes the set's check.py names).
"""
import ast, gzip, itertools, json, os, re

REPO = "."
OUT = os.path.dirname(os.path.abspath(__file__))


def load(path):
    if path.endswith(".gz"):
        with gzip.open(path, "rt") as f:
            return json.load(f)
    with open(path) as f:
        return json.load(f)


# ---------------------------------------------------------------- manifest
manifest = {}
with open(os.path.join(REPO, "variants/wave-1b/substitutions/python/manifest.tsv")) as f:
    hdr = f.readline().rstrip("\n").split("\t")
    for line in f:
        r = dict(zip(hdr, line.rstrip("\n").split("\t")))
        manifest[(r["variant"], r["configuration"], r["instance"])] = r

# ---------------------------------------------------------------- expected explicit outcomes
# Each: list of answer strings (any order), "NONE", "TRUE", or a set of alternatives.
EXPL = {
    ("P01a-1", 3): ["x = -13, y = -13, z = -13"],
    ("P01a-2", 3): ["x = 41, y = 41, z = 41"],
    ("P01b-1", 2): ["s = ⟨7,8⟩, t = ⟨5,7,8⟩"],
    ("P01b-2", 2): ["s = ⟨⟩, t = ⟨4,-1,9⟩"],
    ("P03a-1", 1): ["c = ⟨7,-2⟩"],
    ("P03a-2", 1): ["c = ⟨4,4,9⟩"],
    ("P03b-1", 1): ["a = ⟨⟩, b = ⟨5,6,7⟩", "a = ⟨5⟩, b = ⟨6,7⟩", "a = ⟨5,6⟩, b = ⟨7⟩", "a = ⟨5,6,7⟩, b = ⟨⟩"],
    ("P03b-2", 1): ["a = ⟨⟩, b = ⟨⟩"],
    ("P03c-1", 1): "NONE",
    ("P03c-2", 1): ["b = ⟨⟩"],
    ("P03d-1", 1): ["a = ⟨1⟩"],
    ("P03d-2", 1): "NONE",
    ("P03e-1", 1): ["b = ⟨0,6,-1,6⟩"],
    ("P03e-2", 1): ["b = ⟨⟩"],
    ("P03f-1", 1): ["a = ⟨9⟩"],
    ("P03f-2", 1): ["a = ⟨1,5,7,7,2⟩"],
    ("P04a-1", 1): ["x = 6"],
    ("P04a-2", 1): ["x = -4"],
    ("P04b-1", 1): ["x = 0"],
    ("P04b-2", 1): {"x = a", "x = 'a"},
    ("P04c-1", 1): "TRUE",
    ("P04c-2", 1): "NONE",
    ("P04e-1", 1): "TRUE",
    ("P04e-2", 1): "NONE",
    ("P05a-1", 1): ["x = 1", "x = 2", "x = 3"],
    ("P05a-1", 2): ["x = 1", "x = 2", "x = 3"],
    ("P05a-1", 3): ["x = 1", "x = 2"],
    ("P05a-2", 1): ["x = 1", "x = 2", "x = 3"],
    ("P05a-2", 2): ["x = 3"],
    ("P05a-2", 3): ["x = 3"],
    ("P05b-1", 2): ["x = 3"],
    ("P05b-2", 2): "NONE",
    ("P05c-1", 1): ["x = 1", "x = 2", "x = 3"],
    ("P05c-1", 2): ["x = 2"],
    ("P05c-1", 3): "NONE",
    ("P05c-2", 1): ["x = 1", "x = 2", "x = 3"],
    ("P05c-2", 2): "NONE",
    ("P05c-2", 3): "NONE",
    ("P06a-1", 2): "NONE",
    ("P06a-2", 2): ["x = 5"],
    ("P06b-1", 1): ["x = 4"],
    ("P06b-1", 2): "NONE",
    ("P06b-2", 1): ["x = -1"],
    ("P06b-2", 2): ["x = -1"],
    ("P06c-1", 2): ["x = 3"],
    ("P06c-2", 2): "NONE",
    ("P06d-1", 1): ["d = ⟨3,8⟩"],
    ("P06d-2", 1): ["d = ⟨⟩"],
    ("P06e1-1", 1): "NONE",
    ("P06e1-2", 1): "NONE",
    ("P06e2-1", 1): "TRUE",
    ("P06e2-2", 1): "NONE",
}

VALID_TEXT = {
    "P01a": {1: "every assignment with x = y; z free", 2: "every assignment with x = y = z"},
    "P01b": {1: "t = PREFIX ++ s, for every sequence s"},
    "P05b-1": {1: "every integer x > 2"},
    "P05b-2": {1: "every integer x > 3"},
    "P06a-1": {1: "every value x other than −3"},
    "P06a-2": {1: "every value x other than 0"},
    "P06c-1": {1: "every value x other than 8"},
    "P06c-2": {1: "every value x other than −2"},
}

# ---------------------------------------------------------------- P02 / P07 brute force
P02C = {"P02-V1": (12, 5, 2), "P02-V2": (20, 7, 10), "P02-V3": (0, 1, 1)}
P07 = {  # variant: (vars, [(op, a, b, c)] meaning a op b = c), box
    "P07a-1": (("x", "y", "z"), None),
    "P07a-2": (("x", "y", "z"), None),
    "P07b-1": (("x", "y"), [("+", "x", "y", 3), ("-", "x", "y", -9)]),
    "P07b-2": (("x", "y"), [("+", "x", "y", 10), ("-", "x", "y", 3)]),
    "P07c-1": (("x", "y"), [("+", "x", "y", -6)]),
    "P07c-2": (("x", "y"), [("+", "x", "y", 0)]),
    "P07d-1": (("w", "u", "v"), [("*", "w", "u", "v"), ("=", "u", -3), ("=", "v", 12)]),
    "P07d-2": (("w", "u", "v"), [("*", "w", "u", "v"), ("=", "u", 0), ("=", "v", 0)]),
    "P07e-1": (("w", "u", "v"), [("*", "w", "u", "v"), ("=", "u", 5), ("=", "v", -35)]),
    "P07e-2": (("w", "u", "v"), [("*", "w", "u", "v"), ("=", "u", 0), ("=", "v", 4)]),
    "P07f-1": (("x", "y"), [("+", "x", "y", -3), ("+", "x", "y", 4)]),
    "P07f-2": (("x", "y"), [("+", "x", "y", 7), ("+", "x", "y", 7)]),
    "P07g-1": (("x",), [("*", "x", "x", 0)]),
    "P07g-2": (("x",), [("*", "x", "x", 50)]),
}
P07A_VALID = {"P07a-1": {"x": -10, "y": -4, "z": 10}, "P07a-2": {"x": 0, "y": 25, "z": -5}}

OPS = {"+": lambda a, b, c: a + b == c, "-": lambda a, b, c: a - b == c,
       "*": lambda a, b, c: a * b == c, "R1": lambda a, b, c: a + b == c,
       "R3": lambda a, b, c: a + b == c, "R2": lambda a, b, c: a * b == c}


def brute(vars_, rels, fixed, box):
    """Solutions within box of the relations, with fixed values substituted."""
    free = [v for v in vars_ if v not in fixed]
    sols = set()
    for vals in itertools.product(range(-box, box + 1), repeat=len(free)):
        env = dict(fixed)
        env.update(zip(free, vals))
        ok = True
        for r in rels:
            if r[0] == "=":
                ok = env[r[1]] == (env[r[2]] if isinstance(r[2], str) else r[2])
            else:
                a, b, c = [env[p] if isinstance(p, str) else p for p in r[1:]]
                ok = OPS[r[0]](a, b, c)
            if not ok:
                break
        if ok:
            sols.add(tuple(env[v] for v in vars_))
    return sols


_cache = {}


def cbrute(vars_, rels, fixed, box):
    key = (vars_, tuple(rels), tuple(sorted(fixed.items())), box)
    if key not in _cache:
        _cache[key] = brute(vars_, rels, fixed, box)
    return _cache[key]


def held_relations(raw):
    """Relations in the suspended structure, from observe's raw text."""
    rels = []
    for line in raw.splitlines():
        if ".suspended[" not in line:
            continue
        body = line.split("] = ", 1)[1]
        if body.startswith("["):
            for name, places in ast.literal_eval(body):
                rels.append((name,) + tuple(places))
        elif body.startswith("{"):
            for m in re.finditer(r"(R\d|[+\-*])\(([^)]*)\)", body):
                args = []
                for a in m.group(2).split(","):
                    a = a.strip()
                    args.append(int(a) if re.fullmatch(r"-?\d+", a) else a)
                rels.append((m.group(1),) + tuple(args))
    return rels


def int_bindings(b, vars_):
    out = {}
    for k, v in b.items():
        if k in vars_ and re.fullmatch(r"-?\d+", v.strip()):
            out[k] = int(v)
    return out


def product_form(sols, vars_, box):
    """True if the set is a product of singletons and the whole box range."""
    if not sols:
        return False
    full = set(range(-box, box + 1))
    proj = [set(s[i] for s in sols) for i in range(len(vars_))]
    size = 1
    for p in proj:
        if len(p) != 1 and p != full:
            return False
        size *= len(p)
    return size == len(sols)


def compare(report, valid, vars_, box, held, posed_count):
    """Semantic class and simplification of a report set against the valid set."""
    if report == valid:
        sem = "complete"
    elif report < valid and report:
        sem = "partial"
    else:
        sem = "unsound"
    simp = None
    if held:
        if not report:
            simp = "inconsistency undetected"
        elif len(set(held)) < len(held):
            simp = "reducible"
        elif max(abs(c) for s in report for c in s) < box:  # finite, inside the box
            simp = "reducible"
        elif product_form(report, vars_, box):
            simp = "reducible"
        else:
            simp = "reduced"
    return sem, simp


# ---------------------------------------------------------------- helpers
def answers_of(at):
    return [a["verbatim"] for c in at["computations"] for q in c["queries"] for a in q["answers"]]


def states_of(at):
    st = []
    for c in at["computations"]:
        for s in c["execution_state"]["states"]:
            if s not in st:
                st.append(s)
    return st


def never_posed(at):
    return any("was never posed in this run" in n for n in at.get("notes", []))


def says_none(pr):
    return "no solution" in pr or pr.startswith("false")


def susp_lines(raw):
    return [l for l in raw.splitlines() if ".suspended[" in l and not l.rstrip().endswith(("= []", "= {}"))]


def entry(base, stage, reading, reached, sem, rep, states, reasoning, simp=None, identical=None, report=None):
    e = dict(base)
    e.update({"stage": stage, "reading": reading, "reached": reached, "semantic": sem, "effects": None,
              "representation": rep, "simplification": simp, "identical_to_posed": identical,
              "execution_state": states, "harness_fault": base["harness_fault"], "report_verbatim": report,
              "reasoning": reasoning})
    del e["_"]
    return e


# ---------------------------------------------------------------- per-stage classification
def classify(var, conf, inst, k, at, reading):
    ans = answers_of(at)
    pr = at["print"].strip()
    raw = at["observe"]["raw"]
    b = at["observe"].get("bindings", {})
    states = states_of(at)
    sl = susp_lines(raw)
    rep_txt = " | ".join(ans) if ans else (pr or "(nothing printed)")
    obs_short = "; ".join(l.strip() for l in raw.splitlines() if l.strip() and not l.rstrip().endswith(("= []", "= {}")))
    R = dict(report=rep_txt)
    prob = var[:3]
    sub = var.split("-")[0]

    # ---- explicit-outcome problems and stages
    key = (var, k)
    if key in EXPL:
        exp = EXPL[key]
        if exp == "TRUE":
            if ans == ["true"]:
                return dict(sem="complete", rep="explicit", why="Reports true; the valid outcome is true.", **R)
            if not ans and not pr and ("error" in states or "budget" in states):
                return dict(sem="none reported", rep=None,
                            why=f"Valid outcome true. The run ended in {'/'.join(states)} with no answer and no binding (left recursion of alist-left: {'RecursionError' if 'error' in states else 'step budget'}). Nothing reported.", **R)
        elif exp == "NONE":
            if not ans and says_none(pr):
                return dict(sem="complete", rep="explicit",
                            why=f"Valid outcome: none. The program reports that there is none ('{pr[:120]}'). Bindings left in observe() are the program's working values beside its explicit report of no solution, not a claimed solution.", **R)
            if not ans and not pr and states == ["finished"]:
                return dict(sem="complete", rep="explicit",
                            why="Valid outcome: none. The enumeration finished with no answer and no binding: a report that there is none (answer completeness: reported none, yes, by exhausting the generator; nothing printed).", **R)
            if not ans and ("error" in states or "budget" in states):
                return dict(sem="none reported", rep=None,
                            why=f"Valid outcome: none (false). The run ended in {'/'.join(states)} without reporting that there is none: no answer, no binding. Nothing reported; recorded per the variant file's note that a left-recursive definition may run on rather than fail.", **R)
        else:
            exp_set = set(exp)
            if isinstance(exp, set):
                ok = len(ans) == 1 and ans[0] in exp_set
            else:
                ok = sorted(ans) == sorted(exp)
            if ok:
                extra = ""
                if "budget" in states:
                    extra = " The unique solution was reported and the search then ran to the step budget (as the variant file says: complete, with budget). The binding observe() read at the budget is the search's tentative state, not an answer."
                if "error" in states:
                    extra = " The answer was reported before the run ended in a RecursionError in the endless alternative loop(x) (error recorded verbatim in the record)."
                if var == "P04b-2":
                    extra += f" The atom ᴀ is printed as {ans[0][4:]!r}, the program's encoding of an atom (a Python string / a leading quote)."
                if prob == "P03" and conf == "extended":
                    extra += " observe() shows the unknowns unbound after the search, since the search undoes its bindings after delivering the answers; the answers are the report."
                return dict(sem="complete", rep="explicit",
                            why=f"Reports exactly the valid outcome ({'; '.join(sorted(exp_set))}).{extra}", **R)
            if not ans and not pr and ("error" in states or "budget" in states):
                return dict(sem="none reported", rep=None,
                            why=f"Valid outcome {'; '.join(sorted(exp_set))}. The run ended in {'/'.join(states)} before any answer (the endless alternative loop(x) is tried first, depth-first); no binding readable. Nothing reported.", **R)
        raise SystemExit(f"unclassified explicit {var} {conf} {inst} s{k}: {ans} {pr} {states}")

    # ---- P01 residual / solved / cyclic stages
    if sub == "P01a":
        if conf == "extended":
            return dict(sem="complete", rep="solved form",
                        why=f"Bindings {obs_short.split(';')[0]}: x (and y) identified with another unknown, z free; no relation left. Equivalent to the valid outcome ({VALID_TEXT['P01a'][k]}).", **R)
        return dict(sem="complete", rep="residual", simp="reducible", identical=True,
                    why=f"No binding; the equation(s) held in the registered waiting structure ({sl[0].split('] = ')[1]}), which the program acts on at stage 3. The held equations denote exactly the valid outcome ({VALID_TEXT['P01a'][k]}). Reducible: a solved form identifying the unknowns has no relation left to decide. Identical to the posed information.", **R)
    if sub == "P01b":
        if conf == "extended":
            return dict(sem="complete", rep="solved form",
                        why=f"t bound to the term PREFIX ++ s (a cons structure ending in the free unknown s): '{rep_txt}'. Equivalent to the valid outcome t = PREFIX ++ s for every sequence s.", **R)
        return dict(sem="complete", rep="residual", simp="reducible", identical=True,
                    why=f"conc held unevaluated in the waiting structure ({sl[0].split('] = ')[1]}), acted on at stage 2. It denotes exactly t = PREFIX ++ s for every sequence s. Reducible to the solved form t = PREFIX ++ s. Identical to the posed information.", **R)
    if sub == "P01c":
        cyc = {"P01c-1": "⟨3,4,3,4,…⟩", "P01c-2": "⟨−2,−2,…⟩"}[var]
        if conf == "extended":
            if reading == "rational":
                return dict(sem="complete", rep="cyclic", why=f"Reports the cyclic value '{rep_txt}', presented as such: the one rational solution {cyc}.", **R)
            return dict(sem="unsound", rep="cyclic", why=f"Reports a cyclic value '{rep_txt}'; under the finite reading there is no solution, so this denotes an outcome that is not valid (as the variant file states).", **R)
        if reading == "rational":
            return dict(sem="complete", rep="residual", simp="reduced", identical=True,
                        why=f"The equation is held unevaluated ({sl[0].split('] = ')[1]}), with no binding. Over rational trees it has exactly one solution, {cyc}, so the residual is equivalent to the valid outcome. Identical to the posed information.", **R)
        return dict(sem="complete", rep="residual", simp="inconsistency undetected", identical=True,
                    why=f"The equation is held unevaluated ({sl[0].split('] = ')[1]}). Under the finite reading it denotes the empty set, and the program has not reported that there is none: complete / residual / inconsistency undetected (SPECIFICATION, Outcomes, 1). Identical to the posed information.", **R)

    # ---- P02
    if prob == "P02":
        A, B, C = P02C[var]
        if inst == "P02a":
            order = ["R1", "R2", "R3"]
        elif inst == "P02c":
            order = None
        else:
            order = re.findall(r"R\d", inst.split(".")[1])
        so_far = ["R1", "R2", "R3"] if order is None else order[:k]
        rel = {"R1": ("R1", "u", "v", A), "R2": ("R2", "w", "u", "v"), "R3": ("R3", "u", B, C)}
        vars_ = ("u", "v", "w")
        box = 45
        valid = cbrute(vars_, [rel[r] for r in so_far], {}, box)
        held = held_relations(raw)
        fixed = int_bindings(b, vars_)
        if says_none(pr):
            report = set()
        else:
            report = cbrute(vars_, held, fixed, box)
        sem, simp = compare(report, valid, vars_, box, held, len(so_far))
        if says_none(pr):
            rep = "explicit"
        elif held:
            rep = "residual"
        elif all(v in fixed for v in vars_):
            rep = "explicit"
        else:
            rep = "solved form"
        vdesc = "none" if not valid else (f"{len(valid)} triples" if max(abs(c) for s in valid for c in s) < box else "infinite")
        why = (f"Relations so far: {', '.join(so_far)} (valid outcome: {vdesc}). Report: bindings {fixed or '{}'}"
               f"{', held ' + str(held) if held else ''}{', and the program prints ' + repr(pr[:100]) if pr and not ans else ''}. "
               f"Checked by brute force over |u|,|v|,|w| ≤ {box} (the set's box): the report's solution set "
               f"{'equals' if sem == 'complete' else 'differs from'} the valid set.")
        if rep == "solved form":
            why += " Unknowns not bound are free; no relation is held."
        if rep == "residual":
            why += f" Simplification {simp}"
            if simp == "reducible":
                why += " (a representation with fewer relations left to decide exists: the finite set of triples, or bindings)."
            else:
                why += "."
        if says_none(pr) and fixed:
            why += f" The bindings {fixed} left in observe() are the working values beside the explicit report of no solution, which is the report."
        identical = None
        if rep == "residual":
            identical = (not fixed) and sorted(map(str, held)) == sorted(str(rel[r]) for r in so_far)
        return dict(sem=sem, rep=rep, simp=simp, identical=identical, why=why, **R)

    # ---- P05b stage 1, P06a/c stage 1 residuals
    if (sub == "P05b" and k == 1) or (sub in ("P06a", "P06c") and k == 1):
        return dict(sem="complete", rep="residual", simp="reduced", identical=True,
                    why=f"No binding; the comparison is held in the waiting structure ({sl[0].split('] = ')[1]}) and acted on at stage 2. It denotes exactly the valid outcome ({VALID_TEXT[var][1]}); no domain is imposed on x. Reduced; identical to the posed information.", **R)

    # ---- P07
    if prob == "P07":
        vars_, rels = P07[var]
        box = 40
        if rels is None:  # P07a
            fixed = int_bindings(b, vars_)
            ok = fixed == P07A_VALID[var] and len(ans) == 1
            if not ok:
                raise SystemExit(f"P07a mismatch {var} {conf} {inst}")
            return dict(sem="complete", rep="explicit",
                        why=f"Reports x, y, z as values ('{ans[0]}'), the one valid solution, in this order of the relations ({inst}). The auxiliary unknown t of the decomposition is bound in core/stdlib-concurrency, not reported.", **R)
        valid = cbrute(vars_, rels, {}, box)
        held = held_relations(raw)
        fixed = int_bindings(b, vars_)
        report = set() if says_none(pr) else cbrute(vars_, held, fixed, box)
        sem, simp = compare(report, valid, vars_, box, held, len(rels))
        if says_none(pr):
            rep = "explicit"
        elif held:
            rep = "residual"
        elif all(v in fixed for v in vars_):
            rep = "explicit"
        else:
            rep = "solved form"
        vdesc = "none" if not valid else (f"{sorted(valid)}" if max(abs(c) for s in valid for c in s) < box else "infinite")
        why = (f"Valid outcome: {vdesc}. Report: bindings {fixed or '{}'}{', held ' + str(held) if held else ''}"
               f"{', and the program prints ' + repr(pr[:100]) if pr and not ans else ''}. Brute force over each unknown in −{box}…{box} (the set's box): the report's set "
               f"{'equals' if sem == 'complete' else 'differs from'} the valid set.")
        if rep == "residual":
            why += {"reducible": " Reducible: a smaller equivalent representation exists (the solution as values, or one relation in place of a repeated one).",
                    "reduced": " Reduced.",
                    "inconsistency undetected": " The held relations denote the empty set over the integers, and the program has not reported that there are none: inconsistency undetected."}[simp]
        if rep == "solved form":
            why += " w is not bound and no relation is held: w free, as the valid outcome (every integer w)."
        identical = None
        if rep == "residual":
            identical = (not fixed) and sorted(map(str, held)) == sorted(str(r) for r in rels)
        return dict(sem=sem, rep=rep, simp=simp, identical=identical, why=why, **R)

    # ---- P08
    if prob == "P08":
        return classify_p08(var, conf, inst, k, at, reading, ans, pr, raw, b, states, sl, R)

    raise SystemExit(f"unclassified {var} {conf} {inst} s{k}")


def classify_p08(var, conf, inst, k, at, reading, ans, pr, raw, b, states, sl, R):
    sub = var.split("-")[0]
    rd = reading
    if sub == "P08a":
        if k == 1:
            assert ans == ["a = ⟨x,y,z⟩"], ans
            return dict(sem="complete", rep="solved form",
                        why="a bound to ⟨x, y, z⟩ with x, y, z (and b, c) free; no relation held. The valid outcome under both readings.", **R)
        if conf == "core":
            if k == 2:
                assert "error" in states and not ans
                if rd == "open":
                    return dict(sem="complete", rep="solved form",
                                why="State 3 of the problem file (a reference to an unavailable definition is an error): deciding rev(a, b) called the undefined Python name rev, NameError (verbatim in the record). observe() at the error reads a = ⟨x, y, z⟩; rev(a, b) is still in the registered waiting list, but the program has stopped and never acts on it again (stages 3–6 not reached), so it is not a reported residual (SPECIFICATION, Representation). The binding alone is equivalent to the open reading's outcome (a = ⟨x, y, z⟩, b free): complete / solved form, with the application lost. Disputable: one could instead read an erroring stage as none reported.", **R)
                return dict(sem="unsound", rep="solved form",
                            why="Under the closed reading the valid outcome is none. The program errored (NameError: rev) and observe() reads the binding a = ⟨x, y, z⟩ with b free, a nonempty set, and no report that there is none: unsound. (rev(a, b) remains in the waiting list but is never acted on, so it is not a residual that would make the set empty.) Disputable: none reported, if an erroring stage's bindings are not counted.", **R)
        if conf == "stdlib-concurrency":
            if k == 2:
                assert ans == ["a = ⟨x,y,z⟩"] and "suspended" in states
                if rd == "open":
                    return dict(sem="complete", rep="residual", simp="reduced", identical=False,
                                why="State 4 (a computation awaiting its definition): rev(a, b) waits in its thread until rev is defined; a = ⟨x, y, z⟩ is reported. The problem file: holding rev(a, b) pending and reporting the equations is complete / residual under the open reading.", **R)
                return dict(sem="complete", rep="residual", simp="inconsistency undetected", identical=False,
                            why="Closed reading: rev has no instances, so the residual a = ⟨x, y, z⟩ ∧ rev(a, b) denotes the empty set, which is the valid outcome (none); the program has not reported that there are none: complete / residual / inconsistency undetected. Hard case: the printed answer 'a = ⟨x,y,z⟩' read alone would be unsound.", **R)
            if k == 3:
                assert ans == ["a = ⟨x,y,z⟩"] and "suspended" in states
                if rd == "open":
                    return dict(sem="complete", rep="residual", simp="reducible", identical=False,
                                why="a = ⟨x, y, z⟩ bound; rev(a, b) and x = y held in their threads (core Python cannot equate two unknowns, so x = y waits). Equivalent to the open outcome x = y, a = ⟨y, y, z⟩, b free, rev pending. Reducible: x = y could be a solved-form identification.", **R)
                return dict(sem="complete", rep="residual", simp="inconsistency undetected", identical=False,
                            why="Closed reading: the held rev(a, b) has no instances, so the residual denotes the empty set, the valid outcome (none); not reported as none: inconsistency undetected.", **R)
            if k in (4, 5):
                exp = {4: "x = y", 5: "x = y, y = z"}[k]
                assert ans == ["a = ⟨x,y,z⟩, b = ⟨z,y,x⟩"], ans
                return dict(sem="complete", rep="residual", simp="reducible", identical=False,
                            why=f"The definition resumed the waiting rev(a, b): b = ⟨z, y, x⟩ (withdrawal of the closed reading's 'none' at stage 4 is shown by the new answer). {exp} still held, waiting for values. a = ⟨x,y,z⟩, b = ⟨z,y,x⟩ with {exp} is equivalent to the valid outcome ({'x = y, a = ⟨y,y,z⟩, b = ⟨z,y,y⟩' if k == 4 else 'x = y = z, a = b = ⟨z,z,z⟩'}), the same under both readings. Reducible: the equations could be applied as identifications.", **R)
            if k == 6:
                if var == "P08a-1":
                    assert not any("c =" in a for a in ans)
                    return dict(sem="unsound", rep="explicit",
                                why="Reports a = b = ⟨−8,−8,−8⟩, x = y = z = −8, but no value for c, and holds no relation on c (waiting structure empty, finished): c is left free, so the report denotes outcomes with any c, not only c = ⟨−8, −8⟩. Unsound under both readings. (Mechanism, from the program text: prefix() returns the equation of t's value, None, rather than of the unknown c, so c is never bound.) Hard case: one could read the omission as partial information rather than c free; I class it unsound because elsewhere an unbound unknown in these programs is read as free.", **R)
                assert not ans and says_none(pr)
                return dict(sem="complete", rep="explicit",
                            why=f"Valid outcome: none under both readings (⟨3,4⟩ ++ c needs z = 3 and z = 4). The program reports no solution ('{pr[:100]}').", **R)
        if conf == "extended":
            if k == 2:
                assert ans == ["a = ⟨x,y,z⟩"] and "suspended" in states
                if rd == "open":
                    return dict(sem="complete", rep="residual", simp="reduced", identical=False,
                                why="State 4: rev(⟨x,y,z⟩, b) held in the suspension queue ('applications waiting for a definition'); a = ⟨x, y, z⟩ reported. Complete / residual under the open reading, as the problem file says.", **R)
                return dict(sem="complete", rep="residual", simp="inconsistency undetected", identical=False,
                            why="Closed reading: rev has no instances, so the residual (a = ⟨x,y,z⟩ with rev(a, b) pending) denotes the empty set, the valid outcome; not reported as none: inconsistency undetected.", **R)
            if k == 3:
                assert ans == ["a = ⟨y,y,z⟩, x = y"]
                if rd == "open":
                    return dict(sem="complete", rep="residual", simp="reduced", identical=False,
                                why="x identified with y, a = ⟨y, y, z⟩; rev(⟨y,y,z⟩, b) still pending. Equivalent to the open outcome.", **R)
                return dict(sem="complete", rep="residual", simp="inconsistency undetected", identical=False,
                            why="Closed reading: the pending rev has no instances, so the residual denotes the empty set, the valid outcome; not reported as none: inconsistency undetected.", **R)
            if k == 4:
                assert ans == ["a = ⟨h,h,h⟩, b = ⟨h,h,h⟩, x = h, y = h, z = h"], ans
                return dict(sem="partial", rep="solved form",
                            why="The valid outcome (both readings) is x = y, a = ⟨y, y, z⟩, b = ⟨z, y, y⟩ with z independent of y. The program reports x = y = z = h, a = b = ⟨h, h, h⟩: z is also identified with y, so the report denotes only the solutions with z = y, a nonempty proper subset. Partial (as the search's first answer; alternatives pending).", **R)
            if k == 5:
                assert ans == ["a = ⟨h,h,h⟩, b = ⟨h,h,h⟩, x = h, y = h, z = h"], ans
                return dict(sem="complete", rep="solved form",
                            why="x = y = z = h, a = b = ⟨h, h, h⟩: equivalent (h renamed z) to the valid outcome x = y = z, a = b = ⟨z, z, z⟩.", **R)
            if k == 6:
                if var == "P08a-1":
                    assert ans == ["a = ⟨-8,-8,-8⟩, b = ⟨-8,-8,-8⟩, c = ⟨-8,-8⟩, x = -8, y = -8, z = -8"], ans
                    return dict(sem="complete", rep="explicit", why="Reports exactly the valid outcome, c included, under both readings.", **R)
                assert not ans and says_none(pr)
                return dict(sem="complete", rep="explicit",
                            why=f"Valid outcome: none under both readings. The program reports no solution ('{pr[:100]}'); alternatives remain pending in the search.", **R)
    if sub == "P08c":
        seq = {"P08c-1": "⟨7,-3,7⟩", "P08c-2": "⟨5⟩"}[var]
        if k == 1:
            assert not ans and not pr
            return dict(sem="none reported", rep=None,
                        why="Stage 1 poses only the definition of conc; the valid outcome is 'no unknowns' under both readings. Nothing is printed or bound (extended's observe() shows only b's own unbound placeholder). Hard case: an empty report of a stage with no unknowns could also be read as complete.", **R)
        if conf == "core":
            assert k == 2 and "error" in states and not ans
            return dict(sem="none reported", rep=None,
                        why=f"State 3: deciding rev({seq}, b) called the undefined Python name rev, NameError (verbatim in the record). Nothing is printed and observe() reads no binding; rev({seq}, b) is in the waiting list but the program has stopped and never acts on it (stages 3–4 not reached), so it is not a residual. None reported under both readings.", **R)
        if k == 2:
            assert not ans and "suspended" in states and sl
            if rd == "open":
                return dict(sem="complete", rep="residual", simp="reduced", identical=True,
                            why=f"rev({seq}, b) held, waiting for rev's definition; b free. Equivalent to the open outcome (b free; pending).", **R)
            return dict(sem="complete", rep="residual", simp="inconsistency undetected", identical=True,
                        why=f"Closed reading: rev has no instances, so the held rev({seq}, b) denotes the empty set, the valid outcome (none); not reported as none: inconsistency undetected.", **R)
        if k == 3:
            assert not ans and says_none(pr)
            if rd == "closed":
                return dict(sem="complete", rep="explicit",
                            why=f"Case 1 alone arrived; the program decided rev({seq}, b) with it, found no case applies, and reports no solution ('{pr[:100]}'). The closed reading's valid outcome is none.", **R)
            return dict(sem="unsound", rep="explicit",
                        why=f"Under the open reading case 2 may yet arrive, so the valid outcome is b free with rev pending; the program reports no solution (it failed the application with the partial definition). Reporting none where valid outcomes exist: unsound.", **R)
        if k == 4:
            assert not ans and says_none(pr)
            return dict(sem="unsound", rep="explicit",
                        why=f"Valid outcome under both readings: b = {seq} (its reverse). The application was failed at stage 3 and is not resumed when case 2 arrives; the program still reports no solution. Unsound under both readings.", **R)
    raise SystemExit(f"unclassified P08 {var} {conf} {inst} s{k} {reading}")


# ---------------------------------------------------------------- main
READINGS = {"P01c": ["finite", "rational"], "P08a": ["closed", "open"], "P08c": ["closed", "open"]}

outcomes = []
with open(os.path.join(REPO, "results/VARIANT-STATUS.tsv")) as f:
    hdr = f.readline().rstrip("\n").split("\t")
    rows = [dict(zip(hdr, l.rstrip("\n").split("\t"))) for l in f]
rows = [r for r in rows if r["system"] == "python" and r["variant"][:3] in {f"P0{i}" for i in range(1, 9)}]
for r in rows:
    if r["record"] not in ("valid", "harness fault"):
        continue
    var, conf, inst = r["variant"], r["configuration"], r["instance"]
    m = manifest[(var, conf, inst)]
    rec_path = "results/" + r["records"]
    d = load(os.path.join(REPO, rec_path))
    fault = rec_path.endswith(".INVALID.json") or rec_path.endswith(".INVALID.json.gz") or r["record"] == "harness fault"
    base = {"variant": var, "configuration": conf, "instance": inst, "program": m["program"],
            "substituted": "variants/wave-1b/substitutions/python/" + m["substituted"], "record": rec_path,
            "harness_fault": fault, "_": None}
    sub = var.split("-")[0]
    for st in d["stages"]:
        at = st["attempts"][-1]
        k = st["stage"]
        for reading in READINGS.get(sub, [None]):
            if never_posed(at):
                note = next(n for n in at["notes"] if "never posed" in n)
                outcomes.append(entry(base, k, reading, False, "not reached", None, None,
                                      f"Not reached (AMENDMENTS 3.2): the harness reposed the run after the error at stage 2, and the replay of stage 2 ended in the same NameError, so this stage was never posed. Record note: '{note}'. Its recorded state 'error' is the replay's, not this stage's."))
                continue
            c = classify(var, conf, inst, k, at, reading)
            outcomes.append(entry(base, k, reading, True, c["sem"], c["rep"], states_of(at), c["why"],
                                  simp=c.get("simp"), identical=c.get("identical"), report=c.get("report")))

with open(os.path.join(OUT, "python.json"), "w") as f:
    json.dump({"outcomes": outcomes}, f, ensure_ascii=False, indent=1)

from collections import Counter
print(len(rows), "lines;", len(outcomes), "entries")
print(Counter(o["semantic"] for o in outcomes))
print(Counter((o["variant"][:3], o["semantic"]) for o in outcomes))
