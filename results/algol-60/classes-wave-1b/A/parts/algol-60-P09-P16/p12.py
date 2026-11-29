"""Compare each P12 variant run's answers with the variant's valid solutions (read-only)."""
import json, re, gzip
R="./results/"
def sols(v,n):
    h=n//2; L=lambda k:"l"*k; Rr=lambda k:"r"*k
    return {"P12a-1":["", "r"+L(n-1)], "P12a-2":[L(h)+Rr(h),"rr"], "P12b-1":["lr"], "P12b-2":[],
            "P12c-1":[Rr(n-1)+"l"], "P12c-2":[Rr(n-1)], "P12d-1":[L(n-1)+"r"], "P12d-2":[L(n-1)]}[v]
def dfs_order(n):
    out=[]
    def rec(k,pre):
        out.append(pre)
        if k>0:
            rec(k-1,pre+"l"); rec(k-1,pre+"r")
    rec(n,""); return out
orders={n:{s:i+1 for i,s in enumerate(dfs_order(n))} for n in (8,12,16)}
for line in open("run.tsv"):
    c=line.rstrip("\n").split("\t")
    if not c[2].startswith("P12"): continue
    p=R+c[10]; d=json.load(gzip.open(p,"rt")) if p.endswith(".gz") else json.load(open(p))
    at=d["stages"][0]["attempts"][-1]; cp=at["computations"][0]
    n=int(re.search(r"\.n(\d+)\.",c[4]).group(1)); mode=c[4].split(".")[-1]
    ans=[]
    for q in cp["queries"]:
        for a in q["answers"]:
            t=a["verbatim"]; m=re.match(r"\s*s = \((.*)\)\s*$",t)
            ans.append("".join(x.strip() for x in m.group(1).split(",") if x.strip()) if m else "??"+t)
    v=sols(c[2],n); vs=sorted(v,key=lambda s:orders[n][s])
    cand=re.search(r"\[candidates\s*\+?\s*(\d+)",at["observe"]["raw"])
    st=cp["execution_state"]["states"]
    ok = (ans==vs) if mode=="all" else ((len(ans)==1 and ans[0] in v) if v else ans==[])
    sub = set(ans)<=set(v)
    err=at["stderr"].strip().splitlines()[-1] if at["stderr"].strip() else ""
    print(c[2],c[1],c[4],",".join(st),"natt=%d"%len(d["stages"][0]["attempts"]),"T" if at["safety_limit"]["hit"] else "-",
          "ans=%s"%ans if len(ans)<5 else "ans=%d"%len(ans),"valid=%s"%vs,"cand=%s"%(cand.group(1) if cand else None),
          "MATCH" if ok else ("SUBSET" if sub else "BAD"), "obs=%d"%len(at["observe"]["raw"]), err[:80])
