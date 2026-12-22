#!/bin/sh
# v20 (the plan clause taken out, nothing added) on the sets that stress `doing`, then on the scene sets; v9 on H and J is already there
cd /workspace/bench
export DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
for x in "v20 J 4" "v20 J 5" "v20 D 4" "v20 D 5" "v20 H 4" "v20 H 5" "v20 E 4" "v20 E 5" "v20 A 4" "v20 B 4" "v20 C 4" "v20 A 5" "v20 B 5" "v20 C 5"; do set -- $x; python3 bench2_v20.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o2_$1_$2_s$3.jsonl > b2_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain15.done
