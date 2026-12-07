"""(c157) A witness can discuss what this person actually told them about an inspected source."""
import sys
from copy import deepcopy
from types import SimpleNamespace as NS

sys.path.insert(0, ".")
import config
from llm.contracts import ActionPlan
from scenes import investigation
from engine import ledger


class Store:
    def __init__(self, entity):
        self.entity = deepcopy(entity)

    def interview_features(self, contacts):
        return [deepcopy(self.entity)] if self.entity.data["interview_contact"] in contacts else []

    def load_entity(self, ref):
        return deepcopy(self.entity) if ref == self.entity.ref else None

    def save_entity(self, entity):
        self.entity = deepcopy(entity)


source = NS(ref="feature:mill:weight", kind="feature", state="seen", place="mill", name="weighing stone",
            data={"interview_contact": "clerk", "observations": {"guest": {"text": "The stone weighs half a pound.", "minute": 61}}})
store = Store(source)
contact = NS(id="clerk", name="Adra", label=lambda _: "the clerk", gone=False)
ws = NS(store=store, acting="guest", present=[contact], minutes=82, partner=contact)
ws.player_of = lambda actor: NS(location="mill")
config.INVESTIGATION_EVIDENCE = True
offered = investigation.sources(ws, "guest")
assert source.ref in offered and not investigation.sources(ws, "other")
schema = investigation.contract(ActionPlan, offered)
words = "I weighed the stone. It comes up half a pound."
raw = f'I tell the clerk, "{words}"'
def read(meaning, quote=words, target="clerk", kind="talk"):
    plan = schema.model_validate({"actions": [{"kind": kind, "target": target, "speech": words}],
        "evidence": [{"source": source.ref, "meaning": meaning, "spoken": quote, "to": target}]})
    investigation.bind(plan.actions, plan.evidence, offered, raw, ws.acting, ws.partner.id)
    return plan.actions[0]

act = read("present")
clipped = read("present")
clipped._presented_observation = None
denial = "Clerk, if I said " + words + " I would be lying."
investigation.bind([clipped], [investigation.Reference(source=source.ref, to="clerk", spoken=words, meaning="present")],
                   offered, denial, ws.acting, ws.partner.id)
assert not investigation.address(ws, "guest", contact, clipped, words), "a conditional became firsthand testimony"
quoted_denial = f'Adra, do not ascribe these words to me: "{words}" Someone else said that.'
investigation.bind([clipped], [investigation.Reference(source=source.ref, to="clerk", spoken=words, meaning="present")],
                   offered, quoted_denial, ws.acting, ws.partner.id)
assert not investigation.address(ws, "guest", contact, clipped, words), "a quotation lost its attribution"
reference = investigation.Reference(source=source.ref, to="clerk", spoken=words, meaning="present")
lean = f'I lean closer and whisper, "{words}"'
asked = []
def read_frame(raw, spoken, frame):
    asked.append((raw, spoken, frame))
    return True
investigation.bind([clipped], [reference], offered, lean, ws.acting, ws.partner.id, confirm=read_frame)
assert asked == [(lean, words, "I lean closer and whisper")] and clipped._presented_observation
investigation.bind([clipped], [reference], offered, lean, ws.acting, ws.partner.id, confirm=lambda *_: False)
assert not clipped._presented_observation
assert not investigation.address(ws, "stranger", contact, act, words)
assert not investigation.address(ws, "guest", NS(id="wrong"), act, words)
assert not investigation.address(ws, "guest", contact, read("present", quote="half a pound"), words)
assert not investigation.address(ws, "guest", contact, read("present", kind="look"), words)
assert not investigation.address(ws, "guest", contact, read("revisit"), words)
ledger.add("found", say="A private observation.", visible_to=["character:guest"])
ledger.add("found", say="A public event.")
assert ledger.decided("npc:clerk") == ["A public event."]
assert ledger.decided("character:guest") == ["A private observation.", "A public event."]
assert not investigation.address(ws, "guest", contact, act, "")
assert not store.entity.data["observations"]["guest"].get("interview")
brief = investigation.address(ws, "guest", contact, act, words)
assert words in brief and "The stone weighs half a pound." not in brief
saved = deepcopy(store.entity.data["observations"]["guest"]["interview"])
assert saved["contact"] == "clerk" and saved["minute"] == 82 and saved["said"] == words
ws.minutes += 35
investigation.address(ws, "guest", contact, act, words)
assert saved == store.entity.data["observations"]["guest"]["interview"]
correction = "I need to correct that. I did not see a unit marked on the stone."
amended = schema.model_validate({"actions": [{"kind": "talk", "target": "clerk", "speech": correction}],
                                "evidence": [{"source": source.ref, "meaning": "present", "spoken": correction, "to": "clerk"}]})
investigation.bind(amended.actions, amended.evidence, offered, correction, ws.acting, "")
assert investigation.address(ws, "guest", contact, amended.actions[0], correction)
assert correction in investigation.address(ws, "guest", contact, read("revisit"), words)
config.INVESTIGATION_EVIDENCE = False
offered = investigation.sources(ws, "guest")
assert words in investigation.address(ws, "guest", contact, read("revisit"), words)
assert not investigation.address(ws, "guest", contact, read("present"), words)
store.entity.data["interview_contact"] = "elsewhere"
assert not investigation.address(ws, "guest", contact, read("revisit"), words)
print("PASS grounded presentation, actor and addressee, remembered words, replay and disabled enrollment")
