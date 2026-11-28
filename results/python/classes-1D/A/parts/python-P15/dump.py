# Print a token file grouped by source line: "line | first-last | tokens"
import sys, csv
path = sys.argv[1]
rows = list(csv.reader(open(path, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))[1:]
cur = None; buf = []
def flush():
    if buf:
        print("%4s | %4d-%4d | %s" % (cur, buf[0][0], buf[-1][0], " ".join(t for _, t in buf)))
for r in rows:
    i, line, tok = int(r[0]), r[1], r[2]
    if line != cur:
        flush(); cur = line; buf = []
    buf.append((i, tok))
flush()
