"""One line per stage of every variant run record, X1 number padding normalised (read-only)."""
import gzip
import json
import re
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


def norm(s):
    s = re.sub(r"([+-])\s+(\d)", lambda m: ("-" if m.group(1) == "-" else "") + m.group(2), s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" +(\]|\)|,|\[/)", r"\1", s)
    return s.strip()


def rows(prefixes):
    for line in open(OUT + "run.tsv"):
        c = line.rstrip("\n").split("\t")
        if any(c[2].startswith(p) for p in prefixes):
            yield c


def stage_lines(d, obs):
    out = []
    for st in d["stages"]:
        at = st["attempts"][-1]
        parts = []
        for cp in at["computations"]:
            ans = []
            for q in cp["queries"]:
                for a in q["answers"]:
                    ans.append(norm(a["verbatim"] if isinstance(a, dict) else str(a)))
            parts.append("%s:%s:%s" % (cp["id"], ",".join(cp["execution_state"]["states"]) or "-", " | ".join(ans) if ans else "NOANS"))
        o = norm(at["observe"]["raw"]).replace("\n", " / ") if obs else ""
        err = ""
        if at["stderr"] and "exhausted" not in at["stderr"] and "No input" not in at["stderr"]:
            err = " ERR=" + norm(at["stderr"].strip().splitlines()[-1])[:120]
        out.append("S%s[%s%s%s] %s%s%s" % (st["stage"], at["posed"]["how"][0], len(st["attempts"]),
                                          "T" if at["safety_limit"]["hit"] else "",
                                          " ;; ".join(parts), err, (" OBS{" + o + "}") if obs else ""))
    return out


def main():
    args = sys.argv[1:]
    obs = "--obs" in args
    lim = 100000
    for a in args:
        if a.startswith("--lim="):
            lim = int(a[6:])
    args = [a for a in args if not a.startswith("--")]
    for c in rows(args):
        d = load(c[10])
        print("##", c[2], c[1], c[4], ("ALT" if "alternative" in c[6] else ""), c[9], "faults=%s" % (d.get("harness_faults") or ""))
        for l in stage_lines(d, obs):
            print("  ", l[:lim])


main()
