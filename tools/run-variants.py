#!/usr/bin/env python3
"""Run a system's programs on the hidden variants, from the verifier's substitutions.

    tools/run-variants.py SYSTEM [--configs A,B] [--problems P01,P02] [--skip-logged] [--log PATH]

Reads variants/wave-1b/substitutions/SYSTEM/manifest.tsv (written by the verifier,
committed before any variant is run) and, for every line with status
`substituted` (or `substituted (alternative reading: ...)`, into a folder `<variant>-alt`), runs the harness in behaviour mode with its variant setting:

  Absys       the substituted program; ABSYS_HARNESS_PURPOSE=variant, ABSYS_HARNESS_VARIANT
  SWI-Prolog  the substituted program; CP_PURPOSE=variant, CP_VARIANT
  Python      the substituted program; CP_PURPOSE=variant, CP_VARIANT
  ALGOL 60    the committed program, unchanged; ALGOL60_CONSTANTS = the substituted
              constants file; HARNESS_PURPOSE=variant, ALGOL60_VARIANT

Behaviour mode only: a variant run is classified on the semantic and effects axes
(PROTOCOL.md, "Writing a program", rule 6). Records go to
results/SYSTEM/<configuration>/<problem>/raw-variants/<variant>/, one folder per
variant, so P13's rule (larger n not run after a run stopped by a limit) applies
within one variant, by the driver's own rule (tools/run-batch.py). Lines marked
`cannot substitute` are logged, not run.
"""
import importlib.util, json, os, subprocess, sys, time

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("rb", os.path.join(here, "run-batch.py"))
rb = importlib.util.module_from_spec(spec); spec.loader.exec_module(rb)

ENV = {"absys": ("ABSYS_HARNESS_PURPOSE", "ABSYS_HARNESS_VARIANT"),
       "swi-prolog": ("CP_PURPOSE", "CP_VARIANT"), "python": ("CP_PURPOSE", "CP_VARIANT"),
       "algol-60": ("HARNESS_PURPOSE", "ALGOL60_VARIANT")}

def main():
    args = sys.argv[1:]
    def opt(name):
        if name in args:
            i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    configs = opt("--configs"); problems = opt("--problems"); logpath = opt("--log")
    skip = None
    if "--skip-logged" in args:
        args.remove("--skip-logged"); skip = set()
    system = args[0]
    base = f"variants/wave-1b/substitutions/{system}"
    logpath = logpath or f"results/{system}/logs/1b-variants.tsv"
    if skip is not None and os.path.exists(logpath):
        for l in open(logpath):
            f = l.rstrip("\n").split("\t")
            if len(f) >= 7 and f[6] == "exit 0":
                skip.add(tuple(f[1:5]))
    stages = {p["problem"]: p for p in json.load(open("harnesses/stages.json"))["problems"]}
    order = {i["id"]: (p["problem"], k, j) for p in stages.values() for k, sp in enumerate(p["subproblems"])
             for j, i in enumerate(sp["instances"])}
    lines = open(f"{base}/manifest.tsv").read().splitlines()
    head = lines[0].split("\t")
    rows = [dict(zip(head, l.split("\t"))) for l in lines[1:] if l.strip()]
    rows.sort(key=lambda r: (r["configuration"], r["variant"], r["program"], order.get(r["instance"], (r["problem"], 99, 99))))
    os.makedirs(os.path.dirname(logpath), exist_ok=True)
    log = open(logpath, "a")
    pvar, vvar = ENV[system]
    for r in rows:
        cfg, var, prob, inst_id, prog = r["configuration"], r["variant"], r["problem"], r["instance"], r["program"]
        if configs and cfg not in configs.split(","):
            continue
        if problems and prob not in problems.split(","):
            continue
        key = (cfg, var, inst_id, prog)
        if skip is not None and key in skip:
            continue
        stamp = time.strftime('%FT%TZ', time.gmtime())
        if not r["status"].startswith("substituted"):
            log.write(f"{stamp}\t{cfg}\t{var}\t{inst_id}\t{prog}\tbehaviour\tcannot substitute: {r.get('note', '')}\n"); log.flush()
            continue
        sub = f"{base}/{r['substituted']}"
        alt = r["status"] != "substituted"            # an alternative reading, kept beside the verifier's own
        out = f"results/{system}/{cfg}/{prob}/raw-variants/{var}{'-alt' if alt else ''}/"
        os.makedirs(out, exist_ok=True)
        env = dict(os.environ, **{pvar: "variant", vvar: var})
        run_prog = prog if system == "algol-60" else sub
        if system == "algol-60":
            env["ALGOL60_CONSTANTS"] = sub
        p = stages[prob]
        if (p.get("limits") or {}).get("stop_larger_n_after_limit"):
            sp = [s for s in p["subproblems"] if any(i["id"] == inst_id for i in s["instances"])][0]
            inst = [i for i in sp["instances"] if i["id"] == inst_id][0]
            prev = rb.smaller_n_stopped(out, sp, inst, run_prog, "behaviour")
            if prev:
                log.write(f"{stamp}\t{cfg}\t{var}\t{inst_id}\t{prog}\tbehaviour\tnot run: {prev} was stopped by a limit (P13, Budget)\n"); log.flush()
                continue
        t = time.time()
        res = subprocess.run([f"harnesses/{system}/run", cfg, prob, inst_id, "behaviour", run_prog, out],
                             capture_output=True, text=True, env=env)
        line = f"{time.strftime('%FT%TZ', time.gmtime())}\t{cfg}\t{var}\t{inst_id}\t{prog}\tbehaviour\texit {res.returncode}\t{time.time()-t:.1f}s"
        print(line, flush=True); log.write(line + "\n"); log.flush()
        if res.returncode != 0:
            log.write("\t" + (res.stderr or res.stdout).strip().replace("\n", "\n\t")[:2000] + "\n")

if __name__ == "__main__":
    main()
