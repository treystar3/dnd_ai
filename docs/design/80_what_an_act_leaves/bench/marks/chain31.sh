#!/bin/sh
# after chain28: the held-out set M at seed 5 on v26 again (its first run kept no answers: the folder was missing)
cd /workspace/bench
export MERAVIA_ROOT=/workspace/study/dnd_ai DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
while [ ! -f chain28.done ]; do sleep 5; done
BASE31=v26 python3 bench31_final.py --live --outdir /workspace/bench/out31f_v26 --arm y5 --set M --seed 5 > b8_v26_M_s5.log 2>&1
echo done > /workspace/bench/chain31.done
