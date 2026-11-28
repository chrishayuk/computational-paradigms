import sys,csv
for p in sys.argv[1:]:
    print('=====',p)
    rows=list(csv.reader(open(p),delimiter='\t',quoting=csv.QUOTE_NONE))[1:]
    cur=None; buf=[]
    for i,l,t in rows:
        if l!=cur:
            if buf: print(cur+': '+' '.join(buf))
            cur=l; buf=[]
        buf.append('%s:%s'%(i,t))
    print(cur+': '+' '.join(buf))
