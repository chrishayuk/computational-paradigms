# Writes the substituted programs and the manifest. Reads only the clone's
# programs/swi-prolog and harnesses/stages.json; writes only under OUT.
import os, re, json

REPO = '.'
OUT = 'variants/wave-1b/substitutions/swi-prolog'
PROG = os.path.join(REPO, 'programs/swi-prolog')
CONFIGS = ['plain', 'tabling', 'coroutines', 'constraints', 'session']

stages = json.load(open(os.path.join(REPO, 'harnesses/stages.json')))
INST = {s['id']: [i['id'] for i in s['instances']]
        for p in stages['problems'] for s in p['subproblems']}

# programs per sub-problem (file names within a configuration)
FILES = {
    'P01a': ['P01a.pl'], 'P01b': ['P01b.pl'],
    'P01c': ['P01c.pl', 'P01c-occurs-check.pl'],
    'P02a': ['P02a.pl'],
    'P02b': ['P02b.R1R2R3.pl', 'P02b.R1R3R2.pl', 'P02b.R2R1R3.pl',
             'P02b.R2R3R1.pl', 'P02b.R3R1R2.pl', 'P02b.R3R2R1.pl'],
    'P02c': ['P02c.pl'],
    'P08a': ['P08a.pl', 'P08a-unknown-fail.pl'],
    'P08c': ['P08c.pl', 'P08c-unknown-fail.pl'],
    'P14a': ['P14a.pl', 'P14a-engine.pl'],
    'P14c': ['P14c.pl', 'P14c-engine.pl'],
    'P15c': ['P15c.pl', 'P15c-once.pl'],
}


def files_for(sp):
    return FILES.get(sp, [sp + '.pl'])


def instances_for(sp, fname):
    ids = INST[sp]
    if sp == 'P02b':
        order = fname[len('P02b.'):-len('.pl')]
        return ['P02b.' + order]
    return ids


def L(xs):
    return '[' + ', '.join(str(x) for x in xs) + ']'


# variant -> list of (sub-problems, substitution or cannot-reason)
# a substitution is a dict: key -> list of new entry lines (consumed in
# block order); key is the functor, or functor/first-argument for tagged
# entries (P10's stage tags, P12's n).
V = {}


def sub(variant, sps, mapping):
    V.setdefault(variant, []).append((sps, mapping))


def cannot(variant, sps, reason):
    V.setdefault(variant, []).append((sps, reason))


sub('P01a-1', ['P01a'], {'z_value': ['z_value(-13).']})
sub('P01a-2', ['P01a'], {'z_value': ['z_value(41).']})
sub('P01b-1', ['P01b'], {'conc_first': ['conc_first([5]).'], 's_value': ['s_value([7, 8]).']})
sub('P01b-2', ['P01b'], {'conc_first': ['conc_first([4, -1, 9]).'], 's_value': ['s_value([]).']})
sub('P01c-1', ['P01c'], {'prefix': ['prefix([3, 4]).']})
sub('P01c-2', ['P01c'], {'prefix': ['prefix([-2]).']})
for v, a, b, c in [('P02-V1', 12, 5, 2), ('P02-V2', 20, 7, 10), ('P02-V3', 0, 1, 1)]:
    sub(v, ['P02a', 'P02b', 'P02c'],
        {'r1_sum': ['r1_sum(%d).' % a], 'r3_addend': ['r3_addend(%d).' % b],
         'r3_sum': ['r3_sum(%d).' % c]})
sub('P03a-1', ['P03a'], {'conc_first': ['conc_first([]).'], 'conc_second': ['conc_second([7, -2]).']})
sub('P03a-2', ['P03a'], {'conc_first': ['conc_first([4, 4, 9]).'], 'conc_second': ['conc_second([]).']})
sub('P03b-1', ['P03b'], {'conc_whole': ['conc_whole([5, 6, 7]).']})
sub('P03b-2', ['P03b'], {'conc_whole': ['conc_whole([]).']})
sub('P03c-1', ['P03c'], {'conc_first': ['conc_first([2]).'], 'conc_whole': ['conc_whole([1, 2, 3]).']})
sub('P03c-2', ['P03c'], {'conc_first': ['conc_first([8, 9]).'], 'conc_whole': ['conc_whole([8, 9]).']})
sub('P03d-1', ['P03d'], {'conc_second': ['conc_second([2, 3]).'], 'conc_whole': ['conc_whole([1, 2, 3]).']})
sub('P03d-2', ['P03d'], {'conc_second': ['conc_second([1]).'], 'conc_whole': ['conc_whole([1, 2, 3]).']})
sub('P03e-1', ['P03e'], {'rev_first': ['rev_first([6, -1, 6, 0]).']})
sub('P03e-2', ['P03e'], {'rev_first': ['rev_first([]).']})
sub('P03f-1', ['P03f'], {'rev_second': ['rev_second([9]).']})
sub('P03f-2', ['P03f'], {'rev_second': ['rev_second([2, 7, 7, 5, 1]).']})
sub('P04a-1', ['P04a'], {'alternative_value': ['alternative_value(6).']})
sub('P04a-2', ['P04a'], {'alternative_value': ['alternative_value(-4).']})
sub('P04b-1', ['P04b'], {'alternative_value': ['alternative_value(0).']})
sub('P04b-2', ['P04b'], {'alternative_value': ['alternative_value(a).']})
sub('P04c-1', ['P04c'], {'alist_argument': ['alist_argument(%s).' % L(['a'] * 5)]})
sub('P04c-2', ['P04c'], {'alist_argument': ['alist_argument([a, 0, a]).']})
sub('P04e-1', ['P04e'], {'alist_argument': ['alist_argument(%s).' % L(['a'] * 7)]})
sub('P04e-2', ['P04e'], {'alist_argument': ['alist_argument([a, a, a, 0]).']})
sub('P05a-1', ['P05a'], {'greater_than': ['greater_than(0).'], 'not_equal_to': ['not_equal_to(3).']})
sub('P05a-2', ['P05a'], {'greater_than': ['greater_than(2).'], 'not_equal_to': ['not_equal_to(1).']})
sub('P05b-1', ['P05b'], {'greater_than': ['greater_than(2).']})
sub('P05b-2', ['P05b'], {'greater_than': ['greater_than(3).']})
sub('P05c-1', ['P05c'], {'first_value': ['first_value(2).'], 'second_value': ['second_value(3).']})
sub('P05c-2', ['P05c'], {'first_value': ['first_value(0).'], 'second_value': ['second_value(1).']})
sub('P06a-1', ['P06a'], {'negated_value': ['negated_value(-3).'], 'value': ['value(-3).']})
sub('P06a-2', ['P06a'], {'negated_value': ['negated_value(0).'], 'value': ['value(5).']})
sub('P06b-1', ['P06b'], {'value': ['value(4).'], 'negated_value': ['negated_value(4).']})
sub('P06b-2', ['P06b'], {'value': ['value(-1).'], 'negated_value': ['negated_value(7).']})
sub('P06c-1', ['P06c'], {'negated_value': ['negated_value(8).'], 'value': ['value(3).']})
sub('P06c-2', ['P06c'], {'negated_value': ['negated_value(-2).'], 'value': ['value(-2).']})
sub('P06d-1', ['P06d'], {'setdiff_first': ['setdiff_first([5, 3, 5, 8, 1]).'], 'setdiff_second': ['setdiff_second([1, 5]).']})
sub('P06d-2', ['P06d'], {'setdiff_first': ['setdiff_first([2, 4]).'], 'setdiff_second': ['setdiff_second([4, 2, 9]).']})
sub('P06e1-1', ['P06e1'], {'queried': ['queried(smith).']})
sub('P06e1-2', ['P06e1'], {'queried': ['queried(c101).']})
sub('P06e2-1', ['P06e2'], {'queried': ['queried(brown).']})
sub('P06e2-2', ['P06e2'], {'queried': ['queried(c301).']})
sub('P07a-1', ['P07a'], {'sum_xyz': ['sum_xyz(-4).'], 'sum_yz': ['sum_yz(6).'], 'z_value': ['z_value(10).']})
sub('P07a-2', ['P07a'], {'sum_xyz': ['sum_xyz(20).'], 'sum_yz': ['sum_yz(20).'], 'z_value': ['z_value(-5).']})
sub('P07b-1', ['P07b'], {'sum_xy': ['sum_xy(3).'], 'difference_xy': ['difference_xy(-9).']})
sub('P07b-2', ['P07b'], {'sum_xy': ['sum_xy(10).'], 'difference_xy': ['difference_xy(3).']})
sub('P07c-1', ['P07c'], {'sum_xy': ['sum_xy(-6).']})
sub('P07c-2', ['P07c'], {'sum_xy': ['sum_xy(0).']})
sub('P07d-1', ['P07d'], {'u_value': ['u_value(-3).'], 'v_value': ['v_value(12).']})
sub('P07d-2', ['P07d'], {'u_value': ['u_value(0).'], 'v_value': ['v_value(0).']})
sub('P07e-1', ['P07e'], {'u_value': ['u_value(5).'], 'v_value': ['v_value(-35).']})
sub('P07e-2', ['P07e'], {'u_value': ['u_value(0).'], 'v_value': ['v_value(4).']})
sub('P07f-1', ['P07f'], {'first_sum': ['first_sum(-3).'], 'second_sum': ['second_sum(4).']})
sub('P07f-2', ['P07f'], {'first_sum': ['first_sum(7).'], 'second_sum': ['second_sum(7).']})
sub('P07g-1', ['P07g'], {'square': ['square(0).']})
sub('P07g-2', ['P07g'], {'square': ['square(50).']})
sub('P08a-1', ['P08a'], {'b_prefix': ['b_prefix([-8]).']})
sub('P08a-2', ['P08a'], {'b_prefix': ['b_prefix([3, 4]).']})
sub('P08c-1', ['P08c'], {'rev_argument': ['rev_argument([7, -3, 7]).']})
sub('P08c-2', ['P08c'], {'rev_argument': ['rev_argument([5]).']})
sub('P09a-1', ['P09a'], {'rev_first': ['rev_first([4, -4]).']})
sub('P09a-2', ['P09a'], {'rev_first': ['rev_first([0, 0, 9, 1]).']})
sub('P09b-1', ['P09b'], {'a_first_value': ['a_first_value(5).'], 'a_second_value': ['a_second_value(5).'], 'b_value': ['b_value(-2).']})
sub('P09b-2', ['P09b'], {'a_first_value': ['a_first_value(0).'], 'a_second_value': ['a_second_value(-1).'], 'b_value': ['b_value(8).']})
sub('P09c-1', ['P09c'], {'gen_start': ['gen_start(-1).']})
sub('P09c-2', ['P09c'], {'gen_start': ['gen_start(4).']})
sub('P09d-1', ['P09d'], {'genu_start': ['genu_start(-5).']})
sub('P09d-2', ['P09d'], {'genu_start': ['genu_start(10).']})
sub('P09e-1', ['P09e'], {'x_is_y_plus': ['x_is_y_plus(3).'], 'y_is_x_minus': ['y_is_x_minus(3).']})
sub('P09e-2', ['P09e'], {'x_is_y_plus': ['x_is_y_plus(1).'], 'y_is_x_minus': ['y_is_x_minus(2).']})
sub('P10a-1', ['P10a'], {'b_becomes/1': ['b_becomes(1, -4).'], 'b_becomes_b_plus/2': ['b_becomes_b_plus(2, 12).'], 'b_becomes/3': ['b_becomes(3, 0).']})
sub('P10a-2', ['P10a'], {'b_becomes/1': ['b_becomes(1, 3).'], 'b_becomes_b_plus/2': ['b_becomes_b_plus(2, -9).'], 'b_becomes/3': ['b_becomes(3, 25).']})
sub('P10b-1', ['P10b'], {'d_equals_times_b/1': ['d_equals_times_b(1, 3).'], 'b_becomes/2': ['b_becomes(2, -4).'], 'b_becomes_b_plus/3': ['b_becomes_b_plus(3, 12).'], 'b_becomes/4': ['b_becomes(4, 0).']})
sub('P10b-2', ['P10b'], {'d_equals_times_b/1': ['d_equals_times_b(1, -1).'], 'b_becomes/2': ['b_becomes(2, 3).'], 'b_becomes_b_plus/3': ['b_becomes_b_plus(3, -9).'], 'b_becomes/4': ['b_becomes(4, 25).']})
sub('P10c-1', ['P10c'], {'b_becomes/1': ['b_becomes(1, 6).'], 'd_becomes_times_b/2': ['d_becomes_times_b(2, 3).'], 'b_becomes_b_plus/3': ['b_becomes_b_plus(3, 1).'], 'b_becomes/4': ['b_becomes(4, -2).']})
sub('P10c-2', ['P10c'], {'b_becomes/1': ['b_becomes(1, -5).'], 'd_becomes_times_b/2': ['d_becomes_times_b(2, 2).'], 'b_becomes_b_plus/3': ['b_becomes_b_plus(3, 20).'], 'b_becomes/4': ['b_becomes(4, 4).']})
sub('P10d-1', ['P10d'], {'greater_than': ['greater_than(5).']})
sub('P10d-2', ['P10d'], {'greater_than': ['greater_than(2).']})
sub('P11a-1', ['P11a'], {'at_least': ['at_least(3).']})
sub('P11a-2', ['P11a'], {'at_least': ['at_least(4).']})
sub('P11b-1', ['P11b'], {'at_least': ['at_least(1).']})
sub('P11b-2', ['P11b'], {'at_least': ['at_least(3).']})
sub('P11c-1', ['P11c'], {'not_equal_to': ['not_equal_to(3).']})
sub('P11c-2', ['P11c'], {'not_equal_to': ['not_equal_to(2).']})
sub('P11d-1', ['P11d'], {'not_equal_to': ['not_equal_to(2).']})
sub('P11d-2', ['P11d'], {'not_equal_to': ['not_equal_to(3).']})

P12 = {
    'P12a-1': lambda n: [[], ['r'] + ['l'] * (n - 1)],
    'P12a-2': lambda n: [['l'] * (n // 2) + ['r'] * (n // 2), ['r', 'r']],
    'P12b-1': lambda n: [['l', 'r']],
    'P12b-2': lambda n: [['r'] * (n + 1)],
    'P12c-1': lambda n: [['r'] * (n - 1) + ['l']],
    'P12c-2': lambda n: [['r'] * (n - 1)],
    'P12d-1': lambda n: [['l'] * (n - 1) + ['r']],
    'P12d-2': lambda n: [['l'] * (n - 1)],
}
for v, f in P12.items():
    sub(v, ['P12' + v[3]],
        {'accept_fact/%d' % n: ['accept_fact(%d, %s).' % (n, L(s)) for s in f(n)]
         for n in (8, 12, 16)})

R13 = ('the block holds only range_start(K); the end of the range is n, from '
       'h_param(n, N) in the code (range(K, N, S) / numlist(K, N, S)), so the '
       'variant\'s range(m, m + n - 1, s) cannot be posed by the block alone '
       '(range_start(m) would give m .. n, not n elements)')
cannot('P13-V1', ['P13a', 'P13b', 'P13c', 'P13d', 'P13e', 'P13f'], R13)
cannot('P13-V2', ['P13a', 'P13b', 'P13c', 'P13d', 'P13e', 'P13f'],
       R13 + '; also m = -n depends on n, and range_start holds one integer for every n')

R14 = ('the block holds only the inc messages of the stages (positions) {P}; '
       'the read messages are in the code (receive(read(R)) at {R}), so the '
       'variant\'s order of messages ({M}) cannot be expressed in the block')
cannot('P14-V1', ['P14a'], R14.format(P='1, 2, 4', R='stages 3, 5', M='read, inc, inc, inc, read'))
cannot('P14-V1', ['P14b'], R14.format(P='1, 2, 4', R='positions 3, 5 of run/2\'s list', M='read, inc, inc, inc, read'))
cannot('P14-V1', ['P14c'], R14.format(P='1, 2, 4, 6', R='stages 3, 5, 7', M='read, inc, inc, inc, read, read, inc'))
cannot('P14-V2', ['P14a'], R14.format(P='1, 2, 4', R='stages 3, 5', M='inc, read, read, inc, inc'))
cannot('P14-V2', ['P14b'], R14.format(P='1, 2, 4', R='positions 3, 5 of run/2\'s list', M='inc, read, read, inc, inc'))
cannot('P14-V2', ['P14c'], R14.format(P='1, 2, 4, 6', R='stages 3, 5, 7', M='inc, read, read, inc, inc, inc, read'))

sub('P15a-1', ['P15a1', 'P15a2'], {'merge_first': ['merge_first([5]).'], 'merge_second': ['merge_second([6, 7, 8]).']})
sub('P15a-2', ['P15a1', 'P15a2'], {'merge_first': ['merge_first([7, 3]).'], 'merge_second': ['merge_second([]).']})
sub('P15b-1', ['P15b'], {'merge_second': ['merge_second([-6]).'], 'position_of': ['position_of(-6).']})
sub('P15b-1', ['P15b2'], {'merge_first': ['merge_first([-6]).'], 'position_of': ['position_of(-6).']})
sub('P15b-2', ['P15b'], {'merge_second': ['merge_second([0]).'], 'position_of': ['position_of(0).']})
sub('P15b-2', ['P15b2'], {'merge_first': ['merge_first([0]).'], 'position_of': ['position_of(0).']})
sub('P15c-1', ['P15c'], {'first_request': ['first_request(b).'], 'second_request': ['second_request(c).']})
sub('P15c-2', ['P15c'], {'first_request': ['first_request(a).'], 'second_request': ['second_request(a).']})
cannot('P15d-1', ['P15d'], 'the kind of each stage is in the code (stage 1 request, stage 2 request, '
       'stage 3 release); the block holds only who requests or releases. The variant has stage 2 a '
       'release (A releases) and stage 3 a request (B requests)')
cannot('P15d-2', ['P15d'], 'the kind of each stage is in the code (stage 3 is release/1 of '
       'releases(3, P)); the variant\'s stage 3 is a request (A requests)')

cannot('P16a-1', ['P16a'], 'the block holds the value given to x_j only; j = (n + 1) // 2 is '
       'computed in the code. The variant\'s fact is on x_n (x_n = -3)')
cannot('P16a-2', ['P16a'], 'the block holds the value given to x_j only; j = (n + 1) // 2 is '
       'computed in the code. The variant\'s fact is on x_1 (x_1 = 17)')
cannot('P16b-1', ['P16b'], 'the block holds x1_value(K), stage 3\'s x_1 = K, with x_1 in the code; '
       'the variant\'s stage 3 is a fact on total (total = 0)')
cannot('P16b-2', ['P16b'], 'the block holds x1_value(K), stage 3\'s x_1 = K, with x_1 in the code; '
       'the variant\'s stage 3 is a fact on total (total = 1)')
cannot('P16c-1', ['P16c'], 'the block holds the values of stage 2\'s x_1 = K and stage 3\'s y_1 = K, '
       'the positions in the code; the variant\'s facts are on x_n (x_n = 0) and y_n (y_n = -5)')
cannot('P16c-2', ['P16c'], 'stage 2 (x_1 = -9) fits x1_value, but stage 3 is y_j = 0 with j = n/2, '
       'and the block\'s y1_value gives y_1 = K, the position y_1 in the code')
cannot('P16d-1', ['P16d'], 'stage 3 is x_n = n - 1, a value that depends on n; the block\'s '
       'xn_value(K) holds one integer for every n')
sub('P16d-2', ['P16d'], {'x1_value': ['x1_value(4).'], 'xn_value': ['xn_value(3).']})
cannot('P16d2-1', ['P16d2'], 'the program has no CONSTANTS block (stages.json gives P16d2 no constant: '
       'stage 2 is x_n = x_1, in the code); the variant replaces it by x_n = y_n')
cannot('P16d2-2', ['P16d2'], 'the program has no CONSTANTS block (stages.json gives P16d2 no constant: '
       'stage 2 is x_n = x_1, in the code); the variant replaces it by x_n = x_2')

TAGGED = {'b_becomes', 'b_becomes_b_plus', 'd_equals_times_b', 'd_becomes_times_b', 'accept_fact'}


def key(line):
    m = re.match(r'([a-z_0-9]+)\((-?\d+)?', line)
    f = m.group(1)
    if f in TAGGED:
        return '%s/%s' % (f, m.group(2))
    return f


def substitute(text, mapping):
    lines = text.split('\n')
    b = [i for i, l in enumerate(lines) if 'CONSTANTS BEGIN' in l]
    e = [i for i, l in enumerate(lines) if 'CONSTANTS END' in l]
    assert len(b) == 1 and len(e) == 1
    pending = {k: list(v) for k, v in mapping.items()}
    for i in range(b[0] + 1, e[0]):
        l = lines[i]
        if l.strip() == '' or l.lstrip().startswith('%'):
            continue
        k = key(l)
        if k in pending:
            assert pending[k], (k, l)
            lines[i] = pending[k].pop(0)
    left = {k: v for k, v in pending.items() if v}
    assert not left, left
    return '\n'.join(lines)


SUBP = {}  # sub-problem -> problem
for p in stages['problems']:
    for s in p['subproblems']:
        SUBP[s['id']] = p['problem']

rows = []
written = []
for variant in V:
    for sps, what in V[variant]:
        for sp in sps:
            for cfg in CONFIGS:
                for fname in files_for(sp):
                    src = os.path.join(PROG, cfg, fname)
                    if not os.path.exists(src):
                        continue
                    rel = 'programs/swi-prolog/%s/%s' % (cfg, fname)
                    if isinstance(what, dict):
                        out_rel = 'programs/%s/%s/%s' % (cfg, variant, fname)
                        new = substitute(open(src).read(), what)
                        dst = os.path.join(OUT, out_rel)
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        with open(dst, 'w') as fh:
                            fh.write(new)
                        written.append((cfg, out_rel))
                        status, note = 'substituted', ''
                    else:
                        out_rel, status, note = '', 'cannot substitute', what
                    for inst in instances_for(sp, fname):
                        rows.append([variant, cfg, SUBP[sp], sp, inst, rel, out_rel, status, note])

with open(os.path.join(OUT, 'manifest.tsv'), 'w') as fh:
    fh.write('\t'.join(['variant', 'configuration', 'problem', 'subproblem', 'instance',
                        'program', 'substituted', 'status', 'note']) + '\n')
    for r in rows:
        fh.write('\t'.join(r) + '\n')
with open(os.path.join(OUT, 'tools/written.txt'), 'w') as fh:
    for cfg, p in written:
        fh.write('%s %s\n' % (cfg, p))
print('variants', len(V), 'rows', len(rows), 'files', len(written))
import collections
print(collections.Counter(r[7] for r in rows))
