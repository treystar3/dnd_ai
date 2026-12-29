"""(f1107) Two characters beside the troll. She holds it until both of them are clear, and tells each what is theirs to do. The draught that one of
them got into her was got into her, whoever asks; and what she has told one of them of her own, with the other standing there, both have heard."""
from maren_day import HER, HALL, M, ORDER, WOOD, check, find, finish, fought, game, line, put, skin, to_hall, win
import simlib                                                                               # noqa: E402
from engine import combat, mentor, presence, public_identity, regard                        # noqa: E402
from scenes import combat_scene                                                             # noqa: E402

g, ws = game("two_by_the_troll_1107")
two = simlib.stood_beside(ws, "vessa")
one, other = ws.player.character, two.character
ws.characters = lambda: [one, other]
_enter, _service_of = ws.enter, combat_scene.service_of


def both_enter(place_id):
    two.location = place_id
    _enter(place_id)


def service_of_both(scene, dice=None):
    service = _service_of(scene, dice)
    service.characters = [one, other]
    return service


ws.enter, combat_scene.service_of = both_enter, service_of_both
line(ws), to_hall(ws)
line(ws, "I pay the fee and sign the register.", kind="join_guild")
two.guild_rank = "F"
line(ws)
line(ws, "I take the wolf hunt.", kind="accept_quest", item="1")
line(ws, "I head to the Greywood.", kind="move", destination=WOOD)
find(ws), win(ws), skin(ws)
her = ws.mentor_record
facts_of = lambda who: mentor.round_facts(*ws.combat.fighter_in(who), ws.player_of(who))
knows = lambda who, said: " ".join(t for _, t in mentor.knows(said, ws.player_of(who), regard.of(her(), who), her(), ws.world, ws.minutes, beside=ws.combat and ws.combat.fighter_in(who)).rows)
fought(ws, "I set my guard.", kind="defend")
fought(ws, "I give Maren the healing draught.", kind="item", item="healing draught", buff_for=HER)
check("1. one of them got the draught into her: it was got into her, and each knows whose doing it was",
      [(facts_of(w)["gave_draught"], facts_of(w)["had_draught"]) for w in (one.id, other.id)] == [(True, True), (False, True)])
check("...and nobody is told to do it again", "get it into her" not in knows(other.id, "What do I do?"), knows(other.id, "What do I do?"))
fought(ws, "I set my guard.", kind="defend")
f = ws.combat.fight
check("2. she has it held, and both of them are in her way", f.waits_on_word and {p.id for p in combat.in_the_way(f)} == {"player", "vessa"} and ws.combat.waits_for() == "waits_all", combat.in_the_way(f))
put(ws, lambda f: f.mentor_clear.append("player"))
f = ws.combat.fight
check("...one says that they are clear, and she waits for the other still", not combat.clear_to_strike(f) and ws.combat.waits_for() == "waits_other", combat.in_the_way(f))
check("...the first is not told to get clear, and the other is", "get clear" not in knows(one.id, "What now?") and "get clear" in knows(other.id, "What now?"), (knows(one.id, "What now?"), knows(other.id, "What now?")))
put(ws, lambda f: f.mentor_clear.append("vessa"))
check("...both clear, she may strike", combat.clear_to_strike(ws.combat.fight))
for _ in range(5):
    if ws.combat is None:
        break
    fought(ws, "I set my guard.", kind="defend")
lately = lambda who: " ".join(mentor.lately({**dict.fromkeys(mentor.KNOWS_WHEN, False), **mentor.now(ws.player_of(who), regard.of(her(), who), her(), ws.world, ws.minutes), **mentor.kept_of_hunt(ws.player_of(who))}))
check("3. it is over, and she has had a draught, whoever she talks to", ws.combat is None and "nothing for the blow" not in lately(one.id) + lately(other.id) and "You got a healing draught" in lately(one.id)
      and "Somebody else got a healing draught" in lately(other.id), (lately(one.id), lately(other.id)))
said = knows(other.id, "Are you angry with me?")
check("...she does not say to the other that she got by without", "got by without" not in said and "which of you" in said, said)

# ---------------------------------------------------------------- what is told with the other standing there
h = her()
here = next(n for n in ws.present if n.id == HER)
presence.hears_told(ws, here, ["sword"])
check("4. told to one with the other there, it is told to both", "sword" in regard.of(her(), other.id).told, regard.of(her(), other.id).told)
two.location = HALL
presence.hears_told(ws, here, ["taught"])
check("...and not to one who is somewhere else", "taught" not in regard.of(her(), other.id).told, regard.of(her(), other.id).told)
combat_scene.service_of = _service_of
g.close()
finish()
