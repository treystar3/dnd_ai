#!/bin/sh
# v9 on the three scenes, then the 99-line verdict corpus with the key on, then one more seed of each arm on the inn
cd /workspace/bench
export DND_NUM_THREAD=6 MERAVIA_SAVES=/workspace/bench/saves MERAVIA_LOGS=/workspace/bench/marks
for x in "v9 C 4" "v9 B 4" "v9 A 4"; do set -- $x; python3 bench2.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o2_$1_$2_s$3.jsonl > b2_$1_$2_s$3.log 2>&1; done
cd /workspace/dnd_ai
for c in ruling_cases ruling_cases_act ruling_cases_complex; do python3 tools/ruling_eval.py --live --key --cases data/replay/$c.yaml > /workspace/out/corpus/key2_$c.log 2>&1; done
cd /workspace/bench
for x in "v9 A 5" "v9 C 5" "v9 B 5"; do set -- $x; python3 bench2.py --live --arm $1 --set $2 --seed $3 --out /workspace/bench/o2_$1_$2_s$3.jsonl > b2_$1_$2_s$3.log 2>&1; done
echo done > /workspace/bench/chain1.done
