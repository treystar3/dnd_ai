#!/bin/sh
cd /workspace/bench
export DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
for x in "v13 D 4" "v13 D 5" "v13 C 4" "v13 B 4" "v13 A 4" "v13 C 5" "v13 B 5" "v13 A 5"; do set -- $x; python3 bench2.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o2_$1_$2_s$3.jsonl > b2_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain8.done
