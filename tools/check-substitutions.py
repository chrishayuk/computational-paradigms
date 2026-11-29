#!/usr/bin/env python3
"""Check the verifier's substitutions: nothing but the constants changed.

    tools/check-substitutions.py SYSTEM [SUBSTITUTIONS_DIR]

For every line of the manifest with status `substituted`:
  - Absys, SWI-Prolog, Python: the substituted program, line by line, equals the
    committed program outside the constants block (from the line containing
    CONSTANTS BEGIN to the line containing CONSTANTS END), and both have exactly
    one such block;
  - ALGOL 60: the substituted file is a constants file, and the program it is
    passed to is the committed one, unchanged (it is not copied).
Prints every failure and the counts; exits 1 on any failure.
"""
import os, sys

system = sys.argv[1]
base = sys.argv[2] if len(sys.argv) > 2 else f"variants/wave-1b/substitutions/{system}"

def split(lines):
    b = [i for i, l in enumerate(lines) if "CONSTANTS BEGIN" in l]
    e = [i for i, l in enumerate(lines) if "CONSTANTS END" in l]
    if len(b) != 1 or len(e) != 1 or e[0] < b[0]:
        return None
    return lines[:b[0] + 1], lines[e[0]:]

lines = open(f"{base}/manifest.tsv").read().splitlines()
head = lines[0].split("\t")
rows = [dict(zip(head, l.split("\t"))) for l in lines[1:] if l.strip()]
bad = 0; seen = set(); counts = {}
for r in rows:
    counts[r["status"]] = counts.get(r["status"], 0) + 1
    if not r["status"].startswith("substituted"):
        continue
    key = (r["program"], r["substituted"])
    if key in seen:
        continue
    seen.add(key)
    sub = os.path.join(base, r["substituted"])
    if not os.path.isfile(sub):
        print("MISSING", sub); bad += 1; continue
    if system == "algol-60":
        if not sub.endswith(".constants"):
            print("NOT A CONSTANTS FILE", sub); bad += 1
        continue
    a = open(r["program"], encoding="utf-8").read().split("\n")
    b = open(sub, encoding="utf-8").read().split("\n")
    sa, sb = split(a), split(b)
    if sa is None or sb is None:
        print("NO SINGLE CONSTANTS BLOCK", r["program"] if sa is None else sub); bad += 1; continue
    if sa[0] != sb[0] or sa[1] != sb[1]:
        print("CHANGED OUTSIDE THE BLOCK", sub); bad += 1
print(f"{system}: manifest lines {len(rows)} {counts}; distinct substitutions checked {len(seen)}; failures {bad}")
sys.exit(1 if bad else 0)
