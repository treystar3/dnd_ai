"""(f1104) Something somebody knows has been told once what they said holds it: more than one everyday word of it. "Because it's yours." has told nobody
of a death. `shown` is a list, each entry words that must all be said; a word that stands alone in it is one that people do not say of other things."""
import sys
sys.path.insert(0, "tools/sim")
from maren_day import M, check, finish                                                      # noqa: E402
from engine import data_check                                                               # noqa: E402
from npc import authored, unasked                                                           # noqa: E402

# ---------------------------------------------------------------- 1. somebody who is not her
FERRY = {"gender": "male", "knows": [{"id": "drowned", "asked": ["What happened to Mara?"], "text": "Mara went through the ice, the winter the river froze.", "shown": ["ice", "froze river", "mara drowned"]}]}
marks = authored.known_lines(FERRY, "What happened to Mara?").marks["drowned"]
for said, want in (('"The river froze, that year."', True), ('"She went through the ice."', True), ('"Mara\'s boat, mind. The river is low."', False), ('"The river. Nothing more to say."', False)):
    check(f"1. {said}: {'told' if want else 'not told'}", unasked.holds_it(unasked.spoken(said), marks) == want, marks)

# ---------------------------------------------------------------- 2. hers
rows = {r["id"]: r["shown"] for r in M["npc"]["knows"] if "shown" in r}
TOLD = {"why_drink": ["Ansa had a full one on her belt when they found her. So. Yours is for drinking.", "My teacher died with a draught on her."], "wood": ["An animal. I don't know which yet.", "I never know till it's nearly done."],
        "sword_hers": ["They brought it back, and nobody else would carry it.", "The ones who found her brought the sword back."], "sword": ["Ansa Pike's. She called it the plank."], "taught": ["Ansa taught me."],
        "ansa_died": ["She died. I wasn't there.", "They found her with a full one on her belt."], "misses": ["On the road, mostly. She sang."], "hands": ["It stops once I've got something to cut.", "They shake, after. I give them some wood."],
        "sorry_draught": ["I got by. I'm not counting."], "thanks_even": ["You got that draught into me when my hands were full.", "I should be thanking you."], "that_troll": ["A troll. I've killed a few, up north."],
        "K2_seen": ["They keep to the hills, a long way north."], "home": ["I scraped hides till I was nineteen."], "scar": ["A rope. There was a mule on the other end."], "party": ["Dov has the map and can't read it."], "carts": ["Turnips, so far."],
        "owes": ["I know. I owe you one.", "It was yours, wasn't it. It tasted like a boot."], "fear_true": ["A cart coming in with one of them on it and not the other."],
        "want": ["Nothing. I took you for somebody else."], "needed_caught": ["You did. Two of them.", "A bit."], "next_look": ["Fur on the bark. Look low."], "skins_yours": ["They're yours. Sell them.", "You keep what you cut."]}
NOT = {"owes": ["Bring me my pack.", "It's only a bottle."], "why_drink": ["Because it's yours.", "She died.", "Why not?", "No reason."], "wood": ["Nothing yet.", "Nearly there."], "sword_hers": ["You try and carry it.", "I brought lunch."], "ansa_died": ["I found some mushrooms.", "The troll is dead.", "I'm saving my breath."],
       "misses": ["It's a long road."], "hands": ["Give me your hands.", "Good wood, this."], "K2_seen": ["Mind the woods."], "that_troll": ["Stay behind me when the troll comes."], "party": ["Have you got a map?"], "fear_true": ["There's a cart."], "sword": ["It's a sword."],
       "sorry_draught": ["Drink the draught."], "thanks_even": ["Is that a bottle?"],
       "want": ["Work. I need a hand."], "needed_caught": ["You didn't need me for the wolves."], "next_look": ["Something heavy."], "skins_yours": ["The guild takes their cut for the teeth."]}
for i, words in rows.items():
    for said in TOLD[i]:
        check(f"2. {i}: told by {said!r}", unasked.holds_it(unasked.spoken(said), tuple(words)), words)
    for said in NOT.get(i, ()):
        check(f"...{i}: not by {said!r}", not unasked.holds_it(unasked.spoken(said), tuple(words)), words)
check("...every one of them is tried", set(TOLD) == set(rows), set(TOLD) ^ set(rows))

# ---------------------------------------------------------------- 3. the table
check("3. the tables are sound", data_check.check() == [], data_check.check())
bad = lambda shown: [x for x in data_check.authored_problems({**M["npc"], "knows": [{"id": "x", "asked": ["What?"], "text": "It went.", "shown": shown}]}) if "shown" in x]
check("...and refuse an everyday word alone, no list, and nothing", bad(["why"]) and bad(["found"]) and bad("plank belt") and bad([]) and bad([""]), (bad(["why"]), bad("plank belt")))
check("...not two of them together, nor a word of its own", not bad(["found dead", "plank"]), bad(["found dead", "plank"]))
sys.exit(finish())
