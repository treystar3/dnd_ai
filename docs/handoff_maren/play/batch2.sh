#!/bin/bash
# W: a folder with code/<checkout>, models, runtime, run and play in it; PY: the Python to use
W=${W:-/workspace} PY=${PY:-python3} HERE=$(cd "$(dirname "$0")" && pwd); export W PY
# batch2.sh TAG CODE PORTBASE "persona:cls:seed:name ..."  : each a new game played by route2, spread over the two model servers
TAG=$1 CODE=$2 PB=$3; shift 3
export ANYWAY=1
i=0
for spec in $1; do
  IFS=: read who cls seed name <<< "$spec"
  port=$((PB+i)); run=$([ $((i%2)) = 0 ] && echo a || echo b)
  n=${TAG}_${who}_${cls}
  ( bash $HERE/start_game2.sh $n $port $run $CODE $cls $seed "{\"name\":\"$name\"}" > $W/play/$n.start 2>&1
    $PY $HERE/route2.py $port $who $W/play/$n/route.md 120 > $W/play/$n/route.out 2>&1
    curl -s http://127.0.0.1:$port/keep > /dev/null
    curl -s -X POST -d '{}' http://127.0.0.1:$port/quit > /dev/null ) &
  i=$((i+1)); sleep 1
done
wait
echo BATCH DONE $TAG
