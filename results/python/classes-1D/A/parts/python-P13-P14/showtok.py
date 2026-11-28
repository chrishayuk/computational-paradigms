import sys, csv
# print a token file grouped by line: line: idx:token ...
path = sys.argv[1]
rows = list(csv.reader(open(path, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))[1:]
cur = None; out = []
for i, line, tok in rows:
    if line != cur:
        if out: print(cur + ': ' + ' '.join(out))
        cur = line; out = []
    out.append(i + ':' + tok)
if out: print(cur + ': ' + ' '.join(out))
