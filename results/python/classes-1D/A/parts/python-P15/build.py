# Build the token spans from the span-start lists in spans/*.py, check that every
# token of every text is covered exactly once, and print totals by class.
# Each spans file defines SPANS = [(start_index, class, construct, rule), ...];
# a span runs from its start to the token before the next start (the last to the end).
import csv, json, os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
TOK = "~/cp-roles/classifier-1D-A/results/python/tokens/"
TEXTS = [
    "core/P15a1.py", "core/P15a2.py", "core/P15b.py", "core/P15b2.py", "core/P15c.py", "core/P15d.py",
    "extended/P15a1.py", "extended/P15a2.py", "extended/P15b.py", "extended/P15b2.py", "extended/P15c.py",
    "stdlib-concurrency/P15b.py", "stdlib-concurrency/P15b2.py", "stdlib-concurrency/P15c.py", "stdlib-concurrency/P15d.py",
]
def tokens(t):
    rows = list(csv.reader(open(TOK + t + ".tokens.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))[1:]
    assert [int(r[0]) for r in rows] == list(range(len(rows))), t
    return rows
def build(t):
    toks = tokens(t)
    spec = runpy.run_path(os.path.join(HERE, "spans", t.replace("/", "__")))["SPANS"]
    starts = [s[0] for s in spec]
    assert starts[0] == 0 and starts == sorted(starts) and len(set(starts)) == len(starts), (t, starts)
    out = []
    for n, (s, c, con, rule) in enumerate(spec):
        e = (spec[n + 1][0] - 1) if n + 1 < len(spec) else len(toks) - 1
        assert s <= e < len(toks), (t, s, e)
        assert c in "PCRSH", (t, s, c)
        out.append({"from": s, "to": e, "class": c, "construct": con, "rule": rule})
    covered = [0] * len(toks)
    for sp in out:
        for i in range(sp["from"], sp["to"] + 1): covered[i] += 1
    assert all(x == 1 for x in covered), t
    return toks, out
if __name__ == "__main__":
    show = sys.argv[1:]
    allspans = {}
    for t in TEXTS:
        if not os.path.exists(os.path.join(HERE, "spans", t.replace("/", "__"))):
            print("missing", t); continue
        toks, out = build(t)
        allspans[t] = out
        tot = {c: 0 for c in "PCRSH"}
        for sp in out: tot[sp["class"]] += sp["to"] - sp["from"] + 1
        print("%-32s %5d tokens  %s" % (t, len(toks), "  ".join("%s %d" % kv for kv in tot.items())))
        if t in show:
            for sp in out:
                print("   %4d-%4d %s %-50s | %s" % (sp["from"], sp["to"], sp["class"], sp["construct"][:50], " ".join(r[2] for r in toks[sp["from"]:sp["to"] + 1])[:150]))
    json.dump(allspans, open(os.path.join(HERE, "spans.json"), "w"), ensure_ascii=False, indent=0)
