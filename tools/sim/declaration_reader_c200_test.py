"""Actor-visible declaration and direct-offer reads take one call and preserve consequential differences (c200)."""
import json
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
from llm import declaration_graph as reader


def ref(key, name, *aliases):
    return {"key": key, "name": name, "aliases": list(aliases), "uid": "PRIVATE"}


scene = {
    "subjects": [ref("jar", "glazed jar", "jar"), ref("box", "blue box", "box"), ref("seat1", "Mila")],
    "means": [ref("clay", "red clay", "clay"), ref("thread", "linen thread", "thread")],
    "offers": [
        {"subject": "jar", "act": "seal", "property": "tamper_evidence",
         "description": "An opening leaves a visible trace.", "history": "PRIVATE"},
        {"subject": "jar", "act": "open", "property": "open", "description": "Open this container."},
    ],
    "history": "PRIVATE",
}
source = "I seal the jar with clay and thread so I can tell if it was opened."
node = {"refs": list(range(len(reader.phrases(source)))), "act": "seal", "subject": "jar",
        "target": "jar", "means": ["clay", "thread"], "means_words": ["clay", "thread"],
        "method": "seal", "property": "tamper_evidence", "purpose": "A later opening leaves a trace.",
        "actor": "self", "authority": "now", "actor_words": "I"}


def checked(line, nodes, arm="graph", view=scene, scope="enrolled"):
    answer = {"scope": scope, "nodes" if arm == "graph" else "picks": nodes}
    sent = reader.messages(line, view, arm=arm)
    assert [m["role"] for m in sent] == ["system", "user"] and "PRIVATE" not in str(sent)
    payload = json.loads(sent[1]["content"])
    assert payload["source"] == line and payload["wire"] == reader.WIRE_VERSION
    assert payload["offers"][0]["offer"] == "seal/tamper_evidence"

    def generate(task, system, user, schema, **kwargs):
        assert system == sent[0]["content"] and user == sent[1]["content"]
        assert task == "interpret_action" and schema.__name__ == reader.schema(arm).__name__
        doc = schema.model_json_schema()
        assert doc == reader.request_schema(line, view, arm=arm)
        if arm == "graph":
            assert "jar" in doc["$defs"]["GraphNode"]["properties"]["subject"]["enum"]
        else:
            assert "seal/tamper_evidence" in doc["$defs"]["Pick"]["properties"]["offer"]["enum"]
        assert kwargs["temperature"] == kwargs["retries"] == 0 and kwargs["max_tokens"] == 512 and kwargs["outside"]
        return schema.model_validate(answer)

    with patch.object(reader, "generate", side_effect=generate) as model:
        output = reader.read(line, view, arm=arm)
        assert model.call_count == 1
    other = reader.normalize(line, view, answer, arm=arm)
    assert other == output
    return output


good = checked(source, [node])
assert good.scope == "enrolled" and good.nodes[0].words == source
assert good.nodes[0].means == ["clay", "thread"] and good.nodes[0].purpose == node["purpose"]
direct = {"offer": "seal/tamper_evidence", "choice": "do", "method": "seal", "target": "jar",
          "using": ["clay", "thread"], "want": "tamper_evidence", "why": node["purpose"]}
assert checked(source, [direct], "direct").model_dump() == good.model_dump()
assert "refs" not in reader.schema("direct").model_json_schema()["$defs"]["Pick"]["properties"]
assert "node" not in reader.messages(source, scene, arm="direct")[0]["content"]
from llm.llama import grammar_of
for arm, field in (("graph", "nodes"), ("direct", "picks")):
    wire = reader.schema(arm).model_json_schema()
    yes, no = wire["oneOf"]
    assert yes["properties"][field]["minItems"] == 1
    assert no["properties"][field]["maxItems"] == 0 and grammar_of(wire)

for changes in ({"subject": "box"}, {"target": "blue box"}, {"means": ["clay", "clay"]},
                {"means_words": ["clay", "thre"]}, {"actor": "unknown"}, {"method": ""},
                {"refs": [0]}, {"parent": 1}, {"refs": [True]}, {"actor_words": "Mila"},
                {"purpose": " "}, {"property": ""}, {"extra": True}):
    assert checked(source, [dict(node, **changes)]) is None, changes
assert checked(source, [dict(node, method="Seal", target="JAR", means_words=["CLAY", "thread"])]) == good
assert checked(source, [dict(direct, method="Seal", target="JAR", using=["CLAY", "thread"])], "direct") == good
assert reader.fingerprint(source, scene) != reader.fingerprint(source.upper(), scene)
assert checked(source, [dict(direct, offer="open/open", want="tamper_evidence")], "direct") is None
assert checked(source, [dict(direct, target="box")], "direct") is None
for rival, accepted in (("open", True), ("other", True), ("unknown", True),
                        ("tamper_evidence", False), ("noncatalog", False)):
    assert bool(checked(source, [dict(node, rival=rival)])) == accepted
    assert bool(checked(source, [dict(direct, rival=rival)], "direct")) == accepted
for line, actor_words in (("Mila seals the jar with clay and thread.", ""),
                          ("Mila said, ‘I seal the jar with clay and thread.’", "I"),
                          ("I ask Mila to seal the jar with clay and thread.", "I"),
                          ("I will not seal the jar with clay and thread.", "I"),
                          ("Could I seal the jar with clay and thread?", "I")):
    guess = dict(node, actor_words=actor_words, refs=list(range(len(reader.phrases(line)))))
    assert checked(line, [guess]) is None, line
for line, target in (("I seal my bag beside the jar with clay and thread.", "jar"),
                     ("I seal my bag, not the jar, with clay and thread.", "jar")):
    assert checked(line, [dict(node, target=target, refs=list(range(len(reader.phrases(line)))))]) is None

line = "I decorate the jar with clay."
decor = dict(node, refs=[0], act="decorate", property="decoration", purpose="Leave a pattern.",
             means=["clay"], means_words=["clay"], method="decorate")
assert checked(line, [decor]).nodes[0].property == "decoration"
decor_direct = dict(direct, offer="other", method="decorate", using=["clay"], want="decoration", why="Leave a pattern.")
assert checked(line, [decor_direct], "direct").nodes[0].property == "decoration"
assert checked("I greet the cobbler.", [], scope="elsewhere").scope == "elsewhere"
assert checked("I take it.", [], scope="unresolved").scope == "unresolved"

line = "I seal the jar with clay and thread, then open it if I see Mila board."
pieces = reader.phrases(line)
second = next(i for i, words in enumerate(pieces) if "then open" in words)
first = dict(node, refs=list(range(second)))
condition = {"kind": "observe_board", "subject": "seat1", "viewer": "self", "words": "if I see Mila board"}
next_act = {"refs": list(range(second, len(pieces))), "act": "open", "method": "open", "actor": "self",
            "authority": "conditional", "subject": "jar", "target": "", "property": "open", "purpose": "Open the jar.",
            "parent": 0, "relation": "sequence", "condition": condition}
stage = checked(line, [first, next_act]).nodes[1]
assert stage.parent == 0 and stage.condition.subject == "seat1" and stage.condition.viewer == "self"
direct_second = {"offer": "open/open", "choice": "do_if", "method": "open", "target": "", "want": "open",
                 "why": "Open the jar.", "when": condition}
pair = checked(line, [dict(direct, through=second - 1), direct_second], "direct")
assert pair == checked(line, [first, next_act])
for change in ({"kind": "none"}, {"subject": "box"}, {"viewer": "none"}, {"words": "Mila nodded"}):
    assert checked(line, [first, dict(next_act, condition=dict(condition, **change))]) is None
assert checked(line, [dict(first, refs=list(range(len(pieces)))), next_act]) is None
assert checked(line, [first, dict(next_act, subject="box")]) is None

def refs_in(text, view):
    public = json.loads(reader.messages(text, view)[1]["content"])
    return public["subjects"] + public["means"]

crowd = dict(scene, subjects=scene["subjects"] + [ref("watcher" + str(i), "Witness " + str(i)) for i in range(14)])
assert len(refs_in("Look at the jar.", crowd)) == 12
assert any(r["key"] == "watcher13" for r in refs_in("Ask Witness 13 to wait.", crowd))

duplicate = dict(scene, subjects=scene["subjects"] + [ref("second_jar", "spare jar", "jar")])
assert checked(source, [node], view=duplicate) is None
from llm.errors import LLMError
with patch.object(reader, "generate", side_effect=LLMError("unavailable")) as failed:
    assert reader.read(source, scene) is None and failed.call_count == 1
    for invalid in (dict(scene, means=[ref("clay", {"PRIVATE": True})]),
                    dict(scene, subjects=[ref("x" + str(i), str(i)) for i in range(25)])):
        result = reader.read(source, invalid)
        assert result is None or result.scope == "unresolved"
    assert reader.read("!", scene, arm="bad") is None
    assert reader.read("Read " * 3000, scene).scope == "unresolved"
    assert failed.call_count == 1
print("c200 declarations: one local call, public input, bounded scope, source-grounded graph and matched direct offers")
