# Read-only: summarise the derivations printed in a stage's observe.raw:
# for each status, the bindings of chosen unknowns (first line of each).
import json, gzip, sys, re, collections
rec = sys.argv[1]
names = sys.argv[2].split(",")
op = gzip.open if rec.endswith(".gz") else open
d = json.load(op(rec, "rt"))
for st in d["stages"]:
    a = st["attempts"][-1]
    raw = (a.get("observe") or {}).get("raw") or ""
    head = raw.split("\n", 1)[0]
    blocks = re.split(r"\n  derivation #", "\n" + raw.split("\n#", 1)[0])
    out = collections.defaultdict(list)
    extra = collections.Counter()
    for b in blocks[1:]:
        m = re.match(r"(\d+) \(([^)]*)\)", b)
        status = m.group(2)
        vals = []
        for n in names:
            mm = re.search(r"\n    " + re.escape(n) + r"( = [^\n]*|  uninstantiated)", b)
            vals.append(n + (mm.group(1)[:60] if mm else " ?absent"))
        out[status].append(" ".join(vals))
        for kw in ("suspended", "to do", "outputs"):
            if "\n    " + kw in b:
                extra[(status, kw)] += 1
    print("== stage", st["stage"], "|", head)
    for s, vs in out.items():
        c = collections.Counter(vs)
        print("  ", s, len(vs), "distinct", len(c))
        for v, k in list(c.items())[:int(sys.argv[3]) if len(sys.argv) > 3 else 12]:
            print("     ", k, "x", v)
    print("   with:", dict(extra))
