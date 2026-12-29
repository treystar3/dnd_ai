"""(f1102) A line about sitting with somebody may be words to somebody else, or to them. "Stay with the clerk", read as said to a companion, is an
order to the companion; "I'll stay with you" is said, and is answered. Where nobody may rest, a line that kneels beside somebody is not refused as a
rest. And one that sits down with them and does some small thing as well has sat down, whatever the small thing was read as."""
import sys
sys.path.insert(0, "tools/sim")
from unittest.mock import patch
from maren_day import HER, check, end_troll, find, finish, game, line, skin, to_board, to_wood, win  # noqa: E402
from engine import company                                                                 # noqa: E402

for said, forms, want in (("I'll stay with you.", ["odly"], "also"), ("I sit with you", ["odly"], "also"), ("I sit with Odly", ["odly"], "only"), ("I sit down by Odly and stretch my legs", ["odly"], "only"), ("I sit down by Odly, pull off my boots and let out a long breath", ["odly"], "only"), ("I sit down by Odly and look about", ["odly"], "also"), ("I sit down by Odly and kick her", ["odly"], "also"), ("I'll sit with Odly", ["odly"], "only")):
    check(f"1. {said!r}: {want}", company.kept(said, forms, "she") == want, company.kept(said, forms, "she"))

g, ws = game("said_to_1102")
to_board(ws)
clerk = ws.clerk_here()
trade = f"the {clerk.role.replace('_', ' ')}"
odly = {"id": "h1", "name": "Odly Garth", "role": "fighter", "level": 2, "permanent": True, "rank": "F", "bond": 12, "pronoun": "she", "hp_frac": 1.0, "hp_at": 0,
        "memories": [], "said": [], "talk": [], "blurb": "a sellsword with a dented shield", "temper": ["dry"]}
ws.player.party = [odly]
ws.store.save_player(ws.player)


def spent(text, **step):
    ws.end_company(ws.acting)
    before = ws.minutes
    got = line(ws, text, **step)
    return ws.minutes - before, ws.company_of(ws.acting), got


for said in (f"Stay with {trade}.", f"Wait beside {trade}, Odly.", f"I'll stay with {trade}."):
    went, now, got = spent(said, kind="talk", target="hire:h1", speech=said)
    check(f"2. {said!r}, said to a companion, is theirs to answer", not now and went < 10, (went, now, got))
went, now, got = spent(f"I sit with {trade}.", kind="talk", target="hire:h1", speech=f"I sit with {trade}.")
check("...told of oneself, it is done, whoever it was read as said to", now.get("with") == clerk.id and went == 10, (went, now))
went, now, got = spent(f"sit with {trade}", kind="talk", target=clerk.id, speech=f"sit with {trade}")
check("...and so is one with nobody named as doing it, read as said to the one it names", now.get("with") == clerk.id and went == 10, (went, now))
went, now, got = spent("I'll stay with you.", kind="talk", target="hire:h1", speech="I'll stay with you.")
check("3. a promise to stay is said, and is company from then on", now.get("with") == "hire:h1" and now["quiet"] == 0 and went < 10, (went, now, got))
for kind in ("look", "other", "wait", "talk"):
    went, now, got = spent(f"I sit down by {trade} and stretch my legs", kind=kind)
    check(f"4. sat down, legs stretched, read as {kind}: a quiet stretch with them", now.get("with") == clerk.id and now["quiet"] == 1 and went == 10, (went, now))
from engine import act                                                                      # noqa: E402
for kind in ("look", "other"):
    with patch.object(act, "act", lambda *a, **k: "success"):
        went, now, got = spent(f"I sit down by {trade} and whittle a stick", kind=kind)
    check(f"...and something done beside them, read as {kind}: that, and (f1116) a quiet stretch with them, for nothing was said", now.get("with") == clerk.id and now["quiet"] == 1, (went, now))
went, now, got = spent(f"I sit down by {trade} and whittle a stick", kind="other")
check("...what could not be settled has put nobody anywhere", not now, now)
with patch.object(type(ws), "rest_barred", lambda self: True):
    went, now, got = spent("I kneel beside Odly.", kind="other")
    check("5. where nobody may rest, kneeling beside somebody is not refused as a rest", not any("too dangerous to rest" in str(x) for x in got), got)
g.close()

g, ws = game("said_to_1102b")
to_wood(ws), find(ws), win(ws), skin(ws), end_troll(ws)
line(ws, "I sit down by Maren and stretch my legs", kind="other")
check("6. with her, the line the rehearsal lost", ws.company_of(ws.acting).get("with") == HER, ws.player.company)
g.close()
sys.exit(finish())
