#!/usr/bin/env python3
"""Check that each held residual of a behaviour record is, relation for relation, the posed
relations with succ unfolded (b = a + 1 printed as a + 1 = b), for the flag identical_to_posed."""
import json, re, glob, os
REPO = "~/cp-roles/classifier-1D-A"
for f in sorted(glob.glob(REPO + "/results/absys/*/P16/raw/*.behaviour.*.json")):
    rec = json.load(open(f)); inst = rec["run"]["instance"]
    m = re.match(r"P16(a|b|c|d|d2)\.n(\d+)", inst); sub, n = m.group(1), int(m.group(2))
    xr = ["x%d + 1 = x%d" % (i, i + 1) for i in range(1, n + (1 if sub == "b" else 0))]
    yr = ["y%d + 1 = y%d" % (i, i + 1) for i in range(1, n)] if sub in ("c", "d", "d2") else []
    res = []
    for st in rec["stages"]:
        raw = st["attempts"][-1]["observe"]["raw"]
        held = []
        for l in raw.split("\n"):
            s = l.strip()
            if s.startswith("suspended"):
                held += [re.sub(r"\s+\(waits for .*\)$", "", p.strip()) for p in s[9:].strip().split(";  ")]
        k = st["stage"]
        if k == 1: exp = xr + yr
        elif sub == "b" and k == 2:
            mm = n // 4
            exp = xr + ["x1 + x%d = _A" % (mm + 1), "_A + x%d = _B" % (2 * mm + 1), "_B + x%d = _C" % (3 * mm + 1), "_C + x%d = total" % (n + 1)]
            held = [re.sub(r"_\d+", "_", h) for h in held]; exp = [re.sub(r"_[A-C]", "_", e) for e in exp]
        elif sub in ("c", "d") and k == 2: exp = yr
        elif sub == "d2" and k == 2: exp = xr + yr + ["x%d = x1" % n]
        else: exp = []
        res.append("%d:%s(%d)" % (k, "same-set" if sorted(held) == sorted(exp) else "DIFFERENT", len(held)) + ("" if held == exp else "/order-differs"))
    print(os.path.relpath(f, REPO).split("/")[2], inst, " ".join(res))
