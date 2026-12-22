#!/bin/sh
# after chain11: the fresh held-out set H under the pushed wording, v13, v16 and the two new arms; then v17 and v18 on every set
cd /workspace/bench
export DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
while [ ! -f chain11.done ]; do sleep 5; done
for x in "v9 H 4" "v13 H 4" "v17 H 4" "v18 H 4" "v9 H 5" "v17 H 5" "v18 H 5" "v17 E 4" "v17 D 4" "v17 A 4" "v17 B 4" "v17 C 4" "v18 E 4" "v18 D 4" "v18 A 4" "v18 B 4" "v18 C 4" "v17 E 5" "v17 D 5" "v17 A 5" "v17 B 5" "v17 C 5" "v9 B 5" "v9 C 5" "v9 D 5"; do set -- $x; python3 bench2_v17.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o2_$1_$2_s$3.jsonl > b2_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain12.done
