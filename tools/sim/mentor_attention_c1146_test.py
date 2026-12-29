"""(c1146) A watcher can respond to an observed drink without guessing which identical flask was used."""
import random
import sys
from types import SimpleNamespace
sys.path.insert(0, "tools/sim")
from maren_day import ASKED, HER, M, POTION, by_her, check, draughts, find, finish, fought, game, opened, skin, to_wood, win
from engine import facts, inventory, mentor
from npc import unasked, voiced
from scenes.mentor_actions import MentorActions


def drink(ws, to="self"):
    text = "I drink the healing draught." if to == "self" else "I give Maren the healing draught."
    fought(ws, text, kind="item", item="healing draught", buff_for=to)


def guard(ws):
    return fought(ws, "I set my guard.", kind="defend")


def resolution(mode):
    name = "noticed_c1146_" + mode
    g, ws = game(name)
    to_wood(ws)
    find(ws)
    win(ws)
    skin(ws)
    if mode in ("early", "last"):
        drink(ws)
    guard(ws)
    if mode in ("self", "last", "shared"):
        drink(ws)
    elif mode == "give":
        drink(ws, HER)
    if mode == "shared":
        guard(ws)
        drink(ws, HER)
    if mode == "self":
        g.close()
        g, ws = opened(name)
    for _ in range(M["troll_combat"]["waits"] + 2):
        start = len(ASKED)
        got = guard(ws)
        if not ws.combat:
            break
    assert not ws.combat, mode
    request = next(r.text for r in ASKED[start:] if r.title == "NPCVoice")
    check(mode + " kept the right dose count and recipient", draughts(ws) == {"last": 0, "shared": 0, "keep": 2}.get(mode, 1)
          and ws.player_of(ws.acting).mentor["gave_draught"] == (mode in ("give", "shared")), got)
    g.close()
    return request, by_her(got)


for mode in ("self", "last"):
    request, shown = resolution(mode)
    check(mode + " the voice gets the drink and her personality, with no answer to copy",
          "you drank" in request.lower() and "blunt, earnest" in request and "nearly like this" not in request
          and "still in your pack" not in request and "went to the right place" not in request, request)
    check(mode + " a failed voice preserves only the existing fire invitation",
          shown.strip('"') == next(t["line"] for t in next(r for r in M["day"] if r["id"] == "trolldead")["tells"] if "fire" in t["line"]), shown)
for mode in ("keep", "early"):
    request, shown = resolution(mode)
    check(mode + " no evidence of a drink after the blow", "you drank" not in request.lower() and "You kept the draught" in shown, shown)
request, shown = resolution("give")
check("she still thanks the player who helped her", "Thank you" in shown, shown)

request, shown = resolution("shared")
check("she is asked to notice the drink as well as the help, without prescribing words",
      "you drank" in request.lower() and "got the draught into her" in request and "reaction to seeing you drink" in request
      and "nearly like this" not in request, request)
check("a failed call still thanks the helper and invites them to rest", "Thank you" in shown and "fire" in shown, shown)

g, ws = game("observer_c1146")
to_wood(ws)
find(ws)
f = ws.combat.fight
other = f.player.model_copy(deep=True)
other.id = "other"
assert f.player.id != other.id
good = inventory.GOODS[POTION].name
facts.write(f, "blow", "e1", HER, "hit")
facts.write(f, "item", other, other, "used", what=good)
facts.write(f, "item", f.player, other, "used", what=good)
facts.write(f, "item", f.player, f.player, "used", what="bandage")
check("the recipient and the acting fighter both matter in this wolf fight",
      mentor.won_facts(f, other, 0).get("drank_draught") and not mentor.won_facts(f, f.player, 0).get("drank_draught"))
# The group hears one remark, addressed to the helper first, otherwise the drinker.
players = {key: SimpleNamespace(mentor={}) for key in ("first", "second")}
heard = []
scene = SimpleNamespace(player_of=players.get, mentor_save=lambda cid: None, mentor_keeps=lambda *args: None,
                        mentor_event=lambda event, who, also, **won: heard.append((who, also, won["gave_draught"], won["drank_draught"])))
cast = {"first": f.player, "second": other}
MentorActions.mentor_troll_dead(scene, f, cast)
check("the drinker can be the second character", heard == [("second", ["first"], False, True)], heard)
facts.write(f, "item", f.player, HER, "used", what=good)
MentorActions.mentor_troll_dead(scene, f, cast)
check("a different helper still gets the thanks and nobody else's drink", heard[1:] == [("first", ["second"], True, False)]
      and players["first"].mentor["gave_draught"] and not players["second"].mentor["gave_draught"], heard)
g.close()

voice = voiced.Voice(label="Odo", head="A ferryman.", own={"shapes": ["words"]})
row = dict(id="shore", happened="The boat has landed.", tells=[dict(tell="where the landing is", line="By the mill.")])
for fallback in (False, True):
    moment = unasked.moment({**row, "fallback_only": fallback}, {})
    prompt = unasked.request(voice, moment, random.Random(4))
    check("another speaker retains the fallback separately from the model's brief " + str(fallback),
          unasked.lines_of(moment) == "By the mill." and "where the landing is" in prompt and ("By the mill." in prompt) != fallback, prompt)
check("an invalid fallback setting is refused", unasked.table_problems([{**row, "fallback_only": "false"}], {}, ()))
finish()
