"""(c170) Each proposed act must answer for its own occurrence and every word that governs it."""
import sys
from dataclasses import FrozenInstanceError
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from engine import candidates
from llm import gbnf
from scenes import compound_routing as reader


people = {"hire:kit": ["Kit"], "potter": ["the potter", "~potter"], "hire:nel": ["Nel"]}
actor = "rhea"
schema = reader.contract_for(tuple(people))
info = dict(actor=actor, people=people, partner="potter")


def part(source, mode, **kwargs):
    return dict(source=source, mode=mode, **kwargs)


def read(raw, rows):
    return reader.bind(raw, schema.model_validate({"parts": rows}), **info)


def check(label, value):
    assert value, label
    print("PASS", label)


mixed = [
    part("Kit may carry the reed basket.", "permission"),
    part("Potter, take my copper buckle.", "act", kind="give", item="copper buckle", to=["potter"]),
]
raw = " ".join(row["source"] for row in mixed)
result = read(raw, mixed)
check("permission grants no deed and the other occurrence owns its recipient and words",
      not result.problem and len(result.actions) == 1 and result.actions[0].kind == "give"
      and result.actions[0]._source_clause == mixed[1]["source"]
      and result.actions[0]._compound.target == "potter" and result.actions[0]._compound.occurrence == 2)
try:
    result.actions[0]._compound.actor = "else"
except FrozenInstanceError:
    pass
else:
    raise AssertionError("bound record is mutable")

spoken = [
    part('I whisper to Kit, "Wait here."', "speech", to=["hire:kit"], hearing="private", speech="Wait here."),
    part('I whisper to Nel, "Wait here."', "speech", to=["hire:nel"], hearing="private", speech="Wait here."),
    part('I call to everyone, "The river is rising."', "speech", to=list(people), hearing="public",
         speech="The river is rising."),
]
result = read(" ".join(r["source"] for r in spoken), spoken)
check("two identical private messages keep separate identities and the one public message has three recipients",
      not result.problem and [s.speech for s in result.actions] == ["Wait here.", "Wait here.", "The river is rising."]
      and [s._compound.audience for s in result.actions] == [("hire:kit",), ("hire:nel",), tuple(people)])
wrong = dict(spoken[0], to=["hire:nel"])
check("a private audience must match its own source", read(wrong["source"], [wrong]).problem)
wrong = dict(spoken[0], hearing="public")
check("an explicit whisper cannot gain public witnesses", read(wrong["source"], [wrong]).problem)
wrong = part('I whisper to Kit, "Nel has the chart."', "speech", to=["hire:nel"], hearing="private",
             speech="Nel has the chart.")
check("mentioning a second listener inside a confidence grants no access", read(wrong["source"], [wrong]).problem)
wrong = part('I whisper to Nel about our party, "The axle is loose."', "speech", to=["hire:nel", "potter"],
             hearing="private", speech="The axle is loose.")
check("an incidental group noun cannot expand a directed confidence", read(wrong["source"], [wrong]).problem)
address = "Potter, Kit, could either of you use this buckle?"
offer = part(address, "offer", to=["potter", "hire:kit"], speech=address, item="buckle")
check("an addressed role and a named companion receive one social offer", not read(address, [offer]).problem)
check("a third person cannot be inserted into two vocatives", read(address, [dict(offer, to=list(people))]).problem)
two = " ".join(r["source"] for r in spoken[:2])
merged = part(two, "speech", hearing="private", speech="Wait here. Wait here.", to=["hire:kit", "hire:nel"])
check("a combined private delivery cannot account for two separate addresses", read(two, [merged]).problem)
asked = part("Then I ask the potter what time the kiln cools.", "speech", to=["potter"], speech="what time the kiln cools?")
result = read(asked["source"], [asked])
check("a copied indirect question uses the original occurrence's punctuation", not result.problem
      and result.actions[0].speech == "what time the kiln cools.")
changed = dict(asked, speech="what time my kiln cools?")
check("a changed pronoun still disputes the reading", read(asked["source"], [changed]).problem)

rows = [
    part("Kit, tend my ankle.", "party", command="tend", to=["hire:kit"], speech="tend my ankle."),
    part('The clerk once said, "Tend my ankle!"', "quote"),
    part("Either of you is welcome to my buckle.", "offer", to=["hire:kit", "potter"], item="buckle"),
    part("I slip a reed through the hinge.", "act", kind="other"),
]
result = read(" ".join(r["source"] for r in rows), rows)
check("only the present request tends, an open offer is social, and a creative method reaches the ruling",
      not result.problem and [s.kind for s in result.actions] == ["talk", "talk", "other"]
      and [s._compound.mode for s in result.actions] == ["party", "offer", "act"]
      and result.actions[0]._compound.command == "tend" and not result.actions[1]._compound.target)

many = [mixed[1], *[part(f"I examine stone {i}.", "act", kind="look") for i in range(1, 16)],
        part("Only in exchange for a blue counter.", "condition", governs=[1])]
result = read(" ".join(r["source"] for r in many), many)
check("the source walk accounts for overflow and binds a late condition to the first transfer",
      not result.problem and len(result.actions) == 15 and result.dropped == (many[-2]["source"],)
      and result.actions[0]._compound.terms == (many[-1]["source"],))
for label, line, rows in (
        ("an intervening material restriction", raw.replace(" Potter,", " Keep it unless paid. Potter,"), mixed),
        ("an omitted suffix", raw + " Unless the road is blocked.", mixed),
        ("invented words", raw, [mixed[0], dict(mixed[1], source="Potter, take the buckle.")]),
        ("unattached condition", raw + " At noon only.", [*mixed, part("At noon only.", "condition", governs=[])]),
        ("a guessed clear target contrary to the addressed role", raw, [mixed[0], dict(mixed[1], to=["hire:kit"])]),
):
    result = read(line, rows)
    check(label + " blocks all actions", result.problem and not result.actions)

returned = [
    part("Potter, could I have the tallow back?", "return", to=["potter"], item="tallow"),
    part("If you give it back, I use it.", "act", kind="use", item="it", item_from="prior_return", after=1, requires="transfer",
         guard="If you give it back", deed="I use it."),
    part("I look around.", "act", kind="look"),
]
result = read(" ".join(r["source"] for r in returned), returned)
check("a confirmed transfer is a prerequisite of use and the independent look has none",
      not result.problem and result.actions[1]._compound.uses_result and [(s._compound.depends_on, s._compound.requires) for s in result.actions]
      == [(0, "none"), (1, "transfer"), (0, "none")])
bad = [returned[0], dict(returned[1], after=3), returned[2]]
check("a future declaration cannot supply a prior result", read(" ".join(r["source"] for r in bad), bad).problem)

check("the shipped native schema converter accepts the dynamic visible IDs", bool(gbnf.grammar(schema.model_json_schema())))
calls = []


def capture(task, system, request, cls, **kwargs):
    assert task == "interpret_action" and kwargs["retries"] == 0
    assert kwargs["max_tokens"] <= candidates.I["plan_answer_tokens"]
    calls.append(request)
    return cls.model_validate({"parts": mixed[1:] if len(calls) == 1 else mixed})


with patch.object(reader, "generate", side_effect=capture):
    result = reader.read(raw, **info, context={"recent": [{"shown": "The bell rang."}]})
check("one disputed read is repaired using the original words and missing portion", not result.problem and len(calls) == 2
      and "The bell rang." in calls[0] and mixed[0]["source"] in calls[1])
calls.clear()
with patch.object(reader, "generate", return_value=schema.model_validate({"parts": mixed[1:]})) as send:
    result = reader.read(raw, **info, context={})
check("after two incomplete readings the player retains control of every deed", result.problem and not result.actions
      and send.call_count == 2)

for command, words in [("hold", "Kit, wait outside."), ("follow", "Kit, come with me.")]:
    row = part(words, "party", command=command, to=["hire:kit"], speech=words[5:])
    result = read(words, [row])
    check("a direct party " + command + " has its own command", not result.problem and result.actions[0]._compound.command == command)
for text, row in [
        ('I say just to Kit, "Bring the sail."', part('I say just to Kit, "Bring the sail."', "speech", hearing="public",
                                                    to=["hire:kit"], speech="Bring the sail.")),
        ("Whichever of you wants it, take my copper buckle.", part("Whichever of you wants it, take my copper buckle.",
                                                                  "act", kind="give", to=["potter"], item="copper buckle")),
        ("If I am paid first. Potter, take my buckle.", None),
]:
    rows = [row] if row else [part("If I am paid first.", "context"),
                              part("Potter, take my buckle.", "act", kind="give", to=["potter"], item="buckle")]
    result = read(text, rows)
    check("unjustified public delivery, open transfer or unbound leading condition is disputed", result.problem and not result.actions)
row = part('I say to everyone, "Keep watch."', "speech", to=["hire:kit"], hearing="public", speech="Keep watch.")
check("group address does not secretly select a single addressee", read(row["source"], [row]).problem)
row = part("I press the hinge with my thumb, if the latch lifts.", "act", kind="other")
check("a creative physical method cannot bypass its own condition", read(row["source"], [row]).problem)
unknown = part("I give the last spindle to the other one.", "act", kind="give", item="spindle", to=[])
result = read(mixed[1]["source"] + " " + unknown["source"], [mixed[1], unknown])
check("an unchosen recipient after a complete gift belongs to the second step", not result.problem
      and result.actions[0]._compound.target == "potter" and result.actions[1]._compound.requires == "unresolved")
row = part("I pay for a room.", "act", kind="buy", detail={"ware": "room"})
result = read(row["source"], [row])
check("ordinary owning systems receive normal action fields", not result.problem and result.actions[0].ware == "room")
term = "provided the lot comes in at fourteen copper or less"
buy = part("I buy both rolls " + term, "act", kind="buy", detail={"ware":"roll"}, count=2,
           price_relation="at_most", price_words=term, price_amount="fourteen copper")
result = read(buy["source"], [buy])
check("a maximum in the player's wording yields a total for the independent purchase owner to check",
      not result.problem and result.actions[0]._compound.price_copper == 14)
for value in ["two copper", "four", "ten copper"]:
    wrong = dict(buy, price_amount=value)
    check("another amount cannot become the current budget", read(wrong["source"], [wrong]).problem)
minimum = "I only proceed if the seller gets at least fourteen copper."
minimum_read = part(minimum, "act", kind="buy", requires="unresolved",
                    guard="if the seller gets at least fourteen copper", deed="I only proceed")
check("a minimum with no proven maximum leaves the financial ruling unresolved",
      read(minimum, [minimum_read]).actions[0]._compound.requires == "unresolved")
