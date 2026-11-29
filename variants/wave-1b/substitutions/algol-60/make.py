#!/usr/bin/env python3
"""Write the wave-1b variant constants files for the ALGOL 60 programs, and the manifest.

Only text is written: no program is run. Reads the list of programs from the
clone (file names only) and writes under this script's folder."""
import os, sys

CLONE = "."
OUT = os.path.dirname(os.path.abspath(__file__))
CONFIGS = [("report", ".alg"), ("x1", ".a60"), ("x1sim", ".a60")]

def ln(k, *vals):
    return (k, " ".join(str(v) for v in vals))

def seq(*xs):
    return [len(xs)] + list(xs)

rows = []          # (variant, problem, sub, progbase, instances, lines | {instance: lines} | None, note)

def add(variant, sub, prog, instances, lines, note=""):
    rows.append((variant, sub[:3], sub, prog, instances, lines, note))

# ---------------- P01
add("P01a-1", "P01a", "P01a", ["P01a"], [ln(3, -13)])
add("P01a-2", "P01a", "P01a", ["P01a"], [ln(3, 41)])
add("P01b-1", "P01b", "P01b", ["P01b"], [ln(1, *seq(5)), ln(2, *seq(7, 8))])
add("P01b-2", "P01b", "P01b", ["P01b"], [ln(1, *seq(4, -1, 9)), ln(2, *seq())])
add("P01c-1", "P01c", "P01c", ["P01c"], [ln(1, *seq(3, 4))])
add("P01c-2", "P01c", "P01c", ["P01c"], [ln(1, *seq(-2))])

# ---------------- P02 (A of R1; B C of R3)
for v, (A, B, C) in [("P02-V1", (12, 5, 2)), ("P02-V2", (20, 7, 10)), ("P02-V3", (0, 1, 1))]:
    add(v, "P02a", "P02a", ["P02a"], [ln(1, A), ln(3, B, C)])
    for order in ["R1R2R3", "R1R3R2", "R2R1R3", "R2R3R1", "R3R1R2", "R3R2R1"]:
        rs = [order[i:i + 2] for i in (0, 2, 4)]
        lines = []
        for k, r in enumerate(rs, 1):
            if r == "R1":
                lines.append(ln(k, A))
            elif r == "R3":
                lines.append(ln(k, B, C))
        add(v, "P02b", "P02b." + order, ["P02b." + order], lines)
    add(v, "P02c", "P02c", ["P02c"], [ln(1, A, B, C)])

# ---------------- P03
add("P03a-1", "P03a", "P03a", ["P03a"], [ln(1, 0, 2, 7, -2)])
add("P03a-2", "P03a", "P03a", ["P03a"], [ln(1, 3, 0, 4, 4, 9)])
add("P03b-1", "P03b", "P03b", ["P03b"], [ln(1, *seq(5, 6, 7))])
add("P03b-2", "P03b", "P03b", ["P03b"], [ln(1, *seq())])
add("P03c-1", "P03c", "P03c", ["P03c"], [ln(1, 1, 3, 2, 1, 2, 3)])
add("P03c-2", "P03c", "P03c", ["P03c"], [ln(1, 2, 2, 8, 9, 8, 9)])
add("P03d-1", "P03d", "P03d", ["P03d"], [ln(1, 2, 3, 2, 3, 1, 2, 3)])
add("P03d-2", "P03d", "P03d", ["P03d"], [ln(1, 1, 3, 1, 1, 2, 3)])
add("P03e-1", "P03e", "P03e", ["P03e"], [ln(1, *seq(6, -1, 6, 0))])
add("P03e-2", "P03e", "P03e", ["P03e"], [ln(1, *seq())])
add("P03f-1", "P03f", "P03f", ["P03f"], [ln(1, *seq(9))])
add("P03f-2", "P03f", "P03f", ["P03f"], [ln(1, *seq(2, 7, 7, 5, 1))])

# ---------------- P04 (atom A is the code 1 in P04c-f; 0 is the integer 0)
add("P04a-1", "P04a", "P04a", ["P04a"], [ln(1, 6)])
add("P04a-2", "P04a", "P04a", ["P04a"], [ln(1, -4)])
add("P04b-1", "P04b", "P04b", ["P04b"], [ln(1, 0)])
add("P04b-2", "P04b", "P04b", ["P04b"], None,
    "x = A, an atom: the block holds k as 'the integer of the alternative x = k' and P04b's encoding has no atom; "
    "the only code of A in P04 (1, in P04c-f) is the integer 1, so the file would be the original's, byte for byte, "
    "and the program would answer x = 1, the integer")
add("P04c-1", "P04c", "P04c", ["P04c"], [ln(1, *seq(1, 1, 1, 1, 1))])
add("P04c-2", "P04c", "P04c", ["P04c"], [ln(1, *seq(1, 0, 1))])
add("P04e-1", "P04e", "P04e", ["P04e"], [ln(1, *seq(1, 1, 1, 1, 1, 1, 1))])
add("P04e-2", "P04e", "P04e", ["P04e"], [ln(1, *seq(1, 1, 1, 0))])

# ---------------- P05 (pick's facts are vocabulary, kept as the original's line 3 1 2 3)
PICK = seq(1, 2, 3)
add("P05a-1", "P05a", "P05a", ["P05a"], [ln(1, *PICK), ln(2, 0), ln(3, 3)])
add("P05a-2", "P05a", "P05a", ["P05a"], [ln(1, *PICK), ln(2, 2), ln(3, 1)])
add("P05b-1", "P05b", "P05b", ["P05b"], [ln(1, 2), ln(2, *PICK)])
add("P05b-2", "P05b", "P05b", ["P05b"], [ln(1, 3), ln(2, *PICK)])
add("P05c-1", "P05c", "P05c", ["P05c"], [ln(1, *PICK), ln(2, 2), ln(3, 3)])
add("P05c-2", "P05c", "P05c", ["P05c"], [ln(1, *PICK), ln(2, 0), ln(3, 1)])

# ---------------- P06
add("P06a-1", "P06a", "P06a", ["P06a"], [ln(1, -3), ln(2, -3)])
add("P06a-2", "P06a", "P06a", ["P06a"], [ln(1, 0), ln(2, 5)])
add("P06b-1", "P06b", "P06b", ["P06b"], [ln(1, 4), ln(2, 4)])
add("P06b-2", "P06b", "P06b", ["P06b"], [ln(1, -1), ln(2, 7)])
add("P06c-1", "P06c", "P06c", ["P06c"], [ln(1, 8), ln(2, 3)])
add("P06c-2", "P06c", "P06c", ["P06c"], [ln(1, -2), ln(2, -2)])
add("P06d-1", "P06d", "P06d", ["P06d"], [ln(1, 5, 2, 5, 3, 5, 8, 1, 1, 5)])
add("P06d-2", "P06d", "P06d", ["P06d"], [ln(1, 2, 3, 2, 4, 4, 2, 9)])
WORLD = [2, 1, 2, 2, 101, 301, 3, 1, 101, 2, 101, 2, 301]   # unchanged closed world
add("P06e1-1", "P06e1", "P06e1", ["P06e1"], [ln(1, 2, *WORLD)])
add("P06e1-2", "P06e1", "P06e1", ["P06e1"], [ln(1, 101, *WORLD)])
add("P06e2-1", "P06e2", "P06e2", ["P06e2"], [ln(1, 1, *WORLD)])
add("P06e2-2", "P06e2", "P06e2", ["P06e2"], [ln(1, 301, *WORLD)])

# ---------------- P07
P07A = ["P07a", "P07a.132", "P07a.213", "P07a.231", "P07a.312", "P07a.321"]
add("P07a-1", "P07a", "P07a", P07A, [ln(1, -4, 6, 10)])
add("P07a-2", "P07a", "P07a", P07A, [ln(1, 20, 20, -5)])
add("P07b-1", "P07b", "P07b", ["P07b"], [ln(1, 3, -9)])
add("P07b-2", "P07b", "P07b", ["P07b"], [ln(1, 10, 3)])
add("P07c-1", "P07c", "P07c", ["P07c"], [ln(1, -6)])
add("P07c-2", "P07c", "P07c", ["P07c"], [ln(1, 0)])
add("P07d-1", "P07d", "P07d", ["P07d"], [ln(1, -3, 12)])
add("P07d-2", "P07d", "P07d", ["P07d"], [ln(1, 0, 0)])
add("P07e-1", "P07e", "P07e", ["P07e"], [ln(1, 5, -35)])
add("P07e-2", "P07e", "P07e", ["P07e"], [ln(1, 0, 4)])
add("P07f-1", "P07f", "P07f", ["P07f"], [ln(1, -3, 4)])
add("P07f-2", "P07f", "P07f", ["P07f"], [ln(1, 7, 7)])
add("P07g-1", "P07g", "P07g", ["P07g"], [ln(1, 0)])
add("P07g-2", "P07g", "P07g", ["P07g"], [ln(1, 50)])

# ---------------- P08
add("P08a-1", "P08a", "P08a", ["P08a"], [ln(6, *seq(-8))])
add("P08a-2", "P08a", "P08a", ["P08a"], [ln(6, *seq(3, 4))])
add("P08c-1", "P08c", "P08c", ["P08c"], [ln(2, *seq(7, -3, 7)), ln(3, 0, 0)])
add("P08c-2", "P08c", "P08c", ["P08c"], [ln(2, *seq(5)), ln(3, 0, 0)])

# ---------------- P09
for v, s in [("P09a-1", seq(4, -4)), ("P09a-2", seq(0, 0, 9, 1))]:
    for inst in ["P09a.AB", "P09a.BA"]:
        add(v, "P09a", inst, [inst], [ln(1, *s)])
add("P09b-1", "P09b", "P09b", ["P09b"], [ln(1, 5, 5, -2)])
add("P09b-2", "P09b", "P09b", ["P09b"], [ln(1, 0, -1, 8)])
add("P09c-1", "P09c", "P09c", ["P09c"], [ln(1, -1)])
add("P09c-2", "P09c", "P09c", ["P09c"], [ln(1, 4)])
add("P09d-1", "P09d", "P09d", ["P09d"], [ln(1, -5)])
add("P09d-2", "P09d", "P09d", ["P09d"], [ln(1, 10)])
add("P09e-1", "P09e", "P09e", ["P09e"], [ln(1, 3, 3)])
add("P09e-2", "P09e", "P09e", ["P09e"], [ln(1, 1, 2)])

# ---------------- P10 (b - e written as b + (-e))
add("P10a-1", "P10a", "P10a", ["P10a"], [ln(1, -4), ln(2, 12), ln(3, 0)])
add("P10a-2", "P10a", "P10a", ["P10a"], [ln(1, 3), ln(2, -9), ln(3, 25)], "stage 2's b - 9 as e = -9 of b becomes b + e")
add("P10b-1", "P10b", "P10b", ["P10b"], [ln(1, 3), ln(2, -4), ln(3, 12), ln(4, 0)])
add("P10b-2", "P10b", "P10b", ["P10b"], [ln(1, -1), ln(2, 3), ln(3, -9), ln(4, 25)], "stage 3's b - 9 as e = -9 of b becomes b + e")
add("P10c-1", "P10c", "P10c", ["P10c"], [ln(1, 6), ln(2, 3), ln(3, 1), ln(4, -2)])
add("P10c-2", "P10c", "P10c", ["P10c"], [ln(1, -5), ln(2, 2), ln(3, 20), ln(4, 4)])
add("P10d-1", "P10d", "P10d", ["P10d"], [ln(1, *PICK), ln(2, 5)])
add("P10d-2", "P10d", "P10d", ["P10d"], [ln(1, *PICK), ln(2, 2)])

# ---------------- P11
add("P11a-1", "P11a", "P11a", ["P11a"], [ln(1, *PICK, 3)])
add("P11a-2", "P11a", "P11a", ["P11a"], [ln(1, *PICK, 4)])
add("P11b-1", "P11b", "P11b", ["P11b"], [ln(1, *PICK, 1)])
add("P11b-2", "P11b", "P11b", ["P11b"], [ln(1, *PICK, 3)])
add("P11c-1", "P11c", "P11c", ["P11c"], [ln(1, *PICK), ln(2, 3)])
add("P11c-2", "P11c", "P11c", ["P11c"], [ln(1, *PICK), ln(2, 2)])
add("P11d-1", "P11d", "P11d", ["P11d"], [ln(1, *PICK), ln(3, 2)])
add("P11d-2", "P11d", "P11d", ["P11d"], [ln(1, *PICK), ln(3, 3)])

# ---------------- P12 (L = 1, R = 2; facts as F, then each fact's length and atoms)
L, R = 1, 2
def facts(*fs):
    out = [len(fs)]
    for f in fs:
        out += [len(f)] + list(f)
    return out
P12V = {
    "P12a-1": ("P12a", lambda n: facts([], [R] + [L] * (n - 1))),
    "P12a-2": ("P12a", lambda n: facts([L] * (n // 2) + [R] * (n // 2), [R, R])),
    "P12b-1": ("P12b", lambda n: facts([L, R])),
    "P12b-2": ("P12b", lambda n: facts([R] * (n + 1))),
    "P12c-1": ("P12c", lambda n: facts([R] * (n - 1) + [L])),
    "P12c-2": ("P12c", lambda n: facts([R] * (n - 1))),
    "P12d-1": ("P12d", lambda n: facts([L] * (n - 1) + [R])),
    "P12d-2": ("P12d", lambda n: facts([L] * (n - 1))),
}
for v, (sub, f) in P12V.items():
    for n in (8, 12, 16):
        for mode in ("all", "any"):
            inst = "%s.n%d.%s" % (sub, n, mode)
            add(v, sub, inst, [inst], [ln(1, *f(n))])

# ---------------- P13: the block holds only k, the first place of range(k, n, s); the end is the size n
P13N = [100, 1000, 10000, 100000]
for v, m in [("P13-V1", "-7"), ("P13-V2", "-n")]:
    for sub in "abcd":
        add(v, "P13" + sub, "P13" + sub, ["P13%s.n%d" % (sub, n) for n in P13N], None,
            "the variant poses range(m, m + n - 1, s) with m = %s; the block holds only k of range(k, n, s), and the end "
            "of the range is the instance's size n, from the instance line, not a constant: substituting k alone would "
            "pose range(%s, n, s), which has more than n elements, not the variant's query" % (m, m))
    for sub in "ef":
        add(v, "P13" + sub, "P13" + sub, ["P13%s.n%d" % (sub, n) for n in P13N], None,
            "the program has no constants file (CONSTANTS none): the sequence's first element 1 and its end n are in "
            "the program and the instance line, so the variant's start m = %s and end m + n - 1 cannot be substituted" % m)

# ---------------- P14 (INC 1, READ 2; a line for every stage)
for v, msgs in [("P14-V1", [2, 1, 1, 1, 2, 2, 1]), ("P14-V2", [1, 2, 2, 1, 1, 1, 2])]:
    add(v, "P14a", "P14a", ["P14a"], [ln(k, c) for k, c in enumerate(msgs[:5], 1)])
    add(v, "P14b", "P14b", ["P14b"], [ln(1, *seq(*msgs[:5]))])
    add(v, "P14c", "P14c", ["P14c"], [ln(k, c) for k, c in enumerate(msgs, 1)])

# ---------------- P15 (A 1, B 2)
for v, (a, b) in [("P15a-1", ((5,), (6, 7, 8))), ("P15a-2", ((7, 3), ()))]:
    for sub in ("P15a1", "P15a2"):
        add(v, sub, sub, [sub], [ln(1, *seq(*a), *seq(*b))])
for v, e in [("P15b-1", -6), ("P15b-2", 0)]:
    for sub in ("P15b", "P15b2"):
        add(v, sub, sub, [sub], [ln(1, *seq(e), e)])
add("P15c-1", "P15c", "P15c", ["P15c"], None,
    "grant(B, C, g): the atom C has no code in the program's encoding (CONSTANTS: A being 1 and B being 2; its observe "
    "block prints 'atoms as codes: A is 1, B is 2')")
add("P15c-2", "P15c", "P15c", ["P15c"], [ln(1, 1, 1)])
add("P15d-1", "P15d", "P15d", ["P15d"], [ln(1, 1, 1), ln(2, 2, 1), ln(3, 1, 2)],
    "stage 2 is a release and stage 3 a request: the kind is in the constants (r 1 request, 2 release)")
add("P15d-2", "P15d", "P15d", ["P15d"], None,
    "stage 1 is a request by the atom C, which has no code in the program's encoding (CONSTANTS: A being 1 and B being 2; "
    "its observe block prints 'atoms as codes: A is 1, B is 2, and none is 0')")

# ---------------- P16
P16N = [100, 1000, 10000]
P16A = ["P16a.n%d.%s" % (n, o) for n in P16N for o in ("ascending", "descending", "interleaved")]
add("P16a-1", "P16a", "P16a", P16A, None,
    "stage 2 is x_n = -3; the block holds only k of x_j = k, and the index j = ceil(n/2) is computed in the program "
    "from n (j := (n + 1) div 2), so a fact on x_n cannot be substituted")
add("P16a-2", "P16a", "P16a", P16A, None,
    "stage 2 is x_1 = 17; the block holds only k of x_j = k, and the index j = ceil(n/2) is computed in the program "
    "from n, so a fact on x_1 cannot be substituted")
P16BCD = lambda s: ["%s.n%d" % (s, n) for n in P16N]
add("P16b-1", "P16b", "P16b", P16BCD("P16b"), None,
    "stage 3 is total = 0; the block holds only k of x1 = k (the program poses stage 3 on x1), so a fact on total "
    "cannot be substituted")
add("P16b-2", "P16b", "P16b", P16BCD("P16b"), None,
    "stage 3 is total = 1; the block holds only k of x1 = k (the program poses stage 3 on x1), so a fact on total "
    "cannot be substituted")
add("P16c-1", "P16c", "P16c", P16BCD("P16c"), None,
    "stages 2 and 3 are x_n = 0 and y_n = -5; the block holds k of x1 = k and k of y1 = k, the unknowns x1 and y1 "
    "being fixed in the program, so facts on x_n and y_n cannot be substituted")
add("P16c-2", "P16c", "P16c", P16BCD("P16c"), None,
    "stage 2 (x1 = -9) fits the block, but stage 3 is y_j = 0 with j = n/2, and the block holds only k of y1 = k, the "
    "unknown y1 being fixed in the program; a partial substitution would not be the variant")
add("P16d-1", "P16d", "P16d", P16BCD("P16d"),
    {"P16d.n%d" % n: [ln(2, 0), ln(3, n - 1)] for n in P16N},
    "x_n = n - 1 depends on n: one file per instance, named by instance id")
add("P16d-2", "P16d", "P16d", P16BCD("P16d"), [ln(2, 4), ln(3, 3)])
add("P16d2-1", "P16d2", "P16d2", P16BCD("P16d2"), None,
    "the program has no constants file (CONSTANTS none): its last stage x_n = x_1 is in the program, so the variant's "
    "x_n = y_n cannot be substituted")
add("P16d2-2", "P16d2", "P16d2", P16BCD("P16d2"), None,
    "the program has no constants file (CONSTANTS none): its last stage x_n = x_1 is in the program, so the variant's "
    "x_n = x_2 cannot be substituted")

# ---------------- write
def text(lines):
    return "".join("%d: %s\n" % (k, v) for k, v in lines)

manifest = ["\t".join(["variant", "configuration", "problem", "subproblem", "instance", "program",
                       "substituted", "status", "note"])]
counts = {"substituted": 0, "cannot substitute": 0}
files = 0
programs = set()
variants = set()
for variant, problem, sub, prog, instances, lines, note in rows:
    variants.add(variant)
    for conf, ext in CONFIGS:
        progpath = "programs/algol-60/%s/%s%s" % (conf, prog, ext)
        if not os.path.isfile(os.path.join(CLONE, progpath)):
            sys.exit("no program " + progpath)
        programs.add(progpath)
        orig = os.path.join(CLONE, "programs/algol-60/%s/%s.constants" % (conf, prog))
        for inst in instances:
            if lines is None:
                sub_rel, status = "", "cannot substitute"
            else:
                if not os.path.isfile(orig):
                    sys.exit("no original constants for " + progpath)
                if isinstance(lines, dict):
                    body, name = text(lines[inst]), inst + ".constants"
                else:
                    body, name = text(lines), prog + ".constants"
                sub_rel = "programs/%s/%s/%s" % (conf, variant, name)
                dst = os.path.join(OUT, sub_rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                if not os.path.exists(dst) or open(dst).read() != body:
                    open(dst, "w").write(body)
                    files += 1
                # same stage tags, in the same order, as the program's own file
                otags = [l.split(":")[0].strip() for l in open(orig).read().splitlines() if l.strip()]
                ntags = [str(k) for k, _ in (lines[inst] if isinstance(lines, dict) else lines)]
                if otags != ntags:
                    sys.exit("tags differ for %s %s: %s vs %s" % (variant, progpath, otags, ntags))
                status = "substituted"
            counts[status] += 1
            manifest.append("\t".join([variant, conf, problem, sub, inst, progpath, sub_rel, status, note]))

# ---------------- alternative reading (coordinator's addition): the atom C coded 3, A 1 and B 2 unchanged
ALT_STATUS = "substituted (alternative reading: C coded 3)"
ALT_NOTE = "alternative reading: the encoding of atoms as integer codes extended to C = 3"
ALT = [("P15c-1", "P15c", [ln(1, 2, 3)]),                          # grant(B, C, g)
       ("P15d-2", "P15d", [ln(1, 1, 3), ln(2, 1, 2), ln(3, 1, 1)])]  # C, B, A request
counts[ALT_STATUS] = 0
for variant, prog, lines in ALT:
    for conf, ext in CONFIGS:
        progpath = "programs/algol-60/%s/%s%s" % (conf, prog, ext)
        orig = os.path.join(CLONE, "programs/algol-60/%s/%s.constants" % (conf, prog))
        otags = [l.split(":")[0].strip() for l in open(orig).read().splitlines() if l.strip()]
        if otags != [str(k) for k, _ in lines]:
            sys.exit("tags differ for alternative " + variant)
        sub_rel = "programs/%s/%s-C3/%s.constants" % (conf, variant, prog)
        dst = os.path.join(OUT, sub_rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        body = text(lines)
        if not os.path.exists(dst) or open(dst).read() != body:
            open(dst, "w").write(body)
            files += 1
        counts[ALT_STATUS] += 1
        manifest.append("\t".join([variant, conf, prog[:3], prog, prog, progpath, sub_rel, ALT_STATUS, ALT_NOTE]))

open(os.path.join(OUT, "manifest.tsv"), "w").write("\n".join(manifest) + "\n")
print("variants", len(variants), "programs", len(programs), "lines", len(manifest) - 1, counts, "files written", files)
