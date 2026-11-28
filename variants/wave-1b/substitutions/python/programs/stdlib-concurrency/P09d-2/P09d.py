# CP-POSING: incremental
#
# PROVENANCE
#   author: implementation-python (an agent: Claude Opus 5.5, claude-opus-5-5), 2026-11-28
#   seen a precursor (absys E01-E09): no
#   primary program of stdlib-concurrency for P09d, written before any program was run
#   idioms:
#     - the stage loop, cp calls: harnesses/python/README.md, sections 3 and 8
#     - one thread per relation, waiting on a condition variable until the
#       information it needs has arrived; the goals of a case's body posed
#       as threads of their own: The Python Library Reference (3.13),
#       "threading -- Thread-based parallelism": "Thread Objects" (daemon
#       threads), "Condition Objects" (wait_for, notify_all, the with
#       statement on a condition; the default lock is an RLock); the same
#       threads (told, hold, pose, settle) as this configuration's P02 and
#       P08 programs
#     - <h> ++ t as a cell of a head and a tail, the tail possibly an
#       unknown: McCarthy, "Recursive functions of symbolic expressions and
#       their computation by machine, Part I", CACM 3(4), 1960; The Python
#       Language Reference, "Data model" ("Basic customization", __repr__)
#
# P09d. One computation: genu(<k>, s) and sum3(s, total), in that order.
# The same text as this configuration's P09c, with genu in place of gen.
# Each application of a relation is given a thread of its own, in the order
# posed: genu(<k>, s), then sum3(s, total). genu, by its one case, gives s
# its first cell, <n> ++ rest with rest a new unknown, and poses its body's
# goal genu(n + 1, rest) as a new thread, without end. sum3 waits until s
# is known as far as three elements, then gives total, while the producer
# goes on. The main thread waits until no relation thread is busy, which
# does not happen while genu goes on, and reports the conjunction's
# solution only once s is known to its end and total has a value.

import threading

# CONSTANTS BEGIN
# stage 1
GENU_FROM = 10
# CONSTANTS END

changed = threading.Condition()   # guards everything below; notified at every change


class Unknown:
    """An unknown, as a place of a relation: its name."""

    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return self.name


class Cell:
    """The sequence <head> ++ tail, its tail a sequence or an unknown."""

    def __init__(self, head, tail):
        self.head, self.tail = head, tail

    def __repr__(self):
        return "⟨%r⟩ ++ %r" % (self.head, self.tail)


NIL = ()
S, TOTAL = Unknown("s"), Unknown("total")

known = {}       # the bindings: unknown's name -> value
waiting = []     # relations whose threads wait for a value: (name, places)
failed = []      # relations found not to hold
count = {"busy": 0, "news": 0, "fresh": 0}   # relation threads not waiting; bindings made; new unknowns

cp.bindings(known)
cp.suspended("relations waiting in their threads", waiting)
cp.held("relations found not to hold", failed)


def place(p):
    """The value of a place: an unknown's value, None while it has none."""
    return known.get(p.name) if isinstance(p, Unknown) else p


def fresh():
    """A new unknown, for the rest of a sequence."""
    count["fresh"] += 1
    return Unknown("rest%d" % count["fresh"])


def equal(a, b):
    """The relation a = b, on places. Returns (bindings, goals): the
    unknown given a value, and no goal; False if it does not hold; None if
    it must wait."""
    va, vb = place(a), place(b)
    if va is not None and vb is not None:
        return ([], []) if va == vb else False
    if va is not None:
        return [(b, va)], []
    if vb is not None:
        return [(a, vb)], []
    return None


def genu(n, s):
    """The relation genu(n, s), by its one case, n known: its head's
    equation on s, and the goal of its body."""
    n = place(n)
    if n is None:
        return None
    rest = fresh()                          # 1. genu(n, <n> ++ rest) if genu(n + 1, rest)
    head = equal(s, Cell(n, rest))
    if head is False:
        return False
    return head[0], [("genu", (n + 1, rest))]


def sum3(s, total):
    """The relation sum3(s, total), by its one case: waits until s is known
    as far as its first three elements; fails if s ends before them."""
    firsts = []
    t = place(s)
    while len(firsts) < 3:
        if t is None:
            return None
        if not isinstance(t, Cell):
            return False
        firsts.append(t.head)
        t = place(t.tail)
    p, q, r = firsts                        # 1. sum3(<p, q, r> ++ m, total)
    return equal(total, p + q + r)          #    if p + q + r = total


cp.relations(genu=genu, sum3=sum3, equal=equal)

RELATION = {"genu": genu, "sum3": sum3, "=": equal}


def told():
    """With `changed` held, after a new binding: wake every waiting
    relation thread, counting it busy from now."""
    count["news"] += 1
    count["busy"] += len(waiting)
    waiting.clear()
    changed.notify_all()


def hold(rel):
    """The thread of one relation: decide it, waiting while it cannot."""
    name, places = rel
    with changed:
        while (outcome := RELATION[name](*places)) is None:
            waiting.append(rel)
            count["busy"] -= 1
            changed.notify_all()
            seen = count["news"]
            changed.wait_for(lambda: count["news"] != seen)
        if outcome is False:
            failed.append(rel)
        else:
            bindings, goals = outcome
            new = False
            for u, v in bindings:
                if u.name not in known:
                    known[u.name] = v
                    new = True
            for goal in goals:
                pose(goal)
            if new:
                told()
        count["busy"] -= 1
        changed.notify_all()


def pose(rel):
    """Give a relation that has arrived its own thread."""
    with changed:
        count["busy"] += 1
    threading.Thread(target=hold, args=(rel,), daemon=True).start()


def settle():
    """Wait until no relation thread is busy."""
    with changed:
        changed.wait_for(lambda: count["busy"] == 0)


def elements(p):
    """Output adapter: the elements of a sequence that is known to its end,
    or None if it is not."""
    items = []
    t = place(p)
    while isinstance(t, Cell):
        items.append(t.head)
        t = place(t.tail)
    return items if t == NIL else None


def report():
    if failed:
        print("no solution: these relations do not hold:", failed)
        return
    seq, total = elements(S), place(TOTAL)
    if seq is not None and total is not None:
        cp.answer("s = ⟨%s⟩, total = %s" % (",".join(str(e) for e in seq), total))


while (s := cp.stage()) is not None:
    if s.k == 1:
        pose(("genu", (s.constants["GENU_FROM"], S)))   # genu(<k>, s)
        pose(("sum3", (S, TOTAL)))                      # and sum3(s, total)
    settle()
    if not s.replay:
        report()
