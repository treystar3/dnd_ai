"""(f1021) What a talk leaves (engine/said.py): a townsperson's reply says, behind a gate, whether the exchange leaves something true from now
on, and one standing fact on that person holds it. "I promise the smith ten ore by week's end" left a memory row at best. Each check is
named by the fault it catches, through the real turn with the stub handing the reply, and again on a second character's line.
Run: python tools/sim/talk_leaves_1021_test.py"""
import copy
import itertools
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, PLACE, SECOND, Room, check, finish, ruling
import simlib
from engine import actor, clock, data_check, lasting, presence
from llm import contracts
from npc import life, prompts

room = Room("talk_leaves_1021")
ws, stub = room.ws, room.stub
REPLIES, READS = [], []
below = simlib.below()


def chat(**k):
    title = k["format"].get("title")
    (REPLIES if title in ("NPCReply", "NPCReplyMany", "NPCRemark") else READS).append((k["format"], [str(m["content"]) for m in k["messages"]]))
    return below.chat(**k)


simlib.stand_in(chat=chat, embed=None, name="talk_leaves_1021_spy")
KEPT, MAYBE, NOTHING = "something is now so", "only talked of, not settled", "nothing new"
TOLD, PROMISED, THREAT, GAVE, AGREED, LENT = ("they told you something about themselves or the world", "they promised you something", "they threatened you",
                                              "you promised them something", "you agreed to keep or do something for them", "you let them use something here")
WRITTEN = ["speech", "intent", "reveals", "trust_change", "told_own_name", "learned_player_name", "remember", "journal_note"]
LAST = "WHAT THIS EXCHANGE LEAVES"
ref = lambda who: who or ws.acting
keeper = next(n for n in presence.people_for(ws, ws.acting) if n.role == "innkeeper")


voice = type(ws).show_speech
type(ws).show_speech = lambda self, speaker, reply, *a, **k: (room.shown.append(("speech", reply.speech)), voice(self, speaker, reply, *a, **k))[1]


SPEECHES = (f"The {b} {a} {c}." for c, a, b in itertools.product(("today", "again", "at last", "this week", "these days"),
    ("needs mending", "is quiet", "can wait", "looks better", "came early", "is my worry", "went well", "was old"), ("roof", "cellar", "yard", "cart", "kettle", "gate", "oven", "well", "stable", "loft")))
contracts._speech_checks = lambda *a, **k: None               # how a speech sounds is not what is asked here: a reply sent back is the gate's doing


def talk(words, who="", to=None, **fields):
    """One line said to a person, answered with these fields: the lines shown, the requests made and the operations."""
    to, scene = to or keeper, room.scenes[who]
    stub.reply_extra = {"speech": next(SPEECHES), "intent": "share", **fields}
    del REPLIES[:], READS[:]
    speech = stub.reply_extra["speech"]
    t = room.say(f'I say to the {to.role}, "{words}"', who=who, kind="talk", target=to.id, speech=words)
    stub.reply_extra = None
    assert REPLIES, (t.shown, t.failures)
    t.answered = t.shown.index(speech) if speech in t.shown else None
    return t


def settle():
    """Both characters look up at noon, when people are about."""
    noon()
    for scene in room.scenes.values():
        with actor.bind(scene.actor):
            scene.restore(PLACE)


def kept(kind, what, owes="nobody", **more):
    return {"after": KEPT, "kind": kind, "what": what, "who_owes": owes, **more}


def facts(who=None, on=None):
    """The standing facts on a person, those of one character or everyone's."""
    return [f for f in room.store.find_entities(kind="fact", state="standing", place=f"npc:{(on or keeper).id}") if who is None or f.owner == ref(who)]


def lines(t):
    return [x for x in t.shown if x.startswith("Remembered by ")]


def heard():
    return simlib.remembered(room.store, keeper.id, kind="promise_heard")


def noon(who=""):                                   # when people are about
    room.inside(lambda w: w.advance((12 * 60 - w.minutes) % 1440), who)


noon(), noon(SECOND)
ORE = "The stranger promised the innkeeper ten iron ore by week's end."

# ---------- the key off: today's reply, whatever comes back
for who in ("", SECOND):
    t = talk("I promise you ten iron ore by week's end.", who, they_promised="ten iron ore", **kept(PROMISED, ORE, "they"))
    fmt, asked = REPLIES[0]
    check("with the key off the reply is asked what the exchange leaves", "anyOf" not in fmt and not {"after", "kind", "what", "who_owes"} & set(fmt["properties"])
          and LAST not in " ".join(asked) and fmt == contracts.NPCReplyPromised.model_json_schema(), sorted(fmt.get("properties", ())))
    check("...or leaves something all the same, or no longer keeps today's promise row", facts() == [] and lines(t) == [] and len(heard()) == (2 if who else 1),
          (facts(), lines(t), heard()))
before_key = len(heard())

with KEY():
    for who, second in (("", SECOND), (SECOND, "")):
        if who:
            talk("I promise you ten iron ore by week's end.", **kept(PROMISED, ORE, "they"))
        firsts = facts("")
        # ---------- the interface
        t = talk("A quiet night, this.", who)
        fmt, asked = REPLIES[0]
        a, b = fmt["anyOf"]
        check("the reply's fields are not the measured ones, in the measured order", a["required"] == WRITTEN + ["after"]
              and b["required"] == WRITTEN + ["after", "kind", "what", "who_owes"] and list(a["properties"])[:9] == a["required"] and list(b["properties"])[:12] == b["required"]
              and set(list(a["properties"])[9:]) == {"gesture", "gives", "offers_work", "offers_quest"}, (a["required"], b["required"], list(b["properties"])))
        check("...or their words are others", a["properties"]["after"]["enum"] == [NOTHING, MAYBE] and b["properties"]["after"]["enum"] == [KEPT]
              and b["properties"]["kind"]["enum"] == [TOLD, PROMISED, THREAT, GAVE, AGREED, LENT] and b["properties"]["who_owes"]["enum"] == ["nobody", "they", "you"]
              and (b["properties"]["what"]["minLength"], b["properties"]["what"]["maxLength"]) == (12, 200), b["properties"])
        check("the paragraph is not the last thing asked, or the instructions changed", asked[1].rstrip().endswith(prompts.LEAVES_ASK) and asked[1].index("THEY SAY:") < asked[1].index(LAST)
              and asked[0] == prompts.CONVERSATION_SYSTEM and LAST not in asked[0], asked[1][-400:])
        check("nothing new leaves something", facts() == ([] if not who else facts("")) and lines(t) == [], facts())

        # ---------- a promise
        t = talk("I promise you ten iron ore by week's end.", who, they_promised="ten iron ore", **kept(PROMISED, ORE, "they"))
        check("a line that may promise is no longer asked what was promised, before the gate", REPLIES[0][0]["anyOf"][1]["required"] == WRITTEN + ["they_promised", "after", "kind", "what", "who_owes"]
              and REPLIES[0][1][1].index("A PROMISE?") < REPLIES[0][1][1].index(LAST), REPLIES[0][0]["anyOf"][1]["required"])
        mine = facts(who)
        check("a word given leaves nothing that stands", len(mine) == 1 and mine[0].data["what"] == ORE and mine[0].links["on"] == f"npc:{keeper.id}" and not mine[0].data["secret"]
              and not (mine[0].data["items"] or mine[0].data["things"] or mine[0].data["coin"] or mine[0].data["shuts"]), (mine, t.failures))
        check("...or not whose it is to keep, or how it was said", mine and {k: mine[0].data["source"].get(k) for k in ("said", "owes")} == {"said": PROMISED, "owes": "they"}
              and "ten iron ore" in mine[0].data["source"]["line"], mine and mine[0].data["source"])
        check("the page does not show it once, after the speech", len(lines(t)) == 1 and ORE in lines(t)[0] and keeper.label(ref(who)) in lines(t)[0]
              and sum(ORE in x for x in t.shown) == 1 and t.answered is not None and t.answered < t.shown.index(lines(t)[0]), t.shown)
        check("a second row of the same word is kept beside it", len(heard()) == before_key, heard())
        n = keeper.id
        t = talk("Cold out.", who)
        asked_at = room.scenes[who].minutes
        mine_block = REPLIES[0][1][1].partition("WHAT STANDS HERE")[2].partition("THEY SAY:")[0]
        check("...the person it was said to is not told it when they speak next", ORE in mine_block, REPLIES[0][1][1][-900:])
        check("...nor whoever reads the next line", any(ORE in m[-1].partition("STANDING HERE")[2] for _, m in READS), [m[-1][-300:] for _, m in READS])
        check("...nor the narrator", ORE in lasting.told(room.scenes[who], ref(who), "narrator"), lasting.told(room.scenes[who], ref(who), "narrator"))
        check("...nor the next ruling", ORE in room.seen_by(who).block(), room.seen_by(who).block())
        room.reopen()
        settle()
        keeper = next(x for x in presence.people_for(room.ws, room.ws.acting) if x.id == n)
        # a word of a talk is told as what was said, when and between whom
        when = lambda f, by="", at=None: clock.ago(f.since, at or room.ws.minutes, by)
        own = facts(who)[0]
        check("the person's own talk is told them as a stranger's deed they saw", f"(said {when(own, keeper.id, asked_at)}, between you and the one in front of you)" in mine_block
              and "(on you)" not in mine_block and "you saw" not in mine_block, mine_block)
        rows = lambda nid: [m["text"] for m in simlib.remembered(room.store, nid) if ORE in m["text"]]
        by_other = [n for n in facts(who)[0].data["seen"] if n != keeper.id]
        check("...or remembered so", any(x.startswith("In my talk with ") for x in rows(keeper.id)) and not any("I saw" in x for x in rows(keeper.id)), rows(keeper.id))
        check("...or whoever stood by remembers a deed", by_other and all(any(x.startswith("I heard this said in a talk with ") for x in rows(n)) and not any("I saw" in x for x in rows(n))
                                                                        for n in by_other), [(n, rows(n)) for n in by_other])
        label = keeper.label(ref(who))
        views = lambda w: {"narrator": lasting.told(room.scenes[w], ref(w), "narrator"), "reader": lasting.told(room.scenes[w], ref(w), "reader"), "ruling": room.seen_by(w).block()}
        said_line = lambda text: next((x for x in text.splitlines() if ORE in x and "said" in x), "")
        for to, name in (("narrator", "the player"), ("reader", "the player"), ("ruling", "you")):
            mine_, theirs = views(who)[to], views(second)[to]
            check(f"in the {to}'s words the promise is not its maker's", f"{ORE} (said {when(own)}, between {label} and {name})" in mine_
                  or f"{ORE} [said {when(own)}, between {label} and {name}]" in mine_, said_line(mine_))
            check(f"...or it is read as the other character's own", f"between {keeper.label(ref(second))} and someone else, not {name}" in theirs, theirs)
        t = talk("What news?", second)
        block = REPLIES[0][1][1].partition("WHAT STANDS HERE")[2].partition("THEY SAY:")[0]
        check("the person takes the first's word for the second's", "between you and someone else, not the one in front of you)" in block, block)
        room.inside(lambda w: w.advance(3 * 1440), who)
        settle()
        old = views(who)
        check("a word three days old reads as true and still so", all(when(own) in v and when(own) != clock.ago(own.since, own.since) for v in old.values()), old["narrator"])

        check("...or a save and a load lose it", [f.data["what"] for f in facts(who)] == [ORE], facts(who))

        # ---------- one fact for one thing
        t = talk("Good ale.", who, **kept(PROMISED, "The stranger promised the innkeeper ten iron ore by the week's end.", "they"))
        check("a later line keeps the same promise again", len(facts(who)) == 1 and lines(t) == [], facts(who))
        BENCH = "The stranger promised to mend the broken bench tomorrow morning."
        t = talk("And I'll mend that bench tomorrow.", who, **kept(PROMISED, BENCH, "they"))
        check("...or a different promise is taken for it", len(facts(who)) == 2 and len(lines(t)) == 1, facts(who))
        for one, two in (("The stranger promised the innkeeper bread.", "The stranger promised the innkeeper salt."),
                         ("The stranger promised the innkeeper a keg of cider by market day.", "The stranger promised the innkeeper a sack of flour by market day."),
                         ("The stranger promised the innkeeper 10 eels.", "The stranger promised the innkeeper 20 eels.")):
            n = len(facts(who))
            shown = [len(lines(talk("You'll have it.", who, **kept(PROMISED, x, "they")))) for x in (one, two, two, one.replace(" by market day", ""))]
            check(f"two promises are one, or one is two: '{two}'", len(facts(who)) == n + 2 and shown == [1, 1, 0, 0], (shown, [f.data["what"] for f in facts(who)]))
            for f in facts(who)[n:]:
                room.inside(lambda w: lasting.end(w, w.acting, f), who)
        for one, two in (("The stranger said they are a knight.", "The stranger said they are not a knight."), ("The stranger promised to help.",
                         "The stranger promised to help find her daughter in the mine by market day."), ("The stranger promised the innkeeper bread.",
                         "The stranger promised the innkeeper bread and butter.")):
            n = len(facts(who))
            shown = [len(lines(talk("Mark that.", who, **kept(PROMISED, x, "they")))) for x in (one, two, one, two)]
            check(f"what a repeat adds is lost: '{two}'", shown == [1, 1, 0, 0] and [f.data["what"] for f in facts(who)[n:]] == [one, two], (shown, [f.data["what"] for f in facts(who)]))
            for f in facts(who)[n:]:
                room.inside(lambda w: lasting.end(w, w.acting, f), who)
        WAKE = "The innkeeper agreed to wake the stranger at first light."
        talk("Can you wake me at first light?", who, **kept(AGREED, WAKE, "you"))
        t = talk("First light, mind.", who, **kept(GAVE, WAKE.replace(" at first light", ""), "you"))
        check("a thing they promised and the same thing they agreed to do are two", len(facts(who)) == 3 and lines(t) == [], facts(who))
        check("...or it is not theirs to keep", [f.data["source"]["owes"] for f in facts(who)] == ["they", "they", "you"], [f.data["source"] for f in facts(who)])
        t = talk("I keep my word, you know.", who, **kept(TOLD, ORE))
        check("a thing told in the words of a promise is lost to it", len(facts(who)) == 4, facts(who))
        room.inside(lambda w: lasting.end(w, w.acting, facts(who)[-1]), who)

        # ---------- nothing kept
        n = len(facts())
        for name, fields in (("a thing only talked of", {"after": MAYBE}), ("the gate shut", {"after": NOTHING}), ("a gate of no value", {"after": "perhaps"}),
                             ("a shut gate with a sentence behind it", {**kept(PROMISED, BENCH.replace("bench", "stool"), "they"), "after": MAYBE}),
                             ("a kind of no list", kept("they sang", "The stranger sang all night long.")), ("no one to owe it", kept(THREAT, "The stranger threatened the innkeeper.", "")),
                             ("an id in the sentence", kept(TOLD, f"The stranger knows npc:{keeper.id} of old.")), ("no sentence", kept(TOLD, " "))):
            t = talk(f"Well now, {name}.", who, **fields)
            check(f"{name} leaves something, or costs the talk", len(facts()) == n and lines(t) == [] and t.failures == [] and t.answered is not None
                  and len(REPLIES) == 1, (len(facts()) - n, lines(t), t.failures, len(REPLIES)))

        t = talk("I am a tax man, or so I say.", who, **kept(TOLD, "The stranger is a tax man " + chr(0x2014) + " or says so."))
        check("a dash in the sentence loses the word, or is shown", len(facts()) == n + 1 and "tax man" in facts(who)[-1].data["what"] and chr(0x2014) not in facts(who)[-1].data["what"]
              and len(lines(t)) == 1, (t.shown, facts(who)))
        room.inside(lambda w: lasting.end(w, w.acting, facts(who)[-1]), who)

        # ---------- a word is known to those who heard it
        def goes(where):
            scene = room.scenes[second]
            scene.player_of(scene.acting).location = where
            room.store.save_player(scene.player_of(scene.acting), scene.acting)
        CARD = f"The stranger said they once cheated at cards in {'Parth' if who else 'Ironvein'}."
        shows = lambda w: [lasting.told(room.scenes[w], ref(w), "narrator"), lasting.told(room.scenes[w], ref(w), "reader"), room.seen_by(w).block()]
        goes("redstone")
        talk("I once cheated at cards.", who, **kept(TOLD, CARD))
        goes(PLACE)
        check("one who was not there is told what was said", not any(CARD in x for x in shows(second)), shows(second)[0])
        check("...or the one who said it is not", all(CARD in x for x in shows(who)), shows(who)[0])
        absent = next(n for n in map(room.store.load_npc, sorted(room.store.list_npcs())) if n.id not in facts(who)[-1].data["seen"] and not n.gone)
        stood_by = room.store.load_npc(next(i for i in facts(who)[-1].data["seen"] if i != keeper.id))
        hears = lambda n: CARD in lasting.told_person(room.scenes[who], n, ref(who))
        check("...a person who was not there is, or keeps a memory of it", not hears(absent) and not any(CARD in m["text"] for m in simlib.remembered(room.store, absent.id)), absent.id)
        check("...or the one it was said to, or who stood by, is not", hears(room.store.load_npc(keeper.id)) and hears(stood_by), stood_by.id)
        forgot = room.store.load_npc(keeper.id)
        with patch.object(lasting, "_did", lambda *a: ("", False)):
            block = lasting.told_person(room.scenes[who], forgot, ref(who))
        check("a word whose speaker is forgotten is said to be another's", "between you and someone)" in block and "someone else" not in block, block)
        room.inside(lambda w: lasting.end(w, w.acting, facts(who)[-1]), who)
        HERE = f"The stranger said they once won at cards in {'Parth' if who else 'Ironvein'}."
        talk("I once won at cards.", who, **kept(TOLD, HERE))
        check("a second character who was there is not told", all(HERE in x for x in shows(second)), shows(second)[0])
        room.inside(lambda w: lasting.end(w, w.acting, facts(who)[-1]), who)
        # said again, it is known to whoever hears it then
        by = room.store.load_npc(stood_by.id)
        out = lambda: patch.object(presence, "people_for", lambda w, a, _was=presence.people_for: [n for n in _was(w, a) if n.id != by.id])
        rows_of = lambda n, words: [m["text"] for m in simlib.remembered(room.store, n) if words in m["text"]]
        for again, both in (("in the same words", True), ("shortened, before someone new", False), ("shortened, before the same few", None)):
            WON = f"The stranger said they won {'a mule' if both else 'a goat' if both is None else 'a sow'} at dice in {'Parth' if who else 'Ironvein'}."
            SHORT = WON if both else WON.partition(" at dice")[0] + "."
            goes("redstone")
            with out():
                talk("I won a beast at dice.", who, **kept(TOLD, WON))
                first = facts(who)[-1]
                if both is None:
                    talk("I won a beast, I say.", who, **kept(TOLD, SHORT))
            goes(PLACE)
            check("one who was away when it was said is told already", not any(WON in x for x in shows(second)) and by.id not in first.data["seen"] and rows_of(by.id, WON) == [], first.data)
            if both is not None:
                t = talk("I won a beast, I say.", who, **kept(TOLD, SHORT))
            now = [f for f in facts(who) if f.since >= first.since and "won a" in f.data["what"]]
            settle()
            if both:
                check(f"a word said again {again} is a second fact, or a second line", len(now) == 1 and lines(t) == [] and now[0].since == first.since, now)
                check("...or one who hears it now is not told", all(WON in x for x in shows(second)) and WON in lasting.told_person(room.scenes[who], room.store.load_npc(by.id), ref(who)),
                      (now[0].data["known"], now[0].data["seen"]))
                check("...or keeps no memory of it, or another keeps two", [len(rows_of(n, WON)) for n in (by.id, keeper.id)] == [1, 1] and rows_of(by.id, WON)[0].startswith("I heard this said"),
                      (rows_of(by.id, WON), rows_of(keeper.id, WON)))
                room.reopen()
                settle()
                check("...or a save and a load lose it", ref(second) in facts(who)[-1].data["known"] and by.id in facts(who)[-1].data["seen"] and all(WON in x for x in shows(second)), facts(who)[-1].data)
            elif both is False:
                check(f"a word said again {again} tells them more than they heard", [f.data["what"] for f in now] == [WON, SHORT] and all(SHORT in x and WON not in x for x in shows(second)), now)
            else:
                check(f"a word said again {again} is a second fact", [f.data["what"] for f in now] == [WON], now)
            for f in now:
                room.inside(lambda w: lasting.end(w, w.acting, f), who)

        # a word an act takes back: its row is for those who heard it
        TOOK = f"The stranger said they fear {'geese' if who else 'bells'}."
        goes("redstone")
        with out():
            talk("I fear them.", who, **kept(TOLD, TOOK))
        goes(PLACE)
        t = room.say("I take back what I said of my fears.", ruling(gone=[TOOK]), who=who)
        row = next((r for r in t.rows if r.get("say", "").startswith("No longer so: ") and TOOK in r["say"]), {})
        sees = lambda viewer: viewer in row.get("visible_to", [viewer])
        check("the end of a word is told to one who never heard it", row and not sees(f"npc:{by.id}") and not sees(f"character:{ref(second)}"), (row, t.failures))
        check("...or not to one who did", row and sees(f"npc:{keeper.id}") and sees(f"character:{ref(who)}"), row)

        mark = room.inside(lambda w: lasting.leave(w, w.acting, on=room.table.ref, at="", what="A star is cut in the table."), who)[0]
        check("a fact an act leaves is kept from who did not see it made", all("A star is cut" in x for x in shows(second)) and "A star is cut" in
              lasting.told_person(room.scenes[who], absent, ref(who)) and ref(who) in mark.data["known"], (mark.data["known"], shows(second)[0]))     # (f1026) and whoever saw it left
        room.inside(lambda w: lasting.end(w, w.acting, mark), who)

        # ---------- a talk that may leave no fact is today's talk, and keeps today's row
        from scenes import investigation
        GOOSE = "The stranger promised the innkeeper a goose."

        def as_if(prepare=None, **more):
            talks = type(ws).on_talk

            def on_talk(self, intent, text, **k):
                undo = prepare(self, intent) if prepare else None
                try:
                    return talks(self, intent, text, **{**k, **more})
                finally:
                    if undo:
                        undo()
            return patch.object(type(ws), "on_talk", on_talk)

        def fighting(scene, intent):
            scene.combat = MagicMock()
            return lambda: setattr(scene, "combat", None)

        def aside(scene, intent):
            intent._private_delivery = investigation.PrivateDelivery(scene.acting, keeper.id, "I promise you a goose.", "I promise you a goose.", keeper.label(scene.acting))
        for name, how, leaves in (("one who only answers", as_if(answer_only=True), True), ("a talk in a fight", as_if(fighting), False), ("a word to one alone", as_if(aside), False)):
            n, had = len(facts()), len(heard())
            with how:
                t = talk("I promise you a goose.", who, they_promised="a goose", **kept(PROMISED, GOOSE, "they"))
            check(f"{name}: a promise leaves nothing at all", (len(facts()) - n, len(heard()) - had) == ((1, 0) if leaves else (0, 1)), (len(facts()) - n, len(heard()) - had, t.failures))
            check("...or the reply is asked under the other contract", ("anyOf" in REPLIES[0][0]) is leaves and (LAST in REPLIES[0][1][1]) is leaves, sorted(REPLIES[0][0]))
            for f in [f for f in facts(who) if f.data["what"] == GOOSE]:
                room.inside(lambda w: lasting.end(w, w.acting, f), who)
        before_key = len(heard())

        # ---------- a claim, as it was said; and whose fact is whose
        TAX = "The stranger said they are the king's tax collector."
        t = talk("I am the king's tax collector.", who, **kept(TOLD, TAX))
        check("a claim is not kept as it was said, or somebody owes it", facts(who)[-1].data["what"] == TAX and facts(who)[-1].data["source"]["owes"] == "nobody", facts(who))
        if who:
            check("the second character's word is the first's, or ends it", facts("") == firsts and len(firsts) == 1 and len(facts(SECOND)) == 4,
                  [(f.owner, f.data["what"]) for f in facts()])
        purse = room.character(who).coins
        t = talk("Keep these twenty silver for me.", who, **kept(AGREED, "The innkeeper agreed to keep twenty silver for the stranger.", "you"))
        check("coin or a thing moves on a word", room.character(who).coins == purse and facts(who)[-1].data["coin"] == 0 and room.sound() == [], facts(who)[-1])

        # ---------- a word owed does not lapse; a thing told does
        def older(w):
            for f in facts(who):
                f.since -= (lasting.L["fade_days"] + 1) * 1440
                w.store.save_entity(f)
        owed = {f.ref for f in facts(who) if f.data["source"]["owes"] != "nobody"}
        room.inside(older, who)
        check("a word owed is no longer shown past its days", ORE in room.seen_by(who).block() and TAX not in room.seen_by(who).block(), room.seen_by(who).block())
        room.inside(lambda w: lasting.fade(w, w.acting, PLACE), who)
        check("a word owed ends by age, or a claim does not", {f.ref for f in facts(who)} == owed and owed, ([f.data["what"] for f in facts(who)], len(owed)))
        room.inside(lambda w: [lasting.leave(w, w.acting, on=f"npc:{keeper.id}", at="", what=f"The innkeeper has ribbon number {i} on.") for i in range(lasting.L["per_person"] + 2)], who)
        check("...or is the first to go when a person's count is full", owed <= {f.ref for f in facts(who)} and len(facts()) <= lasting.L["per_person"], [f.data["what"] for f in facts()])
        words = ["mend the roof", "bring salt", "sing at the wedding", "find the lost goat", "carry a letter north", "pay for the window", "sweep the yard", "teach the boy to read"]
        for w_ in words:
            talk(f"I'll {w_}.", who, **kept(PROMISED, f"The stranger promised to {w_}.", "they"))
        check("words owed pile up past a person's count", len(facts()) <= lasting.L["per_person"], len(facts()))
        for f in facts(who):
            room.inside(lambda w: lasting.end(w, w.acting, f), who)

        # ---------- a reply that does not stand
        with patch.object(type(ws), "show_speech", side_effect=RuntimeError("the page failed")):
            t = talk("I promise you a barrel of cider.", who, **kept(PROMISED, "The stranger promised the innkeeper a barrel of cider.", "they"))
        check("a reply taken back leaves its word", facts(who) == [], (facts(who), t.states))
        for f in [f for f in facts()]:
            room.inside(lambda w: lasting.end(w, w.acting, f), who)
    # ---------- the paths that clear what a reply carries, and the ways of talk that are not asked
    from scenes import witness_publication
    R = contracts.reply_contract(True, True, True)
    full = R.model_validate({"speech": "Aye.", "intent": "share", "they_promised": "to pay", **kept(PROMISED, ORE, "they")})
    check("a reply that says what is left carries the promise row too", full.answers("p")[0].they_promised == "" and full.after == KEPT, full)
    clear = witness_publication.WitnessPage.spoken_answer(full)
    from engine import said
    n = len(facts())
    room.inside(lambda w: said.keep(w, w.acting, keeper, clear, "I promise."))
    check("an answer from a written entry leaves the word it was cleared of", clear.after == "" and len(facts()) == n, clear)
    for who in ("", SECOND):
        had = len(heard())
        stub.reply_extra = {"speech": next(SPEECHES), "intent": "share", **kept(PROMISED, "The stranger promised the innkeeper a nod.", "they")}
        del REPLIES[:]
        room.say("*I nod to the innkeeper*", who=who, kind="talk", target=keeper.id, speech="")
        stub.reply_extra = None
        check("a line with nothing said aloud leaves a word, or is asked for one", len(facts()) == n and len(heard()) == had and REPLIES and "anyOf" not in REPLIES[0][0], (facts(), len(REPLIES)))
    from scenes import typed_market
    P = typed_market.SellerPublication(ws, keeper, "How much?")
    decision = SimpleNamespace(price_lines=(), product_fact="", coverage="Two silver.")
    with patch.object(typed_market, "remember_spoken_price", lambda *a, **k: decision):
        sold, answer = P.review(full, full)
    check("a reply the market replaced leaves the word it was cleared of", sold.after == "" and answer.after == "", (sold, answer))
    del REPLIES[:]
    stub.reply_extra = None
    life.converse_many(keeper, room.store, ws.world, ws.catalog, [], [("a", "the stranger", "I promise you ore."), ("b", "their friend", "And I salt.")])
    check("two at once are asked what the exchange leaves", len(REPLIES) == 1 and LAST not in REPLIES[0][1][1] and "after" not in str(REPLIES[0][0]["properties"]), sorted(REPLIES[0][0]["properties"]))
    req = life.reply_request(keeper, room.store, ws.world, ws.catalog, [], "A cup falls.", who=ws.acting, remark=True)
    check("...or one who only remarks on what happened", LAST not in str(req.prompt) and req.contract is contracts.NPCRemark)
    check("...or a hire, or the mentor", not any("after" in getattr(contracts, c).model_json_schema()["properties"] for c in ("CompanionReply", "MentorReply", "NPCSpeech")))

for word in (*contracts.AFTER, *contracts.LEFT_KINDS, *contracts.WHO_OWES):
    check(f"the paragraph does not give the word '{word}'", f'"{word}"' in " ".join(prompts.LEAVES_ASK.split()), word)
bad_yaml = copy.deepcopy(lasting.L)
bad_yaml["receipts"]["said"], bad_yaml["spoken"] = "Remembered.", {**(bad_yaml.get("spoken") or {}), "mark": "said {when}", "other": "someone"}
check("a line with no person in it starts the game", all(any(k in x for x in lasting.problems(bad_yaml)) for k in ("receipts.said", "spoken.mark", "spoken.other")), lasting.problems(bad_yaml))
check("the data does not hold together", data_check.check() == [], data_check.check()[:5])
finish()
