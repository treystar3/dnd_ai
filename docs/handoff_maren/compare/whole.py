"""A recording replayed in a tree to its end, the state after each input kept instead of compared: what is left is compared as ever (each
request, each word shown, each outcome, each operation). whole.py ROOT NAME OUT [loose]"""
import json, os, sys, pickle, tempfile
from pathlib import Path
root, name, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
root, out, W = root.resolve(), str(Path(out).resolve()), tempfile.mkdtemp()
os.environ["MERAVIA_SAVES"], os.environ["MERAVIA_LOGS"] = W + "/saves", W + "/logs"
sys.path.insert(0, str(root)); os.chdir(root)
from tools import rerun
from storage import statehash
folder = root / "data/replay/sessions" / name
turns = [json.loads(l) for l in (folder / "turns.jsonl").read_text().splitlines()]
from engine import recording
class Anything:
    def __eq__(self, other): return True
    def __ne__(self, other): return False
dumps, words = [], []
told = recording.told_words
def told_words(*a, **k):
    words.append(told(*a, **k))
    return words[-1]
recording.told_words = told_words
def digest(store=None, dumped=None):
    d = json.loads(json.dumps(statehash.dump(store), default=str))
    d["the words shown"] = list(words)
    words.clear()
    dumps.append(d)
    return turns[len(dumps) - 1]["state"]
statehash.digest = digest
load = rerun.load
def loaded(*a, **k):
    rec = load(*a, **k)
    for t in rec["turns"]: t["shown"] = Anything()
    return rec
rerun.load = loaded
if sys.argv[4:] == ["loose"]:                    # a request in other words is served all the same, and the replay goes on
    class Same(str):
        def __eq__(self, other): return True
        def __ne__(self, other): return False
    recording.request_hash = lambda k: Same()
got = rerun.replay(folder)
print(root.name, name, "matched but for the state", got["matched"], "of", got["of"], "calls", got["calls"], "of", got["recorded_calls"], "parted:", str(got["parted"])[:400], file=sys.stderr)
pickle.dump(dumps, open(out, "wb"))
