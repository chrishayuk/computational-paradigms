import sys,csv
for p in sys.argv[1:]:
    rows=list(csv.DictReader(open(p),delimiter='\t'))
    print("==",p.split('tokens/')[1],len(rows))
    cur=None;buf=[]
    for r in rows:
        if r['line']!=cur:
            if buf: print(cur, ' '.join(buf))
            cur=r['line'];buf=[]
        buf.append(f"{r['index']}:{r['token']}")
    print(cur,' '.join(buf))
