"""(f919) A key item is matched by its name, never by one shared word (docs/design/84 C3).

The phone trial of 2026-12-10: with the dispatch gone, "give the sealed guild dispatch" found the guild badge on the one word "guild",
because find_key took any key item sharing a word. Now find_key (scenes/inventory_actions.py) takes the acting character's key item
whose name holds every word the reader's item phrase says, (f1064) or failing that the one whose name holds the thing said, the words reduced as doc 72 B1 reduces them (holding.words: small words
aside, plurals to their singular), and ranks several as holding.resolve ranks (a name said in full first, then the earlier listed). A
miss is a miss: each caller says what it said when nothing is held. When the reader gives no item, the whole typed line is matched as
before, on any shared word: how a line is matched is the owner's open D9 (docs/design/72), so that path is pinned as today, not
settled here. Held, through every caller:
- refused, the key item kept and never shown: give to someone (the iron key for "the old iron lantern", the case unlike the one found;
  the badge for "the sealed guild dispatch"); give with no one named (a quest key's recipient is never found through a shared word,
  so nothing is delivered); show; discard (no question asked); drop through refuse_key (a thing not held is not carried);
- found: "the seal" for a market seal, refused as a key item when dropped; "the badge" shown; "my guild badge" and a plural;
  "the badge" asked of a discard; a quest key named in full delivered to its recipient with no one named;
- the fuller name ranks first ("the iron key" is the iron key, not the iron key ring listed before it); a word inside another
  word finds nothing ("the key" and a monkey idol);
- a second character's key item is never matched for the first (rule 8), and the second's record is untouched;
- with no item read, "I show my badge to the clerk" still shows the badge (the whole line, matched on one word as today, until D9).
Run: python tools/sim/key_by_name_919_test.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
shown = simlib.quiet_console()
from core.models import KeyItem
from engine import ledger
from llm.contracts import ActionIntent as A

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("key_by_name_919", cls="warrior", seed=919, minutes=1500, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
farmer = next(n for n in ws.present if n.role == "farmer")
check("(Parth has a farmer to give to and show to)", farmer is not None)
for n in ws.present:
    v = simlib.view(n, ws.acting)
    v.met, v.trust = True, 60
TALKED: list = []
ws.on_talk = lambda intent, text, **k: TALKED.append((intent.target, intent.speech))      # what a person is handed or shown

IRON = KeyItem(id="iron_key", name="iron key", description="a heavy key of black iron")
BADGE = KeyItem(id="guild_badge", name="guild badge (rank F)", description="a rank F badge")
SEAL = KeyItem(id="market_seal", name="market seal", description="the market warden's seal")
RING = KeyItem(id="key_ring", name="iron key ring", description="a ring of small keys")
IDOL = KeyItem(id="monkey_idol", name="monkey idol", description="a little idol of green stone")
COMPASS = KeyItem(id="brass_compass", name="brass compass", description="a compass that points to the sea")


def hold(*keys):
    """The acting character holding these key items and nothing in the pack, so a name asked is a key item's or nothing."""
    c = ws.player_of(ws.acting).character
    c.inventory = []
    c.key_items = [k.model_copy() for k in keys]
    store.clear_question()
    ws.halted = False
    ws.partner = None
    TALKED.clear()
    ledger.begin()


def run(handler, kind, item, text, target=""):
    k = len(shown)
    getattr(ws, handler)(A(kind=kind, target=target, item=item), text)
    return " ".join(t for _, t in shown[k:])


def held():
    return [k.id for k in ws.player_of(ws.acting).character.key_items]


def found(phrase):
    key = ws.find_key(phrase)
    return key.id if key else None


# ---------------------------------------------------------------- the word rule, asked of find_key itself
hold(IRON)
check("a word the name lacks is no match: 'the old iron lantern' with an iron key held finds nothing", found("the old iron lantern") is None,
      found("the old iron lantern"))
hold(BADGE)
check("...nor 'the sealed guild dispatch' with only a guild badge held (the trial's case)", found("the sealed guild dispatch") is None,
      found("the sealed guild dispatch"))
for phrase in ("the badge", "my guild badge", "guild badge (rank F)", "the rank F badge", "badges"):
    check(f"every word a word of the name is a match: {phrase!r} finds the badge", found(phrase) == "guild_badge", found(phrase))
# (f1064) no name holds every word: the one key item whose name holds the thing said, the last word before "for", "from" or the like
DISPATCH = KeyItem(id="dispatch", name="sealed guild dispatch", description="a letter under wax")
hold(BADGE, DISPATCH)
for phrase in ("the captain's dispatch", "the dispatch for the farmer", "that folded dispatch"):
    check(f"...{phrase!r} finds the dispatch, never the badge", found(phrase) == "dispatch", found(phrase))
check("...but not a word that is not the thing: 'the sealed jar', 'the guild lantern'", found("the sealed jar") is None and found("the guild lantern") is None)
hold(IRON, IRON.model_copy(update={"id": "brass_key", "name": "brass key"}))
check("...nor one of two alike: 'the rusty key' with an iron key and a brass key held", found("the rusty key") is None, found("the rusty key"))
hold(SEAL)
for phrase in ("the seal", "seals", "the market seal"):
    check(f"...{phrase!r} finds the market seal", found(phrase) == "market_seal", found(phrase))
hold(IDOL)
check("a word inside another word is no match: 'the key' with a monkey idol held finds nothing", found("the key") is None, found("the key"))
hold(RING, IRON)
check("the fuller name ranks first, as holding.resolve ranks: 'the iron key' is the iron key, not the ring listed before it",
      found("the iron key") == "iron_key", found("the iron key"))
check("...and 'the key ring' is the ring", found("the key ring") == "key_ring", found("the key ring"))
hold()
check("nothing held, nothing found", found("the iron key") is None, found("the iron key"))
hold(IRON)
check("...and with a key held, an empty phrase and one of small words only find nothing", found("") is None and found("the") is None,
      (found(""), found("the")))

# ---------------------------------------------------------------- give, to someone here (on_give's key, then the show it falls to)
hold(IRON)
out = run("on_give", "give", "old iron lantern", "I give the farmer the old iron lantern.", farmer.id)
check("give 'the old iron lantern' with an iron key held: refused as a thing not carried", "You aren't carrying that." in out, out)
check("...the iron key kept, and never shown to the farmer", held() == ["iron_key"] and not TALKED, (held(), TALKED))
hold(BADGE)
out = run("on_give", "give", "sealed guild dispatch", "I give the farmer the sealed guild dispatch.", farmer.id)
check("give 'the sealed guild dispatch' with a guild badge held: refused, the badge kept and never shown",
      "You aren't carrying that." in out and held() == ["guild_badge"] and not TALKED, (out, held(), TALKED))

# ---------------------------------------------------------------- give with no one named: the key item's recipient is found by the key
LETTER_KEY = IRON.model_copy(update={"kind": "quest", "source": "the miller", "for_whom": farmer.name})
hold(LETTER_KEY)
out = run("on_give", "give", "old iron lantern", "I give the old iron lantern.")
check("give 'the old iron lantern', no one named, a quest iron key meant for the farmer held: no one is found to give it to",
      "There's no one here to give that to." in out, out)
check("...and nothing is delivered: the key kept", held() == ["iron_key"] and "Delivered" not in out and not TALKED, (held(), out, TALKED))
hold(LETTER_KEY)
out = run("on_give", "give", "iron key", "I give the iron key.")
check("give 'the iron key', no one named: the key named in full is delivered to the one it is meant for",
      held() == [] and "Delivered: iron key." in out and any(t == farmer.id for t, _ in TALKED), (held(), out, TALKED))

hold(BADGE, DISPATCH.model_copy(update={"kind": "quest", "source": "the captain", "for_whom": farmer.name}))
out = run("on_give", "give", "captain's dispatch", "I give the farmer the captain's dispatch.", farmer.id)
check("(f1064) give 'the captain's dispatch' to the one it is meant for: delivered, the badge kept", held() == ["guild_badge"]
      and "Delivered: sealed guild dispatch." in out, (held(), out))

# ---------------------------------------------------------------- show
hold(BADGE)
out = run("on_show", "show", "badge", "I show the badge to the farmer.", farmer.id)
check("show 'the badge': the guild badge is shown to the farmer", any(t == farmer.id and "[They show you guild badge (rank F)" in s
                                                                     for t, s in TALKED), (out, TALKED))
hold(BADGE)
out = run("on_show", "show", "sealed guild dispatch", "I show the farmer the sealed guild dispatch.", farmer.id)
check("show 'the sealed guild dispatch' with a guild badge held: 'You don't have that to show.', nothing shown",
      "You don't have that to show." in out and not TALKED, (out, TALKED))
hold(BADGE)
out = run("on_show", "show", "", "I show my badge to the clerk", farmer.id)
check("no item from the reader: 'I show my badge to the clerk' still shows the badge (the whole line is matched on one word, "
      "as today, pending doc 72's D9)", any(t == farmer.id and "[They show you guild badge (rank F)" in s for t, s in TALKED), (out, TALKED))

# ---------------------------------------------------------------- drop, through refuse_key
hold(SEAL)
out = run("on_drop", "drop", "seal", "drop the seal")
check("drop 'the seal' with a market seal held: refused as a key item, and kept",
      "Market seal is a key item. You can't drop it." in out and held() == ["market_seal"], (out, held()))
hold(IRON)
out = run("on_drop", "drop", "old iron lantern", "drop the old iron lantern")
check("drop 'the old iron lantern' with an iron key held: refused as a thing not carried, never as the key item",
      "You aren't carrying that." in out and "key item" not in out and held() == ["iron_key"], (out, held()))

# ---------------------------------------------------------------- discard
hold(BADGE)
out = run("on_discard", "discard", "sealed guild dispatch", "I throw away the sealed guild dispatch.")
check("discard 'the sealed guild dispatch' with a guild badge held: 'You don't have that.', and no question asked",
      "You don't have that." in out and not store.load_question() and held() == ["guild_badge"], (out, store.load_question()))
hold(BADGE)
run("on_discard", "discard", "the badge", "I throw away the badge.")
q = store.load_question() or {}
check("discard 'the badge': the question is asked of the guild badge", q.get("kind") == "discard"
      and (q.get("data") or {}).get("item") == "guild badge (rank F)", q)
store.clear_question()

# ---------------------------------------------------------------- rule 8: a second character's key item is never the first's
hold(IRON)
other = simlib.stood_beside(ws, "vessa")
other.character.key_items = [COMPASS.model_copy()]
theirs = other.model_dump_json()
check("a second character's key item is never found for the acting one: 'the brass compass' finds nothing",
      found("the brass compass") is None, found("the brass compass"))
out = run("on_show", "show", "brass compass", "I show the farmer the brass compass.", farmer.id)
check("...shown, it is a thing the acting character does not have, and the second's record is untouched",
      "You don't have that to show." in out and not TALKED and other.model_dump_json() == theirs, (out, TALKED))
del ws.player_of

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
