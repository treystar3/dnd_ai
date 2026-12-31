"""(f1218) A question aside (llm/gateway.py aside): one the turn does not hang on, answered in a schema's form or as one of a few answers
with the odds of each. It is asked only on a background lane, and is in no budget, tally, call log or list of fallbacks. A request that
asks for no pick is sent, fingerprinted and handed to a stand-in as it always was.
Run: python tools/sim/aside_1218_test.py"""
import sys

sys.path.insert(0, ".")
import simlib

simlib.quiet_console()
import config
from core import paths
from llm import backend, gateway, llama, sampling
from llm.errors import Failure

bad = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


YES_NO = 'root ::= "yes" | "no"'
ASKED = []


def answer(**k):
    ASKED.append(k)
    if k.get("pick"):
        return backend.Reply(text="yes", odds={"yes": -0.1, " no": -2.5})
    return backend.Reply(text='{"words": "a loaf"}')


def ask(**k):
    with backend.lane("background", session="here"):
        return gateway.aside("story_read", "You read.", "Is it so?", **k)


undo = backend.use(backend.StandIn(chat=answer))
log = paths.written(config.LOG_PATH)
before = (dict(gateway.TALLY), len(gateway.OUTCOMES), list(gateway.FALLBACKS), log.read_text(encoding="utf-8") if log.exists() else "")
try:
    got = ask(pick=YES_NO)
    check("one of a few answers comes back with its odds", got.text == "yes" and got.odds == {"yes": -0.1, " no": -2.5}, got)
    check("...and the source was told what it may pick from", ASKED[-1].get("pick") == YES_NO, ASKED[-1])
    got = ask(schema={"title": "Told", "type": "object", "properties": {"words": {"type": "string"}}}, max_tokens=50)
    check("an answer in a schema's form", got.text == '{"words": "a loaf"}' and ASKED[-1]["format"]["title"] == "Told" and "pick" not in ASKED[-1], ASKED[-1])
    try:
        gateway.aside("story_read", "You read.", "Is it so?", pick=YES_NO)
        check("never asked in the turn's own lane", False)
    except RuntimeError as e:
        check("never asked in the turn's own lane", "beside the turn" in str(e), e)
finally:
    undo()
undo = backend.use(backend.StandIn(chat=lambda **k: (_ for _ in ()).throw(ConnectionError("gone"))))
try:
    ask(pick=YES_NO)
    check("a server's failure is the asker's to carry", False)
except Failure as e:
    check("a server's failure is the asker's to carry", e.kind == "server", e.kind)
finally:
    undo()
after = (dict(gateway.TALLY), len(gateway.OUTCOMES), list(gateway.FALLBACKS), log.read_text(encoding="utf-8") if log.exists() else "")
check("no tally, outcome, fallback or row of the call log, answered or failed", before == after)

# ---- the request llama-server is sent, and the one every other call still makes
from pydantic import BaseModel


class Read(BaseModel):
    x: str


plain = backend.ChatRequest([{"role": "user", "content": "u"}], Read, sampling.Sampling(0.4), 60)
pick = backend.ChatRequest([{"role": "user", "content": "u"}], Read, sampling.Sampling(0.0), 4, pick=YES_NO)
b0, b1 = llama.llama_body(plain), llama.llama_body(pick)
check("a pick is sent its grammar and asks for the odds", b1["grammar"] == YES_NO and b1["logprobs"] is True and b1["top_logprobs"] == llama.PICK_ODDS, b1)
check("no other request says a word of it", not {"logprobs", "top_logprobs"} & set(b0) and "pick" not in backend.neutral_request(plain)
      and "pick" not in backend.legacy_kwargs(plain) and backend.neutral_request(pick)["pick"] == YES_NO)
odds = llama.odds_of({"logprobs": {"content": [{"token": "yes", "logprob": -0.2, "top_logprobs": [
    {"token": "yes", "logprob": -0.2}, {"token": " yes", "logprob": -3.0}, {"token": "no", "logprob": -1.9}]}, {"token": "x", "top_logprobs": [{"token": "z", "logprob": 0}]}]}})
check("the odds are the first token's", odds == {"yes": -0.2, " yes": -3.0, "no": -1.9}, odds)
check("a server that gives none gives none", llama.odds_of({}) == {} and llama.odds_of({"logprobs": None}) == {})

print("\n" + ("ALL PASS" if not bad else f"{len(bad)} FAILED: {bad}"))
sys.exit(1 if bad else 0)
