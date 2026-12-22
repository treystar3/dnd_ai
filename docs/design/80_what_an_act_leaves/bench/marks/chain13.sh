#!/bin/sh
# the candidate v18 (the question said by what it asks; blocks; the name; own_things as pushed) on every set at two seeds, then v9 where a second seed is missing
cd /workspace/bench
export DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
for x in "v18 H 5" "v18 E 4" "v18 D 4" "v18 A 4" "v18 B 4" "v18 C 4" "v18 E 5" "v18 D 5" "v18 A 5" "v18 B 5" "v18 C 5" "v9 D 4" "v9 D 5" "v9 B 5" "v9 C 5"; do set -- $x; python3 bench2_v17.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o2_$1_$2_s$3.jsonl > b2_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain13.done
