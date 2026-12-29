"""(f1093) What somebody beside you tells you to do in a fight. The same warning may be given twice: words are not sent back there for having
been said before, whoever says them. What a person knows that is not of the fight is no part of their answer unless it is asked for outright. Where
getting it wrong would cost the character dear, the game says it too, in its own words, under theirs, and only while it is true."""
from maren_day import HER, M, check, find, finish, fought, game, skin, to_wood, win
from npc import authored, unasked

# ---------------------------------------------------------------- 1. a row's note, of anyone
rows = [{"id": "wall", "when": {"fight": "bridge"}, "text": "The wall is coming down.", "note": "Get away from the wall."},
        {"id": "beer", "text": "The beer at the bridge house is thin.", "asked": ["How is the beer?"]},
        {"id": "hold", "when": {"fight": "bridge"}, "text": "Hold the near end of the bridge.", "asked": ["Where on the bridge do I stand?"]}]
own = lambda said, fight="": authored.known_lines({"knows": rows}, said, {"fight": fight})
noted = lambda fight="": authored.notes({"knows": rows}, {"fight": fight})
ids = lambda o: {i for i, _ in o.rows}
check("1. a row's note stands while the row is true, and only then", noted("bridge") == {"wall": "Get away from the wall."} and not noted())
Q = "Do I stand on the bridge or at the bridge house?"
check("...in a fight, what is not of it is out of the answer", ids(own(Q, "bridge")) == {"", "hold"}, own(Q, "bridge").rows)
check("...unless it is asked for outright", "beer" in ids(own("How is the beer?", "bridge")))
check("...and out of one it may be told as before", "beer" in ids(own(Q)), own(Q).rows)

# ---------------------------------------------------------------- 2. in play: the troll
g, ws = game("fight_advice_1093")
to_wood(ws)
find(ws)
win(ws)
got = skin(ws)
notes = lambda got: [w for k, _, w in got if k == "note"]
who = ws.mentor_record().label(ws.acting)
T = [unasked.fill(r["note"], {"who": who}) for i in ("her_troll_first", "her_troll_flask", "her_troll_held") for r in M["npc"]["knows"] if r["id"] == i]
check("2. as she steps in front of you the game says so too, after her", got[-1][0] == "note" and got[-1][2] == T[0], got[-3:])
got = fought(ws, "I set my guard.", kind="defend")
check("...and what the flask is for", T[1] in notes(got) and T[0] not in notes(got), notes(got))

her = next(n for n in ws.present if n.id == HER)
her.said = ["That's a troll. Get behind me.", "My hands are full. That draught. Get it in me."]
ws.store.save_npc(her)
seen = []
from npc import life                                                                         # noqa: E402
_request = life.reply_request


def kept(*a, **k):
    r = _request(*a, **k)
    seen.append((k.get("beside"), r.context["recent"]))
    return r


life.reply_request = kept
got = fought(ws, "Maren what do we do next", kind="talk", target=HER)
check("3. asked in the fight, what she said before is held against nothing", seen and seen[-1][0] and seen[-1][1] == [], seen)
check("...and the game, which has said it once, does not say it again (f1110)", not {*T} & {*notes(got)}, notes(got))
life.reply_request = _request
g.close()

# ---------------------------------------------------------------- 4. what she has to go on
from engine import mentor, regard                                                            # noqa: E402
g, ws = game("fight_advice_1093b")
to_wood(ws)
find(ws)
win(ws)
skin(ws)
fought(ws, "I set my guard.", kind="defend")
asked = lambda: mentor.knows("Maren what do we do next", ws.player, regard.of(ws.mentor_record(), ws.acting), ws.mentor_record(), ws.world, ws.minutes, beside=ws.combat.fighter_in(ws.acting))
own = asked()
told = " ".join(t for _, t in own.rows)
check("4. she has the flask and the troll to answer with, and no word of the days she has left", "draught in your hand" in told and "stay behind her" in told and "days yet" not in told, own.rows)
check("...nothing in it can be turned round into going at the troll", "hit it" not in told)
fought(ws, "I give Maren the healing draught.", kind="item", item="healing draught", buff_for=HER)
own = asked()
said = mentor.notes(ws.player, regard.of(ws.mentor_record(), ws.acting), ws.mentor_record(), ws.world, ws.minutes, ws.combat.fighter_in(ws.acting))
check("...and with the flask gone the game no longer speaks of it", T[1] not in said.values(), (said, [i.good for i in ws.player.character.inventory], ws.combat.fight.mentor_phase))
g.close()
finish()
