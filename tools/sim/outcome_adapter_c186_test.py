"""A different first reader still sends the original submission through the game's normal action checks."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools" / "action_inference.py"


def deed(words, effect, who="self", timing="now"):
    return dict(words=words, effect=effect, timing=timing, who=who, target="", listener="", amount=0,
                condition="", price_words="")


with TemporaryDirectory() as temp:
    scratch = Path(temp)
    files = [scratch / (name + ".json") for name in ("frozen", "staging", "answers")]
    wait = "I wait four minutes."
    other = "My sister practices her lullaby."
    mixed = "I wait three minutes. My sister practices her lullaby."
    order = "I buy two trail rations"
    terms = {"ceiling_ok":"if the total is at most thirty copper", "ceiling_low":"if the total is at most twenty copper"}
    inputs = dict(waiting=wait, not_mine=other, partial=mixed, **{key: order + " " + term + "." for key, term in terms.items()})
    scene = dict(location="trading_square", minutes=120, seed=88)
    fixtures = {k: dict(scene=scene, responses={"AuditMeaning":{"meaning":"Read the current player's own choice."},
                                               "AuditVerdict":{"matches":True}}) for k in inputs}
    answers = {"r0001.1":{"deeds":[deed(wait, "wait")]},
               "r0002.1":{"deeds":[deed(other, "other", who="other", timing="reported")]},
               "r0002.2":{"actions":[{"kind":"look"}]},
               "r0003.1":{"deeds":[deed("I wait three minutes.", "wait"), deed(other, "other", who="other", timing="reported")]},
               "r0003.2":{"actions":[{"kind":"look"}]}}
    for index, (key, term) in enumerate(terms.items(), 4):
        fixtures[key]["scene"] = dict(scene, partner_ware="flour", coins=550)
        price = term.partition("at most ")[2]
        fixtures[key]["responses"]["PurchaseDeclaration"] = dict(authorized=True, order=order, lot="two trail rations",
            question="", restrictions=[dict(source=term, kind="maximum", amount=price)], clauses=[])
        purchase = dict(deed(inputs[key], "acquire", timing="conditional"), target="g0", amount=2,
                        price_words=price, condition=term)
        answers[f"r{index:04}.1"] = {"deeds":[purchase]}
    misleading = "My sister waits nine minutes."
    inputs.update(wrong_actor=misleading, omitted=mixed)
    fixtures.update(wrong_actor=fixtures["not_mine"], omitted=fixtures["partial"])
    answers.update({"r0006.1":{"deeds":[deed(misleading, "wait")]}, "r0006.2":{"actions":[{"kind":"look"}]},
                    "r0007.1":{"deeds":[deed("I wait three minutes.", "wait")]}, "r0007.2":{"actions":[{"kind":"look"}]}})
    documents = [dict(version=1, cases=[dict(id=k, player=v, domain="unseen", expected="private 30617") for k,v in inputs.items()]),
                 dict(version=1, cases=fixtures), dict(answers=answers)]
    for file, obj in zip(files, documents):
        file.write_text(json.dumps(obj), encoding="utf-8")
    out = scratch / "report"
    run = subprocess.run([sys.executable, str(TOOL), str(files[0]), "--fixtures", str(files[1]), "--out", str(out),
                          "--reader", "supplied", "--answers", str(files[2]), "--interpretation", "outcomes",
                          "--purchase-authority", "on"],
                         cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace")
    assert run.returncode == 0, run.stderr + run.stdout
    for key in inputs:
        result = json.loads((out / f"{key}.json").read_text(encoding="utf-8"))
        path, = result["interpretations"]
        assert path["outcome"]["deeds"] and "private 30617" not in json.dumps(result["calls"])
        assert path["raw"][0]["schema"] == "OutcomeReading" and path["raw"][0]["reply"]
        assert result["after"] == result["reopened"]
        if key == "waiting":
            assert path["origin"] == "outcomes" and path["lowered"][0]["wait_minutes"] == 4, path
            assert result["reopened"]["minutes"] == 124, result["reopened"]
        elif key in terms:
            assert path["origin"] == "outcomes" and path["lowered"][0]["kind"] == "buy", path
            assert result["reopened"]["coins"] == (520 if key == "ceiling_ok" else 550), result["input_outcome"]
        else:
            assert path["origin"] == "ordinary_fallback" and path["reason"], path
            assert result["reopened"]["minutes"] == 122, result["reopened"]
        primary = [c["title"] for c in result["calls"] if c["primary"]]
        assert primary[0] == "OutcomeReading" and (len(primary) == 1 if path["origin"] == "outcomes" else "ActionPlan" in primary)
        assert any(c["task"] != "interpret_action" for c in result["calls"]), key
    assert json.loads((out / "run.json").read_text(encoding="utf-8"))["interpretation"] == "outcomes"
    service = "I ask you to wrap my own trail ration."
    second = dict(waiting=wait, work=service, omitted=mixed)
    preview_files = [dict(version=1, cases=[dict(id=k, player=v, domain="unseen", expected="private") for k,v in second.items()]),
                     dict(version=1, cases={k: dict(fixtures["not_mine"], scene=dict(scene, partner_ware="flour", coins=550))
                                            for k in second}),
                     dict(answers={"r0001.1":{"picks":[dict(pick="wait", through=1, mode="now", who="self", n=4)]},
                                   "r0002.1":{"picks":[dict(pick="service_p0", through=1, mode="now", who="self", n=0, to="p0")]},
                                   "r0003.1":{"picks":[dict(pick="wait", through=1, mode="now", who="self", n=3)]},
                                   "r0003.2":{"actions":[dict(kind="look")]}})]
    for file, obj in zip(files, preview_files):
        file.write_text(json.dumps(obj), encoding="utf-8")
    out = scratch / "preview"
    run = subprocess.run([sys.executable, str(TOOL), str(files[0]), "--fixtures", str(files[1]), "--out", str(out),
                          "--reader", "supplied", "--answers", str(files[2]), "--interpretation", "previews",
                          "--purchase-authority", "on"], cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace")
    assert run.returncode == 0, run.stderr + run.stdout
    for key in second:
        result = json.loads((out / f"{key}.json").read_text(encoding="utf-8"))
        path, = result["interpretations"]
        assert path["raw"][0]["schema"] == "PreviewReading" and json.loads(path["raw"][0]["reply"])["picks"]
        assert result["after"] == result["reopened"] and result["reopened"]["coins"] == 550
        if key == "omitted":
            assert path["origin"] == "ordinary_fallback" and path["outcome"] is None
        else:
            assert path["origin"] == "previews" and path["outcome"]["deeds"][0]["words"] == second[key]
            if key == "waiting":
                assert result["reopened"]["minutes"] == 124
            else:
                assert path["lowered"][0]["kind"] == "talk" and path["lowered"][0]["target"]
print("PASS typed and unsupported first-read paths, mixed-plan fallback, provenance and normal reopened state")
