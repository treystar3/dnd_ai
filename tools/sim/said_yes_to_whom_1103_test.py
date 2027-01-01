"""(f1103) Who asked, who was answered, and for how long. A companion who asks the character to sit down is told yes on the page a player meets, the turn
after; a yes said to somebody else answers that person; the length is the one asked for, or the player's own; a long wait beside somebody keeps them
through the question it asks; waiting for a person is not sitting with one; who is down keeps nobody company; and what somebody has asked is
answered by doing it. However the character goes, nobody is left sitting there."""
import sys
sys.path.insert(0, "tools/sim")
from maren_day import HALL, HER, M, SQUARE, check, copied, end_troll, find, finish, game, hers, line, opened, skin, to_board, to_wood, win      # noqa: E402
from engine import company, regard                                                         # noqa: E402

g, ws = game("yes_to_whom_1103")
to_board(ws)
clerk = ws.clerk_here()
odly = {"id": "h1", "name": "Odly Garth", "role": "fighter", "level": 2, "permanent": True, "rank": "F", "bond": 12, "pronoun": "she", "hp_frac": 1.0, "hp_at": 0,
        "memories": [], "said": [], "talk": [], "blurb": "a sellsword with a dented shield", "temper": ["dry"]}
ws.player.party = [odly]
ws.store.save_player(ws.player)
me = lambda: ws.player_of(ws.acting)
hire = lambda: next(m for m in me().party if m["id"] == "h1")


def asked(words):
    """The companion said this in the turn before, as the page a player meets has it."""
    ws.end_company(ws.acting)
    ws.end_conversation()
    hire()["talk"] = [["Player", "Long day."], ["Odly", words]]
    ws._hire_last = ("Odly Garth", ws.store.meta.turn - 1)


def spent(text, **step):
    before = ws.minutes
    line(ws, text, **step)
    return ws.minutes - before


# ---------------------------------------------------------------- 1. a companion who asked
asked("It was. Come sit with me for half an hour.")
went = spent("Sure.", kind="talk", target="hire:h1", speech="Sure.")
check("1. a companion's asking, told yes the turn after", 30 <= went <= 34 and ws.company_of(ws.acting).get("with") == "hire:h1", (went, me().company))
asked("It was. Come sit with me for half an hour.")
went = spent("No.", kind="talk", target="hire:h1", speech="No.")
check("...and told no", went < 10 and not me().company, (went, me().company))
asked("It was. Come sit with me for an hour.")
went = spent('I tell the clerk, "Yes."', kind="talk", target=clerk.id, speech="Yes.")
check("...a yes said to the clerk is the clerk's", went < 10 and not me().company, (went, me().company))

# ---------------------------------------------------------------- 2. how long
for words, said, kind, least, most in (("Sit for half an hour.", "Yes.", "talk", 30, 34), ("Sit for half an hour.", "I sit down.", "look", 30, 30), ("Sit for half an hour.", "Yes, five minutes.", "talk", 5, 9),
                                       ("Sit down.", "I sit down for twenty minutes.", "wait", 20, 20), ("Sit for an hour.", "Okay, one minute.", "talk", 0, 5)):
    ws.end_company(ws.acting)
    ws._hire_last = None
    ws.partner, ws.convo = next(n for n in ws.present if n.id == clerk.id), [("Stranger", "Hello."), (clerk.name, words)]
    ws.player_of(ws.acting).took_up = []                  # (f1120) said now
    went = spent(said, kind=kind, **({"target": clerk.id, "speech": said} if kind == "talk" else {}))
    check(f"2. {words!r} {said!r}: {least} to {most} minutes", least <= went <= most, went)

# ---------------------------------------------------------------- 3. a long wait beside somebody, and the question it asks
ws.end_company(ws.acting)
with ws.operation("test", ""):
    ws.store.meta.minutes = 24 * 60                       # eight in the morning: the clerk is there until long after
    ws.refresh_present()
clerk = ws.clerk_here()
line(ws, "I sit beside the guild clerk for six hours.", kind="wait", target=clerk.id)
g.close()
g, ws = opened("yes_to_whom_1103")
before = ws.minutes
line(ws, "Wait.", kind="wait")
check("3. six hours beside the clerk are asked about, and are still beside them, the save opened again between", ws.minutes - before >= 300 and me().company.get("with") == clerk.id, (ws.minutes - before, me().company))

# ---------------------------------------------------------------- 4. what is no company
with ws.operation("test", ""):
    ws.store.meta.minutes = 2 * 24 * 60 + 240
    ws.refresh_present()
ws.end_company(ws.acting)
clerk = ws.clerk_here()
line(ws, "I wait for the clerk to finish.", kind="wait", target=clerk.id)
check("4. waiting for the clerk is not sitting with them", not me().company, me().company)
hire()["down"] = True
ws.store.save_player(ws.player)
line(ws, "I sit beside Odly.", kind="wait", target="hire:h1")
check("...nor does a companion who is down keep anybody company", not me().company, me().company)

# ---------------------------------------------------------------- 5. however they go
trade = "the guild clerk"
line(ws, f"I sit with {trade}.", kind="wait")
check("5. sitting with the clerk", me().company.get("with") == clerk.id, me().company)
ws.walk_to(SQUARE, "")
check("...over once they walk off from the pane", not me().company, me().company)
ws.walk_to(HALL, "")
line(ws, f"I sit with {trade}.", kind="wait")
ws.partner = next(n for n in ws.present if n.id == clerk.id)
line(ws, "Goodbye.", kind="talk", target=clerk.id, speech="Goodbye.")
check("...and once they have said goodbye", not me().company, me().company)
g.close()

# ---------------------------------------------------------------- 6. a question answered by doing it
g, ws = game("yes_to_whom_1103b")
to_wood(ws)
find(ws)
win(ws)
skin(ws)
end_troll(ws, give=False)
g.close()
for name, text, step, words in (("yes_to_whom_1103b", "I sit down beside Maren.", {"kind": "wait", "target": HER}, "stopped there"), (copied("yes_to_whom_1103b", "yes_to_whom_1103c"), "I go back to Parth.", {"kind": "move", "destination": SQUARE}, "walked on")):
    g, ws = opened(name)
    with ws.operation("test", ""):
        her = hers(ws)
        mine = regard.own(her, ws.acting)
        row = next(r for r in M["day"] if (r.get("asks") or {}).get("id") == "stop")["asks"]
        mine.asked = {**{k: row[k] for k in ("id", "what", "keeps", "deeds")}, "minute": ws.minutes}
        ws.store.save_npc(her)
        ws.reread_here()
    line(ws, text, **step)
    mine = regard.own(hers(ws), ws.acting)
    check(f"6. asked whether they would stop a while, {text!r} is the answer", not mine.asked and words in mine.answers.get("stop", {}).get("words", ""), (mine.asked, mine.answers))
    g.close()
finish()
