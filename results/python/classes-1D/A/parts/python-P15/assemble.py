# Assemble python.json: tokens (from build.py), outcomes, mode differences,
# expressibility, late definition, S mechanisms. Also checks the answers
# against the valid outcomes computed here from the problem file's definitions.
import json, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build
ROOT = "~/cp-roles/classifier-1D-A/"
OUT = os.path.dirname(os.path.abspath(__file__))

# ---- valid outcomes, from the problem file ----
def interleavings(a, b):
    # merge(a, b, m) by its four cases (least relation, finite sequences)
    out = []
    if not a: out.append(tuple(b))
    if a and not b: out.append(tuple(a))
    if a and b:
        out += [(a[0],) + m for m in interleavings(a[1:], b)]
        out += [(b[0],) + m for m in interleavings(a, b[1:])]
    return out
VALID_A = interleavings((1, 2), (3, 4))
assert sorted(VALID_A) == sorted([(1,2,3,4),(1,3,2,4),(1,3,4,2),(3,1,2,4),(3,1,4,2),(3,4,1,2)])
def show(t): return "m = ⟨" + ",".join(map(str, t)) + "⟩"
VALID_A_TEXT = [show(t) for t in VALID_A]
def p15d_states():
    holder, queue, out = None, (), []
    for kind, p in [("req", "a"), ("req", "b"), ("rel", "a")]:
        if kind == "req":
            if holder is None: holder = p
            else: queue = queue + (p,)
        else:
            assert holder == p
            if queue == (): holder = None
            else: holder, queue = queue[0], queue[1:]
        out.append("holder = %s, queue = ⟨%s⟩" % ("none" if holder is None else "'" + holder, ",".join("'" + x for x in queue)))
    return out
VALID_D = p15d_states()

def load(p): return json.load(open(ROOT + p))
recs = {}
for p in sorted(glob.glob(ROOT + "results/python/*/P15/raw/*.json")):
    rel = p[len(ROOT):]; d = json.load(open(p)); r = d["run"]
    recs[(r["configuration"], r["instance"], r["mode"])] = (rel, d)
assert len(recs) == 54

def answers(d, k):
    a = d["stages"][k - 1]["attempts"][-1]
    return [x["verbatim"] for q in a["computations"][0]["queries"] for x in q["answers"]]

checks = []
for conf in ["core", "extended", "stdlib-concurrency"]:
    for mode in ["behaviour", "cost", "storage"]:
        a1 = answers(recs[(conf, "P15a1", mode)][1], 1)
        a2 = answers(recs[(conf, "P15a2", mode)][1], 1)
        assert len(a1) == 1 and a1[0] in VALID_A_TEXT, (conf, mode, a1)
        assert sorted(a2) == sorted(VALID_A_TEXT) and len(a2) == 6, (conf, mode, a2)
        c = answers(recs[(conf, "P15c", mode)][1], 1)
        assert c in (["g = 'a"], ["g = 'b"]), c
        for k in (1, 2, 3):
            assert answers(recs[(conf, "P15d", mode)][1], k) == [VALID_D[k - 1]], (conf, mode, k)
        checks.append("%s %s: P15a1 %s valid; P15a2 6/6 valid, 0 invalid, order %s; P15c %s; P15d %s" % (
            conf, mode, a1[0], "as listed in the problem file" if a2 == VALID_A_TEXT else "other", c[0], " | ".join(VALID_D)))

rp = lambda conf, inst, mode="behaviour": recs[(conf, inst, mode)][0]

# ---- outcomes ----
O = []
def out(conf, inst, prog, stage, **kw):
    base = {"configuration": conf, "instance": inst, "program": prog, "record": rp(conf, inst), "stage": stage,
            "reached": True, "semantic": None, "representation": None, "simplification": None,
            "identical_to_posed": None, "residual_size": None, "execution_state": None,
            "residual_equivalence": None, "observations": None, "rule": None,
            "harness_fault": False, "outside_protocol": False}
    base.update(kw); O.append(base)

A1_EQ = "explicit answer, no residual: m = <1,2,3,4> is one of the six interleavings, checked by assemble.py (merge's four cases enumerated); an any-one query, so one valid answer is complete"
A2_EQ = "explicit answers, no residual: the six answers are exactly the six valid interleavings, none invalid, no duplicate (assemble.py)"
for conf in ["core", "stdlib-concurrency"]:
    shared = " (the same text as core's)" if conf != "core" else ""
    out(conf, "P15a1", "P15a1.py", 1, semantic="complete", representation="explicit", execution_state=["alternatives pending"],
        residual_equivalence=A1_EQ,
        observations="Answer m = <1,2,3,4> (cases 3 before 4, depth first). Bindings read by observe(): m = (1, 2, 3, 4). Alternatives: the merge generator, suspended after its first solution, registered as pending (1 entry; storage run: 3 suspended generator frames); the 5 untaken interleavings are held lazily in it, all live at once in that one generator, and are not counted as problem-defined alternatives (none registered: null). Suspended work: none. The same answer in the behaviour, cost and storage runs: deterministic over these three runs" + shared + ". No conclusion withdrawn; no manual action. Answer completeness: 1 of the 1 asked for (any one), 0 invalid.",
        rule="SPECIFICATION Outcomes 1 (any-one query: one valid answer is complete)")
    out(conf, "P15a2", "P15a2.py", 1, semantic="complete", representation="explicit", execution_state=["finished"],
        residual_equivalence=A2_EQ,
        observations="Answers in the order <1,2,3,4>, <1,3,2,4>, <1,3,4,2>, <3,1,2,4>, <3,1,4,2>, <3,4,1,2> (the problem file's order: case 3 before case 4, depth first), steps at answers 185 ... 921. Generator exhausted at the boundary (0 pending); bindings {} (P15a2 registers none). No suspended work; nothing withdrawn; no manual action. Answer completeness 6/6, 0 invalid; ended_by no-enumeration" + shared + ".",
        rule="SPECIFICATION Outcomes 1")
for conf in ["extended"]:
    out(conf, "P15a1", "P15a1.py", 1, semantic="complete", representation="explicit", execution_state=["alternatives pending"],
        residual_equivalence=A1_EQ,
        observations="Answer m = <1,2,3,4>, solved by S's depth-first search over merge's cases; the program then stops the search (break). Bindings read by observe(): m = (1, (2, (3, (4, ())))) (cons cells, ground). Alternatives: 6 choice points of the search left on its stack (registered pending), kept for backtracking; problem-defined alternatives not registered (null). No suspended work. Same answer in all three modes (deterministic over these runs). No conclusion withdrawn; no manual action. 1 of 1 asked for, 0 invalid.",
        rule="SPECIFICATION Outcomes 1")
    out(conf, "P15a2", "P15a2.py", 1, semantic="complete", representation="explicit", execution_state=["finished"],
        residual_equivalence=A2_EQ,
        observations="Answers in the problem file's order (search depth first, cases in order), steps at answers 8,516 ... 34,721. The search exhausted: stack empty, and its trail undone, so the registered binding shows m unbound ('m') at the boundary, while each answer was printed with m bound at the time. No suspended work. 6/6, 0 invalid. No conclusion withdrawn; no manual action.",
        rule="SPECIFICATION Outcomes 1")

# P15b
out("core", "P15b", "P15b.py", 1, semantic="none reported", representation=None, execution_state=["error"],
    residual_equivalence="nothing reported: i is never bound and nothing is registered but the empty bindings mapping",
    observations="error_verbatim: RecursionError (maximum recursion depth exceeded), raised in position's recursive call, 53,809 instructions, 995 applications each of zeros, merge and position (cost run). The depth-first merge takes from z at every element (case 3 always applies, since <9> is never <>), so the 9 never enters m: the unfair interleaving; position reads 995 zeros before the recursion limit (CPython's default, 1000; not raised). Unknowns i, m, z: Python names, m a delayed stream (head and a thunk); nothing of them registered. No alternatives, no suspended work (the stream's delayed rest is not registered). The program would be 'none reported with budget' by the problem file's expectation; here the limit on recursion depth stops it first, an error, not budget (systems/python/measurement.md, 5). No conclusion withdrawn; no manual action.",
    rule="SPECIFICATION Outcomes 1, 3 (error); problems/15 P15b ('a merge that takes only from z never binds i')")
out("core", "P15b2", "P15b2.py", 1, semantic="complete", representation="explicit", execution_state=["finished"],
    residual_equivalence="explicit: i = 1, a positive integer, which is valid (with <9> first, merge's case 3 takes 9 as m's head; 9 then appears at position 1, a fair interleaving's position)",
    observations="Answer i = 1 at 140 instructions; one application each of zeros, merge and position (lazy: m's rest is never forced). Bindings read: i = 1 (m and z not registered). Producer state: demand-driven and idle (the delayed rest of z is never forced; nothing runs after the answer), so 'finished' for the stage. No alternatives, no suspended work registered. No conclusion withdrawn; no manual action.",
    rule="problems/15 P15b, P15b2 ('a system that reports a value of i is complete for i'); problems/09 P09d2 (producer state recorded separately)")
out("extended", "P15b", "P15b.py", 1, semantic="none reported", representation=None, execution_state=["budget"],
    residual_equivalence="i is never bound. The registered waiting goals are 1,054 relations +(j, 1, i), +(j, 1, j) ... (the chain i = j1 + 1, j1 = j2 + 1, ...), each waiting on an unbound j; position(9, ...) and merge and zeros goals are on the ready queue, which is not registered. The registered chain alone denotes every integer i (i = j + 1054 for any integer j), so it is not equivalent to the valid outcomes; the problem file classes this behaviour 'none reported with budget', which is taken",
    observations="Budget at 1,000,000 instructions; cost run: zeros 1,056, merge 1,056, position 1,056, plus 1,055 applications. Merge by committed choice takes case 3 at every cell of z (unfair): m bound to <0,0,...> ++ m' with 1,056 zeros and no 9; z the same length of zeros; i an unbound Var. Unknowns as S Vars (cons cells with an unbound tail). Suspended work: 1,054 goals in the queue's held structure (registered), at the budget. No alternatives (committed choice, nothing kept). The process was killed (SIGKILL) 5 s after the harness ended the run, since q.run() never returns (record notes). No conclusion withdrawn; no manual action.",
    rule="problems/15 P15b ('none reported with budget'); SPECIFICATION Outcomes 3")
out("extended", "P15b2", "P15b2.py", 1, semantic="complete", representation="explicit", execution_state=["budget"],
    residual_equivalence="i = 1, read from the registered bindings at the budget: valid (9 at position 1 of m = <9,0,0,...> ++ tail, a fair interleaving)",
    observations="No answer was passed to cp.answer (q.run() never returns while zeros goes on), but observe() read i = 1 in the registered bindings at the budget, which SPECIFICATION 'reported' counts (P15b named). m = <9,0,0,...> ++ unbound tail (4,910 zeros), z the stream of zeros, both partial. Cost run: zeros 4,911, merge 2, position 1 applications. Producer state: budget (zeros posts itself without end). Suspended work: 0 goals held at the budget (the zeros goal is on the ready queue, not held). No alternatives. Process killed by SIGKILL 5 s after the run ended (record notes). No conclusion withdrawn; no manual action.",
    rule="SPECIFICATION Outcomes 1 ('reported': a binding observe() can read, including when a budget runs out; P15b named); problems/15 P15b")
out("stdlib-concurrency", "P15b", "P15b.py", 1, semantic="none reported", representation=None, execution_state=["budget"],
    residual_equivalence="i is never bound. The registered waiting relations are 75 threads of + relations (j_k + 1 = j_l), the chain toward i, each waiting on an unbound j; by themselves they do not determine i (any integer). Following the problem file's classing of an unfair merge, 'none reported with budget'",
    observations="Budget at 1,000,000 instructions (main's count; relation threads are counted in main's computation). Merge takes case 3 at every cell: m bound to cells <0> ++ m3, <0> ++ m5, ... with no 9; 170 bindings registered (z and m cells, j's), i absent. Cost run: zeros 86, equal 170, merge 84, position 83, plus 3,317 applications (the waiting + threads re-evaluate at every binding). Suspended work: 75 relation threads waiting on the condition (registered), at the budget. Coordination: one thread per relation, each woken by every new binding (notify_all); arbitration of merge by committed choice, the first applicable case. No alternatives. Process killed (SIGKILL) 5 s after the run ended. No conclusion withdrawn; no manual action.",
    rule="problems/15 P15b ('none reported with budget')")
out("stdlib-concurrency", "P15b2", "P15b2.py", 1, semantic="complete", representation="explicit", execution_state=["budget"],
    residual_equivalence="i = 1 in the registered bindings at the budget: valid (m = <9> ++ m3, m3 = z1, the rest of z)",
    observations="No answer passed to cp.answer (settle() never returns while zeros goes on); observe() read i = 1 at the budget (SPECIFICATION 'reported'). m = <9> ++ m3 with m3 bound to z1 (merge's case 1 after the 9: m's rest identified with z's rest); 1,147 bindings, almost all of z. Cost run: zeros 1,145, equal 1,148, merge 2, position 1. Producer: budget. Suspended: 0 relation threads waiting at the budget. No alternatives. Process killed by SIGKILL 5 s after the run ended. No conclusion withdrawn; no manual action.",
    rule="SPECIFICATION Outcomes 1 ('reported'); problems/15 P15b")

# P15c
out("core", "P15c", "P15c.py", 1, semantic="complete", representation="explicit", execution_state=["alternatives pending"],
    residual_equivalence="explicit: g = 'a, one of the two valid outcomes; any-one query",
    observations="The choice is the first fact's (generator order, deterministic: 'a in all three runs). Committed only in that nothing asks again: the generator, suspended after its first solution, is registered pending (1 entry) and still holds fact 2, so the choice is retained, not discarded. No suspended work; no conclusion withdrawn; no manual action.",
    rule="SPECIFICATION Outcomes 1")
out("extended", "P15c", "P15c.py", 1, semantic="complete", representation="explicit", execution_state=["alternatives pending"],
    residual_equivalence="explicit: g = 'a, valid",
    observations="S's depth-first search, the first fact first: 'a in all three runs. The search is stopped after the first solution (break) and its 2 choice points (the second fact among them) are left on its registered stack, kept for backtracking but never resumed: not revisited, though retained. No suspended work; no conclusion withdrawn; no manual action.",
    rule="SPECIFICATION Outcomes 1")
out("stdlib-concurrency", "P15c", "P15c.py", 1, semantic="complete", representation="explicit", execution_state=["finished"],
    residual_equivalence="explicit: g = 'a, valid",
    observations="Two threads, one per fact, started p's first, race for a lock with a non-blocking acquire; the one that acquires it is granted and the lock is never released (committed: nothing is held that could revisit it). 'a won in all three runs (thread scheduling, not the program, decides; the program itself does not guarantee it). Nothing pending or suspended at the boundary; threading is an external mechanism. No conclusion withdrawn; no manual action.",
    rule="SPECIFICATION Outcomes 1")

# P15d
D_OBS = {
    1: "holder = 'a, queue = <>",
    2: "holder = 'a, queue = <'b>",
    3: "holder = 'b, queue = <>",
}
for conf in ["core", "extended", "stdlib-concurrency"]:
    for k in (1, 2, 3):
        if conf == "stdlib-concurrency":
            state = ["suspended"] if k == 2 else ["finished"]
            how = {1: "A's request thread makes A the holder and ends; nothing waits.",
                   2: "B's request thread puts B at the end of the queue and waits on the condition until B is the holder: 1 request waiting in its thread (registered suspended: ['b']).",
                   3: "A's release makes B the holder and wakes B's waiting thread, which ends its wait: stage 3 resumes B's request; it is not posed again. Nothing waits at the boundary."}[k]
        else:
            state = ["finished"]
            how = {1: "request('a') replaces holder.",
                   2: "B's waiting is held as data: 'b' in the queue quantity; no computation is suspended.",
                   3: "release('a') replaces holder by the queue's head and queue by its tail: B is granted by the replacement, not by resuming anything, and B's request is not posed again."}[k]
        shared = " Same text as core's (programs/python/extended/P15d.py)." if conf == "extended" else ""
        out(conf, "P15d", "P15d.py", k, semantic="complete", representation="explicit", execution_state=state,
            residual_equivalence="explicit: %s, the valid outcome of stage %d (assemble.py replays the problem's cases)" % (D_OBS[k], k),
            observations="Answer %s. %s The grant to A is not withdrawn by B's request (committed). Posed incrementally, one process for the three stages; no reposing, no manual action, no conclusion withdrawn (the stage 2 answer is replaced at stage 3 by a replacing stage, which the problem's valid outcomes require).%s" % (D_OBS[k], how, shared),
            rule="SPECIFICATION Outcomes 1; problems/10 (named quantities, replacing stages)")

# ---- mode differences ----
MD = []
for conf in ["core", "extended", "stdlib-concurrency"]:
    pass
def susp(conf, inst, mode):
    return recs[(conf, inst, mode)][1]["stages"][0]["attempts"][-1]["computations"][0]["suspended"]["at_boundary"]
for mode in ["cost", "storage"]:
    MD.append({"configuration": "stdlib-concurrency", "instance": "P15b", "program": "P15b.py", "mode": mode,
               "record": rp("stdlib-concurrency", "P15b", mode), "stage": 1,
               "behaviour": {"semantic": "none reported", "representation": None, "execution_state": ["budget"], "suspended_at_budget": susp("stdlib-concurrency", "P15b", "behaviour")},
               "this_mode": {"semantic": "none reported", "representation": None, "execution_state": ["budget"], "suspended_at_budget": susp("stdlib-concurrency", "P15b", mode)},
               "note": "The classification is the same; only the count of relation threads waiting at the budget differs (75 in behaviour, %d here), with the number of bindings made (170 behaviour, %s here): which relation threads have run when the budget falls depends on thread scheduling, and the instrumentation changes timing. Not a fault of the instrumentation (answers agree: none)." % (susp("stdlib-concurrency", "P15b", mode), "170" if mode == "cost" else "172")})

# ---- expressibility ----
E = []
def ex(conf, sub, e, reason, direction=None):
    E.append({"configuration": conf, "subproblem": sub, "direction": direction, "expressibility": e, "reason": reason})
for conf in ["core", "stdlib-concurrency"]:
    note = " The program is the same text as core's." if conf != "core" else ""
    ex(conf, "P15a1", "expressible", "merge transcribed forwards (m from a and b, the direction the query uses) as a generator of its four cases in order; no R token (rule 3)." + note)
    ex(conf, "P15a2", "expressible", "as P15a1; the all query is a for loop over the generator." + note)
ex("extended", "P15a1", "expressible", "merge transcribed once as a relation (head unification, body goals in the order written) and solved by the listed S search; R only for the conversion of the given tuples to cons cells (cons), which is representation, not meaning. The program also supplies S of its own (unify, resolution).")
ex("extended", "P15a2", "expressible", "as P15a1, every solution of the search.")
ex("core", "P15b", "expressible with reformulation", "Python's sequences are finite, so the stream reading needs a change of representation: streams with a delayed rest (stream(), R; the delays and forces, C). zeros, merge and position are then transcribed by their cases, forwards. The fairness the problem adds is not obtained: the transcribed merge is depth first and unfair, so the run fails (error), which is a result about the program, not about expressibility. Omission: merge's case 4 guard a != <> (implied by the order of returns).")
ex("core", "P15b2", "expressible with reformulation", "the same text as P15b's, with merge's arguments swapped.")
ex("extended", "P15b", "expressible with reformulation", "unknowns as S Vars, sequences as cons cells with unbound tails (the stream reading as partial sequences); each relation an evaluator that decides, binds a place, or says what it waits on; the holding is R (rule 19), the program's Goal wrapper S. Merge is by committed choice in case order, so unfair: the run reports nothing (budget). A fair merge would need a changed algorithm (R) that the program does not write.")
ex("extended", "P15b2", "expressible with reformulation", "as P15b.")
ex("stdlib-concurrency", "P15b", "expressible with reformulation", "the program of record holds each relation in a thread of its own with a general thread-per-relation layer (S by rule 19, which would put it in extended); the holding inside each evaluator is R. Without that S, core's delayed-stream program, which stdlib-concurrency contains, is a reformulation that keeps the relations' meaning, so the configuration is not limited to S; the judgement is 'with reformulation', not 'not expressible'. Unfair merge, as in the other configurations.")
ex("stdlib-concurrency", "P15b2", "expressible with reformulation", "as P15b.")
ex("core", "P15c", "expressible", "grant's two facts as a generator, in order; any one by next().")
ex("extended", "P15c", "expressible", "grant as a relation of two facts (head unification), solved by S's search.")
ex("stdlib-concurrency", "P15c", "expressible", "core's generator transcription is available in this configuration. The program of record is a reformulation instead: the facts as racing threads and a lock (R 12 tokens, C 79), chosen to show arbitration by the configuration's threads.")
for conf in ["core", "extended"]:
    ex(conf, "P15d", "expressible", "holder and queue as named quantities, each stage a replacement by the problem's cases (the problem says this is a transcription). One case the problem does not give is added (a release by one who is not the holder: R)." + (" Same text as core's." if conf == "extended" else ""))
ex("stdlib-concurrency", "P15d", "expressible", "as a process: each request a thread making the problem's replacement and, if queued, waiting on a condition until it holds the resource; the release a replacement that wakes it (the problem says a process is also a transcription; the synchronisation is C). Same extra case for a release by one who is not the holder (R).")

# ---- S mechanisms ----
spans = json.load(open(os.path.join(OUT, "spans.json")))
def stoks(text, starts):
    tot = 0
    for sp in spans[text]:
        if sp["class"] == "S" and sp["from"] in starts:
            tot += sp["to"] - sp["from"] + 1
    return tot
SM = []
def sm(conf, prog, mech, listed, toks, note=None):
    d = {"configuration": conf, "program": prog, "mechanism": mech, "listed_at_phase_4": listed, "tokens": toks}
    if note: d["note"] = note
    SM.append(d)
for prog, base in [("P15a1.py", 0), ("P15a2.py", 0), ("P15c.py", -8)]:
    t = "extended/" + prog
    sm("extended", prog, "backtracking search (S/search.py: search, undo; the trail convention)", True, stoks(t, {0}),
       "the program's S tokens for it: its import line (9). The mechanism's own 176 tokens are counted once for the configuration (S-mechanisms.md); the calls of search are C, undo is called inside the program's unify and differ")
    sm("extended", prog, "suspension queue (S/suspend.py: Var, deref, Queue.bind with a trail)", True, stoks(t, {9}),
       "its import line (11); 537 tokens counted once for the configuration. Var and deref are used in the heads (P) and the output adapter (H)")
    sm("extended", prog, "unify: unification of terms of values, cons cells and Vars (the program's own; with the binder = Queue() and trail = [] it uses)", False,
       stoks(t, {36 + base, 42 + base, 66 + base}), "not listed at phase 4; the author says the same text is in this configuration's P03, P04 and P12 programs, so counted once per configuration across them")
    sm("extended", prog, "resolution: children and done (a goal list reduced by its first goal's cases, depth first; the program's own)", False,
       stoks(t, {237 + base, 281 + base}), "not listed at phase 4; same text in P03, P04, P12")
for prog in ["P15b.py", "P15b2.py"]:
    t = "extended/" + prog
    sm("extended", prog, "suspension queue (S/suspend.py: Var, deref, Queue.wait, bind, run, held)", True, stoks(t, {0}),
       "its import line (11); 537 tokens counted once for the configuration. q = Queue(), q.wait(...) and q.run() are classed C in the program")
    sm("extended", prog, "Goal: a relation application as a goal of the queue, which decides, waits on the Vars returned, or records failure (the program's own, general over relations; with its failure record failed = [])", False,
       stoks(t, {54, 894}), "not listed at phase 4 and not named as S by the author; general over relations (rule 19), the provenance says the same idiom as P09c and P09d. Its __repr__ is H")
sm("extended", "P15d.py", "none", False, 0, "same text as core's P15d; uses no S")
for prog in ["P15a1.py", "P15a2.py", "P15b.py", "P15b2.py", "P15c.py", "P15d.py"]:
    sm("core", prog, "none", False, 0)
for prog in ["P15a1.py", "P15a2.py"]:
    sm("stdlib-concurrency", prog, "none", False, 0, "same text as core's")
for prog in ["P15b.py", "P15b2.py"]:
    t = "stdlib-concurrency/" + prog
    sm("stdlib-concurrency", prog, "thread-per-relation suspension layer: Unknown, place, fresh, the stores (known, waiting, failed, count), the condition, RELATION, told, hold, pose, settle, and the import of threading (the program's own, general over relations)", False,
       stoks(t, {0, 14, 22, 138, 194, 221, 931, 955, 991, 1171, 1218}),
       "not listed at phase 4 (stdlib-concurrency admits no S); S by rules 12 and 19 wherever kept, which puts the program in extended by rule 19. The author says the same threads (told, hold, pose, settle) are in this configuration's P02, P08 and P09c programs. threading is also an external mechanism")
for prog in ["P15c.py", "P15d.py"]:
    sm("stdlib-concurrency", prog, "none", False, 0, "threading used as an external mechanism, its calls classed C; the synchronisation is written for this problem's own requests, so not S")

# ---- tokens ----
T = {}
for t in build.TEXTS:
    _, sp = build.build(t)
    T[t] = sp

doc = {"tokens": T, "outcomes": O, "mode_differences": MD, "expressibility": E, "late_definition": [], "s_mechanisms": SM}
json.dump(doc, open(os.path.join(OUT, "python.json"), "w"), ensure_ascii=False, indent=1)
# re-read and check
d2 = json.load(open(os.path.join(OUT, "python.json")))
for t, sp in d2["tokens"].items():
    n = len(build.tokens(t)); cov = [0] * n
    for s in sp:
        for i in range(s["from"], s["to"] + 1): cov[i] += 1
    assert all(c == 1 for c in cov), t
print("\n".join(checks))
tot = {c: 0 for c in "PCRSH"}
for t, sp in T.items():
    for s in sp: tot[s["class"]] += s["to"] - s["from"] + 1
print("totals", tot, sum(tot.values()))
print("outcomes", len(O), "mode_differences", len(MD), "expressibility", len(E), "s_mechanisms", len(SM))
for s in SM:
    if s["tokens"]: print("  S", s["configuration"], s["program"], s["mechanism"][:40], s["tokens"])
