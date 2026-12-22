#!/bin/sh
# the held-out set M again for the three bases at seed 4 (their first runs kept no answers: the folder was missing), right after the set now running
cd /workspace/bench
export MERAVIA_ROOT=/workspace/study/dnd_ai DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves2 MERAVIA_LOGS=/workspace/bench/marks2
for base in v26 v25 v24; do
  BASE31=$base python3 bench31_final.py --live --outdir /workspace/bench/out31f_$base --arm y5 --set M --seed 4 > b8_${base}_M_s4.log 2>&1
done
echo done > /workspace/bench/chain29.done
