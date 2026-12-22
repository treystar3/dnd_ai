#!/bin/sh
# after chain24: the six new fields (arm y5) on three bases: v26 (three kinds of line, and a power only when the act is the power), v25 (three kinds), v24 (pushed).
# M is the set written after v25 and v26 were frozen; D, K and J were seen while they were written.
cd /workspace/bench
export MERAVIA_ROOT=/workspace/study/dnd_ai DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
while [ ! -f chain24.done ]; do sleep 5; done
for x in "M 4" "M 5" "D,K,J 4" "G,F 4" "E,H 4" "A,B,C 4" "D,K,J 5" "G 5" "E,H 5" "A,B,C 5"; do set -- $x
  for base in v26 v25 v24; do
    BASE31=$base python3 bench31_final.py --live --outdir /workspace/bench/out31f_$base --arm y5 --set $1 --seed $2 > b7_${base}_$(echo $1 | tr -d ,)_s$2.log 2>&1
  done
done
echo done > /workspace/bench/chain28.done
