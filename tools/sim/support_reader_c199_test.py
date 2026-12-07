"""A proposed physical interpretation must account for the source before seeing an engine menu."""
import json
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
from llm import support_reader as reader
from llm.errors import LLMError


scene = {"name": "slate shelf", "aliases": ["shelf"], "materials": [{"name": "oak spar", "good": "oak"}]}
source = "I wedge my oak spar under the shelf, but keep the spar loose."
attempt = {"words": "I wedge my oak spar under the shelf,", "stance": "attempt", "method": "wedge",
           "agent": "self", "actor_words": "I",
           "target": "shelf", "means": "oak spar", "site": "slate shelf", "good": "oak",
           "intent": "put the spar beneath the shelf to bear weight", "limitations": []}
limit = {"words": "but keep the spar loose.", "stance": "prohibit", "method": "keep", "target": "spar",
         "means": "", "site": "", "good": "", "intent": "retain the ability to remove it",
         "limitations": ["keep the spar loose"]}
work = {"mode": "reinforce", "mechanism": "structural_brace", "evidence": [0, 1],
        "target": "shelf", "site": "slate shelf", "means": "oak spar", "good": "oak", "goal": "improve",
        "limitations": ["keep the spar loose"]}
hold = dict(work, mode="withhold", mechanism="other")


def call(fn, args, answer, **kwargs):
    def answer_model(task, system, user, schema, **settings):
        assert task == "interpret_action" and settings["retries"] == 0 and settings["outside"]
        assert 0 < settings["max_tokens"] <= 2048
        assert "secret_fact" not in user and "secret_fact" not in system
        assert json.loads(user)["source"] == args[0]
        if fn is reader.read:
            contract = json.dumps(schema.model_json_schema())
            assert all(word not in (system + user + contract) for word in ("structural_brace", "tension_binding", "test_capacity"))
        return schema.model_validate(answer, context=settings.get("validation_context"))
    with patch.object(reader, "generate", side_effect=answer_model):
        return fn(*args, **kwargs)


def read(clauses, line=source):
    private = dict(scene, secret_fact="secret_fact", materials=[dict(scene["materials"][0], uid="secret_fact")])
    return call(reader.read, (line, private), {"clauses": clauses})


def options(rows, declaration, line=source, **kwargs):
    return call(reader.options, (line, scene, declaration), {"proposals": rows}, **kwargs)


decl = read([attempt, limit])
assert decl and decl.clauses[0].good == "oak" and decl.clauses[1].limitations == ["keep the spar loose"]
for broken in ([attempt], [limit, attempt], [attempt, attempt, limit],
               [dict(attempt, words=attempt["words"].replace("my ", "")), limit],
               [dict(attempt, words=attempt["words"].upper()), limit],
               [dict(attempt, method="keep"), limit], [dict(attempt, target="he"), limit],
               [dict(attempt, site="other shelf"), limit], [dict(attempt, good="metal"), limit],
               [dict(attempt, means=""), limit], [dict(attempt, target=""), limit],
               [attempt, dict(limit, limitations=["saw it in half"])], [dict(attempt, stance="wish"), limit]):
    assert read(broken) is None, broken

# Identical commands can occur twice; both original occurrences must be covered (c199).
repeat = dict(attempt, words="Wedge the shelf.", method="Wedge", means="", good="", actor_words="")
assert read([repeat, repeat], "Wedge the shelf. Wedge the shelf.")
assert read([repeat], "Wedge the shelf. Wedge the shelf.") is None
assert read([repeat], "Wedge the shelf?") is None

assert [p.mode for p in options([work, hold], decl)] == ["reinforce", "withhold"]
assert len(options([hold], decl)) == 1
assert options([hold], decl, compare=False)[0].limitations == ["keep the spar loose"]
for broken in ([], [work, hold, work, hold], [work, dict(work, evidence=[1, 0])],
               [dict(work, evidence=[True, 0])], [dict(work, evidence=[0, 0])],
               [dict(work, evidence=[2])], [dict(work, evidence=[1])],
               [dict(work, limitations=[])], [dict(work, limitations=["use two spars"])],
               [dict(work, means="spar")], [dict(work, site="north shelf")], [dict(work, good="iron")],
               [dict(work, mode="fly")], [dict(work, goal="success")]):
    assert options(broken, decl) is None, broken
assert options([work, hold], decl, compare=False) is None

aliased = read([dict(attempt, site="SHELF", good="Oak Spar"), limit])
assert aliased.clauses[0].site == "slate shelf" and aliased.clauses[0].good == "oak"
aliased_option = options([dict(work, site="SHELF", good="OAK SPAR")], aliased)[0]
assert aliased_option.site == "slate shelf" and aliased_option.good == "oak"
two_materials = dict(scene, materials=scene["materials"] + [dict(name="oak spar", good="other")])
assert call(reader.read, (source, two_materials), {"clauses": [dict(attempt, good="oak spar"), limit]}) is None

budget = dict(limit, words="if I can keep two in reserve.", stance="condition", method="keep",
              target="", means="", intent="keep two spars", limitations=["keep two in reserve"])
qualified = attempt["words"] + " " + budget["words"]
qualified_decl = read([attempt, budget], qualified)
term = dict(words="keep two in reserve", kind="retain_units", amount=2, good="Oak Spar")
offered = dict(work, limitations=budget["limitations"], terms=[term])
parsed_term = options([offered], qualified_decl, qualified)[0].terms[0]
assert (parsed_term.good, parsed_term.amount, parsed_term.kind) == ("oak", 2, "retain_units")
for invalid in (dict(term, words="keep two"), dict(term, amount=1), dict(term, good="iron"),
                dict(term, kind="no_material", amount=1), dict(term, amount=-1)):
    assert options([dict(offered, terms=[invalid])], qualified_decl, qualified) is None, invalid
assert options([dict(offered, terms=[term, term])], qualified_decl, qualified) is None

examine = dict(attempt, words="I watch the shelf without moving anything.", method="watch", means="", good="",
               intent="look for signs of movement", limitations=["without moving anything"])
inquiry = dict(work, mode="observe", mechanism="test_capacity", goal="current_capacity", means="", good="",
               evidence=[0], limitations=examine["limitations"])
unchanged = dict(words="without moving anything", kind="no_change", amount=0, good="")
view = read([examine], examine["words"])
assert options([dict(inquiry, terms=[unchanged])], view, examine["words"])[0].terms[0].kind == "no_change"
assert options([dict(inquiry, terms=[dict(unchanged, amount=1)])], view, examine["words"]) is None

for stance in ("prohibit", "report", "purpose", "condition", "unclear", "inquiry"):
    line = "Would wedging the oak spar under the shelf help?"
    clause = dict(attempt, words=line, stance=stance, method="wedging", actor_words="")
    read_back = read([clause], line)
    mistaken = dict(work, evidence=[0], limitations=[])
    assert options([mistaken], read_back, line) is None, stance
    assert options([dict(mistaken, mode="withhold", mechanism="other")], read_back, line)[0].mode == "withhold"

with patch.object(reader, "generate", side_effect=LLMError("gateway unavailable")):
    assert reader.read(source, scene) is None
    assert reader.options(source, scene, decl) is None
with patch.object(reader, "generate") as model:
    assert reader.options(source + " Stop.", scene, decl) is None
    assert not model.called

def owned(line, method, actor, *, agent="self"):
    return reader.owns_attempt(reader.Clause(**dict(attempt, words=line, method=method,
                                                   actor_words=actor, agent=agent)))


for line, method, actor in [
        ("I wedge my oak spar under the shelf.", "wedge", "I"),
        ("I'll wedge my oak spar under the shelf.", "wedge", "I"),
        ("With my oak spar, I gently wedge the shelf.", "wedge", "I"),
        ("Using my oak spar, wedge the shelf.", "wedge", ""),
        ("Please wedge my oak spar under the shelf.", "wedge", ""),
        ("Wedge my oak spar under the shelf.", "Wedge my oak spar", "")]:
    assert owned(line, method, actor), line
for line, method, actor in [
        ("Mira wedges my oak spar under the shelf.", "wedges", ""),
        ("Mira wedges my oak spar under the shelf.", "Mira wedges", ""),
        ("Mira wedges my oak spar under the shelf.", "wedges", "Mira"),
        ("Mira, wedge my oak spar under the shelf.", "wedge", ""),
        ("Wedge my oak spar under the shelf, Mira.", "Wedge", ""),
        ("She wedges the shelf with my oak spar.", "wedges", "my"),
        ("I ask Mira to wedge the shelf with my oak spar.", "wedge", "I"),
        ("I ask Mira to wedge the shelf with my oak spar.", "ask", "I"),
        ("I let Mira wedge the shelf with my oak spar.", "let", "I"),
        ("I have Mira wedge the shelf with my oak spar.", "have", "I"),
        ("I wedge it if Mira will wedge the shelf.", "wedge the shelf", "I"),
        ("Mira says I wedge the shelf with my oak spar.", "wedge", "I"),
        ("I wedge my oak spar under the shelf.", "wedge", ""),
        ("Iris wedges the shelf with my oak spar.", "wedges", "I")]:
    assert not owned(line, method, actor), line
assert not owned("I wedge the shelf with my oak spar.", "wedge", "I", agent="unknown")
assert not owned("I wedge the shelf with my oak spar.", "wedge", "I", agent="other")
other = "Mira wedges my oak spar under the shelf."
misread = read([dict(attempt, words=other, method="wedges", actor_words="", stance="attempt")], other)
assert options([dict(work, evidence=[0], limitations=[])], misread, other) is None
print("PASS complete source occurrences, public referents, negative readings, constrained comparisons and unavailable calls")
