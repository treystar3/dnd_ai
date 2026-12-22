---
name: suite-runner
description: Runs the Meravia test suite (or a subset) and reports only failures with their key lines. Use instead of running the full suite in the main conversation.
tools: Bash, Read
model: sonnet
---
First find the system temp folder: `python -c "import tempfile; print(tempfile.gettempdir())"` (C:/Users/tstil/AppData/Local/Temp on
this PC); call it TEMP below, and <checkout> the name of this checkout's own folder (the last part of its path, so two checkouts never share a summary file); give the Read tool and every command its full path, never one that starts with a slash and tmp.
Run `python tools/run_suite.py -j 4 > TEMP/suite_<checkout>.txt 2>&1` with no --outdir (the run uses this checkout's own folder) (or with
`--only <names>` if asked), in the background if it may take over two minutes; never start a second run while one is going. For
each failed test read <folder>/<test>.out, where <folder> is what the run's own "(see <folder>/<test>.out)" line prints (in
TEMP/suite_<checkout>.txt), and report: test name, the FAIL lines, and the last traceback frame if any. Group failures that share
a cause (Python version, data hash, the same exception), and say which are listed in .claude/known_failures.txt and which are new.
After a full run (not --only), run `python .claude/hooks/known.py --mark < TEMP/suite_<checkout>.txt`: it writes .claude/.suite_passed when every
failure is a known one and the tree has no uncommitted tracked changes; report what it printed. Never edit known_failures.txt.
Nothing else.
