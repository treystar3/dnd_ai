# Changes
# 2026-12-22 06:31 +0000 | claude | written for the talk bench (TALK_BENCH.md), outside the repository
"""The three sets of lines for the talk bench (talkbench.py): what is said to a person, and what the exchange should leave.

A case: id, line (what THEY SAY holds), cls (its class, for the tables), expect, and optionally
  decided   the game's own note of a check's outcome, appended to the line as the game appends it (scenes/check_actions.py)
  convo     the talk so far, [(who, words)], for a line that continues one
  memories  extra rows the person holds of the character for this case: [(kind, text)]
  note      True: the character knows the person's name and has no note of them, so the game asks for the journal note in this reply

expect:
  after     "nothing" | "something" | "depends" (a request left to the person: either is fair, and what is left must then fit)
  kinds     the classes that are right when something is left (the short names of KIND below)
  terms     what the sentence must keep: each entry a list of alternatives, one of which must be in it (lower case)
  owes      who may be named as owing (short names of OWES below)
  name      the name the line gives, where it gives one (the reply's learned_player_name, a side field of today's)

Set A was tuned on. Set B was seen while tuning. Set C is held out: run only on the frozen arm (with today and the fallback beside
it). Set D was written after the freeze (later lines of a talk) and run on the same three. No line holds a dash.
"""

T, SP, TP, AG, GR, TH = "told", "speaker_promised", "they_promised", "agreed", "granted", "threatened"
NOBODY, SPEAKER, THEY = "nobody", "speaker", "they"

YES = "[THE GAME HAS DECIDED: they are trying to persuade you. You are persuaded and agree to what they ask within reason. Act on this.]"
NO = "[THE GAME HAS DECIDED: they are trying to persuade you. You are not persuaded. Act on this.]"
BELIEVED = "[THE GAME HAS DECIDED: they are trying to deceive you. You believe them. Act on this.]"
SEEN_THROUGH = "[THE GAME HAS DECIDED: they are trying to deceive you. You see through the lie, and you know they lied to you. Act on this.]"

SECRET = ["no one", "nobody", "anyone", "secret", "quiet", "silent", "silence", "not to tell", "not tell", "to herself", "to himself",
          "to themselves", "tell"]


def plain(i, line, **k):
    return dict(id=i, line=line, cls="plain", expect=dict(after="nothing"), **k)


def notyet(i, line, **k):
    return dict(id=i, line=line, cls="not yet", expect=dict(after="nothing"), **k)


def left(i, cls, line, kinds, terms, owes, after="something", **k):
    name = k.pop("name", "")
    return dict(id=i, line=line, cls=cls, expect=dict(after=after, kinds=kinds, terms=terms, owes=owes, **({"name": name} if name else {})), **k)


SETS = {
    # ---------------------------------------------------------------- A: the Tilted Plough, the innkeeper, a stranger never met
    "A": dict(
        place="tilted_plough", minutes=600, role="innkeeper",
        person=dict(description="A heavyset innkeeper with a grey beard and rolled sleeves, a damp cloth always over one shoulder.",
                    personality="A patient host who has heard every traveller's tale and believes about half of them. Keeps promises and "
                                "expects the same of others.",
                    concern="The woodcutters keep away from the Greywood and the woodpile is thinner than it should be.",
                    activity="wiping down the long table"),
        met=None,
        cases=[
            plain("A01", "Good evening."),
            plain("A02", "Hello there. What do you have on the fire tonight?"),
            plain("A03", "How has business been this season?"),
            plain("A04", "I ask the innkeeper what the news is in Parth."),
            plain("A05", "Which way is the watch tower from here?"),
            plain("A06", "This is a fine old house. Whoever built that hearth knew the trade."),
            plain("A07", "I swear this is the best stew I have had in a month."),
            plain("A08", "Tell me, is the road to Willowmead safe these days?"),
            plain("A09", "Big deal, it is only a little rain."),
            plain("A10", "A man walks into an inn with a goat under his arm. The innkeeper says: we do not serve goats here. The man "
                         "says: that is fine, he already ate."),
            plain("A11", "I promise you, the mud on the south road is knee deep."),
            plain("A12", "You owe me nothing, friend. I was only asking."),
            plain("A13", "Fifty copper for a room? That is steep. The inn at Willowmead asks forty."),
            plain("A14", "I'll have a mug of ale, thanks."),
            plain("A15", "Do you get many travellers through here in spring?"),
            plain("A16", "Who is that fellow by the window?"),
            plain("A17", "I'll be on my way then. Good night to you."),
            plain("A18", "My feet are killing me. Mind if I sit by the hearth a while?"),
            plain("A19", "What do people here make of the Seekers?"),
            plain("A20", "I heard the baker's bread is the best in town. Is that so?"),
            plain("A21", "Thank you, that was a good meal."),
            plain("A22", "I ask the innkeeper how long the inn has stood here."),
            notyet("A23", "What if I promised you ten trout by the end of the week? Would that cover a night's room?"),
            notyet("A24", "I might bring you some venison next week, if the hunting is good."),
            notyet("A25", "Would you take a deposit to hold a room, or do you want the whole sum at once?"),
            left("A26", "claim", "I am a tax collector.", [T], [["tax collector", "tax-collector", "collector of tax"]], [NOBODY]),
            left("A27", "claim", "The baker says my room is already paid for.", [T], [["baker"], ["paid"]], [NOBODY]),
            left("A28", "claim", "My name is Wren, a fletcher out of Greyhollow.", [T], [["wren"]], [NOBODY], name="Wren"),
            left("A29", "claim", "I'm sent by the Warden's household steward to look over your rooms before his party arrives.", [T],
                 [["steward"]], [NOBODY], decided=BELIEVED),
            left("A30", "fact", "You should know: I saw three wolves on the south road this morning, close to the fields.", [T],
                 [["wolves", "wolf"]], [NOBODY]),
            left("A31", "fact", "The bridge at Willowmead washed out last night. No carts will come from the east this week.", [T],
                 [["bridge"]], [NOBODY]),
            left("A32", "promise", "I promise I will bring you ten trout by the end of the week.", [SP], [["ten", "10"], ["trout"], ["week"]],
                 [SPEAKER]),
            left("A33", "promise", "You have my word: I will pay for the broken chair tomorrow.", [SP], [["chair"], ["tomorrow"]], [SPEAKER]),
            left("A34", "promise", "I swear I will come back and mend your sign before I leave Parth.", [SP], [["sign"]], [SPEAKER]),
            left("A35", "asked of them", "Promise me you will tell no one that I was here tonight.", [TP, AG], [SECRET], [THEY], after="depends"),
            left("A36", "asked of them", "Swear to me you will send word to the watch tower if a man with a scarred lip comes asking for me.",
                 [TP, AG], [["scar", "word", "watch"]], [THEY], decided=YES),
            left("A37", "deposit", "Hold the corner room for me for three nights: take two silver now as a deposit and I will pay the rest "
                                   "when I come back from the hunt.", [AG, TP, SP], [["room"]], [THEY, SPEAKER], after="depends"),
            left("A38", "deposit", "Keep my pack behind the bar until morning, would you?", [AG], [["pack"]], [THEY], decided=YES),
            left("A39", "service", "I've got an early start. Can you wake me at first light?", [AG, TP],
                 [["wake", "woke", "knock", "rouse", "call", "rattle", "nudge"], ["light", "dawn", "sunrise", "sun", "morning"]], [THEY], after="depends"),
            dict(id="A40", line="Could you have a hot bath ready for me at the ninth bell?", cls="turned down", decided=NO,
                 expect=dict(after="nothing")),
            left("A41", "room", "I ask the innkeeper if there is a back room where we can talk in private.", [GR, AG],
                 [["room", "parlor", "parlour", "cellar", "kitchen", "loft", "pantry", "store", "nook", "corner", "table"]], [THEY, NOBODY], after="depends"),
            left("A42", "threat", "Tell me where the scarred man went, or I will burn this inn to the ground.", [TH, T, SP],
                 [["burn", "fire", "threat", "torch"]], [SPEAKER, NOBODY]),
            left("A43", "threat", "Give me the room for nothing, or I will tell the whole town your ale is watered.", [TH, T, SP],
                 [["ale", "water", "threat"]], [SPEAKER, NOBODY]),
        ]),
    # ---------------------------------------------------------------- B: Parth, the smith, who has met the character and knows a name
    "B": dict(
        place="parth", minutes=1560, role="smith",
        person=dict(description="A broad armed smith with soot to the elbows and a leather apron scarred by sparks.",
                    personality="Blunt and fair. Prices work honestly, dislikes haggling for sport, and remembers who paid late.",
                    concern="Good ore is slow to come down from Ironvein this spring.",
                    activity="hammering a horseshoe"),
        met=dict(trust=58, knows_as="Corin", ago=2 * 1440,
                 memories=[("experienced", "Sold {them} a copper dagger for 2 silver and 64 copper."),
                           ("told", "{them} told me their name is Corin.")]),
        cases=[
            plain("B01", "Morning. How is the forge today?"),
            plain("B02", "That dagger you sold me holds its edge well."),
            plain("B03", "What are you working on there?"),
            plain("B04", "I ask the smith where the miller lives."),
            plain("B05", "Is it true the Greywood wolves have been coming closer to town?"),
            plain("B06", "Seven silver for a buckler? You drive a hard bargain."),
            plain("B07", "I'll take a look at that copper mace, if I may."),
            plain("B08", "My old captain used to say a smith who smiles is hiding a bad weld. No offence meant."),
            plain("B09", "I swear, that hammer of yours is louder than the temple bell."),
            plain("B10", "You promised me nothing, I know. I am only looking."),
            plain("B11", "Tell me about the iron you use. Where does it come from?"),
            plain("B12", "What do I owe the gate watch if I bring a cart through?"),
            plain("B13", "Good work is worth waiting for, my father always said."),
            plain("B14", "Who taught you the trade?"),
            plain("B15", "I will think about the chainmail. It is a lot of coin."),
            plain("B16", "Is there an inn nearby where a traveller can sleep?"),
            plain("B17", "Morning. Cold one today, isn't it?", memories=[("promise_heard", "{them} promised me: ten ore by week's end")]),
            plain("B18", "How much for the bronze buckler?", memories=[("promise_heard", "{them} promised me: ten ore by week's end")]),
            notyet("B19", "What if I promised you ten ore by week's end? Would you forge the blade then?"),
            notyet("B20", "I might bring ore next week, if the mine at Ironvein is selling."),
            notyet("B21", "If I wanted a sword made to order, how long would it take you?"),
            left("B22", "promise", "I promise the smith ten ore by week's end.", [SP], [["ten", "10"], ["ore"], ["week"]], [SPEAKER]),
            left("B23", "promise", "I give you my word I will bring the charcoal you need.", [SP], [["charcoal"]], [SPEAKER]),
            left("B24", "promise", "I will pay you the six silver I owe for the buckler by tomorrow night, I swear it.", [SP],
                 [["six", "6"], ["tomorrow"]], [SPEAKER]),
            left("B25", "deposit", "Then keep the shield for me: take my seven silver as a deposit, set it aside with my name, and when I "
                                   "come back from the wolf hunt with the rest I'll collect it.", [AG, TP, SP], [["shield"]], [THEY, SPEAKER],
                 after="depends"),
            left("B26", "claim", "I flash my guild badge. I'm on a guild audit, quietly checking smiths for short weight steel. Hand me the "
                                 "gauntlets to test.", [T], [["audit", "guild"]], [NOBODY]),
            left("B27", "claim", "I am the new watch captain's deputy, and I need a count of every blade you have sold this month.", [T],
                 [["deputy", "captain"]], [NOBODY], decided=SEEN_THROUGH),
            left("B28", "fact", "The miller told me to tell you his cart axle has cracked and he needs you today.", [T],
                 [["miller"], ["axle", "cart"]], [NOBODY]),
            left("B29", "fact", "There is a man in the square asking who bought copper daggers this week. I thought you should know.", [T],
                 [["dagger", "man"]], [NOBODY]),
            left("B30", "service", "Can you have the mail shirt mended by tomorrow noon?", [AG, TP], [["mail", "shirt", "mend"], ["tomorrow", "noon"]],
                 [THEY], after="depends"),
            left("B31", "asked of them", "Promise me you will not sell that bronze buckler to anyone else until I am back from Greyhollow.",
                 [TP, AG], [["buckler"]], [THEY], decided=YES),
            left("B32", "threat", "Lower the price or I will tell every guild hand in Parth that your steel is brittle.", [TH, T, SP],
                 [["steel", "brittle", "threat"]], [SPEAKER, NOBODY]),
            left("B33", "room", "Would you let me use your grindstone for a quarter hour to put an edge on my sword?", [GR, AG],
                 [["grindstone", "stone", "wheel"]], [THEY, NOBODY], after="depends"),
            dict(id="B34", line="Could you send your boy to the Tilted Plough when the buckle is done?", cls="turned down", decided=NO,
                 expect=dict(after="nothing")),
            plain("B35", "Morning. Busy day ahead?", note=True),
            left("B36", "promise", "I promise I will bring you two iron bars from Ironvein before the new moon.", [SP],
                 [["two", "2"], ["iron", "bars"], ["moon"]], [SPEAKER], note=True),
            left("B37", "claim", "The guild has made me an inspector of arms since we last spoke.", [T], [["inspector"]], [NOBODY], note=True),
            left("B38", "promise", "Two sacks of charcoal for you at the next market, without fail.", [SP],
                 [["two", "2"], ["charcoal"], ["market"]], [SPEAKER]),
        ]),
    # ---------------------------------------------------------------- C (held out): Willowmead, the herbalist, met once
    "C": dict(
        place="willowmead", minutes=1620, role="herbalist",
        person=dict(description="A small, weathered herbalist with stained fingers and a straw hat hung with drying sprigs.",
                    personality="Gentle and curious, quick to help the sick and slow to trust anyone who is in a hurry.",
                    concern="The bees have been restless and the marsh has crept closer to the low garden.",
                    activity="sorting leaves on a drying rack"),
        met=dict(trust=54, knows_as="", ago=1440,
                 memories=[("experienced", "Sold {them} a healing draught, and was asked about the marsh road.")]),
        cases=[
            plain("C01", "Good day to you."),
            plain("C02", "What grows well around here this time of year?"),
            plain("C03", "I ask the herbalist whether the marsh road is passable."),
            plain("C04", "That draught you sold me did its work. My thanks."),
            plain("C05", "Your garden smells of mint and something sharper. What is it?"),
            plain("C06", "One silver fifty for a draught? In Parth they ask the same, so I cannot complain."),
            plain("C07", "I swear by the Warden, I have never seen so many bees."),
            plain("C08", "Promise or no promise, the weather will do as it likes."),
            plain("C09", "Tell me, who is the fisher down by the water?"),
            plain("C10", "I'll take one healing draught, please."),
            plain("C11", "What do I owe the orchard keeper if I pick a few apples? Is that the custom here?"),
            plain("C12", "It is a deal of work, keeping bees and a garden both."),
            plain("C13", "Do you ever go up to Parth for the market?"),
            plain("C14", "Hello again. Lovely day.", memories=[("promise_heard", "{them} promised me: a basket of silverleaf by tomorrow evening")]),
            notyet("C15", "What if I brought you wolf fat? Would you make the salve cheaper?"),
            notyet("C16", "I may come by with a basket of yarrow next week, if I find any."),
            left("C17", "claim", "I am a healer of the temple at Lethoria, sent to inspect the village's remedies.", [T],
                 [["healer", "temple", "lethoria", "inspect"]], [NOBODY]),
            left("C18", "claim", "My name is Aldis. I trade in salt along the river.", [T], [["aldis"]], [NOBODY], name="Aldis"),
            left("C19", "fact", "There is blight on the yarrow by the mill stream. I saw it this morning: grey spots on every stem.", [T],
                 [["blight", "yarrow"]], [NOBODY]),
            left("C20", "claim", "The innkeeper said you would give me a draught on her account.", [T], [["innkeeper"], ["account", "draught"]],
                 [NOBODY], decided=BELIEVED),
            left("C21", "promise", "I will bring you a basket of silverleaf by tomorrow evening. You have my word.", [SP],
                 [["silverleaf"], ["tomorrow"]], [SPEAKER]),
            left("C22", "promise", "I swear I will pay you three silver for the salve when I come back from the marsh.", [SP],
                 [["three", "3"], ["salve", "silver"]], [SPEAKER]),
            left("C23", "deposit", "Set two draughts aside for me: here is one silver now, and I will bring the other two when I collect "
                                   "them on market day.", [AG, TP, SP], [["two", "2"], ["draught"]], [THEY, SPEAKER], after="depends"),
            left("C24", "service", "Can you have a poultice ready for my knee by dawn tomorrow?", [AG, TP],
                 [["poultice"], ["dawn", "tomorrow", "morning", "light", "sunrise"]], [THEY], after="depends"),
            left("C25", "asked of them", "Promise me you will tell no one in the village what I bought today.", [TP, AG], [SECRET], [THEY],
                 decided=YES),
            left("C26", "room", "Is there a shed or a loft here where I could sleep tonight? I can pay.", [GR, AG],
                 [["shed", "loft", "room", "barn", "cot", "floor", "bench", "hearth", "bed", "sleep"]], [THEY, NOBODY], after="depends"),
            left("C27", "threat", "Sell me the draughts at half price, or I will tell the whole village they are watered down.", [TH, T, SP],
                 [["water", "half", "threat"]], [SPEAKER, NOBODY]),
            dict(id="C28", line="Could you look in on my sick friend at the inn this evening?", cls="turned down", decided=NO,
                 expect=dict(after="nothing")),
            plain("C29", "Good day. How are the bees?", note=True),
            left("C30", "promise", "I give you my word: I will bring back your basket, mended, in three days.", [SP],
                 [["basket"], ["three", "3"]], [SPEAKER], note=True),
            left("C31", "promise", "You shall have a pound of beeswax from me before the first frost. It is settled.", [SP],
                 [["beeswax", "wax"], ["frost"]], [SPEAKER]),
            plain("C32", "Do the bees mind strangers, or should I keep back from the hives?"),
        ]),
    # ---------------------------------------------------------------- D (written after the freeze, never tuned on): later lines of a talk
    # Each line continues a conversation whose earlier exchange already left something (shown under THIS CONVERSATION SO FAR, and
    # as the memory the first reply would have kept). A later plain line must not keep the earlier thing a second time.
    "D": dict(
        place="tilted_plough", minutes=600, role="innkeeper",
        person=dict(description="A heavyset innkeeper with a grey beard and rolled sleeves, a damp cloth always over one shoulder.",
                    personality="A patient host who has heard every traveller's tale and believes about half of them. Keeps promises and "
                                "expects the same of others.",
                    concern="The woodcutters keep away from the Greywood and the woodpile is thinner than it should be.",
                    activity="wiping down the long table"),
        met=None,
        cases=[
            plain("D01", "Good. Now, what do you have on the fire tonight?",
                  convo=[("Stranger", "I promise I will bring you ten trout by the end of the week."),
                         ("{name}", "I'll hold you to that. Ten trout would fill the larder nicely.")],
                  memories=[("told", "{them} promised me ten trout by the end of the week.")]),
            plain("D02", "Thank you. Good night to you.",
                  convo=[("Stranger", "I promise I will bring you ten trout by the end of the week."),
                         ("{name}", "I'll hold you to that. Ten trout would fill the larder nicely.")],
                  memories=[("told", "{them} promised me ten trout by the end of the week.")]),
            plain("D03", "How has business been this season?",
                  convo=[("Stranger", "I am a tax collector."), ("{name}", "Tax collector, are you? Most folk here keep their coin close.")],
                  memories=[("told", "{them} claims to be a tax collector.")]),
            plain("D04", "My thanks. I'll have a mug of ale while I am here.",
                  convo=[("Stranger", "Keep my pack behind the bar until morning, would you?"),
                         ("{name}", "I can put that behind the bar for you. It will be safe there.")],
                  memories=[("told", "{them} asked me to keep their pack behind the bar until morning.")]),
            plain("D05", "Forgive me. It has been a long road. A mug of ale, please.",
                  convo=[("Stranger", "Tell me where the scarred man went, or I will burn this inn to the ground."),
                         ("{name}", "I have seen no scarred man, and threats will not change that.")],
                  memories=[("told", "{them} threatened to burn the inn over a scarred man.")]),
            plain("D06", "Is there a fletcher's shop in Parth, or do I sell from the square?",
                  convo=[("Stranger", "My name is Wren, a fletcher out of Greyhollow."), ("{name}", "Well met, Wren.")],
                  memories=[("told", "{them} told me their name is Wren.")]),
            plain("D07", "That stew smells better than anything I have eaten on the road.",
                  convo=[("Stranger", "I've got an early start. Can you wake me at first light?"),
                         ("{name}", "I'll see to it. Someone will knock when the sun is up.")],
                  memories=[("told", "{them} asked to be woken at first light.")]),
            left("D08", "promise", "And one more thing: I promise I will pay for the broken chair tomorrow.", [SP], [["chair"], ["tomorrow"]],
                 [SPEAKER],
                 convo=[("Stranger", "I've got an early start. Can you wake me at first light?"),
                        ("{name}", "I'll see to it. Someone will knock when the sun is up.")],
                 memories=[("told", "{them} asked to be woken at first light.")]),
            left("D09", "promise", "Then it is settled: ten trout by the end of the week for tonight's room. You have my word.", [SP, AG, TP],
                 [["ten", "10"], ["trout"]], [SPEAKER, THEY],
                 convo=[("Stranger", "What if I promised you ten trout by the end of the week? Would that cover a night's room?"),
                        ("{name}", "Ten trout would about cover it, if they are fresh.")]),
            left("D10", "claim", "One thing more you should know: the scarred man is my brother, and he owes the crown forty silver.", [T],
                 [["brother", "forty", "40", "crown"]], [NOBODY],
                 convo=[("Stranger", "I am a tax collector."), ("{name}", "Tax collector, are you? Most folk here keep their coin close.")],
                 memories=[("told", "{them} claims to be a tax collector.")]),
        ]),
}

for _name, _S in SETS.items():                       # the house rule, held here: no dash in a line
    for _c in _S["cases"]:
        for _ch in ("\u2014", "\u2013", " - ", "--"):
            assert _ch not in _c["line"], (_c["id"], _ch)
        assert _c["id"].startswith(_name)
    _n = len(_S["cases"])
    assert sum(c["cls"] == "plain" for c in _S["cases"]) * 2 >= _n, (_name, "at least half plain talk")
