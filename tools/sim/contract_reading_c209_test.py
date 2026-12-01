"""Semantic occurrences keep their exact source, public roles and future/conditional authority (c209)."""
import copy
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
if __name__ == "__main__":
    scratch = tempfile.TemporaryDirectory(prefix="meravia_contract_reading_c209_")
    for name in ("MERAVIA_SAVES", "MERAVIA_LOGS"):
        os.environ[name] = str(Path(scratch.name) / name)
from llm import action_reading as reader

PEOPLE = {"person1": reader.Person("keeper#91", "Néra", "innkeeper", ("néra", "the innkeeper"))}
SUBJECTS = {
    "item1": dict(id="tag#2", label="brass tally", kind="item", incarnation=3, forms=["tally"]),
    "site1": dict(id="door#1", label="shutter", kind="site", incarnation=6, forms=["shutter", "stile", "leaf"],
                  moving_name="leaf", frame_name="stile", motion="swing"),
}
EFFECTS = {
    "FallsOnOpening": dict(event="OpenTransition", result="FallsToFloor", roles=dict(subject="item", support="support")),
    "TravelsOnOpening": dict(event="OpenTransition", result="MovesWithSupport", roles=dict(subject="item", support="support")),
}


def occurrence(raw, parts, *, start=0, method="", activity="", scope="now", grouping="ordered", needs=None):
    row = dict(method=method, activity=activity, scope=scope, audience="ordinary", grouping=grouping, parts=[])
    if needs is not None:
        row["needs"] = needs
    for role, words, *value in parts:
        at = raw.index(words, start)
        start = at + len(words)
        row["parts"].append(dict(role=role, text=words, start=at, end=start, value=value[0] if value else ""))
    return row


def read(raw, *alternatives, subjects=None):
    proposal = reader.ContractReading.model_validate(dict(alternatives=[{"occurrences": a} for a in alternatives]))
    return reader.bind(raw, "seat-A", proposal, PEOPLE, subjects=SUBJECTS if subjects is None else subjects, effects=EFFECTS)


def safe(reading):
    return bool(len(reading.plans) == 1 and all(not o["problem"] for o in reading.plans[0]))


def test():
    raw = "I braid the brass tally at the shutter however suits the job so whenever the shutter arcs outward the tally meets the ground."
    row = occurrence(raw, [("actor","I"), ("method","braid"), ("item","the brass tally","item1"), ("join","at"),
                     ("support","the shutter","site1"), ("delegated","however suits the job","relation"),
                     ("effect","so whenever the shutter arcs outward the tally meets the ground","FallsOnOpening")], activity="position")
    row["effect_basis"] = occurrence(raw, [
        ("link","so whenever"), ("support","the shutter","site1"), ("event","arcs outward","OpenTransition"),
        ("subject","the tally","item1"), ("result","meets the ground","FallsToFloor")],
        start=row["parts"][-1]["start"])["parts"]
    reading = read(raw, [row])
    assert safe(reading), reading
    bound, = reading.plans[0]
    assert bound["actor"] == "seat-A" and bound["source"] == raw and bound["method"] == ""
    assert bound["desired_effect"] == "FallsOnOpening" and bound["relation"] == ""
    assert bound["delegated"] == ["relation"] and bound["roles"] == {"item":"tag#2", "support":"door#1"}
    assert bound["incarnations"] == {"item":3, "support":6}
    for piece in bound["ranges"]:
        assert raw[piece["start"]:piece["end"]] == piece["text"]

    for transform in ("omit", "alias", "offset", "duplicate", "nested", "private", "additional", "wrong_effect", "wrong_subject"):
        other = copy.deepcopy(row)
        text = raw
        if transform == "omit":
            other["parts"].pop(-2)
        if transform == "alias":
            other["parts"][2]["value"] = "tag#2"
        if transform == "offset":
            other["parts"][0]["end"] += 1
        if transform == "nested":
            text = '"' + raw + '"'
            for part in other["parts"]:
                part["start"] += 1
                part["end"] += 1
        if transform == "private":
            other["audience"] = "private"
        if transform == "additional":
            text = raw + " and take my purse"
        if transform == "wrong_effect":
            other["parts"][-1]["value"] = "TravelsOnOpening"
        if transform == "wrong_subject":
            other["effect_basis"][1]["value"] = "unseen-site-42"
        assert not safe(read(text, [other, other] if transform == "duplicate" else [other])), transform

    raw = 'If I see the tally on the floor, tell Néra "It fell." after I inspect the shutter for the tally.'
    inspect = occurrence(raw, [("order","after"), ("actor","I"), ("method","inspect"), ("site","the shutter","site1"),
                        ("join","for"), ("item","the tally","item1")], method="Inspect", start=raw.index("after"))
    speak = occurrence(raw, [("guard","If I see"), ("guard_item","the tally","item1"),
                      ("guard_relation","on the floor","floor"), ("method","tell"), ("target","Néra","person1"),
                      ("words","It fell.")], method="Speak", scope="conditional", needs=1)
    reading = read(raw, [speak,inspect])
    assert safe(reading), reading
    a, b = reading.plans[0]
    assert [a["method"], b["method"]] == ["Inspect","Speak"]
    assert b["guard"] == dict(previous=1, kind="Observed", actor="seat-A", item="tag#2", site="door#1", relation="floor",
                              item_incarnation=3, site_incarnation=6)
    assert b["goal"]["actor"] == "seat-A" and b["goal"]["words"] == "It fell." and b["goal"]["target"] == "keeper#91"
    assert b["goal"]["source"] in b["source"]
    for change in ("wrong predecessor","unscoped","misbound","duplicate","negated","cycle"):
        altered = copy.deepcopy(speak)
        second = copy.deepcopy(inspect)
        text = raw
        if change == "wrong predecessor":
            altered["needs"] = 3
        if change == "unscoped":
            altered["scope"] = "now"
        if change == "misbound":
            altered["parts"][1]["value"] = "site1"
        if change == "duplicate":
            altered["parts"].append(altered["parts"][-1])
        if change == "negated":
            text = raw.replace("If I see", "Unless I")
            altered["parts"][0]["text"] = "Unless I"
        if change == "cycle":
            second["needs"] = 0
        assert not safe(read(text, [altered, second])), change

    raw = "I filigree the shutter without marking the stone."
    unknown = occurrence(raw, [("actor","I"), ("method","filigree"), ("site","the shutter","site1"),
                         ("limit","without marking the stone")], method="Unknown")
    result = read(raw, [unknown])
    assert result.plans and result.plans[0][0]["problem"] and result.plans[0][0]["source"] == raw
    assert result.plans[0][0]["roles"]["site"] == "door#1"
    assert result.plans[0][0]["ranges"][-1]["text"] == "without marking the stone"

    raw = "Inspect the shutter."
    row = occurrence(raw, [("method","Inspect"), ("site","the shutter","site1")], method="Inspect")
    assert safe(read(raw, [row]))
    assert len(read(raw, [row], [copy.deepcopy(row)]).plans) == 1
    malformed = copy.deepcopy(row)
    malformed["parts"].pop()
    assert not safe(read(raw, [row], [malformed]))
    hidden = dict(SUBJECTS, site2=dict(id="side#2", label="shutter", kind="site", forms=(), incarnation=4))
    assert not safe(read(raw, [row], subjects=hidden))
    second = copy.deepcopy(row)
    second["parts"][-1]["value"] = "site2"
    choices = read(raw, [row], [second], subjects=hidden)
    assert len(choices.plans) == 2 and all(not plan[0]["problem"] for plan in choices.plans), choices

    for n in (15, 16):
        raw = "; ".join(["Inspect the shutter"] * n)
        rows = [occurrence(raw, [("method","Inspect"), ("site","the shutter","site1")], method="Inspect",
                           start=i*len("Inspect the shutter; ")) for i in range(n)]
        assert safe(read(raw, rows)) == (n == 15)

    for method, tail, accepted in [
            ("crimp", "", True), ("crimp", " so it stands upright", True), ("position", "", False),
            ("pick up", "", False), ("buy", "", False), ("crimp", " if the innkeeper agrees", False),
            ("crimp", " to pay the innkeeper", False), ("crimp", " so Néra gets it", False)]:
        raw = f"I try to {method} the tally{tail}."
        parts = [("actor","I"), ("attempt","try to"), ("method",method), ("item","the tally","item1")]
        if tail:
            parts.append(("purpose",tail.strip()))
        row = occurrence(raw, parts, method="Unknown", activity="alter_item", scope="attempt")
        bound, = read(raw, [row]).plans[0]
        assert bound["ruling_eligible"] == accepted, (raw, bound)
        assert accepted or bound["problem"]

    raw = 'I play dice with the innkeeper for 7 copper. Then I tell the innkeeper "Well played."'
    wager = occurrence(raw, [("actor","I"), ("method","play dice"), ("join","with"),
                             ("target","the innkeeper","person1"), ("join","for"), ("stake","7 copper")], method="Wager")
    talk = occurrence(raw, [("order","Then"), ("actor","I"), ("method","tell"), ("target","the innkeeper","person1"),
                            ("words","Well played.")], method="Speak", start=raw.index("Then"))
    proposal = read(raw, [wager, talk])
    assert safe(proposal), proposal
    a, b = proposal.plans[0]
    assert a["goal"]["stake"] == 7 and b["goal"]["words"] == "Well played."
    assert a["goal"]["source"] in a["source"] and b["goal"]["source"] in b["source"]

    for position, relation in [("in the gap between the leaf and the stile", "pinched"),
                               ("on the stile", "fixed"), ("on the leaf", "moving"), ("in my hand", "hand")]:
        raw = f'Inspect the shutter. If I see the tally {position}, tell Néra "Ready."'
        inspection = occurrence(raw, [("method","Inspect"), ("site","the shutter","site1")], method="Inspect")
        roles = [("guard","If I see"), ("guard_item","the tally","item1"), ("guard_relation",position,relation),
                 ("method","tell"), ("target","Néra","person1"), ("words","Ready.")]
        talk = occurrence(raw, roles, method="Speak", scope="conditional", needs=0)
        proposal = read(raw, [inspection,talk])
        assert safe(proposal) and proposal.plans[0][1]["guard"]["relation"] == relation, proposal
        bad = copy.deepcopy(talk)
        bad["parts"][2]["value"] = "floor"
        assert not safe(read(raw, [inspection, bad]))

    raw = "Close the shutter after I inspect the tally."
    shut = occurrence(raw, [("method","Close","closed"), ("support","the shutter","site1")], method="MoveClosure")
    inspect = occurrence(raw, [("order","after"), ("actor","I"), ("method","inspect"),
                               ("item","the tally","item1")], method="Inspect")
    ordered = read(raw, [shut, inspect])
    assert safe(ordered) and [r["id"] for r in ordered.plans[0]] == [1,0]
    assert ordered.plans[0][1]["needs"] == 1
    raw = "Close the shutter. I inspect the tally."
    first = occurrence(raw, [("method","Close","closed"), ("support","the shutter","site1")], method="MoveClosure", needs=1)
    second = occurrence(raw, [("actor","I"), ("method","inspect"), ("item","the tally","item1")], method="Inspect")
    assert not safe(read(raw, [first, second]))

    for raw, parts in [
            ("The shutter opens.", [("support","The shutter","site1"), ("method","opens","open")]),
            ("I opened the shutter.", [("actor","I"), ("method","opened","open"), ("support","the shutter","site1")]),
            ("I close the shutter open.", [("actor","I"), ("method","close"), ("support","the shutter","site1"),
                                            ("setting","open","open")])]:
        assert not safe(read(raw, [occurrence(raw, parts, method="MoveClosure")]))


if __name__ == "__main__":
    test()
    print("PASS one contract reader, source scope, public bindings, alternatives and observation edges")
