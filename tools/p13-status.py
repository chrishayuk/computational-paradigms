#!/usr/bin/env python3
"""The status of every P13 run, by P13's rule (larger n not run after a run stopped by a limit).

    tools/p13-status.py [CHECKOUT] [OUT]      (defaults: . and results/P13-STATUS.tsv)

For every (system, configuration, sub-problem, program, mode) with a P13 record, and
each instance of the sub-problem, the status is one of:
  primary result             a validated record, run as the protocol says;
  executed outside protocol  a validated record of an n the rule says is not run
                             (a smaller n of the same program and mode was stopped by
                             a limit); kept with its provenance, excluded from the
                             primary scaling analysis;
  harness fault              only a *.INVALID.json record;
  not run (rule)             no record, and the rule says it is not run;
  MISSING                    no record, and the rule says it is run (none expected).
The rule is the driver's own (tools/run-batch.py, smaller_n_stopped), qualified by
tools/qualify-stop-rule.py.
"""
import collections, glob, gzip, importlib.util, json, os, sys
co = sys.argv[1] if len(sys.argv) > 1 else "."; outp = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else None; os.chdir(co); outp = outp or "results/P13-STATUS.tsv"
spec=importlib.util.spec_from_file_location("rb","tools/run-batch.py"); rb=importlib.util.module_from_spec(spec); spec.loader.exec_module(rb)
p13=[x for x in json.load(open("harnesses/stages.json"))["problems"] if x["problem"]=="P13"][0]
sps={sp["id"]:sp for sp in p13["subproblems"]}
recs=collections.defaultdict(list); keys=set()
for f in glob.glob("results/*/*/P13/raw/*.json")+glob.glob("results/*/*/P13/raw/*.json.gz"):
    r=json.load(gzip.open(f) if f.endswith(".gz") else open(f))
    run=r["run"]; k=(run["system"],run["configuration"],run["subproblem"],run["program"]["path"],run["mode"])
    keys.add(k); recs[k+(run["instance"],)].append(f)
status=collections.Counter(); out_rows=[]; problems=[]
for (s,cfg,sp,prog,mode) in sorted(keys):
    out=f"results/{s}/{cfg}/P13/raw/"
    for inst in sps[sp]["instances"]:
        fs=recs.get((s,cfg,sp,prog,mode,inst["id"]),[])
        valid=[f for f in fs if ".INVALID." not in f]; inv=[f for f in fs if ".INVALID." in f]
        stop=rb.smaller_n_stopped(out,sps[sp],inst,prog,mode)
        if len(valid)>1: problems.append(("DUPLICATE",s,cfg,inst["id"],prog,mode,valid))
        if valid: st="executed outside protocol" if stop else "primary result"
        elif inv: st="harness fault"+(" (outside protocol)" if stop else "")
        else: st="not run (rule)" if stop else "MISSING"
        if st=="MISSING": problems.append((st,s,cfg,inst["id"],prog,mode))
        status[(s,cfg,st)]+=1
        out_rows.append("\t".join([s,cfg,inst["id"],prog,mode,st,(stop or ""),";".join(os.path.basename(f) for f in fs)]))
open(outp,"w").write("system\tconfiguration\tinstance\tprogram\tmode\tstatus\tstopped smaller n\trecords\n"+"\n".join(out_rows)+"\n")
tot=collections.Counter()
for (s,cfg,st),n in sorted(status.items()): print(s,cfg,st,n); tot[st]+=n
print(dict(tot)); print("problems:",len(problems)); [print(" ",x) for x in problems[:20]]
