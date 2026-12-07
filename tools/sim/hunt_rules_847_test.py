"""(f847) The first hunt says its rules before the first blow; a way out a fight forbids is refused before the attempt; a line to a
bystander is theirs (doc 42 step 1h, row H2; docs/design/46 section C). Every blind tester met the first wolf hunt as broken: nothing
before the first blow said the hunt was theirs alone, "Maren, attack the wolves!" was read as the player's own attack and spent the
turn (the fight asked addressing about its allies only, and she stands back), and running was refused only once tried. The owner,
2026-11-25: "the tutorial should be forced to go through the motions (think like a pokemon tutorial where you can't run)".
Held here, through the real turn where the game has one:
- her hunt: one of the two approved opening lines, exactly as approved and asked of no model, once, as the hunt begins and before
  the player's first line of the fight, in her record of what she has said; never in the troll fight; the pane's approved line
  from the fight's first showing;
- "I run", a taming and words at the wolves in her hunt: no round, no health, no dice, no fact, no telling of a round, her existing
  line, and no "You attack instead."; a talk said to no one is the reader's (her old tests gone): read as talk, it is talk at the
  wolves, refused free; read as an improvised act, a round; the troll's flight refused at no cost in the pane's line; a flight asked
  of the service directly in a fight that forbids it is never tried; a fight that allows fleeing: the flight tried as before;
- lines to her in the hunt, read by engine/addressing.py: asked to fight (an order whose word opens what is said or follows a "you"),
  one of the two approved refusals, asked of no model, no round and no reading of the fight's; thanks, a draught held out, "take a
  breath" and the like, and a question: her talk, never a refusal; a line with any clause said to no one ("Maren, watch this. Stab
  wolf 1."), the player's own part, or only her name in it: the fight's reader's; "Hey Maren take the left wolf" (no comma) is
  said to no one by addressing (f841) and is the reader's;
- a fight that is not hers while she walks with the character: she stands by in it too, and a line to her is hers;
- a person present who is not fighting, not her: they answer, by the talk road they answer by outside a fight, no round, no reading
  of the fight's, no model call inside the line's transaction (f470), and nothing changes hands: finished work for them is not
  handed in mid-fight, and the same line after the fight hands it in; a line with a clause of the player's own is the reader's;
- rule 8 of doc 45: a second character beside the first types the flight, "Maren, attack the wolves!" and a question to her: the
  refusals and the answer are theirs, under what they know her as, and the first character's record and the fight's round are as
  they were; their line to a townsperson falls to the fight's reader (a known fault: on_talk takes no id).
Run: python tools/sim/hunt_rules_847_test.py"""
import json
import random
import sys
sys.path.insert(0, ".")
import simlib
from types import SimpleNamespace as NS
stub = simlib.Stub("warrior", 847)
simlib.install(stub)
CHOICE = [{"kind": "attack", "target": "e0"}]
stub.bot = NS(combat_choice=lambda: dict(CHOICE[0]))
stub.a_Narration = lambda u, k: {"text": "The fight goes on."}
import config                                                                                        # noqa: E402
from engine import combat, ground_words, mentor, operation, streams                                  # noqa: E402
from ui import console                                                                               # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


ASKED = []                                                   # (title, the operation open when asked, or None)
real = simlib.below()


def chat(**k):
    op = operation.current()
    words = " ".join(str(m.get("content", "")) for m in k["messages"] if m.get("role") == "user")
    ASKED.append((k["format"].get("title"), op.kind if op is not None else None, words))
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat, embed=None)
SHOWN = simlib.quiet_console()
SAID, PANES, PANEL = [], [], []
console.put("say", lambda t, s="": SAID.append((s, str(t))))
console.put("npc_says", lambda s, t, g="": SAID.append((s, str(t))))
console.put("dialogue", lambda b, s, t, a: SAID.append((s, str(t))))
console.put("combat_state", lambda data: (PANES.append(data) if data else None) or False)
console.put("combat_panel", lambda lines: PANEL.append(list(lines)))
DICE = {}
_begin = streams.begin


def begin(*a, **k):                                          # the fight's die as each input begins: a line that rolls nothing leaves it so
    _begin(*a, **k)
    DICE["combat"] = streams.get("combat").getstate()


streams.begin = begin

M = mentor.M
L = M["lessons"]
YOURS, NO_FIGHT = L.get("yours") or [], L.get("no_fight") or []
NO_RUN, NO_TALK, TROLL_RUN = L["no_run"], L["no_talk"], M["troll_combat"]["no_run"]
CANT_RUN = ground_words.flat(ground_words.P).get("no_flight", "")

# ---- the approved lines, in data beside their like, checked at startup
check("the pane's line is in data word for word", CANT_RUN == "You can't run from this one.", CANT_RUN)
check("her opening, a pool of two, word for word", YOURS == ["This one's yours. I step in if you're dying.", "They're yours. Don't look at me."], YOURS)
check("her refusal when asked to fight, a pool of two, word for word",
      NO_FIGHT == ["No. You fight. I watch.", "I'm not doing it for you. Closest one. Go."], NO_FIGHT)
check("her refusals for running and for talking to the wolves stand word for word",
      NO_RUN == ["No. They're faster than you. Fight.", "You run from wolves, they just chase you down. Stand and fight."]
      and NO_TALK == ["They're wolves. They're not going to listen. Fight.", "You can talk to me. Not to them. Fight."], (NO_RUN, NO_TALK))
check("...none with a dash", not any(c in s for s in YOURS + NO_FIGHT + [CANT_RUN] for c in ("—", "–", " - ")))
from engine import data_check                                                                        # noqa: E402
check("...and checked at startup with the pane's words and hers", not ground_words.problems() and not data_check.hunt_lines_problems()
      if hasattr(data_check, "hunt_lines_problems") else False, ground_words.problems())


def state(f):
    """What a round would move: the round, each fighter's health and place, the facts written, the blows."""
    return f.round, {x.id: (round(x.hp, 3), x.zone_id, x.alive) for x in f.fighters}, f.fact_seq, len(f.hits)


def since(n, title):
    return [a for a in ASKED[n:] if a[0] == title]


def hers(n, pool, label=None):
    return [t for s, t in SAID[n:] if t in pool and (label is None or s == label)]


def notes(n):
    return [t for k, t in SHOWN[n:] if k == "note"]


def voiced(n, lines):
    """The model calls since n that put her lines in her words and carry any of these lines (none when they are shown as written)."""
    put = lambda a: (a[2].split("LINES TO SAY", 1)[-1] if a[0] == "MentorLines" else a[2].split("POINTS TO COVER", 1)[-1].split("HOW IT ENDS")[0])
    return [a[0] for a in ASKED[n:] if a[0] in ("MentorLines", "MentorSpeech") and any(x in put(a) for x in lines)]


def hunt(name):
    g = simlib.campaign(name, "warrior", seed=5, location="greywood", never_mentor=False)
    w = g.scene
    w.narrate = lambda e, t="": None
    w.show_exits = lambda *a, **k: None
    config.TURN_LOG_PATH = str(simlib.saves_path(f"{name}_turns.jsonl"))
    mentor.set_stage(w.player, "hunt")
    w.player.mentor.update({"introduced": True, "briefed": True})
    w.mentor_join_party()
    g.store.save_player(w.player)
    return g, w


# ---- 1. her hunt, begun through the real turn
g, w = hunt("hunt847")
stub.plan = [{"kind": "search", "seek": "wolves"}]
s0, p0, n0 = len(SAID), len(PANES), len(ASKED)
w.turn("I search for wolves")
stub.plan = None
sc = w.combat
f = sc.fight if sc is not None else None
check("(the wolves are found through the turn: her hunt is on)", f is not None and f.mentor and not f.mentor_troll, sc)
opening = hers(s0, YOURS, mentor.NAME)
check("as the hunt begins she says one of the two opening lines, word for word, once, under her name", len(opening) == 1, SAID[s0:])
check("...as approved: no model is asked to put it in her words, and the hunt's start asks only its found and start lines",
      not voiced(n0, YOURS) and len(since(n0, "MentorLines")) == 1 and len(since(n0, "MentorSpeech")) == 1, [a[:2] for a in ASKED[n0:]])
start_at = next((i for i, (s, t) in enumerate(SAID[s0:]) if t in YOURS), None)
check("...said as the fight begins, after it is on and before the player's first line of it (the line that found them)",
      start_at is not None and PANES[p0:] and f is not None and not f.rounds_fought and f.round == 1, (start_at, f and f.round))
check("...and kept in the acting character's record of what she has said", opening and any(t == opening[0] for _w, t in w.player.mentor.get("chat", [])),
      w.player.mentor.get("chat", [])[-3:])
first = PANES[p0] if len(PANES) > p0 else {}
check("the pane says it from the fight's first showing", first.get("no_flight") == CANT_RUN, sorted(first))
check("...the terminal's pane too", CANT_RUN and PANEL and any(CANT_RUN in s for s in PANEL[-1]), PANEL[-1:] if PANEL else None)
for e in f.enemies():
    e.hp = e.max_hp = 600                                    # the hunt lasts
w.store.save_combat(sc.to_json())

# ---- 2. the ways out her hunt forbids, typed: refused before the attempt, nothing spent
for kind, text, pool in (("flee", "I run for the trees", NO_RUN), ("tame", "I try to tame the nearest wolf", NO_TALK),
                         ("talk", "Easy now, wolf. Go home.", NO_TALK)):
    CHOICE[0] = {"kind": kind, "target": "e0", "approach": "persuade"}
    f = w.combat.fight
    before, n, s, sh = state(f), len(ASKED), len(SAID), len(SHOWN)
    stood = w.turn(text)
    f = w.combat.fight
    check(f"{kind}: refused, no round, no health, no fact, no blow", stood is True and state(f) == before, (state(f), before))
    check(f"{kind}: no die of the fight's drawn", streams.get("combat").getstate() == DICE.get("combat"))
    check(f"{kind}: her existing line said", len(hers(s, pool, mentor.NAME)) == 1, SAID[s:])
    check(f"{kind}: nothing told as a round, no telling asked", not [t for k_, t in SHOWN[sh:] if k_ == "narrate"] and not since(n, "Narration"),
          SHOWN[sh:])
    check(f"{kind}: no 'You attack instead.'", not any("attack instead" in t for t in notes(sh)), notes(sh))

# whose a talk said to no one is: f840's rule (mentor_wants_talk), in the fight as outside it; in the hunt nobody else is here
CHOICE[0] = {"kind": "talk", "target": "", "approach": ""}
for text in ("What now?", "which one is hurt worst?", "*nods at Maren*"):
    f = w.combat.fight
    before, n, s = state(f), len(ASKED), len(SAID)
    w.turn(text)
    f = w.combat.fight
    check(f"{text!r}, read as a talk aimed at no one: hers by f840's rule, answered, free, never her no_talk line",
          since(n, "MentorReply") and state(f) == before and not hers(s, NO_TALK), (SAID[s:], [a[:2] for a in ASKED[n:]]))
CHOICE[0] = {"kind": "other", "target": "e1", "summary": "looks for an opening"}
f = w.combat.fight
r0, n = f.round, len(ASKED)
w.turn("What now? I look for an opening.")
f = w.combat.fight
check("(known) a question to no one read as an improvised act is played as a round, as the reader read it", since(n, "CombatIntent")
      and f.round == r0 + 1 and not since(n, "MentorReply"), (f.round, r0, ASKED[n:]))

# the service asked directly: a flight her hunt forbids is never tried
from scenes.combat_scene import service_of                                                          # noqa: E402
from services.fight import RoundIntent                                                              # noqa: E402
f = w.combat.fight
before = state(f)
out = service_of(w, random.Random(3)).round(f, RoundIntent(kind="flee", words="I run"))
check("the service asked for a flight in a fight that forbids it refuses it: no round, no fact, the pane's line",
      out.kind == "refused" and out.notes == [CANT_RUN] and state(f) == before, (out.kind, out.notes))

# ---- 3. lines to her in the hunt, read by engine/addressing.py
CHOICE[0] = {"kind": "attack", "target": "e1"}               # what the fight's reader made of them before: the player's own attack
ASKS = ("Maren, attack the wolves!", "Maren, you finish off the wounded one, please", "Thanks Maren, attack the wolves",
        "Maren, help me! attack the wolves!", "Maren, you take the left one", "Okay Maren, kill it",
        "Maren, strike now", "Maren, attack the pack", "Maren, kill the beast", "Maren, take out the leader", "Maren, go for the throat",
        "Maren, kill it", "Maren, you hit them", "Maren, cover me", "Maren, guard my back", "Maren, heal me",
        "Maren, shoot the one on the left", "Maren, take them down")
from engine import inventory                                                                         # noqa: E402
def drop_draughts():
    w.player.character.inventory = [i for i in w.player.character.inventory if i.good != M["hunt"]["potion"]]
    w.store.save_player(w.player)
for text in ASKS:
    f = w.combat.fight
    before, n, s = state(f), len(ASKED), len(SAID)
    w.turn(text)
    f = w.combat.fight
    check(f"{text!r}: one of her two approved refusals, as approved, no round, no reading of the fight's", len(hers(s, NO_FIGHT, mentor.NAME)) == 1
          and state(f) == before and not since(n, "CombatIntent") and not since(n, "MentorLines") and not since(n, "MentorSpeech"),
          (SAID[s:], state(f) == before, [a[:2] for a in ASKED[n:]]))
# known misses of the word rule, pinned as they are: listed, not tuned on
drop_draughts()
for text, got in (("Maren, take my thanks", "refused"), ("Maren, take this draught", "refused"),      # (none carried)
                  ("Maren, get the big one", "talk"), ("Maren, take a breath, I've got this", "refused"),
                  ("Maren, sorry. Attack is my only plan", "refused")):
    f = w.combat.fight
    before, n, s = state(f), len(ASKED), len(SAID)
    w.turn(text)
    f = w.combat.fight
    seen = "refused" if hers(s, NO_FIGHT, mentor.NAME) else "talk" if since(n, "MentorReply") else "?"
    check(f"(known miss) {text!r}: {got}, free either way", seen == got and state(f) == before, (seen, SAID[s:]))
w.to_pack(inventory.make_good(M["hunt"]["potion"]))
w.store.save_player(w.player)
for text in ("Maren, how many are left?", "Thanks Maren, nice fighting", "Maren, thanks for guarding me", "Maren, take this draught",
             "Maren, guard your tongue", "Maren, cover your ears", "Maren, heal quickly, do they?"):
    f = w.combat.fight
    before, n, s = state(f), len(ASKED), len(SAID)
    w.turn(text)
    f = w.combat.fight
    check(f"{text!r}: her talk, free of a turn, no reading of the fight's, no refusal", since(n, "MentorReply") and state(f) == before
          and not since(n, "CombatIntent") and not hers(s, NO_FIGHT), (ASKED[n:], state(f) == before))
CHOICE[0] = {"kind": "attack", "target": "e1"}
for text, why in (("I attack wolf 1, Maren, you take wolf 2", "the player's own part and words to her: the player's attack runs"),
                  ("I glance at Maren and swing at the wolf", "a line that only names her is the player's own"),
                  ("Sorry Maren, I should have attacked sooner", "words to her with a part of the player's own (f841): the reader's"),
                  ("Hey Maren take the left wolf", "no comma and nothing setting her name off: addressing says it is said to no one (f841), "
                                                   "so it is the reader's, as it was"),
                  ("Maren, watch this. Stab wolf 1.", "a clause said to no one, the player's own with no I: the reader's, the stab played"),
                  ("Maren, how many are left? Swing at wolf 2.", "a question to her and a deed said to no one: the reader's")):
    f = w.combat.fight
    r0, n, s = f.round, len(ASKED), len(SAID)
    w.turn(text)
    f = w.combat.fight if w.combat else f
    check(f"{text!r}: {why}; read by the fight, a round played, no refusal of hers and no talk", since(n, "CombatIntent") and f.round == r0 + 1
          and not hers(s, NO_FIGHT) and not since(n, "MentorReply"), (since(n, "CombatIntent"), f.round, r0, SAID[s:]))

# ---- 3b. words no one here takes, in her fight, are words at the foes: refused in her line, never a parley (no die, no fact, no talked)
from npc.models import NPC                                                                           # noqa: E402
herb = NPC(id="herb847", name="Tam Reed", people="human", role="herbalist", location="greywood", traits=[], trust=50)


def not_hers(w):
    """Someone present, the talk open with them and the last talk to them, her last words old: f840's rule does not give her the line."""
    w.present, w.partner = [herb], herb
    mentor.talked_elsewhere(w.player)
    w.player.mentor["spoke_at"] = -50


def parley_free(w, text, target, pool, label=mentor.NAME):
    f = w.combat.fight
    talked0, before, n, s = [e.talked for e in f.enemies()], state(f), len(ASKED), len(SAID)
    CHOICE[0] = {"kind": "talk", "target": target, "approach": "persuade"}
    w.turn(text)
    f = w.combat.fight
    check(f"{text!r} (talk aimed at {target or 'no one'}): refused in her no_talk line, free: no round, no fact, no die, no talked",
          len(hers(s, pool, label)) == 1 and state(f) == before and [e.talked for e in f.enemies()] == talked0
          and streams.get("combat").getstate() == DICE.get("combat") and not since(n, "MentorReply"), (SAID[s:], state(f) == before))


not_hers(w)
parley_free(w, "Stand down, all of you", "", NO_TALK)
w.player.party.append({"id": "h847", "name": "Bram Voss", "role": "fighter", "level": 1, "permanent": True})
w.store.save_player(w.player)
parley_free(w, "Keep your head down.", "h847", NO_TALK)        # aimed at a hire the line does not name, who is no fighter here
w.player.party = [m for m in w.player.party if m["id"] != "h847"]
w.store.save_player(w.player)
f = w.combat.fight
talked0, before = [e.talked for e in f.enemies()], state(f)
out = service_of(w, random.Random(4)).round(f, RoundIntent(kind="talk", target="", words="Stand down, all of you"))
check("the service asked directly for words in her fight refuses them: no fact, no talked, no round", out.kind == "refused"
      and state(f) == before and [e.talked for e in f.enemies()] == talked0, (out.kind, out.notes))
w.present, w.partner = [], None

# ---- 4. rule 8 (doc 45): a second character beside the first, who knows her only as the woman she was
mine = dict(w.player.mentor)
mine["chat"] = [list(x) for x in w.player.mentor.get("chat", [])]
two = {k: v for k, v in mine.items() if k not in ("introduced", "chat", "said")}
second = simlib.stood_beside(w, "second", mentor=two)
check("(the second does not know her name; the first does)", w.mentor_label("second") == M["unnamed"] and w.mentor_label(w.acting) == mentor.NAME)
f = w.combat.fight
first_chat = [list(x) for x in w.player.mentor.get("chat", [])]
CHOICE[0] = {"kind": "flee", "target": "e0"}
before, s = state(f), len(SAID)
w.combat.turn("I run", who="second")
check("rule 8: the second's flight is refused at no cost, in her line, under what the second knows her as",
      state(w.combat.fight) == before and len(hers(s, NO_RUN, M["unnamed"])) == 1 and not hers(s, NO_RUN, mentor.NAME), SAID[s:])
check("...kept in the second's record, not the first's", any(t in NO_RUN for _w, t in second.mentor.get("chat", []))
      and w.player.mentor.get("chat", []) == first_chat, (second.mentor.get("chat"), w.player.mentor.get("chat", [])[-2:]))
n, s = len(SAID), len(SAID)
w.combat.turn("Maren, attack the wolves!", who="second")
check("rule 8: the second's \"Maren, attack the wolves!\" is refused at no cost, as approved, under what the second knows her as",
      state(w.combat.fight) == before and len(hers(s, NO_FIGHT, M["unnamed"])) == 1 and not hers(s, NO_FIGHT, mentor.NAME), SAID[s:])
check("...kept in the second's record, the first's as it was", any(t in NO_FIGHT for _w, t in second.mentor.get("chat", []))
      and w.player.mentor.get("chat", []) == first_chat, second.mentor.get("chat"))
# f840's rule by each character's own record: someone else here, so the last talk decides
from npc.models import NPC                                                                           # noqa: E402
woodcutter = NPC(id="cutter847", name="Hob Venn", people="human", role="woodcutter", location="greywood", traits=[], trust=50)
w.present = [woodcutter]
mentor.talked_to(second)
mentor.talked_elsewhere(w.player)
second.mentor["spoke_at"] = w.player.mentor["spoke_at"] = 0
w.partner = None
CHOICE[0] = {"kind": "talk", "target": "", "approach": ""}
n, s = len(ASKED), len(SAID)
w.combat.turn("What now?", who="second")
check("rule 8: the second, whose last talk was to her, says \"What now?\": hers, under what the second knows her as",
      since(n, "MentorReply") and [x for x in SAID[s:] if x[0] == M["unnamed"]] and state(w.combat.fight) == before, (SAID[s:], ASKED[n:]))
n, s = len(ASKED), len(SAID)
w.combat.turn("What now?")
check("...the first, whose last talk was to another, says it: not hers to answer; in her fight it is words at the foes, refused in "
      "her no_talk line, free", not since(n, "MentorReply") and len(hers(s, NO_TALK, mentor.NAME)) == 1
      and state(w.combat.fight) == before, (SAID[s:], [a[:2] for a in ASKED[n:]]))
mentor.talked_elsewhere(second)
second.mentor["spoke_at"] = 0
n, s = len(ASKED), len(SAID)
w.combat.turn("Stand down, all of you", who="second")
check("rule 8: the bar holds for the second too, whoever stood by: words no one takes are refused under what the second knows her as",
      not since(n, "MentorReply") and len(hers(s, NO_TALK, M["unnamed"])) == 1 and not hers(s, NO_TALK, mentor.NAME)
      and state(w.combat.fight) == before, SAID[s:])
w.present = []
before, first_chat = state(w.combat.fight), [list(x) for x in w.player.mentor.get("chat", [])]
n, s = len(ASKED), len(SAID)
w.combat.turn("Maren, how many are left?", who="second")
check("rule 8: the second's question to her is hers to answer, free, under what the second knows her as",
      since(n, "MentorReply") and state(w.combat.fight) == before and [x for x in SAID[s:] if x[0] == M["unnamed"]] and not [x for x in SAID[s:] if x[0] == mentor.NAME],
      SAID[s:])
check("...the exchange kept in the second's record; the first's is as it was",
      any(t == "Maren, how many are left?" for _w, t in second.mentor.get("chat", [])) and w.player.mentor.get("chat", []) == first_chat,
      second.mentor.get("chat"))
del w.player_of
g.close()

# ---- 5. the troll fight: she fights, so no opening line; running is refused before the attempt, in the pane's line
g, w = hunt("troll847")
mentor.set_stage(w.player, "harvest")
s0, p0 = len(SAID), len(PANES)
w.mentor_troll()
tf = w.combat.fight
check("(the troll fight, her in it)", tf.mentor_troll and tf.mentor_in)
check("no opening line of the hunt's in the troll fight", not hers(s0, YOURS), SAID[s0:])
check("the troll fight's pane says it from its first showing", len(PANES) > p0 and PANES[p0].get("no_flight") == CANT_RUN)
w.store.save_combat(w.combat.to_json())
CHOICE[0] = {"kind": "flee", "target": "e1"}
before, n, s, sh = state(tf), len(ASKED), len(SAID), len(SHOWN)
w.turn("I run")
tf = w.combat.fight
check("running from the troll: refused, no round, no fact, no die", state(tf) == before and streams.get("combat").getstate() == DICE.get("combat"),
      (state(tf), before))
check("...in the pane's approved line (her troll line waits for the owner's read), never the old tried-and-failed line",
      notes(sh) == [CANT_RUN] and not hers(s, TROLL_RUN) and not any(r.lower() in " ".join(t for _k, t in SHOWN[sh:]).lower()
                                                                     for r in M["troll_combat"]["run_fail"]), (notes(sh), SAID[s:]))
CHOICE[0] = {"kind": "talk", "target": "", "approach": ""}
before, n = state(w.combat.fight), len(ASKED)
w.turn("What now?")
check("in the troll fight a talk aimed at no one is hers by the same rule, free", since(n, "MentorReply") and state(w.combat.fight) == before,
      [a[:2] for a in ASKED[n:]])
herb.location = "greywood"
not_hers(w)
parley_free(w, "Back off, you brute", "", M["troll_combat"]["no_talk"])
tf = w.combat.fight
talked0, before = [e.talked for e in tf.enemies()], state(tf)
out = service_of(w, random.Random(4)).round(tf, RoundIntent(kind="talk", target="", words="Back off, you brute", approach="persuade"))
check("the service asked directly for words in the troll fight refuses them: no fact, no talked, no round", out.kind == "refused"
      and state(tf) == before and [e.talked for e in tf.enemies()] == talked0, (out.kind, out.notes))
g.close()


# ---- 6. fights that are not hers (none forbids fleeing): one fled as before, one she stands by, one with a person standing by
def plain(name, place="south_fields"):
    from engine import battlefield_builder as bb
    from scenes import combat_scene as cs
    from services.fight import FightSpec
    g = simlib.campaign(name, cls="warrior", seed=847, location=place)
    w = g.scene
    w.enter(place)
    wolf = w.world.bestiary["wolf"]
    foes = [combat.fighter_from_creature(wolf, 1, "normal", f"e{i}", f"wolf {i}", "near") for i in (1, 2)]
    for e in foes:
        e.hp = e.max_hp = 600
        e.behaviors["fearless"] = 1
    fight, _ = cs.service_of(w, random.Random(7)).begin(FightSpec(creature=wolf, enemies=foes, battlefield=bb.duel_ground(),
                                                                   place="the test ground"))
    w.combat = cs.CombatScene(w, fight, wolf.name)
    p0 = len(PANES)
    w.combat.show()
    w.store.save_combat(w.combat.to_json())
    return g, w, (PANES[p0] if len(PANES) > p0 else {})


CHOICE[0] = {"kind": "flee", "target": "e1"}
g, w, pane = plain("free847")
check("a fight that allows fleeing: its pane says nothing of it", "no_flight" not in pane, pane.get("no_flight"))
f = w.combat.fight
p0 = len(PANES)
w.turn("I run for it")
lines = [r["line"] for d in PANES[p0:] for r in d.get("recap") or []]
check("...a typed flight is tried as before: the flight's own line in the round's recap, whether it got away or was cut off",
      any("escapes" in s or "cut off" in s for s in lines), lines)
g.close()

# a fight that is not hers while she walks with the character on the hunt: she stands by in it too, and a line to her is hers
g, w, pane = plain("road847")
w.player.mentor.update({"stage": "hunt", "introduced": True})
mentor.set_stage(w.player, "hunt")
w.mentor_join_party()
w.store.save_player(w.player)
check("(she is with the character, and no fighter of this fight)", w.mentor_with(w.acting) and not any(x.name == mentor.NAME for x in w.combat.fight.fighters))
CHOICE[0] = {"kind": "attack", "target": "e1"}
for text, pool in (("Maren, go for the big one!", NO_FIGHT), ("Maren, where did these come from?", None)):
    f = w.combat.fight
    before, n, s = state(f), len(ASKED), len(SAID)
    w.turn(text)
    f = w.combat.fight
    got = hers(s, NO_FIGHT, mentor.NAME)
    check(f"another fight, {text!r}: hers, no round, no reading of the fight's, " + ("her refusal" if pool else "her talk"),
          state(f) == before and not since(n, "CombatIntent") and (len(got) == 1 if pool else (since(n, "MentorReply") and not got)),
          (SAID[s:], ASKED[n:]))
g.close()

# a person here who is not fighting: theirs, by the talk road they answer by outside a fight
from engine import regard                                                                            # noqa: E402
from npc.models import NPC                                                                           # noqa: E402
g, w, pane = plain("bystander847", place="guild_house")
odo = NPC(id="odo847", name="Odo Marr", people="human", role="guild_clerk", location="guild_house", traits=[], trust=50)
w.store.save_npc(odo)
w.present, w.residents = [odo], [odo]
regard.own(odo, w.acting).name_known = True
w.store.save_npc(odo)
job = {"id": 9847, "title": "Find the clerk's lost seal", "kind": "hunt", "letter": "F", "guild": False, "issuer": odo.id,
       "issuer_name": odo.name, "count": 1, "progress": 1}
w.player.quests.append(dict(job))
w.store.save_player(w.player)
coins0 = w.player.character.coins
f = w.combat.fight
legacy0 = set(operation.legacy())


def held_still(w):
    """What a mid-fight answer may not move: goods and key items, coin, the job's hand-in, a secret (the arcs), the round, the time."""
    me = w.player
    return {"pack": sorted((i.name, i.quantity) for i in me.character.inventory), "coin": me.character.coins,
            "jobs": sorted(str(q["id"]) for q in me.quests), "arcs": json.dumps(w.store.load_arcs(), sort_keys=True, default=str),
            "round": w.combat.fight.round, "minutes": w.minutes}


def may_move(w, npc):
    """What it may move, named: facts known, the journal's clues, a situation's terms heard, offers, requests, regard, memory."""
    from engine import obligations
    return {"known": list(w.player.character.knowledge), "regard": regard.of(npc, w.acting).trust,
            "memory": len(w.store.load_npc(npc.id).memories), "open": len(obligations.open_ones(w.store, "request", who=w.acting))}


still0, may0 = held_still(w), may_move(w, odo)
before, n, s = state(f), len(ASKED), len(SAID)
w.turn("Odo, get behind the counter!")
f = w.combat.fight
talked = [a for a in ASKED[n:] if a[0] in ("NPCReply", "NPCSpeech", "NPCDecision")]
check("a person here who is not fighting, spoken to: theirs to answer, by the talk road outside a fight", talked, ASKED[n:])
check("...no round, no reading of the fight's", state(f) == before and not since(n, "CombatIntent"), (state(f), before, ASKED[n:]))
check("...and no model call inside the line's transaction (f470): every one asked outside it", set(operation.legacy()) <= legacy0
      and not [a for a in ASKED[n:] if a[1] is not None], [a[:2] for a in ASKED[n:] if a[1] is not None])
check("...and nothing changes hands mid-fight: their finished work is not handed in, no coin moves",
      any(q["id"] == job["id"] for q in w.player.quests) and w.player.character.coins == coins0, (w.player.quests[-1:], w.player.character.coins, coins0))
check("...nothing it may not move moved: goods and key items, coin, the hand-in, a secret, the round, the time", held_still(w) == still0,
      {k: (still0[k], v) for k, v in held_still(w).items() if still0[k] != v})
print("  what the answer may move, before and after:", may0, may_move(w, odo), file=sys.__stdout__)

# a person told to go, mid-fight: they go for the time the rule gives, the fight goes on, and they no longer stand by
brin = NPC(id="brin847", name="Brin Hale", people="human", role="herbalist", location="guild_house", traits=[], trust=50)
w.store.save_npc(brin)
regard.own(brin, w.acting).name_known = True
w.store.save_npc(brin)
w.present = [odo, brin]
stub.reply_extra = {"intent": "leave", "speech": "Fine. I'm going. Goodbye."}
before, n = state(w.combat.fight), len(ASKED)
w.turn("Brin, get out of here!")
stub.reply_extra = None
gone = w.store.load_npc(brin.id)
check("a person told to go mid-fight goes for the time the rule gives; the fight goes on, no round spent, and they stand by no more",
      w.combat is not None and state(w.combat.fight) == before and gone.away_until > w.minutes and "brin847" not in w.combat.bystanders(w.acting),
      (gone.away_until, w.minutes, sorted(w.combat.bystanders(w.acting)) if w.combat else None))
w.present = [odo]
CHOICE[0] = {"kind": "attack", "target": "e1"}
for text, why in (("I glance at Odo and cut at wolf 1", "a line that only names them is the player's own"),
                  ("Odo, get down! Swing at wolf 1.", "a clause said to no one, the player's own with no I")):
    f = w.combat.fight
    r0, n = f.round, len(ASKED)
    w.turn(text)
    f = w.combat.fight
    check(f"{text!r}: {why}: read by the fight, a round played, no talk", since(n, "CombatIntent") and f.round == r0 + 1
          and not [a for a in ASKED[n:] if a[0] in ("NPCReply", "NPCSpeech", "NPCDecision")], ([a[:2] for a in ASKED[n:]], f.round, r0))
# rule 2 (doc 45): the talk road (on_talk) takes no character's id and answers for the scene's own; the new code takes it for that one
# alone, so a second character's line to a townsperson is not taken by it and is read as any line was
second = simlib.stood_beside(w, "second")
regard.own(odo, "second").name_known = True
f = w.combat.fight
n = len(ASKED)
w.combat.turn("Odo, get behind the counter!", who="second")
check("rule 2, a known fault pinned: a second character's line to a townsperson is not taken by the talk road (on_talk takes no id): "
      "it falls to the fight's reader", since(n, "CombatIntent") and not [a for a in ASKED[n:] if a[0] in ("NPCReply", "NPCSpeech", "NPCDecision")],
      [a[:2] for a in ASKED[n:]])
del w.player_of
# the fight over, the same line to them is the talk road whole: the work is handed in
w.combat = None
w.store.save_combat(None)
stub.plan = [{"kind": "talk", "target": odo.id, "speech": "get behind the counter!"}]
w.turn("Odo, get behind the counter!")
stub.plan = None
check("after the fight the same line to them hands the finished work in", not any(q["id"] == job["id"] for q in w.player.quests),
      [q["id"] for q in w.player.quests])
g.close()

SPY()
if bad:
    print(f"\n{len(bad)} FAILED", file=sys.__stdout__)
    sys.exit(1)
print("\nall passed", file=sys.__stdout__)
