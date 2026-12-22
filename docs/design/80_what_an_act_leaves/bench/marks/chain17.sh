#!/bin/sh
# set K (a deed done and asked about, beside the same deeds only supposed) under the pushed wording, v18 and v21; then v21 on the sets that stress `doing`; then the scene sets
cd /workspace/bench
export MERAVIA_ROOT=/workspace/study/dnd_ai DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
for x in "v9 K 4" "v18 K 4" "v21 K 4" "v9 K 5" "v18 K 5" "v21 K 5" "v21 J 4" "v21 J 5" "v21 D 4" "v21 D 5" "v21 H 4" "v21 H 5" "v21 E 4" "v21 E 5" "v21 A 4" "v21 B 4" "v21 C 4" "v21 A 5" "v21 B 5" "v21 C 5"; do set -- $x; python3 bench2_v21.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o2_$1_$2_s$3.jsonl > b2_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain17.done
