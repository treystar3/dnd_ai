"""(f972) The single words of the mark "made to order" name nothing: a piece ordered from a smith is not "the plate I made", nor "my order".
A thing's source is among the words it can be matched by (engine/holding.py item_ref), so f972's mark made "made" and "order" pick the
ordered piece over one's own, and let a line about "the rope I made" move whatever else the reader named.
The owner, 2026-12-25: "leave only the made to order words out of name matching, not every source word." So "my own work" matches as it did,
and the whole label the game shows ("made to order") still answers "Which one?".
A piece ordered before f972 carried no source: "as before f972" is the same pack with that piece's source empty.
The whole mark typed is another thing, and its answers are pinned apart: the plate that is "made to order" is the ordered one.
Each check is marked [red] (fails on the code before this change) or [pinned] (the same before and after).
Run: python tools/sim/ordered_words_972_test.py"""
import ast
import os
import sys
from pathlib import Path

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # its own saves and logs folders, when run by hand (simlib._own)
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import holding, inventory as inv, items, ledger
from game_files import ROOT, game_files

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


MARK, OWN = "made to order", "your own work"
g = simlib.campaign("ordered_words_972", cls="warrior", seed=7, minutes=1500, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
smith = next(n for n in ws.present if n.role == "smith")
simlib.view(smith, ws.acting).met = True         # the pane's Sell rows are for people met
store.save_npc(smith)
simlib.notes_seen(ws)


def piece(base, uid, source="", material="bronze", level=1, rarity="common"):
    return items.make(base, rarity, level, material=material).model_copy(update={"uid": uid, "source": source})


def good(kind, uid, n=1):
    return inv.make_good(kind, n).model_copy(update={"uid": uid})


def bars(material, uid, n=1):
    return items.make_raw(material).model_copy(update={"uid": uid, "quantity": n})


def unmarked(pack):
    """The pack as it was before f972: an ordered piece had no source."""
    return [i.model_copy(update={"source": ""}) if i.source == MARK else i for i in pack]


def carry(pack, worn=None):
    me = ws.player_of(ws.acting)
    me.character.inventory = [i.model_copy(deep=True) for i in pack]
    me.character.equipment = {slot: i.model_copy(deep=True) for slot, i in (worn or {}).items()}
    me.stash = []
    return me


def refs(pack, worn=None):
    carry(pack, worn)
    return holding.reach(ws, ws.acting, ("pack", "worn"))


def ids(found):
    return [r.id for r in (found.ref, *found.also) if r is not None]


def named(pack, phrase):
    return ids(holding.resolve(refs(pack), phrase))


def bound(pack, phrase, item):
    """What bind settles for "I sell <phrase>", read as this item: the piece, the others it might be, or the question's text."""
    carry(pack)
    b = holding.bind(ws, ws.acting, "sell", item, holding.Said(f"I sell {phrase}.", "own"), ("pack",))
    return b.refusal or ids(b)


def smith_here():
    """A played turn reads the place's people again."""
    if smith.id not in {n.id for n in ws.present}:
        ws.present.append(smith)


def played(pack, line, kind, item):
    """The line through the whole turn, read as this one step: (what is left in the pack, coins gained, what the game said, less the purse)."""
    me = carry(pack)
    store.save_player(me)
    store.clear_question()
    ws.halted = False
    smith_here()
    ledger.begin()
    shown.clear()
    coins = me.character.coins
    stub.plan = [{"kind": kind, "item": item, "count": 1, **({"target": smith.id} if kind == "sell" else {})}]
    try:
        ws.play(line)
    finally:
        stub.plan = None
    check(f"(the line was played: {line})", not ws.last_crash, ws.last_failure)
    c = ws.player_of(ws.acting).character
    return [i.uid for i in c.inventory], c.coins - coins, next((t for k, t in shown if k in ("note", "ledger")), "").partition(" Purse:")[0]


ordered, own = piece("plate", "ordered", MARK), piece("plate", "own", OWN)
iron = piece("plate", "ordered", MARK, "iron", 10)                   # ordered too, of another metal: a different make from one's own bronze one
X = items.display_name(ordered)
ASK = f"Which one: {X} ({{}}) or {X} ({{}})?"         # what bind refuses with
ASKED = f"Which one: 1. {X} ({{}}) or 2. {X} ({{}})?"   # (f1235) what the page asks, numbered
NOT_HELD = "You aren't carrying that."

# ---- an ordered plate and one of one's own, both held
for make, first in (("one make", ordered), ("two metals", iron)):
    for pack in ([first, own], [own, first]):
        both, lead = [i.uid for i in pack], f"{make}, {pack[0].uid} first"
        for phrase, want in (("the plate I made", both), ("the thing I made", []), ("what I made", []), ("my order", []), ("the plate from my order", both)):
            check(f"[red] {lead}: \"{phrase}\" names {want or 'nothing'}, not the ordered piece alone", named(pack, phrase) == want, named(pack, phrase))
            got = ids(holding.by_name(refs(pack), phrase, None))
            check("[red] ...and so does by_name, by the reader's item", got == want, got)
        full = [i for i in pack if i.name == X]                      # with no item read, only a whole name typed can name a thing
        got = ids(holding.by_name(refs(pack), "", f"the {X} I made"))
        check(f"[{'red' if make == 'one make' else 'pinned'}] {lead}: \"the {X} I made\", with no item read, names each of that name", got == [i.uid for i in full], got)
for pack in ([iron, own], [own, iron]):
    both, lead = [i.uid for i in pack], f"two metals, {pack[0].uid} first"
    for phrase, want in (("the plate I made", both), ("the thing I made", []), ("what I made", []), ("my order", [])):
        check(f"[red] {lead}: bind, read as \"{phrase}\", settles {want or 'nothing'}, not the ordered piece alone", bound(pack, phrase, phrase) == want, bound(pack, phrase, phrase))
    check(f"[{'pinned' if pack[0] is iron else 'red'}] {lead}: bind of \"the plate I made\", read as a plate, holds it may be either", bound(pack, "the plate I made", "plate") == both, bound(pack, "the plate I made", "plate"))
for pack in ([ordered, own], [own, ordered]):
    ask = ASK.format(*(i.source for i in pack))
    check(f"[pinned] one make, {pack[0].uid} first: bind of \"the plate I made\" asks which", bound(pack, "the plate I made", "plate") == ask, bound(pack, "the plate I made", "plate"))
    for phrase in ("the thing I made", "what I made", "my order"):
        check(f"[red] ...and read as \"{phrase}\" it settles nothing, where it asked", bound(pack, phrase, phrase) == [], bound(pack, phrase, phrase))

# ---- the ordered plate alone: "plate" still names it, "made" and "order" do not
for phrase, want, how in (("the plate I made", ["ordered"], "pinned"), ("the plate from my order", ["ordered"], "pinned"), ("the thing I made", [], "red"), ("my order", [], "red")):
    check(f"[{how}] only the ordered plate held: \"{phrase}\" names {want or 'nothing'}", named([ordered], phrase) == want, named([ordered], phrase))

# ---- one's own work is matched as it was: these answers were recorded on the code before this change
for held, pack, answers in (("both, one make", [ordered, own], (["own"], ["own"], ["own"])), ("both, two metals", [iron, own], (["own"], ["own"], ["own"])),
                            ("one's own alone", [own], (["own"], ["own"], ["own"])), ("the ordered one alone", [ordered], ([], ["ordered"], ["ordered"]))):
    for phrase, want in zip(("my own work", "my own plate", "the plate of my own work"), answers):
        check(f"[pinned] {held}: \"{phrase}\" names {want or 'nothing'}", named(pack, phrase) == want, named(pack, phrase))
        got = bound(pack, phrase, "plate")
        say = ASK.format(MARK, OWN) if len(pack) == 2 and pack[0] is ordered else (["ordered"] if pack == [ordered] else ["own"])
        if pack[0] is iron:
            say = []                                                 # read as a plate, the first held is the iron one, and the words name the other
        check("[pinned] ...and bind, read as a plate, answers as it did", got == say, got)

# ---- played: the line names a thing that is not held, and the reader names the ordered piece. Refused, as before f972. A thing of the
# ordered piece's own metal shares a word with it, so there only its whole labels were left to say "made" (missing_lot_name)
shirt = piece("chain_shirt", "ordered", MARK, "copper", 2)
for it in (ordered, shirt):
    for kind, refused in (("sell", NOT_HELD), ("drop", NOT_HELD), ("use", "You have nothing like that you can use.")):
        for noun in ("rope", "lamp", f"{it.material} sword", f"{it.material} dagger"):
            line = f"I {kind} the {noun} I made" + (" to the smith." if kind == "sell" else ".")
            now, was = played([it], line, kind, it.name), played(unmarked([it]), line, kind, it.name)
            check(f"[pinned] {it.name}, before f972: \"{line}\" is refused", was == (["ordered"], 0, refused), was)
            check("[red] ...and it is refused now, the piece kept", now == was, now)
rope = good("rope", "rope")
got = played([ordered, rope], "I drop the bronze sword I made.", "drop", "rope")
check("[red] ...nor is another thing the reader names, held beside the ordered plate", got == (["ordered", "rope"], 0, NOT_HELD) == played(unmarked([ordered, rope]), "I drop the bronze sword I made.", "drop", "rope"), got)
got = played([ordered], "I sell the plate I made to the smith.", "sell", "plate")
check("[pinned] only the ordered plate held, \"I sell the plate I made\" sells it, as before f972",
      got == played(unmarked([ordered]), "I sell the plate I made to the smith.", "sell", "plate") and got[0] == [] and got[1] == 6000, got)

# ---- played: "I sell the plate I made", an ordered plate and one's own both held
LINE = "I sell the plate I made to the smith."
for pack in ([ordered, own], [own, ordered]):
    ask = ASKED.format(*(i.source for i in pack))
    for item in ("plate", X, "plate I made"):
        got = played(pack, LINE, "sell", item)
        check(f"[pinned] one make, {pack[0].uid} first, read as \"{item}\": the game asks which and sells neither", got == ([i.uid for i in pack], 0, ask), got)
    got = played(pack, LINE, "sell", "thing I made")
    check("[pinned] ...read as \"thing I made\": refused, and neither is sold", got == ([i.uid for i in pack], 0, NOT_HELD), got)
for pack in ([iron, own], [own, iron]):
    got = played(pack, LINE, "sell", X)
    check(f"[pinned] two metals, {pack[0].uid} first, read as one's own by name: one's own is sold, for 290", got[:2] == (["ordered"], 290), got)
    # A bare "plate" for two metals takes the first held (select_lot), whatever each one's source: no word of the mark decides it.
    got, was = (played(p, LINE, "sell", "plate") for p in (pack, unmarked(pack)))
    check(f"[pinned] ...read as a bare \"plate\", the mark decides nothing: it answers as before f972 ({got[2]})", got == was, (got, was))

# ---- the game's question, and the whole label typed back, pick what they did
loot = piece("plate", "loot")
for other, label in ((loot, X), (own, f"{X} ({OWN})")):
    pack = [other, ordered]
    ask = f"Which one: 1. {label} or 2. {X} ({MARK})?"
    got = played(pack, f"I sell the {X} to the smith.", "sell", X)
    check(f"[pinned] {ask}", got == ([other.uid, "ordered"], 0, ask), got)
    for said in (f"{X} ({MARK})", f"{X}, {MARK}", f"{X} {MARK}"):
        for item in (X, f"{X} ({MARK})"):
            got = played(pack, f"I sell the {said} to the smith.", "sell", item)
            check(f"[pinned] ...\"the {said}\", read as \"{item}\", sells the ordered one", got[:2] == ([other.uid], 6000), got)
    got = played(pack, f"I sell the plate {MARK} to the smith.", "sell", "plate")
    check(f"[pinned] ...\"the plate {MARK}\", which is not the whole label, is asked about again", got == ([other.uid, "ordered"], 0, ask), got)
got = played([loot, ordered, own], f"I sell the {X} ({OWN}) to the smith.", "sell", X)
check("[pinned] three makes: one's own is sold by its label", got[:2] == (["loot", "ordered"], 290), got)

# ---- put down and thrown away, a plain piece and the ordered one both held: asked about as a sale is, and the whole label settles it
for kind in ("drop", "discard"):
    for pack in ([loot, ordered], [ordered, loot]):
        both = [i.uid for i in pack]
        got = played(pack, f"I {kind} the {X}.", kind, X)
        check(f"[pinned] {both[0]} first: \"I {kind} the {X}\" asks which, and both are kept", got[:2] == (both, 0) and got[2].startswith("Which one: "), got)
        got = played(pack, f"I {kind} the {X} ({MARK}).", kind, X)
        check("[pinned] ...and by its whole label the ordered one alone goes", got[:2] == (["loot"], 0), got)

# ---- the law of it: the mark changes no answer
PHRASES = ["the plate", "plate armor", "the plate I made", "the plate I had made", "the plate made for me", "the made plate", "the plate from my order", "my order",
           "my orders", "the order", "order", "made", "mad", "the thing I made", "what I made", "the one I made", "the one I ordered", "the piece I ordered",
           "the things I had made", "everything I made", "the armor I made", "the armor from the order", "the armor in order", "the bronze one I made",
           "the iron one from my order", "the iron plate I made", "the bronze plate I made", "the sword I made", "the sword made for me", "the longsword from my order",
           "the shirt I made", "the chain shirt I had made", "the copper shirt", "the robe I made", "the helm I made", "my own work", "my own plate", "my own order",
           "the plate of my own work", "the work I made", "the work I ordered", "the bars I made", "raw iron", "the iron I ordered", "the meal I made", "the hearty meal",
           "the venison I ordered", "the rope I made", "the rope from my order", "a torch", "the lamp I made", "made to order", "the plate made to order",
           f"{X} ({MARK})", "the sword made to order", "the staff I made", "all I made", "the last thing I made"]
sword, robe = piece("longsword", "sword", MARK, "steel", 12), piece("robe", "robe", MARK, "wool_linen", 4)
helm, staff = piece("iron_helm", "helm", OWN, "iron", 10), piece("quarterstaff", "staff", "", "ash", 2)
PACKS = {"one ordered piece": ([ordered], {}), "gear": ([ordered, piece("dagger", "dagger", "", "iron", 10), staff], {}),
         "gear, some worn": ([ordered, staff], {"head": helm, "body": shirt.model_copy(update={"uid": "worn"})}),
         "bars": ([bars("iron", "iron bars", 4), ordered, bars("bronze", "bronze bars", 2)], {}),
         "food and goods": ([good("hearty_meal", "meal", 2), good("venison", "venison"), good("rope", "rope"), sword, good("torch", "torch", 3)], {}),
         "two makes": ([own, ordered], {}), "two makes, two metals": ([own, iron], {}), "two makes, the ordered first": ([iron, own], {}),
         "three makes": ([own, ordered, piece("plate", "loot", "", "bronze", 2)], {}), "three ordered": ([sword, robe, iron, helm], {})}
asks, moved = 0, []
for name, (pack, worn) in PACKS.items():
    with_mark, without = refs(pack, worn), refs(unmarked(pack), dict(zip(worn, unmarked(worn.values()))))
    for phrase in PHRASES:
        for whole in (False, True):
            asks += 1
            a, b = (ids(holding.resolve(r, phrase, whole)) for r in (with_mark, without))
            if a != b:
                moved.append((name, phrase, whole, a, b))
print(f"     {asks} asks ({len(PHRASES)} phrases, {len(PACKS)} packs, by whole words and by parts): {len(moved)} answered otherwise than with no mark")
check("(at least forty phrases)", len(set(PHRASES)) == len(PHRASES) >= 40, len(PHRASES))
check("[red] resolve answers for a pack with an ordered piece as for the same pack with that piece's source empty", not moved, moved[:4])

# ---- and so does select_lot, by which every act picks its thing, for a line that does not say the whole mark
NOUNS = ["plate", X, "bronze plate", "rope", "lamp", "lamp oil", "iron helm", "iron sword", "sword", "bronze sword", "bronze dagger", "torch", "thing", "one", "iron bar", "wolf meat"]
FORMS = ["the {} I made", "the {} I had made", "my {} order", "the {} from my order", "the {} I ordered", "the made {}", "my own {}", "the {} of my own work", "the {} in order"]
LINES = [t for t in dict.fromkeys([f.format(n) for n in NOUNS for f in FORMS] + PHRASES) if MARK not in t]


def picked(pack, read, line):
    s = inv.select_lot(pack, read, clause=line, world=ws.world)
    return s.item.uid if s.item else None, bool(s.choices), s.unavailable


asks, moved = 0, []
for name, (pack, _) in PACKS.items():
    for read in dict.fromkeys([i.name for i in pack] + ["plate"]):
        for t in LINES:
            asks += 1
            a, b = (picked(p, read, f"I sell {t}.") for p in (pack, unmarked(pack)))
            if a != b:
                moved.append((name, read, t, a, b))
print(f"     {asks} asks of select_lot ({len(LINES)} lines, {len(PACKS)} packs, each thing held as the reader's item): {len(moved)} answered otherwise than with no mark")
check("[red] select_lot answers for a pack with an ordered piece as for the same pack with that piece's source empty", not moved, moved[:4])
off = [(name, i.name, t, got) for name, (pack, _) in PACKS.items() for i in pack if i.source == MARK
       for t in (f"{i.name} ({MARK})", f"{i.name}, {MARK}", f"{i.name} {MARK}") for got in [picked(pack, i.name, f"I sell the {t}.")] if got != (i.uid, False, False)]
check("[pinned] ...and the whole label, typed, picks the ordered piece from every pack", not off, off[:4])
# "The bronze plate" for a held bronze plate armor is refused when the reader gives the full name, mark or no mark: missing_lot_name's older
# fault. The mark's last word hid it for an ordered piece alone; it no longer does
GONE = (None, False, True)
for name, pack in (("alone", [ordered]), ("beside one's own", [own, ordered])):
    got = picked(pack, X, f"I sell the bronze plate ({MARK})."), picked(unmarked(pack), X, "I sell the bronze plate.")
    check(f"[red] ...a part of the name with the mark, \"the bronze plate ({MARK})\", {name}, is refused as \"the bronze plate\" is", got == (GONE, GONE), got)
check("[pinned] a looted plate alike in all else is still another piece: the two are told apart", named([loot, ordered], "the plate") == ["loot", "ordered"], named([loot, ordered], "the plate"))

# ---- any other source counts by its single words, as it did
knights, near = piece("plate", "knights", "the order of the oak"), piece("plate", "near", "made to order by a friend")
for it, phrase in ((knights, "the order plate"), (knights, "the oak plate"), (near, "the plate I made"), (near, "the plate from my order"), (own, "the work"), (own, "my own")):
    got = named([loot, it], phrase)
    check(f"[pinned] a piece from \"{it.source}\" is named by \"{phrase}\"", got == [it.uid], got)

# ---- its price and its note
fine = piece("plate", "ordered", MARK, rarity="uncommon")
carry([fine])
smith_here()
row = next(iter(ws.shop_data()["sell"]), {})
check("[pinned] an uncommon ordered plate's row: 10,240, and why", (row.get("total"), row.get("note")) == (10240, "No more than it cost to have made."), row)
got = played([fine], f"I sell the {fine.name} to the smith.", "sell", fine.name)
check("[pinned] ...and the typed sale pays it", got[:2] == ([], 10240), got)

# ---- one copy of the words in the game's code, where the engine names lots
copies = [p.as_posix() for p in game_files() for n in ast.walk(ast.parse((ROOT / p).read_text(encoding="utf-8"))) if isinstance(n, ast.Constant) and n.value == MARK]
check("[red] the mark is written once in the game's code, in engine/inventory.py", copies == ["engine/inventory.py"], copies)

g.close()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + ", ".join(bad))
sys.exit(1 if bad else 0)
