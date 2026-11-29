"""Print the effects log of each P11 variant run (read-only)."""
import json
R="./results/"
for line in open("results/algol-60/classes-wave-1b/A/parts/algol-60-P09-P16/run.tsv"):
    c=line.rstrip("\n").split("\t")
    if not c[2].startswith("P11"): continue
    d=json.load(open(R+c[10]))
    e=d.get("effects") or {}
    print(c[2],c[1],"before",e.get("entries_before_run"),[(x["entry"],x["stage"],x["attempt"],x["during_replay_of"]) for x in e.get("log_after_run",[])])
