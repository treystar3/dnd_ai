#!/bin/sh
# after chain9: the held-out set E (how players phrase an act; questions in other forms) under the frozen wording and the candidates; v16 on every set
cd /workspace/bench
export DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
while [ ! -f chain9.done ]; do sleep 5; done
for x in "v9 E 4" "v13 E 4" "v16 E 4" "v9 E 5" "v13 E 5" "v16 E 5" "v16 A 4" "v16 B 4" "v16 C 4" "v16 D 4" "v16 A 5" "v16 B 5" "v16 C 5" "v16 D 5"; do set -- $x; python3 bench2_v16.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o2_$1_$2_s$3.jsonl > b2_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain10.done
