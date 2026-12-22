#!/bin/sh
# the pushed `doing` with the new `blocks` wording and the name (arm v15) on every set, to see it costs nothing beside v9
cd /workspace/bench
export MERAVIA_ROOT=/workspace/study/dnd_ai DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
for x in "v15 C 5" "v15 C 4" "v15 B 5" "v15 D 5" "v15 E 4" "v15 H 4" "v15 J 4" "v15 K 4" "v15 E 5" "v15 H 5" "v15 J 5" "v15 K 5" "v9 K 5" "v18 K 5" "v21 K 5" "v21 J 4"; do set -- $x; python3 bench2_v21.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o4_$1_$2_s$3.jsonl > b4_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain18.done
