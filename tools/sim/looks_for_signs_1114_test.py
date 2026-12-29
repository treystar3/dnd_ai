"""(f1114) Where a contract's quarry is still to be found, a look for what it leaves behind it ("I look at the trees for fur") is the search for it, of
any contract: she tells a new player to look for just that. What a look is for is the reader's to say. A look for anything else, or with no such
contract, is a look."""
from maren_day import M, WOOD, check, find, finish, game, line, skin, to_wood, win
from engine import encounters, notes

g, ws = game("looks_for_signs_1114")
signs = lambda thing, quarry="wolf": encounters.signs_of(ws.world, thing, quarry)
for thing in ("fur", "fur on the bark", "tracks", "fresh tracks", "a print as wide as my palm", "claw marks", "signs of them", "wolf tracks", "signs of the wolves", "any droppings", "tracks of the pack"):
    check(f"1. {thing!r}: signs of a wolf", signs(thing))
for thing in ("", "Maren", "Maren's fur cloak", "her hair", "somewhere to sit down", "my trail map", "a fur cloak", "the sky", "boar tracks", "signs of the merchant", "mushrooms"):
    check(f"...{thing!r}: not", not signs(thing))
check("...boar tracks are a boar's", signs("boar tracks", "boar"))
to_wood(ws)
line(ws, "I look around.")
line(ws, "I look at Maren.", kind="look", seek="Maren")
check("2. a plain look brings no wolves, nor one at somebody", ws.combat is None)
was = ws.minutes
line(ws, "look at the trees for fur", kind="look", seek="fur")
check("...one for fur is the search for them, and takes as long", ws.combat is not None and ws.combat.fight.mentor and ws.minutes > was, (ws.combat, ws.minutes - was))
win(ws)
line(ws, "I look at the trees for fur.", kind="look", seek="fur")
check("...once they are dead it is a look", ws.combat is None, ws.combat)
g.close()

# ---------------------------------------------------------------- any contract
g, ws = game("looks_for_signs_1114b", location=WOOD, guild_rank="F", mentor={"stage": "done", "paid": 0, "troll_done": True},
             quests=[{"id": "q1", "letter": "A", "kind": "hunt", "title": "Boars", "creature": "boar", "place": WOOD, "count": 2, "progress": 0, "coins": 10}])
sought = []
ws.on_search = lambda intent, text, on_sight=None: sought.append((intent.kind, intent.seek))
line(ws, "I look along the bank for hoofprints.", kind="look", seek="hoofprints")
check("3. a hunt for boars: a look for hoofprints seeks boars, and not whatever left some", sought == [("search", notes.quarry_word(ws.world, "boar"))], sought)
ws.player.quests[0]["progress"] = 2
line(ws, "I look along the bank for hoofprints.", kind="look", seek="hoofprints")
check("...with none left to find it is a look", len(sought) == 1, sought)
g.close()
finish()
