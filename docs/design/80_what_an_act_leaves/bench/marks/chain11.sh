#!/bin/sh
# after chain10: v13 on A again with the bench that knows a tripline does not shut (chain8 scored A9 by the old wording)
cd /workspace/bench
export DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
while [ ! -f chain10.done ]; do sleep 5; done
for x in "v13 A 4" "v13 A 5"; do set -- $x; python3 bench2_v16.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o3_$1_$2_s$3.jsonl > b3_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain11.done
