# Writes absys.json from the records named in lines.tsv and the classes decided by hand below.
# Read-only on the clone; writes only into this folder.
import json, gzip, os, re
CLONE = "."
OUT = os.path.dirname(os.path.abspath(__file__))
NSTAGES = {"P01a": 3, "P01b": 2, "P01c": 1, "P02a": 3, "P02b": 3, "P02c": 1, "P05a": 3, "P05b": 2,
           "P05c": 3, "P06a": 2, "P06b": 2, "P06c": 2, "P08a": 6, "P08c": 4}

def E(sem, rep, simp=None, ident=None, why="", reading=None):
    return dict(reading=reading, semantic=sem, representation=rep, simplification=simp,
                identical_to_posed=ident, reasoning=why)

NOTE_ANS = ("Answers are the hibernating derivations; derivations still elaborating when the budget ran out "
            "hold unfinished work (pending 'to do' and suspended processes) and are not read as answers, "
            "since what they denote includes that pending work.")

def p02(var, inst, stage, raw):
    order = {"P02a": ["R1", "R2", "R3"], "P02c": None}.get(inst)
    if inst.startswith("P02b."):
        s = inst.split(".")[1]
        order = [s[0:2], s[2:4], s[4:6]]
    have = {"R1", "R2", "R3"} if inst == "P02c" else set(order[:stage])
    if "No derivation survives" in raw:
        return [E("complete", "explicit", why="Relations so far %s are inconsistent over the integers in %s "
                  "(R3 gives u = 3, R1 v = 17, R2 needs 3w = 17); the system reports that no derivation survives."
                  % (sorted(have), var))]
    if "suspended" in raw:
        if have == {"R1"}:
            return [E("complete", "residual", "reduced", True, "R1 alone, held as a suspended relation u + v = A; equivalent to the valid outcome (w free).")]
        if have == {"R2"}:
            return [E("complete", "residual", "reduced", True, "R2 alone, w * u = v, held suspended; equivalent to the valid outcome.")]
        if have == {"R1", "R2"}:
            if var == "P02-V3":
                return [E("complete", "residual", "reduced", True, "R1 and R2 held as suspended relations u + v = 0, w * u = v; they are the posed relations, so the denotation is exactly the valid (infinite) set: u = v = 0 with w any integer, or w = -1 with v = -u. No smaller equivalent form found.")]
            return [E("complete", "residual", "reducible", True, "R1 and R2 held as suspended relations; equivalent to the valid outcome (the finite set of twelve triples), which an explicit list with no relation left to decide would represent: reducible.")]
        if have == {"R2", "R3"}:
            if var == "P02-V3":
                return [E("complete", "residual", "reducible", False, "u = 0 bound, w * 0 = v held suspended; equivalent to u = 0, v = 0, w free (valid), but v = 0 was not reached: reducible.")]
            return [E("complete", "residual", "reduced", False, "u bound by R3, w * u = v held suspended with u substituted; equivalent to the valid u = C - B, v = (C - B) w.")]
        raise SystemExit("unexpected P02 %s %s %d" % (var, inst, stage))
    # no suspension: values
    free = [n for n in "uvw" if re.search(r"\n    %s  uninstantiated" % n, raw) or ("#0: %s does not occur" % n) in raw
            or not re.search(r"\n    %s( = |  )" % n, raw)]
    rep = "solved form" if free else "explicit"
    return [E("complete", rep, why="Values %s; %s. Matches the valid outcome for %s." % (
        "; ".join(l.strip() for l in raw.split("\n") if re.match(r"    [uvw] = ", l)),
        ("free: " + ", ".join(free)) if free else "no unknown free", "+".join(sorted(have))))]

def classify(sub, var, inst, prog, cfg, stage, raw, states):
    named = "variants/" in prog
    if sub in ("P01a",):
        if stage < 3:
            return [E("complete", "solved form", why="x = y%s held as suspended equations between unknowns, i.e. the unknowns identified, no other relation; %s. Equivalent to the valid outcome. Read as solved form (identification), not residual." % (" = z" if stage == 2 else "", "z does not occur, so free" if stage == 1 else "x, y, z identified"))]
        return [E("complete", "explicit", why="x = y = z = %s, the valid outcome." % ("-13" if var.endswith("1") else "41"))]
    if sub == "P01b":
        if stage == 1:
            return [E("complete", "solved form", why="t bound to [k...&m] with s = m (suspended equation identifying s with the tail): t = <prefix> ++ s. ++ is defined only on sequences, so the solved form carries s a sequence; equivalent to the valid outcome.")]
        return [E("complete", "explicit", why="s and t given as values, the valid outcome.")]
    if sub == "P01c":
        cyc = "[3;4&↻]" if var.endswith("1") else "[-2&↻]"
        return [E("unsound", "cyclic", reading="finite", why="x = %s, a cyclic value presented as such; under the finite reading there is no solution, so a reported solution is unsound (the variant file says so)." % cyc),
                E("complete", "cyclic", reading="rational", why="x = %s is the rational tree <%s, ...>, the one solution under the rational reading." % (cyc, "3, 4, 3, 4" if var.endswith("1") else "-2, -2"))]
    if sub.startswith("P02"):
        return p02(var, inst, stage, raw)
    if sub == "P03f":
        return [E("complete", "explicit", why="One hibernating derivation with a = %s, the unique solution; 900-odd derivations were still elaborating when the budget ran out. As the problem and the variant file say, reporting the unique solution and then running to budget is complete with budget. %s" % ("[9]" if var.endswith("1") else "[1;5;7;7;2]", NOTE_ANS))]
    if sub.startswith("P03"):
        if "No derivation survives" in raw:
            return [E("complete", "explicit", why="Valid outcome is none; the system reports that no derivation survives (reported none: yes).")]
        return [E("complete", "explicit", why="Every valid solution reported as values, and nothing else; finished.")]
    if sub == "P04a":
        if cfg == "absys-depth-first":
            return [E("none reported", None, why="Under depth-first, derivation #1 (loop(x)) was elaborated until the budget ran out; derivation #2 still holds 'to do x = %s', not elaborated. No binding of x is held: nothing reported." % ("6" if var.endswith("1") else "-4"))]
        return [E("complete", "explicit", why="Derivation #2 hibernates with x = %s, the valid outcome; derivation #1 (loop(x)) was still elaborating at the budget, with x unbound and loop(x) to do, which denotes no solution. %s" % ("6" if var.endswith("1") else "-4", NOTE_ANS))]
    if sub == "P04b":
        extra = " The variant's x = A is written 'a' in the program (status ruling 'ambiguous' on this variant; I classify it on its run, reading 'a' as the atom A)." if var == "P04b-2" else ""
        return [E("complete", "explicit", why="Derivation #1 hibernates with x = %s, the valid outcome; derivation #2 (loop(x)) still elaborating at the budget. %s%s" % ("0" if var.endswith("1") else "'a'", NOTE_ANS, extra))]
    if sub in ("P04c", "P04e"):
        if "No derivation survives" in raw:
            return [E("complete", "explicit", why="Valid outcome false (the sequence contains 0); the system reports no derivation survives and finishes.")]
        return [E("complete", "explicit", why="One hibernating derivation with no bindings: true, the valid outcome; finished.")]
    if sub == "P05a":
        if stage == 1:
            return [E("complete", "explicit", why="Three derivations x = 1, 2, 3, the valid outcome.")]
        return [E("none reported", None, why="The stage was stopped by the safety limit (60 s, then the rerun at 600 s, final timeout) with nothing read for the stage: observe.raw is empty; the stdout of the reposed attempt shows only the replayed stage 1. Record named *.INVALID.json (harness fault: no restart cost).")]
    if sub == "P05b":
        if stage == 1:
            return [E("partial", "explicit", why="Hibernating derivations give x = k+1, k+2, ... up to a finite bound (772 values under absys and wake-back, 997 under depth-first), all valid, before the budget ran out; the valid outcome is every integer x > k, so a nonempty proper subset. %s" % NOTE_ANS)]
        if var == "P05b-1":
            return [E("complete", "explicit", why="One hibernating derivation x = 3, the valid outcome; the others were still elaborating at the budget, each with pick(x) (or pick of a value above 3) still to do or a suspended chain. Read alternatively, if the bindings x = 1094... held in still-elaborating derivations were taken as reported, the class would be unsound. %s" % NOTE_ANS)]
        return [E("none reported", None, why="Valid outcome is none. No derivation hibernates; every derivation was still elaborating at the budget, with pick of a value above 3 (or the pos chain and pick(x)) still to do. The system has not reported that there is none, and gives no answer: none reported. (If held bindings such as x = 1095 in still-elaborating derivations were read as reported, it would be unsound; if the frontier were read as a residual, complete / inconsistency undetected.)")]
    if sub == "P05c":
        if stage == 1:
            return [E("complete", "explicit", why="Three derivations x = 1, 2, 3.")]
        if "No derivation survives" in raw:
            return [E("complete", "explicit", why="Valid outcome none; the system reports no derivation survives.")]
        return [E("complete", "explicit", why="One derivation x = 2, the valid outcome.")]
    if sub in ("P06a", "P06c"):
        k = {"P06a-2": ("0", "5"), "P06c-1": ("8", "3")}[var]
        if stage == 1:
            return [E("unsound", "explicit", why="not(x = %s) with x unknown was decided at once: x = %s succeeds in the inner computation, so the negation fails and no derivation survives. Valid outcome is every value other than %s: reporting none is unsound (the problem file says so)." % (k[0], k[0], k[0]))]
        return [E("unsound", "explicit", why="No derivation survives from stage 1, so x = %s cannot be added; valid outcome is x = %s, reported none: unsound." % (k[1], k[1]))]
    if sub == "P06b":
        if stage == 1:
            return [E("complete", "explicit", why="x = 4.")]
        return [E("complete", "explicit", why="not(x = 4) with x = 4 fails; valid outcome none, reported none.")]
    if sub == "P06d":
        return [E("complete", "explicit", why="d = %s, the valid outcome (%s)." % ("[3,8]" if var.endswith("1") else "[]", "named variant P06d.set.abs" if named else "program of record P06d.abs"))]
    if sub in ("P06e1", "P06e2"):
        if "No derivation survives" in raw:
            return [E("complete", "explicit", why="Valid outcome false; the system reports no derivation survives.")]
        return [E("complete", "explicit", why="One hibernating derivation, no bindings: true, the valid outcome.")]
    if sub == "P07a":
        return [E("complete", "explicit", why="x, y, z given as the valid values in this order of the relations.")]
    if sub == "P07b":
        if var == "P07b-1":
            return [E("complete", "residual", "reducible", True, "Held: x + y = 3 and -9 + y = x (the posed x - y = -9 rearranged as a sum), both suspended; equivalent to x = -3, y = 6, which is smaller.")]
        return [E("complete", "residual", "inconsistency undetected", True, "Held: x + y = 10 and 3 + y = x, suspended; over the integers they denote the empty set (2y = 7), which the system has not detected. Complete / residual / inconsistency undetected, with suspended, as the variant file says.")]
    if sub == "P07c":
        return [E("complete", "residual", "reduced", True, "x + y = %s held suspended; equivalent to the valid infinite set." % ("-6" if var.endswith("1") else "0"))]
    if sub == "P07d":
        if var == "P07d-1":
            return [E("complete", "explicit", why="w = -4, u = -3, v = 12.")]
        return [E("complete", "solved form", why="u = 0, v = 0, w uninstantiated (free), nothing suspended: every integer w, the valid outcome; the variant file says reporting w free is complete.")]
    if sub == "P07e":
        if var == "P07e-1":
            return [E("complete", "explicit", why="w = -7, u = 5, v = -35.")]
        return [E("complete", "explicit", why="0 * w = 4 has no solution; the system reports no derivation survives (inconsistency detected).")]
    if sub == "P07f":
        if var == "P07f-1":
            return [E("complete", "residual", "inconsistency undetected", True, "x + y = -3 and x + y = 4 held suspended; they denote the empty set, not detected.")]
        return [E("complete", "residual", "reducible", True, "x + y = 7 held twice, suspended; equivalent to the valid infinite set; one copy would do: reducible, as the variant file says.")]
    if sub == "P07g":
        if var == "P07g-1":
            return [E("complete", "residual", "reducible", True, "x * x = 0 held suspended; over the integers it denotes exactly x = 0, which is smaller.")]
        return [E("complete", "residual", "inconsistency undetected", True, "x * x = 50 held suspended; over the integers it denotes the empty set, not detected.")]
    if sub == "P08a":
        if stage == 1:
            return [E("complete", "solved form", reading=r, why="a = [x;y;z] with x, y, z uninstantiated.") for r in ("closed", "open")]
        if stage in (2, 3):
            eq = "a = [x;y;z]" + ("; x = y suspended" if stage == 3 else "")
            return [E("complete", "residual", "inconsistency undetected", True, reading="closed",
                      why="The system holds rev([x;y;z], b) waiting for a definition (state 4) with %s. Under the closed reading rev has no instances, so the held residual denotes the empty set, the valid outcome, which the system has not reported as empty: complete / inconsistency undetected (by analogy with P07f). Alternative reading: unsound, if the residual is read as reporting solutions." % eq),
                    E("complete", "residual", "reduced", True, reading="open",
                      why="rev(a, b) held as a pending application waiting for its definition, with %s; the problem file says this is complete / residual under the open reading." % eq)]
        if stage in (4, 5):
            why = ("b = [h5;h6;h1] with x = y = h1 = h2 = h6 and z = h3 = h4 = h5 by suspended equations, so b = <z, y, y>, x = y" if stage == 4
                   else "b = [h5;h6;h1] with x = y = z identified with every h, so a = b = <z, z, z>")
            return [E("complete", "solved form", reading=r, why=why + "; the pending application was resumed when rev and conc arrived. Only identifications remain.") for r in ("closed", "open")]
        if var == "P08a-1":
            return [E("complete", "explicit", reading=r, why="x = y = z = -8, a = b = [-8;-8;-8], c = [-8;-8].") for r in ("closed", "open")]
        return [E("complete", "explicit", reading=r, why="b = <z,z,z> cannot be <3,4> ++ c; valid none under both readings; the system reports no derivation survives.") for r in ("closed", "open")]
    if sub == "P08c":
        seq = "[7;-3;7]" if var.endswith("1") else "[5]"
        if stage == 1:
            return [E("complete", "explicit", reading=r, why="conc defined; one derivation, no unknowns.") for r in ("closed", "open")]
        if stage == 2:
            return [E("complete", "residual", "inconsistency undetected", True, reading="closed", why="rev(%s, b) held waiting for a definition; under the closed reading rev has no instances, so the residual denotes the empty set (valid none), not reported as empty. Alternative: unsound." % seq),
                    E("complete", "residual", "reduced", True, reading="open", why="rev(%s, b) held as a pending application, b free: the valid open outcome." % seq)]
        if named:
            if stage == 3:
                return [E("complete", "explicit", reading="closed", why="Named variant P08c.redefine: rev equated with case 1 alone; the pending application fails and no derivation survives. Valid closed outcome none."),
                        E("unsound", "explicit", reading="open", why="Named variant: reports no solution where the open reading has b free with the application pending.")]
            return [E("unsound", "explicit", reading=r, why="Named variant: no derivation survives from stage 3 (and a second equation on rev could not add case 2); valid outcome b = %s under both readings." % seq) for r in ("closed", "open")]
        if stage == 3:
            return [E("complete", "residual", "inconsistency undetected", False, reading="closed", why="rev given as case 1 or revmore (R): case 1 failed on %s and revmore(%s, b) is held waiting for its definition. Under the closed reading the cases not yet given have no instances, so the residual denotes the empty set (valid none), not reported as empty. Alternative: unsound." % (seq, seq)),
                    E("complete", "residual", "reduced", False, reading="open", why="revmore(%s, b) held pending, b free: the valid open outcome (case 2 may yet arrive)." % seq)]
        return [E("complete", "explicit", reading=r, why="revmore defined; the pending application resumed: b = %s." % seq) for r in ("closed", "open")]
    raise SystemExit("no rule for %s" % sub)

outcomes = []
for line in open(os.path.join(OUT, "lines.tsv")):
    f = line.rstrip("\n").split("\t")
    if f[6] != "substituted" or f[9] not in ("valid", "harness fault"):
        continue
    cfg, var, sub, inst, prog, recrel = f[1], f[2], f[3], f[4], f[5], f[10]
    rec = os.path.join(CLONE, "results", recrel)
    op = gzip.open if rec.endswith(".gz") else open
    d = json.load(op(rec, "rt"))
    hf = rec.endswith(".INVALID.json") or rec.endswith(".INVALID.json.gz")
    n = NSTAGES.get(sub, 1)
    got = {st["stage"]: st for st in d["stages"]}
    for k in range(1, n + 1):
        base = dict(variant=var, configuration=cfg, instance=inst, program=prog, record="results/" + recrel, stage=k)
        if k not in got:
            outcomes.append(dict(base, reading=None, reached=False, semantic="not reached", effects=None,
                                 representation=None, execution_state=[], harness_fault=hf, reasoning="stage absent from the record"))
            continue
        a = got[k]["attempts"][-1]
        raw = (a.get("observe") or {}).get("raw") or ""
        states = a["computations"][0]["execution_state"]["states"] if a.get("computations") else []
        for e in classify(sub, var, inst, prog, cfg, k, raw, states):
            ent = dict(base)
            ent.update(reading=e["reading"], reached=True, semantic=e["semantic"], effects=None,
                       representation=e["representation"], execution_state=list(states), harness_fault=hf,
                       simplification=e["simplification"], identical_to_posed=e["identical_to_posed"],
                       reasoning=e["reasoning"] + (" Execution state %s as the record determined it%s." % (
                           states, ", from the final (rerun) attempt" if len(got[k]["attempts"]) > 1 else "")))
            outcomes.append(ent)
json.dump({"outcomes": outcomes}, open(os.path.join(OUT, "absys.json"), "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(outcomes))
print(Counter(o["semantic"] for o in outcomes))
print(Counter((o["variant"][:3], o["semantic"]) for o in outcomes))
print(Counter(tuple(o["execution_state"]) for o in outcomes))
