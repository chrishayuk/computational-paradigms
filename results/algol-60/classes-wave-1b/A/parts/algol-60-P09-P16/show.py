"""Print the stage details of one or more variant run records (read-only)."""
import gzip
import json
import sys

ROOT = "./results/"


def load(rel):
    p = ROOT + rel
    if p.endswith(".gz"):
        with gzip.open(p, "rt") as f:
            return json.load(f)
    with open(p) as f:
        return json.load(f)


def main():
    full = "--full" in sys.argv
    for rel in [a for a in sys.argv[1:] if not a.startswith("--")]:
        d = load(rel)
        print("=====", rel)
        if full:
            print(json.dumps(d["run"]["confounds"], indent=1))
            print("harness_faults", d.get("harness_faults"), "effects", d.get("effects"))
        for st in d["stages"]:
            for at in st["attempts"]:
                print("-- stage", st["stage"], "attempt", at["attempt"], "posed", json.dumps(at["posed"])[:300])
                if full:
                    print("computations", json.dumps(at["computations"], indent=1)[:3000])
                print("observe.raw:", repr(at["observe"]["raw"])[:3000])
                if full:
                    print("observe:", json.dumps({k: v for k, v in at["observe"].items() if k != "raw"})[:2000])
                print("stdout:", repr(at["stdout"])[:2000])
                print("stderr:", repr(at["stderr"])[:500])
                print("exit:", at["exit"], "safety", at["safety_limit"]["hit"])
                if at.get("effects"):
                    print("effects:", json.dumps(at["effects"])[:1500])


main()
