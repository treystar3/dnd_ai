"""(f990) Only a plain yes takes something for good. A line that opened on a yes was the whole answer, whatever came after it: "Okay, but
what is it for?" threw the sealed letter away, gave a contract's goods to someone else, bound the enchantment and spent the points.
Held here at the four questions that take for good, each asked in play by its own handler and read from the save (the discard, a
contract's goods given to one who does not pay for it and too few given to one who does, the enchantment, the points of a level):
- a yes with anything beside it is asked again in the same words, twice at most, and takes nothing; then the question is let go, the
  thing kept and the line read as new; a plain yes after an asking again takes the thing, once, as the first question would have;
- a plain yes takes it at once: a courtesy beside it, "Why not?", the words of the question itself; a refusal keeps it at once, a
  phone's apostrophe or not;
- the question asked again is the one first asked, all its handler reads with it, after a close and an open too, and the count with it;
- a turn that did not stand leaves the question as it was, and so does a command typed beside it; in a fight, where no blow is struck
  by such a line; a second character's question is hers, and the first's stands as it was;
- every other kind of question is handed such a line at once, as before; and the startup check of the two new keys in questions.yaml.
Run: python tools/sim/plain_yes_990_test.py"""
import copy
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 5)
simlib.install(stub)
stub.bot = NS(combat_choice=lambda: {"kind": "attack", "target": "e0"})
shown = simlib.quiet_console()
import config
from ui import console
for quiet in ("status_block", "combat_state", "combat_panel"):
    console.put(quiet, lambda *a, **k: None)
from core.models import KeyItem
from engine import combat, inventory as inv, quests, questions, told
from llm.contracts import ActionIntent as A
from llm.gateway import LLMError
from scenes.combat_scene import CombatScene

LOGS = simlib.saves_path("plain_yes_990_logs")
LOGS.mkdir(parents=True, exist_ok=True)
config.TURN_LOG_PATH, config.CRASH_LOG_PATH = str(LOGS / "turns.jsonl"), str(LOGS / "crash.log")
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


Q = questions.Q
LEAF, PRICE = "silverleaf", 10 ** 6
WHAT_FOR = "Okay, but what is it for?"
READ, PLANS = [], {}


def reader(text, hint=""):
    """The reader, offline: the step a line of this test asks for, else a look."""
    READ.append(text)
    return [A(**PLANS.get(text, {"kind": "look", "summary": "look around"}))]


def rows():
    p = Path(config.TURN_LOG_PATH)
    return [json.loads(one) for one in p.read_text(encoding="utf-8").splitlines() if one.strip()] if p.exists() else []


def play(line, scene=None):
    """One line played as the game plays it. Returns its rows in the turn log."""
    shown.clear()
    READ.clear()
    n = len(rows())
    (scene or ws).play(line)
    return rows()[n:]


g = simlib.campaign("plain_yes_990", seed=5, minutes=60, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
simlib.notes_seen(ws)
ws.interpret = reader
me = ws.acting
binder, payer, other = [n for n in ws.present if n.role == "farmer"][:3]
binder.role = "enchanter"
for n in (payer, other):
    simlib.view(n, me).met = simlib.view(n, me).name_known = True
for n in (binder, payer, other):
    store.save_npc(n)
ws.reread_here()
FIRST = other.name.split()[0]
START = ws.player.character.attributes.model_copy()
PLANS["I throw the sealed letter away."] = {"kind": "discard", "item": "sealed letter"}
PLANS[f"I give the leaves to {other.name}."] = {"kind": "give", "target": other.id, "item": LEAF, "count": 3}
PLANS[f"I give the leaves to {payer.name}."] = {"kind": "give", "target": payer.id, "item": LEAF, "count": 2}


def held(who=""):
    """What the four questions ask about, as the save has it."""
    c = store.load_player(who or me).character
    return {"letter": any(k.id == "letter" for k in c.key_items), "bound": len(c.equipment["main_hand"].enchantments), "coins": c.coins,
            "points": c.unspent_points, "attributes": c.attributes.model_dump(), "leaves": inv.count_of(c.inventory, LEAF)}


def outfit(leaves=3, scene=None):
    """The character holds all of it again: the letter, a blade with nothing bound to it, coin, five points, and leaves a contract asks for."""
    scene = scene or ws
    p = scene.player
    c = p.character
    c.key_items[:] = [KeyItem(id="letter", name="a sealed letter", kind="quest", for_whom="the watch captain", day=1)]
    c.equipment["main_hand"].enchantments.clear()
    c.coins, c.unspent_points, c.attributes = PRICE, 5, START.model_copy()
    c.inventory[:] = [i for i in c.inventory if i.good != LEAF] + [inv.make_good(LEAF, leaves)]
    q = quests._quest("gather", "F", "Bring 3 leaves", scene.minutes, good=LEAF, count=3)
    q.update(guild=False, issuer=payer.id, issuer_name=payer.name)
    p.quests = [q]
    store.save_player(p)
    for who in (payer.id, other.id):                    # their hands are empty again: a full pack takes no gift
        n = store.load_npc(who)
        n.possessions.clear()
        store.save_npc(n)
    scene.reread_here()
    return held(scene.acting)


CASES = {               # the question: (its kind, the leaves held, the line that has it asked, what a yes changes, a yes in its own words)
    "the discard": ("discard", 3, "I throw the sealed letter away.", {"letter"}, "Yes, discard it."),
    "a contract's goods given to another": ("give_wanted", 3, f"I give the leaves to {other.name}.", {"leaves"}, f"Yes, to {FIRST}."),
    "too few given to the one who pays": ("give_wanted", 2, f"I give the leaves to {payer.name}.", {"leaves"}, "Yes, give two silverleaves."),
    "the enchantment": ("enchant", 3, "#enchant 1 1", {"coins", "bound"}, "Yes, bind it."),
    "the points of a level": ("allocate", 3, "#allocate str 3 dex 2", {"points", "attributes"}, "Confirm."),
}


def ask(name, scene=None):
    """The question asked anew in play by its own handler. Returns (what was held, the stored question)."""
    kind, leaves, line, _, _ = CASES[name]
    before = outfit(leaves, scene)
    play(line, scene)
    return before, store.load_question((scene or ws).acting)


def outcome(before, asked, who=""):
    """What one line came to: "asked again", "taken", "kept" (the question answered no), "let go", or what else changed."""
    changed = {k for k, v in held(who).items() if v != before[k]}
    stands = store.load_question(who or me)
    if changed:
        return "taken" if stands is None else f"taken, and the question stands: {sorted(changed)}"
    if stands is not None:
        return "asked again" if stands["kind"] == asked["kind"] else f"another question: {stands['kind']}"
    return "let go" if any(t in Q["dropped"] or t in Q["dropped_open"] for _, t in shown) else "kept"


def bare(asked):
    """A stored question less what an asking again moves on: the turn it was asked in, and the count."""
    return {**{k: v for k, v in (asked or {}).items() if k != "turn"}, "data": {k: v for k, v in ((asked or {}).get("data") or {}).items() if k != "again"}}


def wrong(name, lines, want):
    """The lines that did not come to `want`, each at the question asked anew."""
    out = {}
    for line in lines:
        before, asked = ask(name)
        play(line)
        got = outcome(before, asked)
        if got != want or not ws.stood:
            out[line] = got if ws.stood else f"{got}, and the turn did not stand: {ws.last_failure}"
    return out


UNCLEAR = ("I will go now.", "I will finish the contract.", "Of course it is.", "Okay, is this permanent", "Okay, I'm good.", "Okay, thanks anyway.",
           f"Yes, but not to {FIRST}.", "Yes, for 72 silver.", "Yes, for good.", f"Yes, give it to {FIRST} anyway.", "Sure, later.", "Yes?")
for name, (kind, _, _, changes, own) in CASES.items():
    before, first = ask(name)
    check(f"{name}: asked in play by its own handler, and nothing is taken yet", (first or {}).get("kind") == kind and held() == before
          and any(first["question"] == t for _, t in shown), (first, shown[-2:]))
    if (first or {}).get("kind") != kind:
        continue
    logged = play(WHAT_FOR)
    stands = store.load_question(me)
    check(f"{name}: {WHAT_FOR!r} takes nothing, and the question is asked again in the same words, once", outcome(before, first) == "asked again"
          and [t for _, t in shown].count(first["question"]) == 1 and not READ, (outcome(before, first), shown[:3], READ))
    check("...it is the question first asked, with all its handler reads", stands is not None and bare(stands) == bare(first), (first, stands))
    check("...and the turn's record has the line as its answer, no question let go", [(r["handled_by"], r.get("let_go")) for r in logged]
          == [(f"answer:{kind}", None)] and stands is not None, [(r["handled_by"], r.get("let_go")) for r in logged])
    gave = inv.count_of(store.load_npc(first["data"]["target"]).possessions, LEAF) if "target" in first["data"] else 0
    play("Yes.")
    now = held()
    moved = {k for k, v in now.items() if v != before[k]}
    done = {"discard": not now["letter"] and [t for _, t in shown].count("Discarded: a sealed letter.") == 1,
            "enchant": before["coins"] - now["coins"] == first["data"].get("quote", {}).get("fee"),
            "allocate": (now["attributes"]["strength"] - START.strength, now["attributes"]["dexterity"] - START.dexterity, now["points"]) == (3, 2, 0),
            "give_wanted": now["leaves"] == 0 and inv.count_of(store.load_npc(first["data"].get("target", other.id)).possessions, LEAF) - gave == before["leaves"]}
    check(f"{name}: 'Yes.' after that takes it, once, as the first question would have, and no question stands", bool(moved) and moved <= changes
          and done[kind] and store.load_question(me) is None, (sorted(moved), now, shown[:3]))
    before, first = ask(name)
    came = []
    for line in (WHAT_FOR, "Sure, later.", "Yes, but tell me what it does."):
        logged = play(line)
        came.append(outcome(before, first))
    check(f"{name}: three unclear answers in a row: asked again twice, then let go, the thing kept and the line read as new",
          came == ["asked again", "asked again", "let go"] and READ == ["Yes, but tell me what it does."]
          and any(r.get("let_go") == kind for r in logged), (came, READ, [(r["handled_by"], r.get("let_go")) for r in logged]))
    got = wrong(name, UNCLEAR, "asked again")
    check(f"{name}: asked again, never taken: a yes with a doubt, a condition, a sum or a word that also refuses beside it", not got, got)
    got = wrong(name, ("Yes.", "Yes, please.", "Why not?", "Sure, why not?", "yes yes", "Aye, I'm sure.", own), "taken")
    check(f"{name}: taken at once: a plain yes, a courtesy beside it, 'Why not?', and {own!r}", not got, got)
    got = wrong(name, ("No.", "Of course not.", "I don\u2019t.", "I don't.", "Of course not, I need it."), "kept")
    check(f"{name}: kept at once: a refusal, 'Of course not.', and 'I don\u2019t.' with a phone's apostrophe", not got, got)
got = wrong("the points of a level", ("Yes, confirm.", "Confirmed.", "confirm please"), "taken")
check("the question that says 'Confirm?' is answered by its own word", not got, got)
before, first = ask("the enchantment")
figures = sorted(set(re.findall(r"\d+", first["question"].split("?")[0])))
got = wrong("the enchantment", [f"Yes, for {n}." for n in figures], "asked again")
check("a figure is no word of the question's own: its fee said back is asked again", figures and not got, (first["question"], got))
said = []
for _ in range(10):
    ask("the discard")
    for line in ("Yes, but tell me what it does.",) * questions.TRIES:
        play(line)
    said += [t for _, t in shown if t in Q["dropped"] or t in Q["dropped_open"]]
check("let go after yeses with a doubt in them, no line says the last was neither a yes nor a no", len(said) == 10 and set(said) <= set(Q["dropped_open"]), said)
got = wrong("the discard", ("No problem.", "Leave it to me."), "kept")
check("(as before: 'No problem.' and 'Leave it to me.' open on a no)", not got, got)
plain = getattr(questions, "plain_yes", lambda asked, text: bool(questions.yes_no(text)))
worded = [told.say(k, n, goods="two silverleaves", whose="Bram Voss's", title="Who took the bell?", name=other.name, held=2, count=3)
          for k in ("give_wanted", "give_short") for n in range(len(told.T[k]))]
odd = [(q, line) for q in worded for line in (*UNCLEAR, WHAT_FOR, "Okay, I took the bell.", "Yes, 3 of them.") if plain({"question": q}, line)]
odd += [(q, line) for q in worded for line in ("Yes.", "Yes, please.", "Why not?", "Sure, why not?", "Yes, two silverleaves.") if not plain({"question": q}, line)]
check("in every wording of the two give questions the same lines are plain and the same are not, a contract's title that asks something never the asking",
      len(worded) >= 6 and not odd, odd)

# ---- a turn that did not stand; a close and an open; a fight
before, first = ask("the discard")


def broken(*a, **k):
    raise LLMError("the turn fell over")


ws.took = broken
play(WHAT_FOR)
del ws.took
check("a turn that did not stand leaves the question as it was first asked, its count too", ws.stood is False and held() == before
      and store.load_question(me) == first, (ws.stood, store.load_question(me), first))
came = []
for line in (WHAT_FOR, WHAT_FOR, WHAT_FOR):
    play(line)
    came.append(outcome(before, first))
check("...so it is still asked again twice, and then let go", came == ["asked again", "asked again", "let go"], came)

before, first = ask("the enchantment")
play(WHAT_FOR)
kept = store.load_question(me)
play("#inventory")
check("a command typed beside a question asked again leaves it standing as it was", kept is not None and store.load_question(me) == kept and held() == before,
      (kept, store.load_question(me)))


def reopened():
    """The game closed and opened again on the same save, its page collected anew."""
    global ws, store
    shown.clear()
    ws = g.reopen()
    store = g.store
    ws.interpret = reader


reopened()
check("a save closed on a question asked again opens on it, in the same words", kept is not None and store.load_question(me) == kept
      and [t for _, t in shown].count(first["question"]) == 1 and bare(kept) == bare(first), (kept, store.load_question(me), shown[-3:]))
play("Yes.")
check("...and a plain yes binds the enchantment offered, at the fee offered", before["coins"] - held()["coins"] == first["data"]["quote"]["fee"]
      and store.load_question(me) is None, (before["coins"], held()["coins"], first["data"]["quote"], shown[:3]))
before, first = ask("the enchantment")
came = []
for line in (WHAT_FOR, WHAT_FOR, WHAT_FOR):
    play(line)
    came.append(outcome(before, first))
    if store.load_question(me) is not None:
        reopened()
check("the count is kept through a close and an open: asked again twice in all, then let go", came == ["asked again", "asked again", "let go"], came)

foes = [combat.fighter_from_creature(g.world.bestiary["wolf"], 4, "normal", "e0", name="wolf")]
foes[0].hp = foes[0].max_hp = 5000
ws.combat = CombatScene.begin(ws, g.world.bestiary["wolf"], foes, "A wolf")
store.save_combat(ws.combat.to_json())
before, first = ask("the points of a level")
at = ws.combat.fight.round
came, rounds = [], []
for line in ("Go on, strike the wolf.",) * 3:
    play(line)
    came.append(outcome(before, first))
    rounds.append(ws.combat.fight.round - at if ws.combat else None)
check("in a fight: 'Go on, strike the wolf.' at the points' question spends none and strikes no blow; let go, it is fought as typed",
      came == ["asked again", "asked again", "let go"] and rounds[:2] == [0, 0] and rounds[2] != 0, (came, rounds, first))
store.save_combat(None)
ws.combat = None
store.clear_question(me)

# ---- a second character, in a scene of her own, while the first's question stands
before, first = ask("the points of a level")
play(WHAT_FOR)
mine = store.load_question(me)
store.arm(False)
store.save_player(simlib.copy_for_guest(ws.player_of(me), "vessa"), "vessa")
with store.character_rows("vessa") as bound:
    guest = g.session.scene(g.catalog, store.load_player())
    guest.enter("parth")
    guest.interpret = reader
    hers, asked = ask("the discard", guest)
    play(WHAT_FOR, guest)
    check("(a second character's question is asked in play)", bound and guest.acting == "vessa" and (asked or {}).get("kind") == "discard", (bound, guest.acting, asked))
    again = store.load_question("vessa")
    check("a second character's unclear yes: her question is asked again, as hers, and takes nothing", outcome(hers, asked, "vessa") == "asked again"
          and bare(again) == bare(asked) and guest.stood is True, (outcome(hers, asked, "vessa"), again, guest.stood))
    play("Yes.", guest)
    check("...and her plain yes takes hers", {k for k, v in held("vessa").items() if v != hers[k]} == {"letter"} and store.load_question("vessa") is None,
          (held("vessa"), store.load_question("vessa")))
check("...the first's question and all he holds stand as they were", mine is not None and store.load_question(me) == mine and held() == before,
      (mine, store.load_question(me)))
store.clear_question(me)

# ---- any other kind of question is as it was
FOUR = {"discard", "give_wanted", "enchant", "allocate"}
odd = {}
for kind in sorted(set(Q["deed"]) - FOUR):
    for line in (WHAT_FOR, "Yes, for good.", "Yes."):
        got = []
        store.save_question({"kind": kind, "question": "Is it so? (y/n)", "speaker": "", "turn": store.meta.turn, "data": {"n": 1}}, me)
        setattr(ws, f"on_answer_{kind}", lambda asked, text: (got.append((asked["data"], text)), True)[1])
        taken = ws.take_line(line)
        delattr(ws, f"on_answer_{kind}")
        if (got, taken, store.load_question(me)) != ([({"n": 1}, line)], True, None):
            odd[kind, line] = (got, taken, store.load_question(me))
            store.clear_question(me)
check("(as before) every other kind of question hands a yes with more beside it to its handler at once", len(set(Q["deed"]) - FOUR) >= 10 and not odd, odd)

# ---- the startup check
check("the data is clean at startup, and the four kinds are the ones in it", questions.problems() == [] and set(Q.get("plain_yes_only") or ()) == FOUR,
      (questions.problems(), Q.get("plain_yes_only")))


def problems(edit):
    d = copy.deepcopy(Q)
    edit(d)
    return questions.problems(d)


check("a courtesy not in lower case is a startup problem naming it", any("courtesies" in p and "Please" in p
      for p in problems(lambda d: d.__setitem__("courtesies", ["i", "Please"]))), problems(lambda d: d.__setitem__("courtesies", ["i", "Please"])))
check("...and so is a kind with no row under deed", any("plain_yes_only" in p and "riddle" in p
      for p in problems(lambda d: d.__setitem__("plain_yes_only", ["discard", "riddle"]))), problems(lambda d: d.__setitem__("plain_yes_only", ["discard", "riddle"])))
check("...while a file without the two keys has none", problems(lambda d: (d.pop("courtesies", None), d.pop("plain_yes_only", None))) == [])

g.close()
check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
