#!/bin/sh
# after chain19: the adopted wording (v24: pushed `doing`, the new `blocks`, the name in the request) on the sets that stress `doing`
cd /workspace/bench
export MERAVIA_ROOT=/workspace/study/dnd_ai DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
while [ ! -f chain19.done ]; do sleep 5; done
for x in "v24 J 4" "v24 K 4" "v24 H 4" "v24 E 4" "v24 J 5" "v24 K 5" "v24 H 5" "v24 E 5" "v24 B 5" "v24 C 6"; do set -- $x; python3 bench2_v24.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o5_$1_$2_s$3.jsonl > b5_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain20.done
