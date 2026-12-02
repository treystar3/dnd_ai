#!/usr/bin/env bash
# Run the trial's own tests and the named guard set directly, each with fresh scratch saves and logs.
# usage: guard.sh <label> [extra name fragments...]
set -u
WT="C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai"
PY="C:/Users/tstil/.codex/meravia-evidence/codex-integration/suite-venv/Scripts/python.exe"
BASE="${GUARD_BASE:-${TMPDIR:-/tmp}/meravia_guard}/$1"
shift
rm -rf "$BASE"; mkdir -p "$BASE"
cd "$WT" || exit 2
FRAGS="c210 audit interp prompt_test truth_test golden_replay owned_state_633 prepared_470 road_aid_c201 road_stop $*"
fail=0; n=0
start=$(date +%s)
for f in tools/sim/*_test.py; do
  name=$(basename "$f" .py)
  hit=0
  for frag in $FRAGS; do case "$name" in *"$frag"*) hit=1;; esac; done
  [ $hit = 1 ] || continue
  n=$((n+1))
  mkdir -p "$BASE/$name/saves" "$BASE/$name/logs"
  out=$(PYTHONUTF8=1 MERAVIA_NO_SERVER=1 MERAVIA_SAVES="$BASE/$name/saves" MERAVIA_LOGS="$BASE/$name/logs" "$PY" "$f" 2>&1)
  code=$?
  if [ $code -ne 0 ]; then
    fail=$((fail+1))
    echo "FAIL $name (exit $code)"
    echo "$out" | grep -E "^FAIL|Error|assert" | head -8
    echo "$out" | tail -3
  else
    echo "ok   $name"
  fi
done
echo "$n tests, $fail failed, $(( $(date +%s) - start ))s"
exit $fail
