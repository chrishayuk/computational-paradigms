import sys, os, collections
root='./programs/swi-prolog'
def block(p):
    L=open(p).read().split('\n')
    b=[i for i,l in enumerate(L) if 'CONSTANTS BEGIN' in l]
    e=[i for i,l in enumerate(L) if 'CONSTANTS END' in l]
    if not b: return None
    return '\n'.join(L[b[0]:e[0]+1])
groups=collections.OrderedDict()
files=sorted({f for c in os.listdir(root) if os.path.isdir(os.path.join(root,c)) for f in os.listdir(os.path.join(root,c))})
for f in files:
    by=collections.defaultdict(list)
    for c in ['plain','tabling','coroutines','constraints','session']:
        p=os.path.join(root,c,f)
        if os.path.exists(p): by[block(p)].append(c)
    print('=====',f)
    for blk,cs in by.items():
        print('--',','.join(cs)); print(blk)
