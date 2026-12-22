#!/bin/sh
# which wording change loses custody on the held-out sea cave under the pushed `doing`: blocks alone (v22), the name alone (v23), blocks and the name in the request (v24)
cd /workspace/bench
export MERAVIA_ROOT=/workspace/study/dnd_ai DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
for x in "v22 C 4" "v23 C 4" "v24 C 4" "v22 C 5" "v23 C 5" "v24 C 5" "v9 C 6" "v22 D 4" "v24 D 4" "v22 A 4" "v24 A 4" "v22 B 4" "v24 B 4" "v22 D 5" "v24 D 5" "v22 A 5" "v24 A 5"; do set -- $x; python3 bench2_v24.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o5_$1_$2_s$3.jsonl > b5_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain19.done
