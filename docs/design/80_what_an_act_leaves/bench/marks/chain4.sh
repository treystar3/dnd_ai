#!/bin/sh
# the "does or only asks" set on the current shape and on the candidate that asks it after the sentence of what happens; then v10 on the three scenes
cd /workspace/bench
export DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
for x in "v9 D 4" "v10 D 4" "v9 D 5" "v10 D 5" "v10 C 4" "v10 B 4" "v10 A 4"; do set -- $x; python3 bench2.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o2_$1_$2_s$3.jsonl > b2_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain4.done
