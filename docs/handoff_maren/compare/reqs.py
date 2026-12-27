"""Every request a recording's replay makes in a tree, as text: reqs.py ROOT NAME OUT (loose: a request in other words is served all the same)."""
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
class Anything:
    def __eq__(self, o): return True
    def __ne__(self, o): return False
n, asked = [0], []
def digest(store=None, dumped=None):
    n[0] += 1
    return turns[n[0] - 1]["state"]
statehash.digest = digest
load = rerun.load
def loaded(*a, **k):
    rec = load(*a, **k)
    for t in rec["turns"]: t["shown"] = Anything()
    return rec
rerun.load = loaded
from engine import recording
real = recording.request_hash
rows = []
def request_hash(k):
    rows.append((k.get("schema", ""), json.dumps(k.get("messages"), ensure_ascii=False, default=str), real(k)))
    return Same()
class Same(str):
    def __eq__(self, o): return True
    def __ne__(self, o): return False
recording.request_hash = request_hash
got = rerun.replay(folder)
print(root.name, name, got["matched"], "of", got["of"], "calls", got["calls"], "parted", str(got["parted"])[:300], file=sys.stderr)
pickle.dump(rows, open(out, "wb"))
