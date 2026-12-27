#!/bin/bash
# W: a folder with code/<checkout>, models, runtime, run and play in it; PY: the Python to use
W=${W:-/workspace} PY=${PY:-python3} HERE=$(cd "$(dirname "$0")" && pwd); export W PY
# start_game.sh NAME PORT RUN(a|b) CODE CLS SEED CHAR_JSON [FROM_DB]
NAME=$1 PORT=$2 RUN=$3 CODE=$4 CLS=$5 SEED=$6 CHAR=$7 FROM=$8
export MERAVIA_MODELS=$W/models MERAVIA_RUNTIME=$W/runtime PYTHONUTF8=1
D=$W/play/$NAME; mkdir -p $D
cd $W/code/$CODE || exit 1
nohup $PY $HERE/serve_game2.py --name $NAME --port $PORT --dir $D --run $W/run/$RUN --cls $CLS --seed $SEED --char "$CHAR" ${FROM:+--from $FROM} > $D/out.txt 2>&1 &
for i in $(seq 1 90); do sleep 1; grep -q "^READY" $D/out.txt && break; grep -q "Traceback\|SystemExit" $D/out.txt && break; done
tail -n 12 $D/out.txt
$PY $HERE/say.py $PORT FIRST
