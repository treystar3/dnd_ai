"""(f1260) The world asks nothing over a question that stands. Wanted, in a room with a guard, "I drop the plate armor" was answered
"Which one: 1 or 2?", then the watch printed its own list under it, and the "2" meant for an armor served two days in jail. The watch,
the quest Orenna and a companion's errand each looked for a question with printed answers only (f1237). Held here:
 1. the game's own line: which of two like pieces, a guard in the room, arrested or only stopped: one question, "2" is the piece, and
    the watch asks as soon as that is answered, so a day of waits and their own question is no way past it;
 2. every kind of question the save keeps (data/rules/questions.yaml), and an errand asked: none of the three asks over it, nothing of
    theirs is spent, and each asks once it is gone;
 3. two characters: a question of one holds back nothing of the other's.
Run: python tools/sim/one_question_1260_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 5)
simlib.install(stub)
shown = simlib.quiet_console()
from ui import console
for quiet in ("status_block", "combat_state", "combat_panel"):
    console.put(quiet, lambda *a, **k: None)
from engine import actor, clock, combat, items, law, questions, quirks
from llm.contracts import ActionIntent as A
from scenes.combat_scene import CombatScene

bad, PLAN = [], []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


class Table:
    """A campaign in Parth's watch tower, with the guards the world keeps there (one with no post walks off as time passes), wanted."""

    def __init__(self, name, heat):
        self.g = simlib.campaign(name, cls="warrior", seed=5, minutes=600, location="parth")
        self.ws, self.store = self.g.scene, self.g.store
        self.ws.interpret = lambda text, hint="": list(PLAN) or [A(kind="look", summary="look around")]
        self.ws.can_store = lambda: True
        self.ws.enter("parth")
        self.ws.enter("watch_tower")
        simlib.notes_seen(self.ws)
        self.wanted(heat)

    me = property(lambda s: s.ws.player_of(s.ws.acting))
    asked = property(lambda s: (s.store.load_question(s.ws.acting) or {}).get("kind", ""))

    def wanted(self, heat):
        self.ws.refresh_present()
        self.me.heat.clear()
        self.me.confronted.clear()
        law.set_heat(self.me, "parth", heat, clock.day(self.ws.minutes))
        self.store.save_player(self.me, self.ws.acting)
        assert any(n.role in law.H["guard_roles"] for n in self.ws.present), "no guard is in the watch tower"

    def play(self, text, *plan):
        PLAN[:] = plan
        shown.clear()
        self.ws.play(text)


def piece(uid, source=""):
    return items.make("plate", "common", 1, material="bronze").model_copy(update={"uid": uid, "source": source})


# ---------- 1. the line that found it
for heat, how in ((75, "arrested"), (45, "stopped")):
    t = Table(f"one_question_{how}", heat)
    t.me.character.inventory = [piece("loot"), piece("own", "made to order")]
    t.store.save_player(t.me, t.ws.acting)
    what, before = items.display_name(t.me.character.inventory[0]), (t.me.character.coins, clock.day(t.ws.minutes))
    t.play(f"I drop the {what}", A(kind="drop", item=what, count=1))
    check(f"{how}: 'which one' stands alone", t.asked == "lot_which" and "under" not in t.store.load_question(t.ws.acting), t.store.load_question(t.ws.acting))
    check(f"{how}: and the watch printed nothing", not any("Pay the fine" in str(x) for x in shown), list(shown))
    t.play("2")
    check(f"{how}: '2' is the second piece", [i.uid for i in t.me.character.inventory] == ["loot"], [i.uid for i in t.me.character.inventory])
    check(f"{how}: no coin and no day went with it", (t.me.character.coins, clock.day(t.ws.minutes)) == before, (t.me.character.coins, clock.day(t.ws.minutes)))
    check(f"{how}: the watch asks as soon as that is answered", t.asked == "law", t.asked)

t = Table("one_question_wait", 75)
was = t.ws.minutes
t.play("I wait eight hours", A(kind="wait", wait_minutes=480, summary="wait"))
check("the wait asks its own question, and the watch is quiet", t.asked.startswith("wait_"), t.asked)
t.play("I'll stay up")
check("the watch comes on the answer, not hours and questions later", t.asked == "law" and t.ws.minutes - was <= 480, (t.asked, t.ws.minutes - was))

t = Table("one_question_unread", 45)
with simlib.acts(t.ws):
    t.ws.pending_clarify = {"text": "the thing", "question": "What do you mean?"}
t.ws.understood = lambda text: t.ws.ask_back("unread", text, "nothing could be made of it")
t.play("mmf the thing")
check("a line the game made nothing of brings no watch", not t.asked and any("Still not sure" in str(x) for x in shown), (t.asked, list(shown)))
t = Table("one_question_fight", 45)
wolf = t.ws.world.bestiary["wolf"]
foe = combat.fighter_from_creature(wolf, 1, "normal", "e1", "the wolf", "near")
foe.hp = 1
with simlib.acts(t.ws):
    t.ws.combat = CombatScene.begin(t.ws, wolf, [foe], "A wolf comes at you.")
stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": "e1"}
for _ in range(25):
    with simlib.acts(t.ws):
        t.ws.ask_next("coin_for", "?", show=False)
    t.play("I strike at the wolf")
    if t.ws.combat is None:
        break
check("nor does a fight's round, the last one either", t.ws.combat is None and t.asked != "law", (t.ws.combat is None, t.asked))
t.play("I look around")
check("and it comes on the next line", t.asked == "law", t.asked)

# ---------- 2. every kind that is kept, and the errand
t = Table("one_question_kinds", 45)
ws = t.ws
GUARDS = [n for n in ws.present if n.role in law.H["guard_roles"]]
ws.enter("parth")                            # the quest comes only in a town's own streets; the guards are beside them there
KINDS = sorted({*questions.Q["deed"], *questions.Q["door"]["kinds"], "clarify"})
HIRE = {"id": "bram", "name": "Bram Voss", "permanent": True, "bond": 35, "quirks": {"errand": ""}}
E = {"kind": "coin", "where": "anywhere"}


def watch():
    ws.law_check()
    return t.asked == "law"


def quest():
    ws.orenna_tick()
    return t.asked == "orenna_name"


def errand():
    ws.errands()
    return ws.__dict__.get("_errand") is not None


def ready():
    """What each of the three needs to ask now."""
    while t.store.load_question(ws.acting):
        t.store.clear_question(ws.acting)
    ws._errand = None
    ws.present = list(GUARDS)
    t.me.confronted.clear()
    t.me.orenna.update(stage="named", due=0)
    HIRE["quirks"].pop("errand_day", None)
    ws.halted = False


ws.quirk_crew = lambda: [HIRE]
ws.errand_here = lambda m, e: True
ws.companion_line = lambda *a, **k: ""
ws.companion_show = lambda *a, **k: None
quirks.errand = lambda m: E
quirks.errand_text = lambda m, key, **k: '"Give me an hour?"'
ASKERS = {"the watch": watch, "the quest Orenna": quest, "an errand (which comes with an arrival, so the next one)": errand}
spent = lambda: (dict(t.me.confronted), dict(t.me.orenna), HIRE["quirks"].get("errand_day"))
with simlib.acts(ws):
    for who, asks in ASKERS.items():
        ready()
        check(f"{who} asks when nothing stands", asks(), t.asked)
        over = []
        for kind in KINDS:
            ready()
            ws.ask_next(kind, "?", show=False)
            kept, had = t.store.load_question(ws.acting), spent()
            asks()
            if t.store.load_question(ws.acting) != kept or spent() != had or ws.__dict__.get("_errand"):
                over.append(kind)
        check(f"{who} asks nothing over any of the {len(KINDS)} kinds, and spends nothing", not over, over)
        ready()
        ws._errand, had = (HIRE, E), spent()
        asks()
        check(f"{who} asks nothing over an errand just asked", not t.asked and spent() == had, (t.asked, spent(), had))
        ready()
        check(f"{who} asks again when it is gone", asks(), t.asked)

# ---------- 3. two characters
with simlib.acts(ws):
    ready()
    ws.ask_next("lot_which", "?", show=False)
    ws._errand = (HIRE, E)
second = simlib.stood_beside(ws, "erlen")
del ws.player_of
t.store.save_player(second, "erlen")
guest = t.g.session.scene(t.g.catalog, t.store.load_player("erlen"))
mine, hers = t.store.load_question(ws.acting), lambda: (t.store.load_question("erlen") or {}).get("kind", "")
with t.store.character_rows("erlen"), actor.bind(guest.actor):
    law.set_heat(guest.player_of("erlen"), "parth", 45, clock.day(guest.minutes))
    guest.present = list(GUARDS)
    with guest.operation("test", "the watch sees the second") as op:
        guest.law_check()
    check("the watch stops the second character while the first has a question and an errand to answer", op.state == "committed" and hers() == "law", (op.state, op.failure, hers()))
    check("and the first's question is as it was", t.store.load_question(ws.acting) == mine, t.store.load_question(ws.acting))
    t.store.clear_question("erlen")
    guest.player_of("erlen").confronted.clear()
    with guest.operation("test", "the second is asked something else first") as op:
        guest.ask_next("coin_for", "?", show=False)
        guest.law_check()
    check("a question of the second's own holds the watch back from them", op.state == "committed" and hers() == "coin_for", (op.state, hers()))

print("one_question_1260_test:", "FAILED " + ", ".join(bad) if bad else "all ok", file=sys.__stdout__)
sys.exit(1 if bad else 0)
