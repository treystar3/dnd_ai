"""(c165) A fresh interpretation-model call checks the viewer's page without changing it."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import page_helper as helper


def check(name, value):
    if not value:
        raise AssertionError(name)
    print("ok   " + name)


def rejects(function, *args):
    try:
        function(*args)
    except ValueError:
        return True
    return False


card = dict(id="bell/9", actor_id="apprentice", recipient_id="sister",
            facts={"bell.heard": "Through the door you heard the bell toll once."},
            page="The bell tolled twice. A ribbon of sound curled under the door.")
finding = dict(kind="conflict", quote="tolled twice", evidence=["bell.heard"],
               reason="Two audible strikes conflict with the single recorded toll.")
verdict = dict(verdict="conflict", findings=[finding])


from unittest.mock import patch
from unittest.mock import Mock
from llm import backend
from llm.errors import LLMError

seen = []


def fresh_call(task, system, user, schema, **options):
    seen.append(json.loads(user))
    check("one advisory call outside the action transaction",
          task == "canon_check" and options["outside"] and options["retries"] == 0)
    if len(seen) == 2:
        raise LLMError("reader stopped")
    return schema.model_validate(verdict)


with TemporaryDirectory() as temp:
    root = Path(temp)
    source = root / "cards.jsonl"
    out = root / "review.jsonl"
    rows = [card, dict(card, id="bell/10", recipient_id="visitor")]
    original = "".join(json.dumps(row) + "\n" for row in rows)
    source.write_bytes(original.encode())
    with patch.object(helper, "generate", side_effect=fresh_call):
        helper.review_file(source, out, {"source": "test", "model": "fixture"})
    results = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    check("each call only sees its own viewer, exact page and facts",
          seen[0] == {k: card[k] for k in ("actor_id", "recipient_id", "facts", "page")}
          and len(seen) == 2 and seen[1]["recipient_id"] == "visitor")
    check("a model failure is counted as unassessed", [r["status"] for r in results] == ["conflict", "unassessed"])
    check("findings retain evidence, identity, cost and the source card digest",
          results[0]["findings"] == [finding] and results[0]["model"]["model"] == "fixture"
          and results[0]["elapsed_s"] >= 0 and len(results[0]["card_sha256"]) == 64)
    check("input stays byte-identical and results cannot silently overwrite it", source.read_bytes() == original.encode())
    try:
        helper.review_file(source, source, {})
    except FileExistsError:
        pass
    else:
        raise AssertionError("overwrote source")
    check("no exact span means no usable finding", rejects(helper.validated, card, dict(verdict, findings=[dict(finding, quote="three tolls")])))
    check("fabricated evidence IDs and unsupported clean passes fail",
          rejects(helper.validated, card, dict(verdict, findings=[dict(finding, evidence=["private.note"])]))
          and rejects(helper.validated, card, dict(verdict="clear", findings=[finding])))
    check("insufficient evidence stays distinct from contradiction",
          helper.validated(card, dict(verdict="insufficient", findings=[dict(finding, kind="insufficient", evidence=[])]))["verdict"] == "insufficient"
          and rejects(helper.validated, card, dict(verdict, findings=[dict(finding, evidence=[])])))
    check("private input fields cannot become fact evidence", rejects(helper.Card.model_validate, dict(card, key="secret")))
    check("a clean reading carries no objections", helper.validated(card, dict(verdict="clear", findings=[]))["verdict"] == "clear")
    with patch.object(helper, "generate") as calls:
        for missing in (dict(card, page=""), dict(card, facts={})):
            check("missing coverage stays unassessed", helper.review(helper.Card(**missing), {})["status"] == "unassessed")
        calls.assert_not_called()
    source.write_text(original + json.dumps(card) + "\n", encoding="utf-8")
    rejected = root / "duplicate.jsonl"
    with patch.object(helper, "generate", return_value=helper.PageReading(**verdict)):
        check("duplicate cards cannot publish partial results",
              rejects(helper.review_file, source, rejected, {}) and not rejected.exists())

previous = backend.source()
native = Mock()
with patch("llm.runtime.attach", return_value=native) as get_source, patch("approaches.check_attached",
           return_value={"chat": {"model_path": "/models/game-weights.gguf"}}):
    with helper.attached(Path("stub-run")) as identity:
        check("only the verified native source supplies the checker", backend.source() is native
              and identity == {"source": "llama.cpp", "model": "game-weights.gguf"})
    check("the original backend is restored", backend.source() is previous)
    native.close.assert_called_once()
