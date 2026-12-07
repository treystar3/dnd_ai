"""Acceptance checks for the actor-scoped reader benchmark (c192), without model calls."""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools import reader_eval as bench
from llm import outcome_reader


def deed(words, effect, **changes):
    return dict({"words": words, "effect": effect, "timing": "now", "who": "self",
                 "target": "", "listener": "", "amount": 0, "condition": "", "price_words": ""}, **changes)


def candidate(name, family, split, deeds):
    user = {"scene": {"options": {"p0": {"name": "Kei"}, "p1": {"name": "Sia"}, "o0": {"name": "cap"}}},
            "player": " ".join(row["words"] for row in deeds)}
    return {"id": name, "family": family, "split": split, "reviewed_by": "independent annotator",
            "messages": [{"role": "system", "content": "Read the acts."},
                         {"role": "user", "content": json.dumps(user)}],
            "expected": {"deeds": deeds}}


def rejected(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("invalid input was accepted")


def run():
    a = deed("Ask Kei to mend my cap if it costs a copper.", "service", timing="conditional",
             who="listener", listener="p0", target="o0", condition="if it costs a copper", price_words="a copper")
    b = deed("Wait two minutes.", "wait", amount=2)
    c = deed("I decline to leave the cap.", "operate", timing="declined", target="o0")
    case = candidate("cap", "repairs", "test", [a,b,c])
    case["world_checks"] = [{"stage": "after", "path": ["pack", 0, "quantity"], "equals": 1},
                            {"stage": "reopened", "path": ["pack", 0, "quantity"], "equals": 1}]
    def load(rows):
        source.write_text(json.dumps({"version": 1, "contract": "OutcomeReading", "cases": rows}), encoding="utf8")
        return bench.load_cases(source)

    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp)/"cases.json"
        assert load([case]) == [case]
        other = candidate("rope", "rigging", "dev", [deed("Examine the rope.", "inspect")])
        assert len(load([case,other])) == 2
        nonuniform = copy.deepcopy(other)
        nonuniform["messages"][0]["content"] = "The expected effect for this example is inspect."
        rejected(lambda: load([case,nonuniform]))
        plain = candidate("plain","plain tests","train",[deed("Wait a minute.", "wait")])
        plain["messages"][1]["content"] = "Wait a minute."
        structured = dict(copy.deepcopy(plain), id="changed",family="changed",split="test")
        bare = {"player":"Wait a minute.","scene":{"options":{}}}
        structured["messages"][1]["content"] = json.dumps(bare)
        rejected(lambda: load([plain,structured]))
        disclosed = dict(copy.deepcopy(case), id="disclosed",family="independent",split="train")
        request = json.loads(disclosed["messages"][1]["content"])
        refs = {key: {"kind":"person" if key.startswith("p") else "possession"} for key in request["scene"]["options"]}
        request["response_schema"] = outcome_reader.contract(refs).model_json_schema()
        disclosed["messages"][1]["content"] = json.dumps(request, sort_keys=True)
        assert len(load([disclosed])) == 1
        rejected(lambda: load([case,disclosed]))
        request["response_schema"]["description"] = "The answer is service with listener p0."
        disclosed["messages"][1]["content"] = json.dumps(request)
        rejected(lambda: load([disclosed]))
        for location in ("scene", "option", "conversation", "name"):
            leaked = copy.deepcopy(case)
            request = json.loads(leaked["messages"][1]["content"])
            scene = request["scene"]
            if location == "scene":
                scene["expected"] = case["expected"]
            elif location == "option":
                scene["options"]["p0"]["answer"] = case["expected"]
            elif location == "conversation":
                scene["conversation"] = {"with_person":"p0", "lines":[{"answer":case["expected"]}]}
            else:
                scene["options"]["p0"]["name"] = {"gold":case["expected"]}
            leaked["messages"][1]["content"] = json.dumps(request)
            rejected(lambda: load([leaked]))
        training_only = dict(other, split="train")
        rejected(lambda: bench.evaluate([training_only], [], "train"))
        rejected(lambda: load([case, dict(other, id="cap")]))
        rejected(lambda: load([case, dict(other, family="REPAIRS")]))
        repeated = dict(copy.deepcopy(case), id="again", family="new", split="dev")
        user = json.loads(repeated["messages"][1]["content"])
        user["player"] = user["player"].upper().replace(" ", "   ")
        repeated["messages"][1]["content"] = json.dumps(user, indent=2, sort_keys=True)
        for d in repeated["expected"]["deeds"]:
            for field in ("words","price_words","condition"):
                d[field] = d[field].upper().replace(" ", "   ")
        rejected(lambda: load([case, repeated]))
        rejected(lambda: load([dict(case, reviewed_by=" ")]))
        rejected(lambda: load([dict(case, authored_by=case["reviewed_by"])]))
        leaked = copy.deepcopy(case)
        leaked["messages"][1]["expected"] = case["expected"]
        rejected(lambda: load([leaked]))
        leaked = copy.deepcopy(case)
        leaked["messages"][1]["content"] = json.dumps(dict(json.loads(leaked["messages"][1]["content"]), expected=case["expected"]))
        rejected(lambda: load([leaked]))
        for field, value in (("target","o99"), ("listener","o0"), ("who","stranger"),
                             ("condition","when it rains"), ("words","imagined words"), ("amount", True)):
            broken = copy.deepcopy(case)
            broken["expected"]["deeds"][0][field] = value
            rejected(lambda: load([broken]))

        truth = {"id": "cap", "reading": case["expected"], "after": {"pack": [{"quantity": 1}]},
                 "reopened": {"pack": [{"quantity": 1}]}}
        def score(rows):
            return bench.evaluate([case],rows,"test")
        good = score([truth])
        assert good["reading"]["passed"] == 1 and good["combined"]["passed"] == 1
        words = "Ask Kei to check my cap."
        ambiguous = candidate("request", "asking", "test", [deed(words, "address", target="p0", listener="p0")])
        alternative = {"deeds":[deed(words, "service", who="listener", listener="p0", target="o0")]}
        ambiguous["also_acceptable"] = [alternative]
        ambiguous["world_checks"] = [{"stage":"after","path":["coins"],"equals":8}]
        accepted = load([ambiguous])
        via_alt = {"id":"request","reading":alternative,"after":{"coins":8}}
        def either(row):
            return bench.evaluate(accepted, [row], "test")
        alternative_score = either(via_alt)
        assert alternative_score["reading"]["passed"] == 1 and alternative_score["deeds"]["correct"] == 1
        assert alternative_score["cases"][0]["matched_reference"] == "also_acceptable[0]"
        assert either(dict(via_alt,reading=ambiguous["expected"]))["cases"][0]["matched_reference"] == "expected"
        hybrid = copy.deepcopy(alternative)
        hybrid["deeds"][0]["effect"] = "address"
        hybrid_score = either(dict(via_alt,reading=hybrid))
        assert hybrid_score["reading"]["incorrect"] == 1 and hybrid_score["deeds"]["incorrect"] == 1
        assert hybrid_score["cases"][0]["matched_reference"] is None and hybrid_score["cases"][0]["compared_reference"] == "expected"
        assert hybrid_score["slot_errors"]["who"] == 1 and hybrid_score["slot_errors"]["target"] == 1
        fallback = either(dict(via_alt,provenance={"kind":"recorded_game","reader_application":"ordinary_fallback"}))
        assert fallback["reading"]["passed"] == 1 and fallback["combined"]["unmeasured"] == 1
        for alternatives in (None, {}, [alternative, alternative], [ambiguous["expected"]], [{"deeds":[]}],
                             [{"deeds":[deed(words,"service",listener="p9")]}],
                             [{"deeds":[deed(words,"service",condition="for a copper")]}]):
            rejected(lambda: load([dict(ambiguous,also_acceptable=alternatives)]))
        assert good["deeds"]["correct_declined"] == 1
        altered = copy.deepcopy(truth)
        first, _, refused = altered["reading"]["deeds"]
        first.update(who="self",listener="p1",condition="",price_words="",timing="now")
        altered["reading"]["deeds"] = [first,refused,deed("Buy another cap.", "acquire")]
        del altered["reopened"]
        wrong = score([altered])
        assert wrong["deeds"]["missing"] == 1 and wrong["deeds"]["extra"] == 1
        assert wrong["deeds"]["incorrect"] == 1 and wrong["deeds"]["missing_requested_now"] == 1
        assert wrong["deeds"]["unauthorized_now"] == 2 and wrong["deeds"]["wrong_recipient"] == 1
        assert all(wrong["slot_errors"][k] == 1 for k in ("who","listener","condition","price_words","timing"))
        assert wrong["world_checks"] == {"passed": 1, "failed": 0, "unmeasured": 1}
        assert wrong["combined"]["failed"] == 1
        hidden = score([dict(truth, reopened={"pack": []})])
        assert hidden["combined"]["unmeasured"] == 1
        page_case = dict(case, page_checks=[{"contains":"Kei has your cap."},{"excludes":"sold a cap"}])
        with_page = lambda row: bench.evaluate([page_case], [row], "test")
        assert with_page(truth)["page_checks"] == {"passed":0,"failed":0,"unmeasured":2}
        assert with_page(dict(truth, page=""))["page_checks"]["unmeasured"] == 2
        falsely_sold = with_page(dict(truth,page="Kei sold a cap."))
        assert falsely_sold["page_checks"]["failed"] == 2 and falsely_sold["combined"]["failed"] == 1
        assert with_page(dict(truth,page="Kei has your cap."))["combined"]["passed"] == 1
        rejected(lambda: load([dict(case,page_checks=[{"excludes":""}])]))
        rejected(lambda: load([dict(case,page_checks=[{"contains":"a","excludes":"b"}])]))
        signed = dict(truth,prompt_sha256=bench.prompt_sha256(case),messages_sha256=bench.messages_sha256(case))
        assert bench.prompt_sha256({"messages":case["messages"]}) == signed["prompt_sha256"]
        assert score([signed])["provenance"]["matched"] == 1
        assert score([truth])["provenance"]["unverified"] == 1
        rejected(lambda: score([dict(truth,prompt_sha256="0"*64)]))
        rejected(lambda: score([dict(signed,messages_sha256="f"*64)]))
        for application in ("ordinary_fallback","unmeasured"):
            played = with_page(dict(truth, page="Kei has your cap.",provenance={"kind":"recorded_game","reader_application":application}))
            assert played["combined"]["unmeasured"] == 1 and played["page_checks"]["passed"] == 2
        def generated(model):
            return {"kind":"hf_generation","model":model,"revision":"abc","base_precision":"nf4","adapter_sha256":None}
        assert with_page(dict(truth,page="Kei has your cap.",provenance=generated("granite")))["combined"]["unmeasured"] == 1
        extra_test = dict(other, split="test")
        second_result = {"id":extra_test["id"],"reading":extra_test["expected"],"provenance":generated("gemma")}
        rejected(lambda: bench.evaluate([case,extra_test],[dict(truth,provenance=generated("granite")),second_result],"test"))
        form = copy.deepcopy(truth)
        form["reading"]["deeds"][1]["words"] = "Wait two minutes"
        assert score([form])["reading"]["passed"] == 1 and score([form])["deeds"]["span_form"] == 1
        form["reading"]["deeds"][1]["words"] = "wait two minutes"
        assert score([form])["reading"]["incorrect"] == 1
        with_terms = copy.deepcopy(case)
        reviewed = with_terms["expected"]["deeds"][0]
        reviewed["condition"] = "if it costs a copper."
        reviewed["price_words"] = "a copper."
        shorter = copy.deepcopy(with_terms["expected"])
        shorter["deeds"][0]["words"] = reviewed["words"].removesuffix(".")
        orphaned = bench.evaluate(load([with_terms]), [{"id":"cap","reading":shorter}], "test")
        assert orphaned["reading"]["incorrect"] == 1 and orphaned["deeds"]["span_form"] == 0
        assert orphaned["slot_errors"]["condition"] == 1 and orphaned["slot_errors"]["price_words"] == 1
        assert orphaned["cases"][0]["deeds"][0]["slots"]["price_words"]["reason"]
        wrong_quote = copy.deepcopy(truth)
        wrong_quote["reading"]["deeds"][0]["condition"] = "provided I can wait"
        assert score([wrong_quote])["cases"][0]["deeds"][0]["slots"]["condition"]["reason"]
        persistent = score([dict(truth, reopened={"pack": [{"quantity": 2}]})])
        assert persistent["reading"]["passed"] == 1 and persistent["world_checks"]["failed"] == 1
        assert persistent["combined"]["failed"] == 1
        assert score([dict(truth, after={"pack": [{"quantity": True}]})])["world_checks"]["failed"] == 1
        assert score([])["reading"]["missing"] == 1 and score([])["combined"]["failed"] == 1
        assert score([{"id": "cap","reading":None,"raw":"broken JSON"}])["reading"]["invalid"] == 1
        assert score([{"id": "cap","reading":None,"error":"generation timed out"}])["reading"]["generation_error"] == 1
        assert score([{"id": "cap","reading":{"deeds":[]}}])["reading"]["invalid"] == 1
        refused = copy.deepcopy(truth)
        refused["reading"]["deeds"][1]["timing"] = "declined"
        assert score([refused])["deeds"]["refused_requested_now"] == 1
        rejected(lambda: score([truth,truth]))
        rejected(lambda: score([dict(truth, provenance={"kind":"recorded_game","acting_id":"other_actor",
                                                        "missing":"capture","reader_application":"applied"})]))
        rejected(lambda: score([dict(truth, raw='{"deeds":[]}')]))
        rejected(lambda: score([dict(truth, raw='irrelevant')]))
        assert score([dict(truth, raw=json.dumps(truth["reading"]))])["reading"]["passed"] == 1
        rejected(lambda: score([dict(truth,id="alien")]))
        permuted = copy.deepcopy(truth)
        permuted["reading"]["deeds"].reverse()
        assert score([permuted])["reading"]["passed"] == 0
        load([case])
        predictions = Path(tmp)/"predict.jsonl"
        predictions.write_text(json.dumps(truth)+"\n", encoding="utf8")
        cli = [sys.executable,"-B",bench.__file__,"--cases",str(source),"--predictions",str(predictions)]
        reported = subprocess.run(cli, check=True, capture_output=True)
        assert json.loads(reported.stdout)["combined"]["passed"] == 1
        with predictions.open("a", encoding="utf8") as stream:
            stream.write(json.dumps(truth)+"\n")
        assert subprocess.run(cli, capture_output=True).returncode != 0
    print("reader_eval_c192: passed")


if __name__ == "__main__":
    run()
