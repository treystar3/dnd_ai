#!/bin/sh
# the study's frozen fields (arm y5) on the adopted wording (base v24): the held-out set G, then the old sets, each beside the base
cd /workspace/bench
export MERAVIA_ROOT=/workspace/study/dnd_ai DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks PYTHONDONTWRITEBYTECODE=1
mkdir -p /workspace/bench/out31
python3 bench31_v24.py --live --outdir /workspace/bench/out31 --arm y5,v24 --set G --seed 4,5 > b31_G.log 2>&1
python3 bench31_v24.py --live --outdir /workspace/bench/out31 --arm y5,v24 --set A,B,C,D,E --seed 4 > b31_old_s4.log 2>&1
python3 bench31_v24.py --live --outdir /workspace/bench/out31 --arm y5 --set F --seed 4 > b31_F.log 2>&1
python3 bench31_v24.py --live --outdir /workspace/bench/out31 --arm y5,v24 --set A,B,C,D,E --seed 5 > b31_old_s5.log 2>&1
echo done > /workspace/bench/chain22.done
