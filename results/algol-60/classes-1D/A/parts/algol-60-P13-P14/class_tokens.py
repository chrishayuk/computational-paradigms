#!/usr/bin/env python3
"""Classifier A's token classes for algol-60 P13 and P14 (batch 1D).

Reads the frozen token files (results/algol-60/tokens/...), classes every
token by construct with the rules of METRICS.md, and writes spans as JSON
to stdout: {"<configuration>/<file>": [span, ...]}. Checks that every token
index is covered exactly once.

Usage: python3 -I class_tokens.py REPO_ROOT > tokens.json
"""
import csv, json, os, sys

ROOT = sys.argv[1]
TEXTS = ['report/P13a.alg', 'report/P13b.alg', 'report/P13c.alg', 'report/P13d.alg',
         'report/P13e.alg', 'report/P13f.alg', 'report/P14a.alg', 'report/P14b.alg',
         'x1/P13a.a60', 'x1/P13b.a60', 'x1/P13c.a60', 'x1/P13d.a60', 'x1/P13e.a60',
         'x1/P13f.a60', 'x1/P14a.a60', 'x1/P14b.a60']

# Variables holding only harness words (README 2.7 item 5), and the reads of
# harness words (item 1). n is read as a harness word (the instance line) but
# is declared P, since the program uses it (README 2.7, "Not H").
HARNESS_READ = {'n', 'cap', 'm', 'code', 'k'}
COUNTERS = {'range1', 'range2', 'sum1', 'sum2', 'rev1', 'rev2', 'conc1', 'conc2',
            'revacc1', 'racc1', 'racc2', 'built', 'added', 'moved', 'run1', 'run2', 'run3'}
ADAPTERS = {'num', 'printseq', 'printvec'}

R_H_READ = 'README 2.7 item 1 (reads a harness word), rule 13'
R_H_LOOP = 'README 2.7 item 2 (message loop and its dispatch), rule 13'
R_H_OUT = 'README 2.7 item 3 (output of tags and the text inside them; output adapter), rule 13'
R_H_CNT = 'README 2.7 item 4 (counter that only counts), rule 13'
R_H_DECL = 'README 2.7 item 5 (declaration of a variable holding only harness words)'

PROC_INFO = {
    'cons': ('cons: construction of the sequence <h> ++ t on the head/tail-index encoding',
             'rule 15 (operations on an encoding the systems file defines as P); systems file, Values'),
    'range': ('range: transcription of its two cases, computing s from m and n',
              'rule 3 (mode-faithful transcription, the direction the query uses); rule 2 (case dispatch on the head); rule 8'),
    'sum': ('sum: transcription of its two cases, computing k from s',
            'rule 3; rule 2 (case dispatch on the head); rule 8 (k = h + j evaluated in the direction the query uses)'),
    'conc': ('conc: transcription of its two cases (as in P03), computing c from a and b',
             'rule 3; rule 2; rule 15 (decomposition by hd/tl)'),
    'rev': ('rev: transcription of its two cases (as in P03), conjuncts in order',
            'rule 3; rule 2; rule 15'),
    'racc': ('racc: transcription of its two cases, computing b from a and c',
             'rule 3; rule 2; rule 15'),
    'revacc': ('revacc: transcription of its one case', 'rule 3'),
    'run': ('run: transcription of its three cases, as a Boolean procedure walking the message sequence',
            'rule 3; rule 2 (dispatch on the message at the head: <>, INC, READ); least relation: no case gives false (SPECIFICATION, Definitions)'),
    'receive': ('receive: the counter as a process, one message by the case of run for its head (problem 14 allows it as P)',
                'problems/14 (either is a transcription, P); rule 2 (dispatch on the head)'),
    'readseq': ('readseq: reading the stage constants (the message sequence) into the encoding',
                'README 2.7 "Not H" (reading the constants is the stage information, P); rule 15 (construction)'),
}


def load_tokens(path):
    rows = []
    with open(path, newline='') as f:
        r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        next(r)
        for row in r:
            idx, line, tok = int(row[0]), int(row[1]), row[2]
            rows.append((idx, line, tok.replace('̲', '')))
    return rows


def split_segments(toks):
    """Split a line's tokens at top-level ';' (kept at the end of the segment)."""
    segs, cur = [], []
    for t in toks:
        cur.append(t)
        if t[2] == ';':
            segs.append(cur)
            cur = []
    if cur:
        segs.append(cur)
    return segs


def is_read(seg):
    """Return the variable read, or None. Forms: ininteger ( 0 , X ) / X := read."""
    tx = [t[2] for t in seg if t[2] != ';']
    if len(tx) >= 6 and tx[0] == 'ininteger':
        return tx[4]
    if len(tx) == 3 and tx[1] == ':=' and tx[2] == 'read':
        return tx[0]
    return None


class Classer:
    def __init__(self, text, toks):
        self.text = text
        self.toks = toks
        self.cls = {}  # idx -> (class, construct, rule)
        self.prob = text.split('/')[1][:3]
        self.sub = text.split('/')[1][:4]
        self.native = self.sub in ('P13e', 'P13f')

    def put(self, toklist, c, construct, rule):
        for t in toklist:
            self.cls[t[0]] = (c, construct, rule)

    def decl(self, seg, ctx):
        """A declaration 'integer a, b, c ;': each identifier is its own construct (rule 20 for commas)."""
        tx = [t[2] for t in seg]
        i = 1
        if len(tx) > 1 and tx[1] in ('procedure', 'array'):
            return False
        groups = []  # (tokens, ident)
        cur = [seg[0]]
        j = 1
        while j < len(seg):
            t = seg[j]
            if t[2] == ',':
                groups.append(cur)
                cur = [t]
            elif t[2] == ';':
                cur.append(t)
            else:
                cur.append(t)
            j += 1
        groups.append(cur)
        for g in groups:
            ident = [t[2] for t in g if t[2] not in (',', ';', 'integer', 'Boolean', 'boolean')][0]
            if self.harness_var(ident):
                self.put(g, 'H', 'declaration of %s, which holds only harness words' % ident, R_H_DECL)
            elif ident in COUNTERS:
                self.put(g, 'H', 'declaration of the counter %s' % ident, R_H_CNT)
            else:
                self.put(g, 'P', 'declaration of %s (%s)' % (ident, ctx), 'rule 1 (the program needs it to compute the reported values); systems file, Values')
        return True

    def harness_var(self, ident):
        if ident in ('cap', 'm', 'code', 'k'):
            return True
        if ident == 'n' and self.prob == 'P14':
            # P14's programs read n from the instance line (it is 0) and never use it
            return True
        if ident == 'i':
            # i is the loop variable of the harness loops only, except in the native
            # programs, where it is also the native loops' subscript.
            return not self.native
        return False

    def assignment(self, seg, ctx_construct, ctx_rule):
        """Chain 'a := b := e': split by left part when counters and others mix."""
        body = [t for t in seg if t[2] != ';']
        semi = [t for t in seg if t[2] == ';']
        lefts = []
        j = 0
        while j + 1 < len(body) and body[j + 1][2] == ':=' and body[j][2] not in ('begin',):
            lefts.append((body[j], body[j + 1]))
            j += 2
        rhs = body[j:]
        if not lefts:
            return False
        names = [l[0][2] for l in lefts]
        if all(nm in COUNTERS for nm in names):
            # tokens after the counter increment that close an enclosing compound (end) are P
            tail_end = [t for t in rhs if t[2] == 'end']
            core = [t for t in rhs if t[2] != 'end']
            for l in lefts:
                self.put(l, 'H', 'counter %s' % l[0][2], R_H_CNT)
            self.put(core, 'H', 'counter %s' % names[0], R_H_CNT)
            self.put(semi, 'H', 'counter %s' % names[0], R_H_CNT)
            self.put(tail_end, 'P', ctx_construct, ctx_rule)
            return True
        if any(nm in COUNTERS for nm in names):
            for l in lefts:
                if l[0][2] in COUNTERS:
                    self.put(l, 'H', 'initialisation of the counter %s (left part of a multiple assignment)' % l[0][2], R_H_CNT)
                else:
                    self.put(l, 'P', 'initialisation of %s (left part of a multiple assignment)' % l[0][2], 'rule 1; rule 15 (the encoding\'s store, or the process state)')
            self.put(rhs + semi, 'P', 'the value 0 given to %s' % ', '.join(n for n in names if n not in COUNTERS), 'rule 1')
            return True
        self.put(body + semi, 'P', ctx_construct, ctx_rule)
        return True

    def run(self):
        lines = {}
        order = []
        for t in self.toks:
            if t[1] not in lines:
                lines[t[1]] = []
                order.append(t[1])
            lines[t[1]].append(t)
        region = None       # 'adapter' or 'output'
        adapter_name = None
        proc = None         # procedure whose body we are in
        after_receive = False
        loop_body_open = False
        seen_end_tag = False
        last_line = order[-1]
        for ln in order:
            lt = lines[ln]
            tx = [t[2] for t in lt]
            # --- regions of H
            if region is None and tx[0] == 'procedure' and tx[1] in ADAPTERS:
                region, adapter_name = 'adapter', tx[1]
            if region == 'adapter':
                self.put(lt, 'H', 'output adapter procedure %s' % adapter_name, R_H_OUT)
                if tx[:2] == ['end', adapter_name]:
                    region = None
                continue
            starts_output = False
            if region is None and not seen_end_tag:
                if any('[answer]' in x for x in tx) and proc is None:
                    starts_output = True
                if self.prob == 'P14' and proc is None and tx in (['if', 'ok', 'then'], ['if', '¬', 'failed', 'then']) and (after_receive or self.sub == 'P14b'):
                    starts_output = True
            if starts_output:
                region = 'output'
            if region == 'output':
                self.put(lt, 'H', 'the answer and the observe block: output of tags and of values the program holds', R_H_OUT)
                if any('[end]' in x for x in tx):
                    region = None
                    seen_end_tag = True
                continue
            # --- after the [end] tag: closing ends
            if seen_end_tag:
                if self.sub == 'P14a' and loop_body_open:
                    self.put(lt, 'H', 'end of the message loop\'s body', R_H_LOOP + '; rule 10')
                    loop_body_open = False
                else:
                    self.put(lt, 'P', 'end of the program\'s block' if ln == last_line else 'end of the inner block that holds the encoding\'s arrays', 'rule 10 (the block takes the class of what it holds: the program\'s definitions and query)')
                continue
            # --- procedure headings
            if tx[0] in ('integer', 'Boolean', 'boolean') and len(tx) > 2 and tx[1] == 'procedure':
                proc = tx[2]
            elif tx[0] == 'procedure':
                proc = tx[1]
            # --- the message loop (P14a)
            if tx[:2] == ['for', 'i'] and 'while' in tx and 'true' in tx:
                self.put(lt, 'H', 'the message loop: for ... while true do', R_H_LOOP)
                loop_body_open = 'pending'
                continue
            if loop_body_open == 'pending' and tx == ['begin']:
                self.put(lt, 'H', 'the message loop\'s body (begin)', R_H_LOOP + '; rule 10')
                loop_body_open = True
                continue
            if tx[:2] == ['receive', '(']:
                after_receive = True
            # --- statement segments
            if proc is not None:
                pc, pr = PROC_INFO[proc]
            for seg in split_segments(lt):
                st = [t[2] for t in seg]
                if False:
                    pass
                core = [x for x in st if x != ';']
                if proc is not None:
                    # counters inside the procedure, possibly after a leading begin
                    if core and core[0] == 'begin' and len(core) > 2 and core[1] in COUNTERS:
                        self.put([seg[0]], 'P', pc, pr + '; rule 10 (the compound that is the case\'s body)')
                        self.assignment(seg[1:], pc, pr)
                    elif core and core[0] in COUNTERS and len(core) > 1 and core[1] == ':=':
                        self.assignment(seg, pc, pr)
                    elif proc == 'readseq' and core[:1] == ['ininteger']:
                        self.put(seg, 'P', pc, pr)
                    else:
                        self.put(seg, 'P', pc, pr)
                    continue
                # main program
                if ln == order[0] and core == ['begin']:
                    self.put(seg, 'P', 'the program\'s block', 'rule 10 (the block takes the class of what it holds: the program\'s definitions and query)')
                    continue
                rv = is_read(seg)
                if rv is not None:
                    if rv in HARNESS_READ:
                        self.put(seg, 'H', 'read of the harness word %s' % rv, R_H_READ)
                    else:
                        what = {'lo': 'the stage constant k, the first place of range', 'len': 'the stage constant L, the length of the message sequence',
                                'msg': 'the stage constant: the message the counter receives'}[rv]
                        self.put(seg, 'P', 'read of ' + what, 'README 2.7 "Not H" (reading the constants is the stage information, P)')
                    continue
                if core[:2] == ['for', 'i'] and 'until' in core and core[core.index('until') + 1] == 'm':
                    self.put(seg, 'H', 'the loop that reads the instance line\'s codes', R_H_READ)
                    continue
                if core and core[0] in ('integer', 'Boolean', 'boolean') and (len(core) < 2 or core[1] not in ('procedure', 'array')):
                    ctx = 'the native algorithm\'s variables' if self.native else ('the process state' if self.sub == 'P14a' else 'the problem\'s values and the encoding\'s store')
                    self.decl(seg, ctx)
                    continue
                if core[:2] == ['integer', 'array']:
                    self.put(seg, 'P', ('declaration of the native vector(s) that hold the sequence (native, rule 18)' if self.native else 'declaration of the arrays that hold the sequences (the encoding)') if 'rv' not in core else 'declaration of the arrays of the encoding and of the unknowns r1, r2, ...',
                             'systems file, Values (encodings are P); rule 15; problems/13, Representation')
                    continue
                if core == ['begin']:
                    self.put(seg, 'P', 'the inner block that holds the encoding\'s arrays', 'rule 10')
                    continue
                if core and core[0] == 'begin' and len(core) == 1:
                    continue
                if core and core[0] == 'for':
                    self.put(seg, 'P', 'native loop header: for i := 1 step 1 until n do', 'rule 18 (a native algorithm is not reformulation; its tokens are P)')
                    continue
                if core and core[0] == 'begin' and self.native:
                    # loop body: begin s[i] := i ; built := built + 1 end
                    self.put([seg[0]], 'P', 'native loop body (compound)', 'rule 18; rule 10')
                    if not self.assignment(seg[1:], 'native loop body', 'rule 18 (a native algorithm is P)'):
                        self.put(seg[1:], 'P', 'native loop body', 'rule 18 (a native algorithm is P)')
                    continue
                if core and core[0] in COUNTERS:
                    self.assignment(seg, 'native loop body', 'rule 18')
                    continue
                # assignments of the main program
                if len(core) > 1 and core[1] == ':=':
                    tgt = core[0]
                    if tgt == 'size' and self.native:
                        c, r = 'store sizing: the bound of the native vector(s), from n', 'rule 18 (a native algorithm is P)'
                    elif tgt in ('size', 'len'):
                        c, r = ('store sizing: the bound of the arrays of the encoding, from k and n' if tgt == 'size' else 'the length L of s, from k and n, for the store sizing'), \
                               'rule 15 (construction of the encoding the systems file defines as P); problems/13, Representation'
                    elif tgt in ('s0', 'r0', 'total', 'ok') and ('range' in core or 'rev' in core or 'revacc' in core or 'sum' in core or 'run' in core):
                        c, r = 'the query: %s' % ' '.join(core[2:]), 'rule 1 (the query, P)'
                    elif tgt == 's0' and 'readseq' in core:
                        c, r = 'the stage information: the message sequence read into the encoding', 'README 2.7 "Not H"; rule 15'
                    elif tgt == 'failed':
                        c, r = 'initialisation of the process state: no message without a case yet', 'rule 1'
                    elif tgt == 'total':
                        c, r = 'native algorithm: total := 0', 'rule 18'
                    else:
                        c, r = 'assignment of %s' % tgt, 'rule 1'
                    self.assignment(seg, c, r)
                    continue
                if core[:2] == ['receive', '(']:
                    self.put(seg, 'P', 'the counter receives the stage\'s message: run on the message at the head', 'problems/14 (the counter as a process is P); rule 1')
                    continue
                self.put(seg, 'P', 'program block', 'rule 10')
            if proc is not None and (tx[:2] == ['end', proc] or (proc == 'run' and tx[:1] == ['else'] and 'false' in tx)):
                proc = None
        # rule 20: a ';' separator takes the class of the construct that follows it
        idxs = [t[0] for t in self.toks]
        text_of = {t[0]: t[2] for t in self.toks}
        for pos, i in enumerate(idxs):
            if text_of[i] == ';' and pos + 1 < len(idxs):
                j = idxs[pos + 1]
                if text_of[j] != 'end':
                    c, con, r = self.cls[j]
                    if self.cls[i][:2] == (c, con):
                        self.cls[i] = self.cls[j]
                    else:
                        self.cls[i] = (c, con, r + '; rule 20 (separator takes the class of the construct after it)')
        missing = [i for i in idxs if i not in self.cls]
        assert not missing, (self.text, missing[:10])
        return self.spans()

    def spans(self):
        out = []
        for t in self.toks:
            c, con, r = self.cls[t[0]]
            if out and out[-1]['class'] == c and out[-1]['construct'] == con and out[-1]['rule'] == r and out[-1]['to'] == t[0] - 1:
                out[-1]['to'] = t[0]
            else:
                out.append({'from': t[0], 'to': t[0], 'class': c, 'construct': con, 'rule': r})
        return out


def main():
    result = {}
    for text in TEXTS:
        p = os.path.join(ROOT, 'results/algol-60/tokens', text + '.tokens.tsv')
        toks = load_tokens(p)
        spans = Classer(text, toks).run()
        # coverage check
        covered = []
        for s in spans:
            covered.extend(range(s['from'], s['to'] + 1))
        assert covered == list(range(len(toks))), text
        result[text] = spans
    json.dump(result, sys.stdout, ensure_ascii=False, indent=1)


main()
