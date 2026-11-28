"""(c104) The makers of a trail can be sighted, prepared for and pursued after a real escape."""
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib

stub = simlib.Stub("warrior", 104)
simlib.install(stub)
shown = simlib.quiet_console()
stub.bot = SimpleNamespace(combat_choice=lambda: {"kind": "attack", "target": "e1"})

from core.models import Ability
from engine import combat, encounters, loadout

bad = []


def check(label, result):
    print(("ok   " if result else "FAIL ") + label, file=sys.__stdout__)
    if not result:
        bad.append(label)


def play(ws, text, kind, **fields):
    stub.plan = [dict(kind=kind, **fields)]
    try:
        ws.turn(text)
    finally:
        stub.plan = None


g = simlib.campaign("quarry_c104", location="greywood", seed=29)
w = g.scene
w.opening()
with patch.object(encounters, "roll", return_value=None):
    play(w, "I look for wolf tracks in the mud.", "search", seek="wolves")
trail = w.fresh_trail() or {}
check("signs are found without starting combat", trail.get("creature") == "wolf" and not w.combat and not w.wildlife)
members = trail.get("foes", [])
check("the signs belong to individual wolves", members and all(row.get("identity", {}).get("story_id") for row in members))
w = g.reopen()
check("the very same trail is available after closing the campaign", w.fresh_trail() == trail)
with patch.object(encounters, "roll", return_value=None) as new_pack:
    for _ in range(5):
        play(w, "I follow the wolf tracks.", "search", seek="wolf tracks")
        if w.wildlife or w.combat:
            break
    check("following the signs does not roll a replacement encounter", not new_pack.called)
check("the tracked pack can be seen before a fight", w.wildlife and not w.combat)
if members and w.wildlife:
    ids = [m["identity"]["story_id"] for m in members]
    check("the wolves in sight are the wolves that left the signs", [f.story_id for f in w.wildlife[1]] == ids)
    w = g.reopen()
    check("the same pack stays in sight on reopen", w.wildlife and [f.story_id for f in w.wildlife[1]] == ids)
    play(w, "I attack the wolves.", "attack", target="wildlife")
    check("choosing to attack engages those individuals", w.combat and [f.story_id for f in w.combat.fight.enemies()] == ids)
    w = g.reopen()
    with patch.object(w, "escape_trail", wraps=w.escape_trail) as ending:
        for turn in range(18):
            if not w.combat:
                break
            target = "e2" if turn < 2 else "e1"
            stub.bot.combat_choice = lambda: {"kind": "attack", "target": target}
            w.turn("I strike the nearest wolf.")
        fight = ending.call_args.args[1] if ending.called else w.combat.fight
    escaped = [f for f in fight.fighters if f.side == "enemy" and f.fled and not f.surrendered and 0 < f.hp < f.max_hp]
    check("a wounded enemy escapes in a played fight", escaped)
    trail = w.fresh_trail() or {}
    check("its flight leaves an individual trail", trail.get("foes"))
    if escaped and trail:
        before = next(e for e in escaped if e.story_id == trail["foes"][0]["identity"]["story_id"])
        check("the combat engine recorded the escape as a real flight",
              any(f.kind == "leave" and f.on == before.id and f.result == "fled" and f.why == "morale" for f in fight.facts))
        check("the hunter can stay put when the quarry runs onto other ground", trail.get("destination") and w.player.spot != trail["destination"])
        w = g.reopen()
        with patch.object(encounters, "roll", return_value=None) as new_pack:
            for _ in range(5):
                play(w, "I follow the wounded wolf's tracks.", "search", seek="wolf tracks")
                if w.wildlife:
                    break
            check("the wounded runner is found without generating fresh wolves", w.wildlife and not new_pack.called)
        if w.wildlife:
            found = w.wildlife[1][0]
            check("the same individual still bears the actual wound", (found.story_id, found.hp, found.max_hp)
                  == (before.story_id, before.hp, before.max_hp))
            check("pursuit actually reaches the ground the runner took", w.player.spot == trail.get("destination"))
            play(w, "I attack the wounded wolf.", "attack", target="wildlife")
            check("engaging again consumes the sighting and puts its wounded fighter in combat",
                  not w.player.hunt and w.combat and any(e.story_id == before.story_id and e.hp == before.hp for e in w.combat.fight.enemies()))
g.close()


g = simlib.campaign("flight_passage_c104", location="greywood", seed=29)
w = g.scene
w.opening()
deer = w.world.bestiary["deer"]
runner = combat.fighter_from_creature(deer, 1, "normal", "e1")
runner.hp -= 1
# (c111) This measures a successful telling; its draft needs to report the sighting.
default_narration = stub.a_Narration
deer_passages = iter(("A deer stands at a distance with a scratch across its flank.",
                      "At {place}, one deer lifts its scraped foreleg.",
                      "You reach {place}. The deer stands on the far side, barely touched."))


def sighting_narration(request, opts):
    if "Wounds still visible:" in request:
        passage = next(deer_passages)
        return {"text": passage.format(place=part.name) if "{place}" in passage else passage}
    return default_narration(request, opts)

stub.a_Narration = sighting_narration
with patch.object(encounters, "roll", return_value=(deer, [runner])), patch.object(stub, "a_Narration", wraps=stub.a_Narration) as told:
    play(w, "I hunt for deer.", "search", seek="deer")
    check("a sighting uses the established sighting narrator", told.call_count == 1 and
          "or a creature is sighted" in told.call_args.args[1]["messages"][0]["content"])
play(w, "I attack the deer.", "attack", target="wildlife")
stub.bot.combat_choice = lambda: {"kind": "defend"}
for _ in range(12):
    with patch.object(stub, "a_Narration", wraps=stub.a_Narration) as told:
        w.turn("I hold my guard.")
    if not w.combat:
        break
trail = w.fresh_trail() or {}
check("a solitary quarry escapes alive during a played round", trail.get("destination"))
if trail.get("destination"):
    part = w.store.load_entity(trail["destination"])
    check("the last round itself reveals the escape route in one telling", told.call_count == 1 and
          "EVENTS:" in told.call_args.args[0] and part.name in told.call_args.args[0] and "tracks" in told.call_args.args[0])
    for route in ("search", "move"):
        w = g.reopen()
        if route == "move":
            from engine import features
            w.player.spot = features.entry_of(w, w.player.location).ref
            w.keep_quarry(w.acting, "tracks", deer, [runner], part.ref)
            w.store.save_player(w.player)
        for _ in range(5):
            with patch.object(stub, "a_Narration", wraps=stub.a_Narration) as told:
                shown.clear()
                if route == "move":
                    play(w, f"I follow the tracks to {part.name}.", "move", destination=part.ref)
                else:
                    play(w, "I follow the deer tracks.", "search", seek="deer")
            if w.wildlife:
                break
        check(f"the {route} turn tells the real walk and wounded sight in one passage", w.wildlife and
              told.call_count == 1 and "The player walks" in told.call_args.args[0] and part.name in told.call_args.args[0] and
              "Wounds still visible" in told.call_args.args[0] and "Nothing else is there" not in told.call_args.args[0]
              and any(kind == "narrate" and part.name in words and "deer" in words for kind, words in shown))

    w = g.reopen()
    w.player_of(w.acting).spot = features.entry_of(w, w.player_of(w.acting).location).ref
    w.keep_quarry(w.acting, "tracks", deer, [runner], part.ref)
    w.store.save_player(w.player_of(w.acting))

    def rejects_sighting(request, opts):
        return {"text": "Six more deer stand on the bank."} if "Wounds still visible:" in request else default_narration(request, opts)

    with patch.object(stub, "a_Narration", side_effect=rejects_sighting) as attempts:
        for _ in range(5):
            shown.clear()
            attempts.reset_mock()
            play(w, f"I follow the tracks to {part.name}.", "move", destination=part.ref)
            if w.wildlife:
                break
    words = " ".join(text for kind, text in shown if kind == "narrate")
    rejected = [request for (request, _), _kwargs in attempts.call_args_list if "Wounds still visible:" in request]
    check("when both sighting drafts break, the actual destination, quarry and wound still reach the player exactly once",
          w.wildlife and w.player_of(w.acting).spot == part.ref and len(rejected) == 2 and
          words.lower().count(part.name.lower()) == 1 and words.count(combat.condition(runner)) == 1 and "deer" in words.lower()
          and "six more deer" not in words.lower())
g.close()
stub.a_Narration = default_narration


def equip_ward(ws):
    sheet = ws.player_of(ws.acting).character
    ward = Ability(id="c104_ward", name="Keen Sight", description="test ward", effect="buff", tier="light", reach="self",
                   resource="mana", context="combat", cost=0, cooldown=0, buff="precision")
    sheet.actives.append(ward)
    loadout.prepared(sheet)
    if ward.id not in sheet.prepared:
        sheet.prepared.append(ward.id)
    return ward


g = simlib.campaign("quarry_person_c104", location="greywood", seed=104)
w = g.scene
w.opening()
ward = equip_ward(w)
g.store.save_player(w.player)
bandit = w.world.bestiary["bandit"]


def meet_bandit(*args, **kwargs):
    return bandit, [combat.fighter_from_creature(bandit, 2, "normal", "e1")]


with patch.object(encounters, "roll", side_effect=meet_bandit):
    play(w, "I hunt for bandits.", "search", seek="bandits")
check("deliberately finding a hostile person also gives the hunter a choice", w.wildlife and not w.combat)
play(w, "I ready Keen Sight.", "ability", ability=ward.id)
w = g.reopen()
check("a preparation made on a separate turn stays with that sighting", w.player.hunt and ward.id in w.player.hunt.get("buffs", ()))
play(w, "I attack the bandit.", "attack", target="wildlife")
check("the prepared effect goes up when the hunter chooses to engage", w.combat and ward.id in w.combat.fight.player.buffs)
g.close()

g = simlib.campaign("quarry_ambush_c104", location="greywood", seed=104)
w = g.scene
w.opening()
ward = equip_ward(w)
w.player.character.prebuffs = [ward.id]
g.store.save_player(w.player)
with patch.object(encounters, "roll", side_effect=meet_bandit):
    play(w, "I rest for an hour.", "wait", wait_minutes=60)
check("hostiles interrupting rest start a fight immediately", w.combat and not w.wildlife and not w.player.hunt)
check("the surprised hunter receives no prepared opening", w.combat and ward.id not in w.combat.fight.player.buffs)
g.close()

g = simlib.campaign("unidentified_tracks_c104", location="greywood", minutes=540, seed=65)
w = g.scene
w.opening()
play(w, "I look for fresh animal tracks.", "search", seek="animal tracks")
lead = w.player.hunt or {}
check("an unnamed search for animal tracks identifies local game before any engagement",
      not w.combat and lead.get("foes") and w.world.bestiary[lead["creature"]].category in ("beast", "swarm"))
if lead:
    group_ids = [row["identity"]["story_id"] for row in lead["foes"]]
    w = g.reopen()
    with patch.object(encounters, "roll", return_value=None) as reroll:
        for _ in range(5):
            play(w, "I follow the prints.", "search", seek="prints")
            if w.wildlife:
                break
        check("even without naming the maker, following the prints keeps the exact group",
              not reroll.called and w.wildlife and [e.story_id for e in w.wildlife[1]] == group_ids)
g.close()

g = simlib.campaign("first_prints_c104", location="greywood", minutes=540, seed=65)
w = g.scene
w.opening()
with patch.object(encounters, "roll", return_value=None):
    play(w, "I search the ground for prints.", "search", seek="prints")
trail = w.fresh_trail() or {}
check("unidentified prints on a missed sighting still belong to real individuals", trail.get("foes") and not w.combat and not w.wildlife)
if trail:
    ids = [row["identity"]["story_id"] for row in trail["foes"]]
    w = g.reopen()
    with patch.object(encounters, "roll", return_value=None) as replacement:
        for _ in range(5):
            play(w, "I follow the tracks.", "search", seek="tracks")
            if w.wildlife:
                break
        check("unidentified tracks lead to the saved group without a species guess or a new roll",
              not replacement.called and w.wildlife and [e.story_id for e in w.wildlife[1]] == ids)
g.close()

g = simlib.campaign("field_search_c104", location="greywood", minutes=540, seed=65)
w = g.scene
w.opening()
play(w, "I go hunting.", "search")
check("setting out to hunt without naming a species leaves the decision to engage with the hunter", w.wildlife and not w.combat)
g.close()

g = simlib.campaign("unrelated_search_c104", location="greywood", minutes=540, seed=65)
w = g.scene
w.opening()
with patch.object(encounters, "roll", side_effect=meet_bandit):
    play(w, "I search for my lost ring.", "search", seek="lost ring")
check("an unrelated search gives no prepared opening against a hostile encounter", w.combat and not w.wildlife)
g.close()

g = simlib.campaign("search_subject_c104", location="greywood", seed=29)
w = g.scene
w.opening()
with patch.object(encounters, "roll", return_value=None):
    play(w, "I scout the south fields for tracks.", "search")
first = w.fresh_trail() or {}
w = g.reopen()
with patch.object(encounters, "roll", return_value=None) as reroll:
    play(w, "I scout the south fields for tracks!", "search")
    kept = w.player.hunt or {}
    check("a search verb that is also somebody's name does not replace unidentified tracks",
          first.get("foes") and not reroll.called and kept.get("foes") == first["foes"])
g.close()

g = simlib.campaign("unknown_source_c104", location="greywood", seed=29)
w = g.scene
w.opening()
with patch.object(encounters, "roll", return_value=None):
    play(w, "I search for the disturbance.", "search", seek="the disturbance")
first = w.fresh_trail() or {}
w = g.reopen()
with patch.object(encounters, "roll", return_value=None) as reroll:
    play(w, "I search for the disturbance!", "search", seek="The disturbance!")
    kept = w.player.hunt or {}
    check("searching again for an unidentified source follows its signs despite punctuation or case",
          first.get("foes") and not reroll.called and kept.get("foes") == first["foes"])
g.close()
sys.exit(1 if bad else 0)
