/^==/{h=$2" "$3" "$4; next}
/STAGE/{s=$2; next}
/comp main/{st=$3; next}
/answers/{a=$0; sub(/^ *answers /,"",a); print h, "s"s, st, a}
