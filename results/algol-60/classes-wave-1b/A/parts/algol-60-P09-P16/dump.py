"""Compact dump of every variant run record for given variant prefixes (read-only)."""
import gzip
import json
import sys

ROOT = "./results/"
OUT = "results/algol-60/classes-wave-1b/A/parts/algol-60-P09-P16/"


def load(rel):
    p = ROOT + rel
    if p.endswith(".gz"):
        with gzip.open(p, "rt") as f:
            return json.load(f)
    with open(p) as f:
        return json.load(f)


def rows(prefixes):
    for line in open(OUT + "run.tsv"):
        c = line.rstrip("\n").split("\t")
        if any(c[2].startswith(p) for p in prefixes):
            yield c


def main():
    args = sys.argv[1:]
    lim = 600
    if args and args[0].startswith("--lim="):
        lim = int(args[0][6:])
        args = args[1:]
    for c in rows(args):
        d = load(c[10])
        print("=====", c[2], c[1], c[4], c[6], c[10].split("/")[-1], "faults:", d.get("harness_faults"))
        for st in d["stages"]:
            at = st["attempts"][-1]
            comps = []
            for cp in at["computations"]:
                qs = [(q["id"], q["ended_by"], [a if isinstance(a, str) else json.dumps(a) for a in q["answers"]][:6]) for q in cp["queries"]]
                comps.append((cp["id"], cp["execution_state"]["states"], qs,
                              (cp.get("suspended") or {}).get("at_boundary"),
                              (cp.get("alternatives") or {}).get("at_boundary")))
            print(" S%s natt=%d posed=%s exit=%s safety=%s" % (st["stage"], len(st["attempts"]), at["posed"]["how"], at["exit"]["status"], at["safety_limit"]["hit"]))
            for cc in comps:
                print("   comp", cc)
            print("   observe:", repr(at["observe"]["raw"])[:lim])
            print("   bindings:", json.dumps(at["observe"].get("bindings"))[:lim])
            print("   stdout:", repr(at["stdout"])[:lim])
            if at["stderr"]:
                print("   stderr:", repr(at["stderr"])[:300])
            if at.get("effects"):
                print("   effects:", json.dumps(at["effects"])[:lim])
        if d.get("effects"):
            print(" record effects:", json.dumps(d["effects"])[:lim])


main()
