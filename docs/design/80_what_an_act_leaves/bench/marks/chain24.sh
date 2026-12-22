#!/bin/sh
# after chain22: the corrected isolating arms (v22 to v24 keep the pushed `doing`; the b5_ runs of those names had v13's by mistake) and v25 (three kinds of line)
cd /workspace/bench
export MERAVIA_ROOT=/workspace/study/dnd_ai DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
while [ ! -f chain22.done ]; do sleep 5; done
for x in "v25 K 4" "v25 J 4" "v24 K 4" "v24 J 4" "v25 K 5" "v25 J 5" "v24 K 5" "v24 J 5" "v25 D 4" "v25 H 4" "v25 E 4" "v24 D 4" "v24 H 4" "v24 E 4" "v24 C 4" "v24 C 5" "v22 C 4" "v22 C 5" "v23 C 4" "v24 A 4" "v24 B 4" "v25 A 4" "v25 B 4" "v25 C 4" "v25 D 5" "v25 H 5" "v25 E 5" "v24 D 5" "v24 H 5" "v24 E 5" "v24 A 5" "v24 B 5" "v22 D 4" "v22 A 4" "v22 B 4"; do set -- $x; python3 bench2_v25.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o6_$1_$2_s$3.jsonl > b6_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain24.done
