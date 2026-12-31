"""(f1056, and the scene's half of f1057) A day with the mentor that is not played straight through by typed lines (docs/design/
87_maren_a_mentor.md): the sections 3 to 9 that day_1056_test leaves to this one. The class is a lesson that holds however it is come at:
by a button, in another order, by two, from an older save, or without the one who gives it. Held, through whole inputs (a line typed, a
command as the pane sends it), her words the table's own:
3. by the pane: the badge, the posting taken, the walk there and back; each thing is said in the input it is due, once;
4. the troll comes on setting out, typed, on the map and by a word of recall, before a step is taken; on resting, before the hour; on
   looking round again and on going further in; once; going further in before that finds the wolves;
5. a wolf spared, and two: she tells that the clerk pays for three, a search finds as many as are owed, and the animal is the wolf;
6. two characters together: one approach, one taking, a draught and a floor under each, each their own marks and animal;
7. a save from before (storage/migrations.py step 23), at each step of the hunt and in either fight: she stands beside the character and goes
   along, nothing is handed over twice, and it is played on to the end; two characters, a hire, her gone, no record of her; one whose party a
   death let go; what they told her in the old lesson is hers to remember; run again, nothing;
8. without her: gone before the hunt was taken, dead on it, out with another character, not in the house at the pay, or the lesson skipped;
   another town's board is an ordinary one;
9. the hunt is not handed back by a line or by either button; no chance meeting in the wood until it has been left with the troll dead; as
   far as she goes with them she says so by the game's word, and where she waits, and that she is back.
Run: python tools/sim/day_more_1056_test.py"""
import json
import sqlite3
import sys
sys.path.insert(0, "tools/sim")
from maren_day import (DAY, HALL, HER, INN, M, ORDER, POTION, SQUARE, WOOD, at, by_her, check, copied, draughts, end_troll, find, finish, fought, game, here, hers, line, lines_of,
                       opened, paid, pane, put, row, simlib, skin, stage, to_board, to_hall, to_wood, told, until_held, visit, win, words)
from llm.contracts import ActiveProposal
from engine import abilities, along, combat, encounters, ground_words, mentor, pulse, regard, roads, told as told_lines
from scenes import combat_scene
from storage import migrations
from storage.campaign import CampaignStore


def beside(ws, who=""):
    """She stands where the character `who` stands, the one of her, and goes along with them, and they have nobody in their party."""
    who = who or ws.acting
    at = ws.player_of(who).location
    return hers(ws).location == at and ws.store.load_place(at).residents.count(HER) == 1 and ws.mentor_along() == who and not ws.player_of(who).party


def carved(ws, who=""):
    """The animals she has cut for the character `who`, by what is in their pack."""
    return [k.name for k in ws.player_of(who or ws.acting).character.key_items if k.id == f"{HER}_keepsake"]


def home(ws):
    return line(ws, "I walk back to the guild house in Parth.", kind="move", destination=HALL)


def recall(ws):
    """The word that folds the road home, which this character has learnt."""
    c = ws.player.character
    if not any(a.field_use == "word_of_recall" for a in c.actives):
        c.actives.append(abilities.materialize_active(ActiveProposal(name="Waystone Word", description="speaks the word that folds the road home", effect="utility", tier="moderate",
                                                                     reach="self", resource="mana", context="out_of_combat", field_use="word_of_recall")))
    c.mana = c.stamina = 10 ** 6
    ws.store.save_player(ws.player)
    return line(ws, "I speak the Waystone Word.", kind="ability", ability=next(a.id for a in c.actives if a.field_use == "word_of_recall"))


further = lambda ws: line(ws, "I go deeper into the wood.", kind="explore", seek="deeper into the wood")


# ---------------------------------------------------------------- 3. by the pane
g, ws = game("day_more_1056_pane")
line(ws)
pane(ws, f"#goto {HALL}")
got = pane(ws, "#boardjoin")
check("3. joined by the pane, she tells of the wolf hunt in that same input", stage(ws) == "board" and lines_of(row("signed")) in by_her(got), (stage(ws), got))
[post] = ws.board_data()["postings"]
got = pane(ws, f"#boardaccept {post['id']}")
check("...the hunt taken by the pane, she goes along", stage(ws) == "hunt" and beside(ws) and mentor.has_contract(ws.player), (stage(ws), hers(ws).location, ws.mentor_along()))
check("...the draught is in hand by the game's own word before she speaks of it", draughts(ws) == 1 and lines_of(row("taken")) in by_her(got)
      and words(got).index("hands you a healing draught") < words(got).index("The wolves are yours to fight."), got)
check("...and the wood she named is on their map", any(r["id"] == WOOD and r["state"] == "heard" for r in ws.places_data()["far"]), ws.places_data()["far"])   # (f1061)
got = pane(ws, "#goroad northwest")
check("...walked to by the pane, the wood has her in it, and her words of it", ws.player.location == WOOD and beside(ws) and lines_of(row("arrive")) in by_her(got), (hers(ws).location, got))
check("...nothing is left over for the next input, and each is said once, as by typed lines", not ws.remarks and by_her(line(ws)) == ""
      and told(ws) == ["meet", "signed", "taken", "arrive"], (ws.remarks, told(ws)))
got = pane(ws, "#mapgo parth")
check("...and she walks back with them by the map, the hunt still to do", ws.player.location == "parth" and beside(ws) and stage(ws) == "hunt" and by_her(got) == "", (hers(ws).location, got))
g.close()

# ---------------------------------------------------------------- 4. the troll comes, whatever they do next
g, ws = game("day_more_1056_further")
to_wood(ws)
further(ws)
check("4. going further into the wood finds the pack, as looking for it does", ws.combat and ws.combat.fight.mentor and len(ws.combat.fight.enemies()) == 3, ws.combat and ws.combat.fight.enemies())
g.close()
g, ws = game("day_more_1056_down")
to_wood(ws)
find(ws)
win(ws)
g.close()
for label, how, do, then in (("setting out", "leaving", home, HALL), ("setting out by the map", "leaving", lambda ws: pane(ws, "#mapgo parth"), "parth"),
                             ("a word of recall", "leaving", recall, "parth"), ("going further in", "searching", further, WOOD),
                             ("resting", "resting", lambda ws: line(ws, "I rest here for an hour.", kind="wait", wait_minutes=60), WOOD),
                             ("looking round again", "searching", find, WOOD)):
    g, ws = opened(copied("day_more_1056_down", f"day_more_1056_{label.replace(' ', '_')}"))
    was = ws.minutes
    got = do(ws)
    check(f"4. {label} with the hides still on, the troll comes first", ws.combat and ws.combat.fight.mentor_troll and M["troll"]["openings"][how] in words(got, "narrate"), got)
    check("...before a step is taken or an hour gone, with her in the fight and her word of it", ws.player.location == WOOD and ws.minutes - was < 10
          and ws.combat.fight.mentor_ally.id == HER and lines_of(row("troll")) in by_her(got), (ws.player.location, ws.minutes - was, got))
    end_troll(ws)
    was = ws.minutes
    do(ws)
    check("...and once: done again, it is done", ws.combat is None and told(ws).count("troll") == 1 and ws.player.location == then and ws.minutes > was,
          (ws.player.location, ws.minutes - was, told(ws)))
    g.close()

# ---------------------------------------------------------------- 5. spared
for n, left, animal in ((1, "a wolf", "wolf"), (2, "two wolves", "wolf")):
    g, ws = game(f"day_more_1056_spared_{n}")
    to_wood(ws)
    find(ws)
    got = win(ws, spare=n)
    check(f"5. {left} left breathing: she tells that the clerk pays for three, and the hunt is not over", stage(ws) == "hunt" and mentor.owed(ws.player) == n
          and lines_of(row("spared"), spared_things=left) in by_her(got), (stage(ws), mentor.owed(ws.player), got))
    check("...and she keeps it of them", any(f"left {left} alive" in m["text"] for m in simlib.remembered(ws.store, HER, subject=ws.acting)), simlib.remembered(ws.store, HER))
    find(ws)
    check("...another search finds as many as are still owed, and no more", ws.combat and ws.combat.fight.mentor and len(ws.combat.fight.enemies()) == n,
          ws.combat and [e.name for e in ws.combat.fight.enemies()])
    got = win(ws)
    check("...and then the hides are next", stage(ws) == "harvest" and told(ws)[-1] == "wolvesdown", (stage(ws), told(ws)))
    skin(ws)
    end_troll(ws)
    home(ws)
    got = paid(ws)
    check(f"...the animal is the {animal}, for the ones left alive", ws.player.mentor["keepsake"] == animal and next(k["animal_line"] for k in M["keepsakes"] if k["animal"] == animal) in by_her(got), (ws.player.mentor.get("keepsake"), got))
    g.close()

# ---------------------------------------------------------------- 6. two together
g, ws = game("day_more_1056_two_beside")
two = simlib.stood_beside(ws, "vessa")
one, other = ws.player.character, two.character
ws.characters = lambda: [one, other]
_enter, _service_of = ws.enter, combat_scene.service_of


def both_enter(place_id):                                    # they walk together: the second is wherever the first comes to
    two.location = place_id
    _enter(place_id)


def service_of_both(scene, dice=None):                       # a fight has a fighter for each of them
    service = _service_of(scene, dice)
    service.characters = [one, other]
    return service


ws.enter, combat_scene.service_of = both_enter, service_of_both
each = lambda what: [what(who) for who in (one.id, other.id)]
marks = lambda key: each(lambda who: ws.player_of(who).mentor.get(key))
got = line(ws)
check("6. two of them stand in the square: she comes over once, and has met them both", each(lambda who: told(ws, who)) == [["meet"], ["meet"]]
      and each(lambda who: stage(ws, who)) == ["met", "met"] and len([x for x in got if x[0] == "says"]) == 1, (each(lambda who: told(ws, who)), got))
to_hall(ws)
line(ws, "I pay the fee and sign the register.", kind="join_guild")
two.guild_rank = "F"
line(ws)
check("...each signs for themselves", each(lambda who: stage(ws, who)) == ["board", "board"], each(lambda who: stage(ws, who)))
got = line(ws, "I take the wolf hunt.", kind="accept_quest", item="1")
check("...the hunt is taken once, and begins for both: she goes along with the one who took it", each(lambda who: stage(ws, who)) == ["hunt", "hunt"] and beside(ws)
      and marks("posting") == [None, None] and by_her(got).count("The wolves are yours to fight.") == 1, (each(lambda who: stage(ws, who)), ws.mentor_along(), got))
check("...with a draught for each", each(lambda who: draughts(ws, who)) == [1, 1] and marks("given") == [["draught"], ["draught"]], (each(lambda who: draughts(ws, who)), marks("given")))
got = line(ws, "I head to the Greywood.", kind="move", destination=WOOD)
check("...in the wood she says it once to both", by_her(got).count("Look where the ground's soft, for tracks.") == 1 and each(lambda who: told(ws, who)[-1]) == ["arrive", "arrive"], got)
find(ws)
f = ws.combat.fight
check("...one pack, and both of them in the fight with it", f.players == ["player", "vessa"] and len(f.enemies()) == 3 and f.floor_holder == HER, (f.players, f.floor_holder))
caught = lambda: {x.on for x in ws.combat.fight.facts if x.kind == "held"}
for _ in range(20):
    until_held(ws, len({x.round for x in ws.combat.fight.facts if x.kind == "held"}) + 1)
    if caught() == {"player", "vessa"}:
        break
check("...the floor is under each of them", caught() == {"player", "vessa"} and each(lambda who: "floor" in told(ws, who)) == [True, True], (caught(), each(lambda who: told(ws, who))))
win(ws)
check("...the pack dead, both are at the hides, and she saw of each what each did", each(lambda who: stage(ws, who)) == ["harvest", "harvest"]
      and marks("saw")[0] != marks("saw")[1] and all(m["downs"] for m in marks("saw")), marks("saw"))
skin(ws)
end_troll(ws, give=True)
check("...one troll for both, and the draught is thanked for on the record of the one who gave it", marks("troll_done") == [True, True] and marks("gave_draught") == [True, False]
      and each(lambda who: told(ws, who).count("troll")) == [1, 1], (marks("troll_done"), marks("gave_draught")))
home(ws)
got = paid(ws)
check("...handed in once, the lesson is over for both", each(lambda who: stage(ws, who)) == ["done", "done"] and None not in marks("paid") and ws.mentor_along() == "",
      (each(lambda who: stage(ws, who)), marks("paid")))
check("...with an animal for each, by what she saw of each", each(lambda who: carved(ws, who)) == [[f"a small wooden {a}"] for a in marks("keepsake")]
      and marks("saw")[0] != marks("saw")[1], (each(lambda who: carved(ws, who)), marks("keepsake")))
check("...and each thing is told to each once", all(len(set(t)) == len(t) for t in each(lambda who: told(ws, who))), each(lambda who: told(ws, who)))
combat_scene.service_of = _service_of
g.close()

# ---------------------------------------------------------------- 7. a save from before
ROW = {"id": "npc_maren", "name": "Maren Holt", "role": "fighter", "level": 110, "rank": "A", "blurb": "Maren Holt, an A-rank adventurer",
       "story": "maren", "tutorial": True, "free": True}
HIRE = {"id": "85-4", "name": "Tobin Ashby", "role": "fighter", "level": 1, "rank": "F", "permanent": True}
TABLES = ("players", "npcs", "places", "entities", "kv", "news", "event_log", "npc_memory")
STEP = next((f for v, _, f in migrations.MIGRATIONS if v == 23), lambda store: None)


def before(g, beats=None, fell=(), **marks):
    """The campaign `g`, closed as the game before this flow kept it at the same step (version 22): she a row in the party of each character
    on her hunt and her record in no place, no going-along, nothing kept of what she handed over or told; `fell`, whose party a death let go
    in the middle of it; `marks`, what that flow kept of the first. One with the old lesson's mark of her name has it by that alone. Her traits as they were rolled, and no date to leave on."""
    st, her = g.store, hers(g.scene)
    out = False                                              # any of them on the hunt: her record is taken out of its place
    for cid in st._players.ids():
        body = json.loads(st._players.text(cid))
        step = body["mentor"]["stage"]
        body["mentor"] = {"stage": step, "briefed": True, "spoke_at": 4, **(marks if cid == "player" else {})}
        body["party"] = [] if cid in fell else body["party"] + [dict(ROW)] * (step in mentor.WALKS)
        out = out or step in mentor.WALKS
        st._players.put(body, cid)
    if out:
        stood = st.load_place(her.location)
        stood.residents = [r for r in stood.residents if r != HER]
        st.save_place(stood)
        her.location = ""
    her.traits, her.concern, her.stays_until = ["lazy", "cowardly", "envious"], "", 0      # as they had been rolled, and no date
    for seen in her.regard.values():
        seen.told, seen.asked, seen.answers = [], {}, {}
    if "introduced" in marks:
        her.regard = {}
    st.save_npc(her)
    st.execute("DELETE FROM entities WHERE kind = ?", (along.KIND,))
    if beats is not None:
        kept = json.loads(st.load_combat())
        kept["fight"].pop("floor_holder", None)
        kept["fight"]["mentor_beats"] = beats
        st.save_combat(json.dumps(kept))
    st.set_version(22)
    g.close()


def everything(st):
    """All that a step could change."""
    return {t: st._db.execute(f"SELECT * FROM {t} ORDER BY 1").fetchall() for t in TABLES}


def empty_pack(ws):
    c = ws.player.character
    c.inventory = [i for i in c.inventory if i.good != POTION]
    ws.store.save_player(ws.player)


g, ws = game("day_more_1056_taken")
to_board(ws)
line(ws, "I take the wolf hunt.", kind="accept_quest", item="1")
before(g, found=False)
g, ws = opened("day_more_1056_taken")
check("7. a save from before, the hunt just taken: she stands beside them and goes along, and the hunt goes on where it was",
      ws.store.version == migrations.CURRENT and beside(ws) and here(ws) == 1 and stage(ws) == "hunt" and mentor.has_contract(ws.player),
      (ws.store.version, hers(ws).location, ws.mentor_along(), ws.player.party, stage(ws)))
check("...an opening is no coming in: she says nothing at the next line", not by_her(line(ws)), told(ws))
got = line(ws, "I head to the Greywood.", kind="move", destination=WOOD)
check("...she comes along to the wood, and tells there how wolves are looked for", beside(ws) and lines_of(row("arrive")) in by_her(got), (hers(ws).location, got))
once = everything(ws.store)
STEP(ws.store)
check("...the step run again finds nothing to do", everything(ws.store) == once)
g.close()

for label, beats, caught, says, more in (("hurt", ["first_blood"], 0, lines_of(row("floor", handed="second")), 1),
                                         ("caught", ["first_blood", "floor"], 1, "That's twice.", 0)):
    name = f"day_more_1056_{label}"
    g, ws = game(name)
    to_wood(ws)
    find(ws)
    if caught:
        until_held(ws, caught)
    empty_pack(ws)
    before(g, beats=beats, found=True)
    g, ws = opened(name)
    f = ws.combat.fight
    check(f"...in the wolves' fight, {label} once: she stands by it and holds the floor", beside(ws) and stage(ws) == "hunt" and f.mentor and f.floor_holder == HER
          and not any(x.id == HER for x in f.fighters), (f.floor_holder, hers(ws).location, ws.mentor_along()))
    got = until_held(ws, caught + 1)
    check(f"...a killing blow is caught, and {'the draught she kept for that is handed over' if more else 'nothing is handed over a second time'}",
          says in by_her(got) and draughts(ws) == more, (draughts(ws), ws.player.mentor.get("given"), got))
    win(ws)
    check("...and the pack dead, the hides are next", ws.combat is None and stage(ws) == "harvest", stage(ws))
    g.close()

g, ws = game("day_more_1056_hides")
to_wood(ws)
find(ws)
win(ws)
before(g, found=True, troll_done=False)
g, ws = opened("day_more_1056_hides")
check("...with the pack dead she stands beside them still", beside(ws) and stage(ws) == "harvest", (hers(ws).location, ws.mentor_along()))
skin(ws)
check("...and the troll comes at the last hide, with her in the fight", ws.combat and ws.combat.fight.mentor_troll and ws.combat.fight.mentor_ally.id == HER)
fought(ws, "I set my guard.", kind="defend")
had = draughts(ws)
before(g, beats=["hurt"], found=True, troll_done=False, troll=True)
g, ws = opened("day_more_1056_hides")
f = ws.combat.fight
check("...in the troll's fight, hurt: she is in it as she was, and holds the floor", beside(ws) and f.mentor_ally.id == HER and f.floor_holder == HER,
      (f.floor_holder, hers(ws).location))
got = fought(ws, "I set my guard.", kind="defend")
check("...she has the troll held, and her draught does not roll over to them again", ws.combat.fight.waits_on_word and draughts(ws) == had, (draughts(ws), had, got))
put(ws, lambda f: setattr(f, "mentor_clear", [p.id for p in f.player_fighters()]))
fought(ws, "I set my guard.", kind="defend")
check("...and at the word she ends it", ws.combat is None and ws.player.mentor["troll_done"] is True, ws.player.mentor)
before(g, found=True, troll_done=True, troll=False)
g, ws = opened("day_more_1056_hides")
home(ws)
check("...the troll dead, she walks back with them", beside(ws) and stage(ws) == "harvest", (hers(ws).location, ws.mentor_along()))
got = paid(ws)
check("...paid, the lesson ends as it does now: the animal once, and some days yet at the hall", stage(ws) == "done" and ws.mentor_along() == "" and here(ws) == 1
      and len(carved(ws)) == 1 and hers(ws).stays_until > ws.minutes, (stage(ws), ws.player.mentor, got))
g.close()

# by the store alone: two characters, her gone, a hire beside her, the board, and a campaign from before she had a record (f857)
LEFT = "left Parth on the work the capital sent her south to do"      # the old end's words, which are nobody's now


def two_of(name, first, second, gone=False, record=True, party=(), fell=(), **marks):
    """A save from before with two characters in it, each (where they stand, their stage), `fell` and `marks` as before() has them, brought forward by the store
    alone: (it as it lay, the store, each one's record by id)."""
    g, ws = game(name)
    to_board(ws)
    with ws.operation("test", ""):
        two = simlib.copy_for_guest(ws.player, "vessa")
        for me, (place, step) in ((ws.player, first), (two, second)):
            hunt = mentor.make_contract(ws.minutes)
            hunt["progress"] = hunt["count"] if step == "harvest" else 0
            me.location, me.mentor["stage"], me.quests, me.party, me.party_mode = place, step, [hunt], [dict(m) for m in party], "hold"
            ws.store.save_player(me, me.character.id)
        if gone:
            her = hers(ws)
            her.gone = LEFT
            ws.store.save_npc(her)
    before(g, fell=fell, **marks)
    db = sqlite3.connect(simlib.saves_path(name) / "campaign.db")
    if not record:
        db.execute("DELETE FROM npcs WHERE id = ?", (HER,))
        db.commit()
    lay = {t: db.execute(f"SELECT * FROM {t} ORDER BY 1").fetchall() for t in TABLES}
    db.close()
    st = CampaignStore.open_or_create(name)
    return lay, st, {p.character.id: p for p in st.characters()}


def with_whom(st):
    """Who she goes along with, and where she stands, by the save alone: ("", ...) with nobody."""
    e, her = st.load_entity(along.ref_of(HER)), st.load_npc(HER)
    return (e.owner if e and e.state == along.ALONG else ""), her.location, st.load_place(her.location).residents.count(HER)


lay, st, who = two_of("day_more_1056_two", (WOOD, "harvest"), (HALL, "hunt"), party=[HIRE], troll_done=False)
check("...two characters at it, apart: she goes along with the first and stands with them, one of her", with_whom(st) == ("player", WOOD, 1), with_whom(st))
check("...each has only their hire left in the party, who holds where they were told to, and is at the step they were at",
      all([m["id"] for m in p.party] == [HIRE["id"]] and p.party_mode == "hold" for p in who.values())
      and [mentor.stage(p) for p in who.values()] == ["harvest", "hunt"], [(p.party, p.party_mode, p.mentor) for p in who.values()])
once = everything(st)
STEP(st)
check("...run again, nothing more", everything(st) == once)
st.close()

lay, st, who = two_of("day_more_1056_gone", (HALL, "done"), (WOOD, "hunt"), gone=True)
check("...one whose lesson ended has her gone, with what was said of it, and the other is on the hunt without her", st.load_npc(HER).gone == LEFT
      and with_whom(st) == ("", "", 0) and not who["vessa"].party and mentor.stage(who["vessa"]) == "hunt", (st.load_npc(HER).gone, with_whom(st), who["vessa"].party))
check("...of the first nothing is changed, nor of what the town heard", [r for r in everything(st)["players"] if r[0] == "player"] == [r for r in lay["players"] if r[0] == "player"]
      and all(everything(st)[t] == lay[t] for t in ("npcs", "places", "entities", "news", "event_log")))
st.close()

two_of("day_more_1056_gone_paid", (HALL, "harvest"), (HALL, "done"), gone=True, troll_done=True)[1].close()
g, ws = opened("day_more_1056_gone_paid")
got = paid(ws)
check("...handed in with the first line, it is paid as any hunt is, and nothing is found of hers: she left on other work, and saw nobody through", stage(ws) == "done"
      and not ws.player.quests and ws.player.mentor.get("paid") is None and M["letter"]["found"] not in words(got), (stage(ws), ws.player.mentor, got))
g.close()

lay, st, who = two_of("day_more_1056_board", (HALL, "board"), (HALL, "met"))
her, now = st.load_npc(HER), st.meta.minutes
check("...at the board, or only met: she is as she is written now, and the days she stays are counted from here", her.traits == M["npc"]["traits"] and her.concern == M["npc"]["concern"]
      and with_whom(st) == ("", HALL, 1) and now + (M["stays"]["met"] - 1) * DAY < her.stays_until <= now + (M["stays"]["met"] + 1) * DAY, (her.traits, her.concern, her.stays_until, now))


def rest(all_):
    """All but her record, and what the old lesson kept for itself of a character."""
    def less(cell):
        body = json.loads(cell) if isinstance(cell, str) and cell.startswith("{") else {}
        return {**body, "mentor": {k: v for k, v in body["mentor"].items() if k not in ("briefed", "spoke_at")}} if "mentor" in body else cell
    return {**all_, "kv": [], "npcs": [r for r in all_["npcs"] if r[0] != HER], "players": [[less(cell) for cell in r] for r in all_["players"]]}


check("...and nothing else is changed", rest(everything(st)) == rest(lay), [t for t in TABLES if rest(everything(st))[t] != rest(lay)[t]])
st.close()

# a death lets the party go: the character who fell on her hunt has no row of her
for step in mentor.WALKS:
    lay, st, who = two_of(f"day_more_1056_fell_{step}", (HALL, step), (HALL, "met"), fell=("player",))
    e = st.load_entity(along.ref_of(HER))
    check(f"...one who fell at the {step}, and has nobody in the party: she waits for them at the guild house", e and (e.owner, e.state, st.load_npc(HER).location) == ("player", "waiting", HALL)
          and with_whom(st)[2] == 1 and [h[1:] for h in e.history] == [["", "waiting", "brought forward from an older save"]] and mentor.stage(who["player"]) == step, (e, with_whom(st)))
    once = everything(st)
    STEP(st)
    check("...run again, nothing more", everything(st) == once)
    st.close()
for fell, goes, place in (("player", "vessa", WOOD), ("vessa", "player", SQUARE)):
    spots = {"player": SQUARE, "vessa": WOOD}
    lay, st, who = two_of(f"day_more_1056_fell_{fell}", (spots["player"], "hunt"), (spots["vessa"], "hunt"), fell=(fell,))
    e = st.load_entity(along.ref_of(HER))
    check(f"...{fell} fell, and she is out with {goes}: she goes on with that one", with_whom(st) == (goes, place, 1) and e.history[0][2] == "along", (with_whom(st), e and e.history))
    st.close()
two_of("day_more_1056_fell_on", (SQUARE, "hunt"), (HALL, "met"), fell=("player",))[1].close()
g, ws = opened("day_more_1056_fell_on")
to_hall(ws)
got = line(ws, "I head to the Greywood.", kind="move", destination=WOOD)
check("...and played on, she is found there and comes along to the wood", beside(ws) and stage(ws) == "hunt", (hers(ws).location, ws.mentor_along(), got))
g.close()

# what they told her in the old lesson
CHAT = [["Player", "I grew up on a barge."], ["Maren", "Then you can swim."], ["Player", "(no words)"], ["Player", " "], ["Player", "My sister Oda is looking for me."], ["Player", "I hate turnips."], ["Player", "Good night."]]
OLD = {"found": True, "said": {"follow": 3}, "opened": ["hunt"], "spared_wolves": 1, "convo": 2, "since_gesture": 1, "talked_to_her": True}
KEPT = ["I grew up on a barge.", "(no words)", "My sister Oda is looking for me.", "I hate turnips."]
for step, place in (("board", HALL), ("hunt", WOOD), ("harvest", WOOD)):
    lay, st, who = two_of(f"day_more_1056_told_{step}", (place, step), (HALL, "met"), chat=CHAT, **OLD)
    rows = simlib.remembered(st, HER, kind="told", subject="player")
    check(f"...what one told her in the old lesson, at the {step}, she remembers of them as its end would have kept it: the first four things", len(rows) == len(KEPT)
          and all(r["text"].endswith(f"told me: {t}") for r, t in zip(rows, KEPT)) and regard.of(st.load_npc(HER), "player").met
          and not simlib.remembered(st, HER, kind="told", subject="vessa"), rows)
    check("...and what that lesson kept for itself is gone from both", not {*OLD, "chat", "briefed", "spoke_at"} & {*who["player"].mentor, *who["vessa"].mentor}, [p.mentor for p in who.values()])
    once = everything(st)
    STEP(st)
    check("...run again, nothing more", everything(st) == once)
    st.close()
lay, st, who = two_of("day_more_1056_told_done", (HALL, "done"), (HALL, "met"), chat=CHAT, **OLD)
check("...with the old lesson over, its end has kept that already, and nothing of it is kept again", not simlib.remembered(st, HER, kind="told") and who["player"].mentor["chat"] == CHAT, simlib.remembered(st, HER))
st.close()

lay, st, who = two_of("day_more_1056_norecord", (WOOD, "hunt"), (HALL, "done"), record=False, introduced=True)
seen = regard.of(st.load_npc(HER), "player")
check("...in a campaign from before she had a record, she has one, beside them, who has met them and given her name", with_whom(st) == ("player", WOOD, 1)
      and seen.met and seen.name_known and not regard.of(st.load_npc(HER), "vessa").met, (with_whom(st), seen))
check("...and nobody left in a party that was told to hold, so it holds no longer", not who["player"].party and who["player"].party_mode == "with", who["player"].party_mode)
st.close()

for record in (True, False):
    lay, st, who = two_of(f"day_more_1056_named_{record}", (HALL, "met"), (HALL, "board"), record=record, introduced=True)
    seen = [regard.of(st.load_npc(HER), cid) for cid in who] if st.npc_exists(HER) else []
    check(f"...one who had her name of the old lesson has it still, not on the hunt yet, {'on her record' if record else 'on the record she gets'}, and the other has not",
          [(x.met, x.name_known) for x in seen] == [(True, True), (False, False)] and with_whom(st) == (("", HALL, 1) if record else ("", "", 0)), (seen, with_whom(st)))
    once = everything(st)
    STEP(st)
    check("...run again, nothing more", everything(st) == once)
    st.close()


# ---------------------------------------------------------------- 8. without her
def killed(ws):
    """She is dead, as the world has it of anybody."""
    with ws.operation("test", ""):
        pulse.remove_npc(ws.store, ws.world, hers(ws), "killed defending Parth", ws.minutes, dead=True, live=ws.live_rows())
        ws.reread_here()
        ws.refresh_present()


def ordinary(ws):
    """The board they read is the ordinary one: several postings, none of them hers."""
    board = ws.ensure_board()
    return len(board) > 1 and not any(q.get("mentor") for q in board)


g, ws = game("day_more_1056_left")
to_board(ws)
check("8. the hunt is posted while she can go, and nothing else", [q.get("mentor") for q in ws.ensure_board()] == [True], ws.ensure_board())
line(ws, "I go to the Tilted Plough.", kind="move", destination=INN)
at(ws, hers(ws).stays_until + DAY + 240)
line(ws)
got = to_hall(ws)
check("...the hunt never taken and she gone, they read the ordinary board, and nobody speaks for her", hers(ws).gone and stage(ws) == "done" and ordinary(ws) and by_her(got) == "",
      (hers(ws).gone, stage(ws), len(ws.ensure_board()), got))
g.close()

g, ws = game("day_more_1056_dead")
to_wood(ws)
killed(ws)
line(ws)
check("...she is dead with the hunt taken: the lesson is over, and the contract is theirs still", stage(ws) == "done" and mentor.has_contract(ws.player) and here(ws) == 0, (stage(ws), ws.player.quests))
del ws.maybe_encounter                                       # what comes by chance is what this wood has now
_roll, wolf = encounters.roll, ws.world.bestiary["wolf"]
encounters.roll = lambda *a, **k: (wolf, [combat.fighter_from_creature(wolf, 1, "normal", "e0", name="wolf")])
find(ws)
line(ws, "I attack the wolf.", kind="attack", target="wolf")
encounters.roll = _roll
f = ws.combat and ws.combat.fight
check("...a wolf found then is a wolf like any other: nobody stands by, and it can be run from", f and not f.mentor and not f.floor_holder
      and ground_words.say("no_flight") not in words(fought(ws, "I run for it.", kind="flee"), "note"), f and (f.mentor, f.floor_holder))
if ws.combat is not None:
    win(ws)
pane(ws, f"#boardabandon {ws.player.quests[0]['id']}")
check("...and the contract can be given up like any other", not ws.player.quests, ws.player.quests)
g.close()


def goes_with(ws, who, place):
    """She is out with another character of the campaign, who stands at this place."""
    with ws.operation("test", ""):
        ws.mentor_put(hers(ws), place)
        along.begin(ws.store, ws.world, hers(ws), who, ["parth", WOOD], HALL, ws.minutes)


def comes_back(ws):
    with ws.operation("test", ""):
        along.end(ws.store, ws.world, ws.store.load_entity(along.ref_of(HER)), ws.minutes)
        ws.mentor_put(hers(ws), HALL)


g, ws = game("day_more_1056_away")
to_board(ws)
with ws.operation("test", ""):
    two = simlib.copy_for_guest(ws.player, "vessa")
    two.location, two.mentor = WOOD, {"stage": "hunt", "at": WOOD}
    ws.store.save_player(two, "vessa")
goes_with(ws, "vessa", WOOD)
line(ws)
check("...she is out with another character: they read the ordinary board, and may still go with her", here(ws) == 0 and ordinary(ws) and stage(ws) == "board", (stage(ws), ws.ensure_board()))
comes_back(ws)
line(ws)
check("...and once she is back her hunt is on it again", here(ws) == 1 and [q.get("mentor") for q in ws.ensure_board()] == [True], ws.ensure_board())
goes_with(ws, "vessa", WOOD)
line(ws)
pane(ws, "#boardaccept " + next(q["id"] for q in ws.board_data()["postings"] if q["ok"]))
comes_back(ws)
line(ws)
check("...other work taken while she was out is the first contract without her: the board is the ordinary one from then on", len(ws.player.quests) == 1 and stage(ws) == "done"
      and not mentor.has_contract(ws.player) and ordinary(ws) and ws.mentor_along() == "", (stage(ws), ws.player.quests))
check("...and the other character's hunt is as it was", mentor.stage(ws.store.load_player("vessa")) == "hunt", ws.store.load_player("vessa").mentor)
g.close()

g, ws = game("day_more_1056_elsewhere")
to_board(ws)
boards = {}
for step in ("met", "board", "hunt"):
    with ws.operation("test", ""):
        mentor.set_stage(ws.player, step)
        ws.store.save_player(ws.player)
    boards[step] = []
    for hall in (HALL, "riverhaven_guild"):
        ws.enter(hall)
        boards[step].append((ordinary(ws), any(q.get("mentor") for q in ws.board_data()["postings"])))
check("...another town's guild house has its ordinary board, at every step at which hers is the one here", all(b[1] == (True, False) and not b[0][0] for b in boards.values()), boards)
g.close()


def dated(ws):
    """The day she leaves on is as many from now as a meeting gives her."""
    return M["stays"]["met"] - 1 < (hers(ws).stays_until - ws.minutes) / DAY <= M["stays"]["met"] + 1


def greets(ws):
    return line(ws, "Good morning.", kind="talk", target=HER, speech="Good morning.")


SKIPPED = dict(guild_rank="F", mentor={"stage": "done", "skipped": True})
g, ws = game("day_more_1056_skipped", location=HALL, **SKIPPED)
line(ws)
unmet = hers(ws).stays_until
greets(ws)
check("...the lesson skipped: she has no day to leave on until they have met her, and then it is counted from there", unmet == 0 and regard.of(hers(ws), ws.acting).met and dated(ws)
      and mentor.stage(ws.player) == "done", (unmet, hers(ws).stays_until, ws.minutes))
until = hers(ws).stays_until
at(ws, ws.minutes + DAY)
greets(ws)
check("...once: another talk moves it no further", hers(ws).stays_until == until, (until, hers(ws).stays_until))
g.close()

g, ws = game("day_more_1056_skipped_two", location=WOOD, **SKIPPED)
with ws.operation("test", ""):
    two = simlib.copy_for_guest(ws.player, "vessa")
    two.location, two.mentor = WOOD, {"stage": "hunt", "at": WOOD}
    ws.store.save_player(two, "vessa")
goes_with(ws, "vessa", WOOD)
line(ws)
greets(ws)
check("...met while she is out with another, she has none: no day of hers runs out on that hunt", regard.of(hers(ws), ws.acting).met and hers(ws).stays_until == 0, hers(ws).stays_until)
comes_back(ws)
line(ws)
check("...and is given one once she is back from it", dated(ws), (hers(ws).stays_until, ws.minutes))
g.close()

g, ws = opened(copied("day_more_1056_down", "day_more_1056_paid_alone"))
skin(ws)
end_troll(ws)
home(ws)
with ws.operation("test", ""):
    her = ws.npc_by_id(HER)
    her.away_until = ws.minutes + 120
    ws.store.save_npc(her)
    ws.refresh_present()
got = paid(ws)
check("...paid while she is out of the house, the lesson is over and nothing is in their hand", stage(ws) == "done" and not carved(ws) and by_her(got) == "", (stage(ws), got))
got = visit(ws, DAY + 240)
check("...and the animal is there for them at the next visit", carved(ws) == ["a small wooden otter"] and told(ws)[-1] == "parting", (carved(ws), told(ws), got))
g.close()

# ---------------------------------------------------------------- 9. kept, and left
g, ws = game("day_more_1056_kept", quiet=False)
met_at = []                                                  # where the world was asked for a chance meeting
encounters.roll = lambda store, world, place, *a, **k: met_at.append(place)


def give_back(ws):
    """The hunt handed back in words, and by the buttons of the board's pane and of the quests': what is told of each."""
    hunt = next(q["id"] for q in ws.player.quests if q.get("mentor"))
    return [words(got, "note") for got in (line(ws, "I hand the wolf hunt back.", kind="abandon_quest", item="wolf hunt"),
                                           pane(ws, f"#boardabandon {hunt}"), pane(ws, f"#questabandon {hunt}"))]


to_wood(ws)
got = give_back(ws)
check("9. the hunt is not handed back, by a line or by either button, and that is told each time", mentor.has_contract(ws.player) and stage(ws) == "hunt"
      and all(M["hunt"]["kept"] in said for said in got), (stage(ws), got))
find(ws)
win(ws)
got = give_back(ws)
check("...nor with the wolves dead", mentor.has_contract(ws.player) and stage(ws) == "harvest" and all(M["hunt"]["kept"] in said for said in got), (stage(ws), got))
skin(ws)
end_troll(ws)
line(ws, "I rest here for an hour.", kind="wait", wait_minutes=60)
check("...all this while nothing in that wood is met by chance: not on coming in, by looking, or in an hour's rest", WOOD not in met_at, met_at)
home(ws)
line(ws, "I go to the Tilted Plough.", kind="move", destination=INN)
line(ws, "I go back to the Greywood.", kind="move", destination=WOOD)
check("...left with the troll dead, it is a wood like any other", ws.player.location == WOOD and here(ws) == 0 and WOOD in met_at, (ws.player.location, met_at))
encounters.roll = _roll
g.close()

roads.R["chance_per_leg"] = 0.0
FAR = "willowmead"


def of_her(ws, got, *kinds):
    """The game's own words of how far she comes along (told.yaml), by kind, with her name in them and where she waits."""
    slots = dict(name=hers(ws).label(ws.acting), place=ws.where_name(HALL))
    said = {kind: {told_lines.say(kind, n, **slots) for n in range(len(told_lines.T.get(kind, ())))} for kind in kinds}
    return [kind for kind in kinds for k, _, w in got if k == "note" and w in said[kind]]


BOTH = ("set_down", "taken_up")
g, ws = game("day_more_1056_far")
to_board(ws)
line(ws, "I take the wolf hunt.", kind="accept_quest", item="1")
got = line(ws, "I head to the Greywood.", kind="move", destination=WOOD)
check("...as far as the wood nothing is said of how far she goes", not of_her(ws, got, *BOTH), got)
home(ws)
got = line(ws, "I travel to Willowmead.", kind="move", destination=FAR)
check("...down the road from Parth it is told, once, that she comes no further, and that she waits at the guild house", ws.player.location == FAR and of_her(ws, got, *BOTH) == ["set_down"]
      and hers(ws).location == HALL and not of_her(ws, line(ws), *BOTH), (ws.player.location, got))
got = line(ws, "I travel back to Parth.", kind="move", destination="parth")
check("...and back in Parth, once, that she is with them again", ws.player.location == "parth" and of_her(ws, got, *BOTH) == ["taken_up"] and beside(ws)
      and not of_her(ws, line(ws), *BOTH), (ws.player.location, hers(ws).location, got))
g.close()
g, ws = game("day_more_1056_far_two")
with ws.operation("test", ""):
    two = simlib.copy_for_guest(ws.player, "vessa")
    two.location, two.mentor = "parth", {"stage": "hunt", "at": "parth"}
    ws.store.save_player(two, "vessa")
goes_with(ws, "vessa", "parth")
o = len(ORDER)
for place in (FAR, "parth"):
    with ws.operation("test", ""):
        ws.bring_prisoners("vessa", place)
check("...of another character's road nothing is told here", not of_her(ws, ORDER[o:], *BOTH) and hers(ws).location == "parth", (ORDER[o:], hers(ws).location))
g.close()
finish()
