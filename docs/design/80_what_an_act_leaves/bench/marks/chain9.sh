#!/bin/sh
# after chain8: which wording change moved which mark (v14: doing alone; v15: blocks and the name alone), and v9 again at a second seed
cd /workspace/bench
export DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
while [ ! -f chain8.done ]; do sleep 5; done
for x in "v14 A 4" "v15 A 4" "v14 D 4" "v14 B 4" "v14 C 4" "v15 B 4" "v15 C 4" "v15 D 4" "v9 A 5" "v14 A 5" "v15 A 5" "v9 D 4"; do set -- $x; python3 bench2_next.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o2_$1_$2_s$3.jsonl > b2_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain9.done
