#!/bin/sh
# after chain24: the six new fields (arm y5) on three wordings of `doing`: the pushed one (v24), the reworded one (v18b), three kinds of line (v25)
cd /workspace/bench
export MERAVIA_ROOT=/workspace/study/dnd_ai DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
while [ ! -f chain24.done ]; do sleep 5; done
for base in v25 v18b v24; do
  for x in "K,J 4" "K,J 5" "D,H,E 4" "G 4" "G 5" "A,B,C 4" "D,H,E 5"; do set -- $x
    BASE31=$base python3 bench31_final.py --live --outdir /workspace/bench/out31f_$base --arm y5 --set $1 --seed $2 > b7_${base}_$(echo $1 | tr -d ,)_s$2.log 2>&1
  done
done
echo done > /workspace/bench/chain25.done
