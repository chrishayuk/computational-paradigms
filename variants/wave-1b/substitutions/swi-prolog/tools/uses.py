import os, re, collections
root = './programs/swi-prolog'


def split(p):
    L = open(p).read().split('\n')
    b = [i for i, l in enumerate(L) if 'CONSTANTS BEGIN' in l]
    e = [i for i, l in enumerate(L) if 'CONSTANTS END' in l]
    if not b:
        return [], L
    return L[b[0]:e[0] + 1], L[:b[0]] + L[e[0] + 1:]


files = sorted({f for c in os.listdir(root) if os.path.isdir(os.path.join(root, c))
                for f in os.listdir(os.path.join(root, c))})
for f in files:
    by = collections.defaultdict(list)
    for c in ['plain', 'tabling', 'coroutines', 'constraints', 'session']:
        p = os.path.join(root, c, f)
        if not os.path.exists(p):
            continue
        blk, rest = split(p)
        names = set()
        for l in blk:
            m = re.match(r'\s*([a-z_0-9]+)\(', l)
            if m:
                names.add(m.group(1))
        if not names:
            continue
        out = [l for l in rest if not l.lstrip().startswith('%')
               and any(re.search(r'\b' + n + r'\(', l) for n in names)]
        by['\n'.join(out)].append(c)
    if not by:
        continue
    print('=====', f)
    for k, cs in by.items():
        print('--', ','.join(cs))
        print(k)
