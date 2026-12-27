"""her_lines.py TREE OUT: every line written for Maren, read from the tree's own data, in plain words (for blind readers and the owner's list)."""
import re, sys
from pathlib import Path
T, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
sys.path.insert(0, str(T))
from core import yamlio
D = yamlio.safe_load((T / "data/world/mentor.yaml").read_text(encoding="utf-8"))
N = yamlio.safe_load((T / "data/rules/notes.yaml").read_text(encoding="utf-8"))["notes"]
one = lambda x: " ".join(str(x).split())
cap = lambda s: s[:1].upper() + s[1:]
YES, NO = "True", "False"
W = {
 "event": {"approach": "she has just come over to you for the first time", "signed": "you have just joined the guild", "taken": "you have just taken the wolf hunt", "arrived": "you have just come into the wood together",
           "fight": "the fight has just begun", "round": "after a round of the fight", "refused": "you tried something the fight does not allow", "won": "the fight is over", "rested": "you have rested",
           "hall": "you have come into the guild house and she is there", "paid": "you have just been paid"},
 "place": {"street": "in the street", "room": "indoors", "hall": "in the guild house", "wood": "in the wood", "afield": "out of town"},
 "badge": {YES: "you have a badge", NO: "you have no badge"}, "armed": {YES: "with a weapon", NO: "with empty hands"},
 "stage": {"new": "before you have met", "met": "you have met and have no badge", "board": "you are in the guild and the hunt is on the board", "hunt": "on the hunt", "harvest": "the wolves are dead and you are not paid yet", "done": "you have been paid"},
 "fight": {"wolves": "the wolves", "troll": "the troll", NO: "in no fight", "": "in no fight", "other": "some other fight"}, "held": {YES: "she caught a killing blow", "2": "for the second time or more"},
 "handed": {"second": "she has just handed you a second draught", "keepsake": "she has just handed you the carving"}, "draught": {YES: "you carry a healing draught", NO: "you carry no draught"},
 "low": {YES: "you are badly hurt", NO: "you are not badly hurt"}, "told": {}, "first_down": {YES: "you brought the first wolf down"}, "quiet": {YES: "nothing worse happened"},
 "split": {YES: "you go from one wolf to another", NO: "you stay on one"}, "unused": {YES: "you have an ability you are not using", NO: "you use what you have"}, "open": {YES: "you were bitten again and again and never guarded", NO: "you guard, or were hardly bitten"},
 "how": {"flee": "you tried to run"}, "short": {YES: "a wolf was let live", NO: "none is left"}, "alone": {YES: "nobody else fought beside you", NO: "somebody else fought beside you"},
 "phase": {"hurt": "it has just hurt her", "held": "she has it held", "": "at its start"}, "gave_draught": {YES: "you gave her the draught", NO: "you did not give her the draught"}, "troll": {YES: "the troll has come", NO: "before the troll"},
 "desk": {"shut": "the clerk has gone home"}, "owed": {YES: "you have not been paid yet"}, "answered": {"buy": "you told her what you would buy", "brother:3": "three days after you told her what to tell her brother"},
 "paid": {YES: "the hunt is paid", NO: "the hunt is not paid yet"}, "last_day": {YES: "on her last day", NO: "not on her last day"}, "close": {YES: "she trusts you", NO: "she does not trust you yet"}, "days": {"1": "a day or more later"},
 "killed_with": {YES: "an ability brought the first one down"}, "guards": {"2": "you guarded twice or more", "3": "you guarded three times or more", NO: "you never guarded"},
 "touched": {"hardly": "they hardly touched you", "badly": "they hurt you badly"}, "downs": {YES: "she had to catch you", NO: "she never had to catch you"}, "stayed": {YES: "you stayed on one until it dropped"},
 "spared": {YES: "you left a wolf alive"}, "used": {"3": "you used three abilities or more"}, "keepsake": {YES: "she has given you the carving", NO: "she has not given you the carving"}, "posted": {YES: "the hunt is on the board", NO: "the hunt is not on the board"}}
SAID = {"evening": "spoken to you that first evening", "fire": "told you whose sword it was", "floor": "caught you", "open": "spoken of guarding", "split": "spoken of staying on one"}
TITLE = {"meet": "Her first words", "signed": "You have joined the guild", "taken": "You have taken the hunt", "arrive": "Under the first trees", "found": "The wolves come", "floor": "She catches a killing blow", "floor_again": "She catches another",
 "low": "Badly hurt, the draught unopened", "onedown": "The first one is down", "split": "You go from one to another", "unused": "Something you have not used", "open": "You never guard", "no_run": "You try to run", "spared": "A wolf let live",
 "wolvesdown": "The wolves are dead", "troll": "The troll comes", "hurt": "She is hurt", "held": "She has it held", "trolldead": "The troll is dead", "fire": "Whose sword it was", "evening": "The first evening", "parting": "The carving",
 "going": "Her last day", "answered": "Her brother has written back", "bought": "What you were going to buy", "mug": "Another morning at her table", "writing": "The letter she is writing"}
def level(v):
    if isinstance(v, dict): return [f"{k}:{x}" for k, x in v.items()]
    return [str(x) for x in v] if isinstance(v, list) else [str(v)]
def when(c):
    out = []
    for k, v in (c or {}).items():
        if k == "told": out += [("she has not " if x in (False, "False") else "she has ") + SAID[i] for i, x in v.items()]
        else: out.append(" or ".join(W[k].get(x, f"{k} {x}") for x in level(v)))
    return cap("; ".join(out)) if out else "Always"
said = lambda k: "; ".join(k) if isinstance(k, list) else k
o = ["# Every line written for Maren", "", '"She" is Maren and "you" is the player\'s character. Words in braces are filled in by the game: {who} is what you know her as, {weapon} what you carry, {best} and {worst} are picked from the list "What she saw you do", '
     '{animal} from "The carving", {buy} and {brother} are what you answered her.', "", "## 1. What she says when nobody has spoken to her", "",
     "*Told* is what the model is given. *To tell* is what she has to get across in her own words. The words in quotation marks are what the player reads when the model does not answer.", ""]
for i, r in enumerate(D["day"], 1):
    o += [f"**{i}. {TITLE[r['id']]}.** {when(r['when'])}.", "", f"- *Told:* {one(r['happened'])}"]
    for k in r.get("know") or ():
        o.append("- *She knows:* " + (one(k["text"]) + f" ({when(k['when'])}.)" if isinstance(k, dict) else one(k)))
    if r.get("around"): o.append(f"- *Around her:* {one(r['around'])}")
    o += [f"- *To tell:* {one(t['tell'])}. \"{one(t['line'])}\"" for t in r.get("tells") or ()]
    if r.get("asks"): o.append(f"- *She asks* {one(r['asks']['what'])}. \"{one(r['asks']['line'])}\"")
    extra = {k: v for k, v in r.items() if k not in ("id", "when", "happened", "know", "tells", "asks", "around", "at", "shape")}
    if extra: o.append(f"- *Also:* {one(extra)}")
    o.append("")
o += ["## 2. What she can tell you when you ask", "", "Given to the model only while it is true and only when your words are near one of the questions. She says it in her own words.", ""]
for r in D["npc"]["knows"]:
    o += [f"- **{'; '.join(r.get('asked') or ['(told whenever it is near)'])}**" + (f" ({when(r['when'])})" if r.get("when") else ""), f"  {one(r['text'])}"]
o += ["", "## 3. Where the two of you stand (told with every answer of hers)", ""] + [f"- *{k}:* {one(v)}" for k, v in D["stands"].items()]
o += ["", "What a condition does in a fight: \"" + one(D["conditions"]["ails"]) + "\" In her plainer words: " + "; ".join(f"{k}: {one(v)}" for k, v in D["conditions"]["plainer"].items())]
pair = lambda r, k: f"- {when(r.get('when'))}: {one(r[k])}. \"{one(r[k + '_line'])}\""
o += ["", "## 4. What she saw you do", "", "*Best, the first that is true:*", ""] + [pair(r, "best") for r in D["saw"]["best"]] + ["", "*To do better, the first that is true:*", ""] + [pair(r, "worst") for r in D["saw"]["worst"]]
o += ["", "## 5. The carving", "", f"In your pack: \"{one(D['keepsake_item']['name'])}\": \"{one(D['keepsake_item']['description'])}\"", ""]
o += [f"- **{cap(k['animal'])}.** {when(k.get('when'))}: {one(k['animal_why'])}. \"{one(k['animal_line'])}\" In your pack: because {one(k['because'])}" for k in D["keepsakes"]]
L = D["letter"]
o += ["", "## 6. The letter", "", f"What you find: \"{one(L['found'])}\" In your pack: \"{one(L['item']['name'])}\": \"{one(L['item']['description'])}\"", "", "In it \"I\" is Maren and \"you\" is the player. She knows:", ""] + [f"- {one(k)}" for k in L["know"]]
o += ["", "It says, of these, what is true, in this order:", ""] + [f"- {when(r.get('when'))}: \"{one(r['text'])}\"" for r in L["lines"]]
o += ["", "## 7. What she is at, where the narrator sees her", ""] + [f"- *{k}:* {one(v)}" for k, v in D["activities"].items()]
P = D["npc"]
o += ["", "## 8. Who she is, and how she talks", "", f"- {one(P['description'])}", f"- {one(P['personality'])}", f"- {one(P['voice'])}", f"- Traits: {', '.join(P['traits'])}. What weighs on her: {one(P['concern'])}.", f"- Samples: {' / '.join(one(x) for x in P['samples'])}",
      f"- The model that writes her words is told: {one(P['own']['who'])}", f"- She carries: {one(P['own']['carries'])}", "", "It is shown these exchanges as if they had just happened, so that it hears her. None is ever said to a player.", ""]
for x in P["own"]["exchanges"]:
    o.append(f"- *{'You say' if x.get('said') else 'What has happened'}:* \"{one(x.get('said') or x['happened'])}\" *She:* {one(x['passage'])}")
o += ["", "## 9. The game's own sentences around her", ""]
o += [f"- *Journal, {k}:* {one(v)}" for k, v in D["journal"].items()]
o += [f"- *Handed over:* {one(x)}" for x in dict.fromkeys(one(g["note"]) for g in D["gives"])]
o += [f"- *Where she went:* {one(P['gone'])}. *News:* {one(P['news'])}", f"- *When you take the hunt and she stands elsewhere:* {one(D['meeting']['arrived'])}", f"- *The wolves are found:* {one(D['arrive']['found_narrate'])}", f"- *The fight begins:* {one(D['arrive']['fight_how'])}"]
o += [f"- *The troll comes ({k}):* {one(v)} {one(D['troll']['narrate_arrive'])}" for k, v in D["troll"]["openings"].items()]
o += [f"- *In the troll's fight ({k}):* {one(v)}" for k, v in D["troll_combat"].items()]
o += [f"- *Topic ({k}):* {one(v)}" for k, v in D["approach"].items()]
o += [f"- *Note ({k}):* {one(N[k]['text'])}" for k in ("item_free", "item_handed", "order_free", "resting") if k in N]
o += ["- *What she keeps of you in her own memory ({them} is you):*"] + [f"  - {one(v)}" for v in D["remembers"].values()]
text = "\n".join(o) + "\n"
assert not re.search("[\u2013\u2014]", text), [l for l in text.split("\n") if re.search("[\u2013\u2014]", l)][:3]
OUT.write_text(text, encoding="utf-8")
print(len(text.split()), "words")
