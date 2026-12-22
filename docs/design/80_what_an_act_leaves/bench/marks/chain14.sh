#!/bin/sh
# after chain13: the what-if arm v19 beside v18 and v9 on the fresh set J, then v19 on the sets that stress `doing`, then on the scene sets
cd /workspace/bench
export DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
while [ ! -f chain13.done ]; do sleep 5; done
for x in "v9 J 4" "v18 J 4" "v19 J 4" "v9 J 5" "v18 J 5" "v19 J 5" "v19 D 4" "v19 D 5" "v19 H 4" "v19 H 5" "v19 E 4" "v19 E 5" "v19 A 4" "v19 B 4" "v19 C 4" "v19 A 5" "v19 B 5" "v19 C 5"; do set -- $x; python3 bench2_v19.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o2_$1_$2_s$3.jsonl > b2_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain14.done
