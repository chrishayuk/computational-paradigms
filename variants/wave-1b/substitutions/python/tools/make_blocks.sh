#!/bin/bash
# Writes the substituted constants blocks, one file per (variant, sub-problem),
# into tools/blocks/<variant>/<sub-problem>.block. Each block keeps the
# original's layout and stage tags; only the values differ.
set -e
B=variants/wave-1b/substitutions/python/tools/blocks
rm -rf "$B"; mkdir -p "$B"
blk() { mkdir -p "$B/$1"; cat > "$B/$1/$2.block"; }

# seq of atom $1 repeated $2 times, as Python tuple elements: "x", "x", ...
rep() { local i out=""; for ((i=0;i<$2;i++)); do out="$out\"$1\", "; done; printf '%s' "${out%, }"; }

# ---------- P01
blk P01a-1 P01a <<'E'
# CONSTANTS BEGIN
# stage 3
Z_VALUE = -13
# CONSTANTS END
E
blk P01a-2 P01a <<'E'
# CONSTANTS BEGIN
# stage 3
Z_VALUE = 41
# CONSTANTS END
E
blk P01b-1 P01b <<'E'
# CONSTANTS BEGIN
# stage 1
PREFIX = (5,)
# stage 2
S_VALUE = (7, 8)
# CONSTANTS END
E
blk P01b-2 P01b <<'E'
# CONSTANTS BEGIN
# stage 1
PREFIX = (4, -1, 9)
# stage 2
S_VALUE = ()
# CONSTANTS END
E
blk P01c-1 P01c <<'E'
# CONSTANTS BEGIN
# stage 1
PREFIX = (3, 4)
# CONSTANTS END
E
blk P01c-2 P01c <<'E'
# CONSTANTS BEGIN
# stage 1
PREFIX = (-2,)
# CONSTANTS END
E

# ---------- P02 (A = R1_SUM, B = R3_ADDEND, C = R3_SUM)
p02() { # variant A B C
blk $1 P02a <<E
# CONSTANTS BEGIN
# stage 1
R1_SUM = $2
# stage 3
R3_ADDEND = $3
R3_SUM = $4
# CONSTANTS END
E
blk $1 P02b <<E
# CONSTANTS BEGIN
# stage 1
R1_SUM = $2
R3_ADDEND = $3
R3_SUM = $4
# stage 2
R1_SUM = $2
R3_ADDEND = $3
R3_SUM = $4
# stage 3
R1_SUM = $2
R3_ADDEND = $3
R3_SUM = $4
# CONSTANTS END
E
blk $1 P02c <<E
# CONSTANTS BEGIN
# stage 1
R1_SUM = $2
R3_ADDEND = $3
R3_SUM = $4
# CONSTANTS END
E
}
p02 P02-V1 12 5 2
p02 P02-V2 20 7 10
p02 P02-V3 0 1 1

# ---------- P03
two() { # variant sub NAME1 VAL1 NAME2 VAL2
blk $1 $2 <<E
# CONSTANTS BEGIN
# stage 1
$3 = $4
$5 = $6
# CONSTANTS END
E
}
one() { # variant sub stage NAME VAL
blk $1 $2 <<E
# CONSTANTS BEGIN
# stage $3
$4 = $5
# CONSTANTS END
E
}
two P03a-1 P03a FIRST "()" SECOND "(7, -2)"
two P03a-2 P03a FIRST "(4, 4, 9)" SECOND "()"
one P03b-1 P03b 1 WHOLE "(5, 6, 7)"
one P03b-2 P03b 1 WHOLE "()"
two P03c-1 P03c FIRST "(2,)" WHOLE "(1, 2, 3)"
two P03c-2 P03c FIRST "(8, 9)" WHOLE "(8, 9)"
two P03d-1 P03d SECOND "(2, 3)" WHOLE "(1, 2, 3)"
two P03d-2 P03d SECOND "(1,)" WHOLE "(1, 2, 3)"
one P03e-1 P03e 1 FORWARDS "(6, -1, 6, 0)"
one P03e-2 P03e 1 FORWARDS "()"
one P03f-1 P03f 1 BACKWARDS "(9,)"
one P03f-2 P03f 1 BACKWARDS "(2, 7, 7, 5, 1)"

# ---------- P04
one P04a-1 P04a 1 X_VALUE 6
one P04a-2 P04a 1 X_VALUE -4
one P04b-1 P04b 1 X_VALUE 0
one P04b-2 P04b 1 X_VALUE '"a"'
one P04c-1 P04c 1 SEQUENCE "($(rep a 5))"
one P04c-2 P04c 1 SEQUENCE '("a", 0, "a")'
one P04e-1 P04e 1 SEQUENCE "($(rep a 7))"
one P04e-2 P04e 1 SEQUENCE '("a", "a", "a", 0)'

# ---------- P05
p05a() {
blk $1 P05a <<E
# CONSTANTS BEGIN
# stage 1
PICK_FACTS = (1, 2, 3)
# stage 2
GREATER_THAN = $2
# stage 3
DIFFERENT_FROM = $3
# CONSTANTS END
E
}
p05a P05a-1 0 3
p05a P05a-2 2 1
p05b() {
blk $1 P05b <<E
# CONSTANTS BEGIN
# stage 1
GREATER_THAN = $2
# stage 2
PICK_FACTS = (1, 2, 3)
# CONSTANTS END
E
}
p05b P05b-1 2
p05b P05b-2 3
p05c() {
blk $1 P05c <<E
# CONSTANTS BEGIN
# stage 1
PICK_FACTS = (1, 2, 3)
# stage 2
EQUAL_TO = $2
# stage 3
EQUAL_TO = $3
# CONSTANTS END
E
}
p05c P05c-1 2 3
p05c P05c-2 0 1

# ---------- P06
s12() { # variant sub NAME1 VAL1 NAME2 VAL2  (stage 1 NAME1, stage 2 NAME2)
blk $1 $2 <<E
# CONSTANTS BEGIN
# stage 1
$3 = $4
# stage 2
$5 = $6
# CONSTANTS END
E
}
s12 P06a-1 P06a NOT_EQUAL_TO -3 EQUAL_TO -3
s12 P06a-2 P06a NOT_EQUAL_TO 0 EQUAL_TO 5
s12 P06b-1 P06b EQUAL_TO 4 NOT_EQUAL_TO 4
s12 P06b-2 P06b EQUAL_TO -1 NOT_EQUAL_TO 7
s12 P06c-1 P06c NOT_EQUAL_TO 8 EQUAL_TO 3
s12 P06c-2 P06c NOT_EQUAL_TO -2 EQUAL_TO -2
two P06d-1 P06d FIRST "(5, 3, 5, 8, 1)" SECOND "(1, 5)"
two P06d-2 P06d FIRST "(2, 4)" SECOND "(4, 2, 9)"
p06e() {
blk $1 $2 <<E
# CONSTANTS BEGIN
# stage 1
STUDENT_FACTS = ("brown", "smith")
MATHS_FACTS = ("c101", "c301")
TAKES_FACTS = (("brown", "c101"), ("smith", "c101"), ("smith", "c301"))
QUERY_STUDENT = "$3"
# CONSTANTS END
E
}
p06e P06e1-1 P06e1 smith
p06e P06e1-2 P06e1 c101
p06e P06e2-1 P06e2 brown
p06e P06e2-2 P06e2 c301

# ---------- P07
p07a() {
blk $1 P07a <<E
# CONSTANTS BEGIN
# stage 1
SUM_XYZ = $2
SUM_YZ = $3
Z_VALUE = $4
# CONSTANTS END
E
}
p07a P07a-1 -4 6 10
p07a P07a-2 20 20 -5
two P07b-1 P07b SUM 3 DIFFERENCE -9
two P07b-2 P07b SUM 10 DIFFERENCE 3
one P07c-1 P07c 1 SUM -6
one P07c-2 P07c 1 SUM 0
two P07d-1 P07d U_VALUE -3 V_VALUE 12
two P07d-2 P07d U_VALUE 0 V_VALUE 0
two P07e-1 P07e U_VALUE 5 V_VALUE -35
two P07e-2 P07e U_VALUE 0 V_VALUE 4
two P07f-1 P07f FIRST_SUM -3 SECOND_SUM 4
two P07f-2 P07f FIRST_SUM 7 SECOND_SUM 7
one P07g-1 P07g 1 SQUARE 0
one P07g-2 P07g 1 SQUARE 50

# ---------- P08
one P08a-1 P08a 6 PREFIX "(-8,)"
one P08a-2 P08a 6 PREFIX "(3, 4)"
p08c() {
blk $1 P08c <<E
# CONSTANTS BEGIN
# stage 2
FORWARDS = $2
# stage 3
CASE1_FIRST = ()
CASE1_SECOND = ()
# CONSTANTS END
E
}
p08c P08c-1 "(7, -3, 7)"
p08c P08c-2 "(5,)"

# ---------- P09
one P09a-1 P09a 1 REV_INPUT "(4, -4)"
one P09a-2 P09a 1 REV_INPUT "(0, 0, 9, 1)"
p09b() {
blk $1 P09b <<E
# CONSTANTS BEGIN
# stage 1
A_FIRST = $2
A_SECOND = $3
B_VALUE = $4
# CONSTANTS END
E
}
p09b P09b-1 5 5 -2
p09b P09b-2 0 -1 8
two P09c-1 P09c GEN_FROM -1 GEN_LAST 5
two P09c-2 P09c GEN_FROM 4 GEN_LAST 5
one P09d-1 P09d 1 GENU_FROM -5
one P09d-2 P09d 1 GENU_FROM 10
two P09e-1 P09e X_ADDEND 3 Y_SUBTRAHEND 3
two P09e-2 P09e X_ADDEND 1 Y_SUBTRAHEND 2

# ---------- P10
p10a() {
blk $1 P10a <<E
# CONSTANTS BEGIN
# stage 1
B_FIRST = $2
# stage 2
B_ADDEND = $3
# stage 3
B_THIRD = $4
# CONSTANTS END
E
}
p10a P10a-1 -4 12 0
p10a P10a-2 3 -9 25
p10b() {
blk $1 P10b <<E
# CONSTANTS BEGIN
# stage 1
D_FACTOR = $2
# stage 2
B_FIRST = $3
# stage 3
B_ADDEND = $4
# stage 4
B_THIRD = $5
# CONSTANTS END
E
}
p10b P10b-1 3 -4 12 0
p10b P10b-2 -1 3 -9 25
p10c() {
blk $1 P10c <<E
# CONSTANTS BEGIN
# stage 1
B_FIRST = $2
# stage 2
D_FACTOR = $3
# stage 3
B_ADDEND = $4
# stage 4
B_THIRD = $5
# CONSTANTS END
E
}
p10c P10c-1 6 3 1 -2
p10c P10c-2 -5 2 20 4
p10d() {
blk $1 P10d <<E
# CONSTANTS BEGIN
# stage 1
PICK_FACTS = (1, 2, 3)
# stage 2
GREATER_THAN = $2
# CONSTANTS END
E
}
p10d P10d-1 5
p10d P10d-2 2

# ---------- P11
two P11a-1 P11a PICK_FACTS "(1, 2, 3)" AT_LEAST 3
two P11a-2 P11a PICK_FACTS "(1, 2, 3)" AT_LEAST 4
two P11b-1 P11b PICK_FACTS "(1, 2, 3)" AT_LEAST 1
two P11b-2 P11b PICK_FACTS "(1, 2, 3)" AT_LEAST 3
s12 P11c-1 P11c PICK_FACTS "(1, 2, 3)" DIFFERENT_FROM 3
s12 P11c-2 P11c PICK_FACTS "(1, 2, 3)" DIFFERENT_FROM 2
p11d() {
blk $1 P11d <<E
# CONSTANTS BEGIN
# stage 1
PICK_FACTS = (1, 2, 3)
# stage 3
DIFFERENT_FROM = $2
# CONSTANTS END
E
}
p11d P11d-1 2
p11d P11d-2 3

# ---------- P12: facts per n, written out
p12() { # variant sub; facts given by function f12 <n>
{
echo "# CONSTANTS BEGIN"
echo "# stage 1"
echo "ACCEPT_FACTS = {"
for n in 8 12 16; do echo "    $n: $(f12 $n),"; done
echo "}"
echo "# CONSTANTS END"
} | blk $1 $2
}
f12() { local n=$1 h=$(($1/2)); echo "((), (\"r\", $(rep l $((n-1)))))"; }; p12 P12a-1 P12a
f12() { local n=$1 h=$(($1/2)); echo "(($(rep l $h), $(rep r $h)), (\"r\", \"r\"))"; }; p12 P12a-2 P12a
f12() { echo "((\"l\", \"r\"),)"; }; p12 P12b-1 P12b
f12() { echo "(($(rep r $(($1+1)))),)"; }; p12 P12b-2 P12b
f12() { echo "(($(rep r $(($1-1))), \"l\"),)"; }; p12 P12c-1 P12c
f12() { echo "(($(rep r $(($1-1)))),)"; }; p12 P12c-2 P12c
f12() { echo "(($(rep l $(($1-1))), \"r\"),)"; }; p12 P12d-1 P12d
f12() { echo "(($(rep l $(($1-1)))),)"; }; p12 P12d-2 P12d

# ---------- P14
p14a() { # variant sub m1 ... mK
local v=$1 s=$2; shift 2
{ echo "# CONSTANTS BEGIN"; local k=1; for m in "$@"; do echo "# stage $k"; echo "MESSAGE = $m"; k=$((k+1)); done; echo "# CONSTANTS END"; } | blk $v $s
}
INC='"inc"'; R1='("read", "r1")'; R2='("read", "r2")'; R3='("read", "r3")'
p14a P14-V1 P14a "$R1" "$INC" "$INC" "$INC" "$R2"
p14a P14-V1 P14c "$R1" "$INC" "$INC" "$INC" "$R2" "$R3" "$INC"
one  P14-V1 P14b 1 MESSAGES "($R1, $INC, $INC, $INC, $R2)"
p14a P14-V2 P14a "$INC" "$R1" "$R2" "$INC" "$INC"
p14a P14-V2 P14c "$INC" "$R1" "$R2" "$INC" "$INC" "$INC" "$R3"
one  P14-V2 P14b 1 MESSAGES "($INC, $R1, $R2, $INC, $INC)"

# ---------- P15
for s in P15a1 P15a2; do
two P15a-1 $s FIRST "(5,)" SECOND "(6, 7, 8)"
two P15a-2 $s FIRST "(7, 3)" SECOND "()"
done
for s in P15b P15b2; do
two P15b-1 $s OTHER "(-6,)" SOUGHT -6
two P15b-2 $s OTHER "(0,)" SOUGHT 0
done
two P15c-1 P15c FIRST '"b"' SECOND '"c"'
two P15c-2 P15c FIRST '"a"' SECOND '"a"'

# ---------- P16 (only P16d-2 can be substituted; see the notes)
blk P16d-2 P16d <<'E'
# CONSTANTS BEGIN
# stage 2
X_FIRST = 4
# stage 3
X_LAST = 3
# CONSTANTS END
E
