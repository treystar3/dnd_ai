#!/bin/bash
# Start the game for blind tester $1 from the clean worktree, its saves, logs and run files in that tester's own scratch folder.
S="/c/Users/tstil/AppData/Local/Temp/claude/dad68772ed0cbd02/ecd8f71c-28e6-459c-aac4-51d3e1f592c6/scratchpad"
B="$S/blindplay"; T="$B/t$1"
mkdir -p "$T/saves" "$T/logs" "$T/run" "$T/notes"
rm -f "$T/url.txt"
cd "$S/wt822" || exit 1
PYTHONUTF8=1 MERAVIA_SAVES="$(cygpath -m "$T/saves")" MERAVIA_LOGS="$(cygpath -m "$T/logs")" MERAVIA_RUN="$(cygpath -m "$T/run")" \
  MERAVIA_MODELS="C:/Users/tstil/Projects/dnd_ai/models" MERAVIA_RUNTIME="C:/Users/tstil/Projects/dnd_ai/runtime" \
  python "$(cygpath -m "$B/serve_page.py")" "$(cygpath -m "$T/url.txt")" --new > "$T/game.out" 2>&1
