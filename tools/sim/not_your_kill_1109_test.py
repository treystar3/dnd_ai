"""(f1109) A body that somebody else brought down lies there, and is not the character's to skin: they are told so, and told whose it is not, where
they name it or where nothing else is there to work. What is theirs beside it is theirs as before. (f1113) Of what is written again only a
better passage is taken; and what somebody says at parting to one they are fond of is for that one."""
from maren_day import HER, M, check, end_troll, find, finish, game, line, skin, stub, to_wood, win, words
from npc import authored, unasked

g, ws = game("not_your_kill_1109")
to_wood(ws), find(ws), win(ws)
got = line(ws, "I skin the troll.", kind="harvest")
check("1. there is no troll there yet: the wolves are worked", ws.combat is not None or "kill" not in words(got), got)
if ws.combat is None:
    skin(ws)
end_troll(ws)
check("...she killed it, and it lies there", [b.get("unearned") for b in ws.bodies_here() if b["creature"] == "troll"] == [True], ws.bodies_here())
pack = len(ws.player.character.inventory)
for said in ("I skin the troll.", "I take what I can from the trolls.", "I butcher it."):
    got = line(ws, said, kind="harvest")
    check(f"2. {said!r}: it is not their kill, and they are told so", "The troll isn't your kill" in words(got) and len(ws.player.character.inventory) == pack, got)
state = ws.store.load_place(ws.player.location)
state.carcasses = [{"creature": "wolf", "level": 1, "minute": ws.minutes}]
ws.store.save_place(state)
check("3. a wolf of theirs beside it: the troll is still not theirs", ws.not_their_kill(state, "I skin the troll.") == "the troll" and ws.not_their_kill(state, "I skin the wolf.") == ""
      and ws.not_their_kill(state, "I skin what's here.") == "" and ws.not_their_kill(state, "I skin the troll and the wolf.") == "")
g.close()

# ---------------------------------------------------------------- the parting
true = lambda **k: {"stage": "done", "last_day": True, "paid": True, "close": False, "fight": False, "troll": True, "had_draught": True, **k}
SLOTS = {k: "x" for k in ("who", "fee", "pay", "best", "best_line", "worst", "worst_line", "animal", "animal_a", "animal_why", "animal_line", "e_level", "draught_price", "e_done", "board_active", "hire", "lands", "times")}
own = lambda said, **k: authored.known_lines(M["npc"], said, true(**k), [], SLOTS)
check("4. on her last day a word about nothing brings the hug to one she is fond of", own("Nice day.", close=True).brings[0] == "goodbye" and own("Nice day.").brings[0] != "goodbye",
      (own("Nice day.", close=True).brings, own("Nice day.").brings))
check("...and anybody who says goodbye is answered", "goodbye_plain" in dict(own("Goodbye, Maren.").rows) and "goodbye" in dict(own("Goodbye, Maren.", close=True).rows), own("Goodbye, Maren.").rows)
finish()
