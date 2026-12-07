"""(f797) Money the prose claims and the engine never moved (docs/design/37_prose_the_engine_backs.md, A; the owner on 2026-11-22, "I
approve the recommended answers"). Found in a blind play (docs/play/2026-11-22_blind_first_hour.md): a performance's ruling said
"a few coins clink into your hat", the narrator told it, and the purse never moved; 2 silver given to a clerk left the purse while
she said "I don't take charity".
Held here: a narrator's passage that tells coin coming to the player, or leaving them, in an input in which no coin moved at all, is
sent back once, and the next answer stands; an input in which coin moved either way is not read (a purchase with change, a sale: the
engine's to tell); a person's speech and coin moving between others are not read, nor a metal that is no coin; a ruling's own words
lose the clause that claims coin before the narrator is told them; a gift is taken or refused before any coin moves, by the person's
trust (a stranger's as a first meeting would set it) and what their traits make of coin, and what was decided is kept in the turn's
record; a bribe taken is kept there too.
The case that found it: the hat's coins. Second cases of the kind: "hands you three silver", "you pocket the coin", a purse that
grows heavier, "you hand over two silver", a purse grown lighter; a refused gift to a proud innkeeper and one to someone who distrusts
the player; and the clerk's gift taken.
Run: python tools/sim/purse_claims_797_test.py"""
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc
uc.put("ledger", lambda *a, **k: None)
from engine import purse

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


# ---- what a passage claims
for text, want in (("You play a lively tune and a few coins clink into your hat.", "gain"),
                   ("The merchant hands you three silver and nods.", "gain"),
                   ("You pocket the coin before anyone sees.", "gain"),
                   ("Your purse feels heavier as you walk away.", "gain"),
                   ("You hand over two silver and take the key.", "spend"),
                   ("Your purse is lighter by a silver.", "spend"),
                   ("The barman sweeps the coins into his till.", ""),
                   ("Coins glint on the gaming table between the two men.", ""),
                   ("You look at your purse and think better of it.", ""),
                   ("A beggar holds out his cup; others drop copper into it.", ""),
                   ("Silver moonlight falls in your hair.", ""),
                   ("You pick up the copper pot from the hearth.", ""),
                   ("You press the silver locket into her hand.", ""),
                   ("The guard eyes the silver in your hand.", ""),
                   ("She pushes the coins back into your hand and shakes her head.", ""),
                   ("You pay attention to the gold glint in the water.", ""),
                   ("He presses two silver into your palm.", "gain"),
                   ("Three silver clatter into your hat.", "gain"),
                   ("A coin lands in your hat.", "gain"),
                   ("The coins in your purse jingle as you walk.", ""),
                   ("You weigh the coins in your hand.", ""),
                   ("She closes your fingers around the coins in your hand.", ""),
                   ("She pushes them into your hand again, the coins still warm.", ""),
                   ("The beggar presses you for coin, but you shake your head.", ""),
                   ("You count out three copper for the boatman.", "spend")):
    check(f"claimed {want or 'nothing'}: {text[:44]!r}", purse.claimed(text) == want, purse.claimed(text))

# ---- against the purse, through the gateway, as the narrator's answer
from llm import gateway                                         # noqa: E402
from llm.contracts import Narration                             # noqa: E402
import json                                                     # noqa: E402
SEEN, ANSWERS = [], []


def answer(**k):
    SEEN.append(k)
    text = ANSWERS.pop(0) if ANSWERS else "You stand in the hall."
    return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=json.dumps({"text": text})))


held = simlib.stand_in(chat=answer)
MOVED = {"by": 0}
purse.use(lambda: MOVED["by"])


def told(answers, moved, task="narrate"):
    SEEN.clear()
    ANSWERS[:] = list(answers)
    MOVED["by"] = (max(moved, 0), max(-moved, 0))                  # (f806) what came and what left
    return gateway.generate(task, "You narrate.", "GAME EVENT: the player plays a song.", Narration, retries=2).text


HAT, PLAIN = "You play and a few coins clink into your hat.", "You play, and the hall goes quiet to listen."
got = told([HAT, PLAIN], 0)
check("the case: coins into the hat while the purse did not move are sent back, and the passage told again", got == PLAIN and len(SEEN) == 2, (got, len(SEEN)))
check("...with the reason the purse gives", purse.P["reasons"]["gain"] in SEEN[1]["messages"][-1]["content"], SEEN[1]["messages"][-1]["content"][-200:])
got = told([HAT], 5)
check("...and told as it is when coin did come to the player this line", got == HAT and len(SEEN) == 1, (got, len(SEEN)))
CHANGE = "You hand over a silver and he presses three copper back into your palm."
got = told([CHANGE], -2)
check("an input in which coin moved either way is not read: a purchase with change goes through", got == CHANGE and len(SEEN) == 1, (got, len(SEEN)))
got = told([SPEND := "You hand over two silver and take the key."], 300)
check("...nor a sale, coin in, told with coin out", got == SPEND and len(SEEN) == 1, (got, len(SEEN)))
got = told([HAT, HAT], 0)
check("sent back once: a second answer that claims it again stands (logged, never a fixed line)", got == HAT and len(SEEN) == 2, (got, len(SEEN)))
SPEND = "You hand over two silver and take the key."
got = told([SPEND, "You take the key."], 0)
check("coin told leaving the player while the purse did not move is sent back too", got == "You take the key." and len(SEEN) == 2, (got, len(SEEN)))
got = told([SPEND], -200)
check("...and told as it is when the player did pay", got == SPEND and len(SEEN) == 1, (got, len(SEEN)))
purse.use(lambda: None)
got = told([HAT], 0)
check("outside a line (no purse to read), nothing is sent back", got == HAT and len(SEEN) == 1, (got, len(SEEN)))
purse.use(lambda: MOVED["by"])
check("a person's speech is not read here: only the narrator's tasks", purse.found("npc_conversation", HAT) == "")
held()
purse.use(None)

# ---- a ruling's own words: every sentence that claims coin goes before the narrator is told them
for words, want in (("You play a reel. A few coins clink into your hat. The crowd cheers.", "You play a reel. The crowd cheers."),
                    ("The crowd cheers, the guard waves you through, and a coin lands in your hat.", "The crowd cheers, the guard waves you through."),
                    ("Heads turn as you play; a few coins clink into your hat.", "Heads turn as you play."),
                    ("Mr. Hale hands you three silver. He nods.", "He nods."),
                    ("You win the bet; the crowd roars, and coins fall into your hand.", "You win the bet; the crowd roars."),
                    ("He hands you two silver; you thank him.", "You thank him."),
                    ("You bow, and three silver clatter into your hat, and the boy grins.", "You bow, the boy grins."),
                    ("The crowd cheers.", "The crowd cheers.")):
    check(f"a ruling's words lose the clause that claims coin: {words[:40]!r}", purse.without(words) == want, purse.without(words))

from engine import act, checks, pulse                            # noqa: E402
g = simlib.campaign("purse_claims_797", seed=3, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
told_events = []
ws.narrate = lambda event, text="": told_events.append(event)
stub.act_ruling = {"sense": "cost", "why": "A tune for the square.", "uses": [], "requires": [], "stakes": {"check": "charisma", "hard": "fair"},
                   "changes": [], "fail": "noticed", "works": "Heads turn as you play; a few coins clink into your hat."}
real_roll = checks.roll
checks.roll = lambda odds, rng=None, c=None: ("success", 1)
try:
    with ws.operation("action:other", "I play a song for the square."):
        ws.on_other(types.SimpleNamespace(kind="other", summary="I play a song for the square"), "I play a song for the square.")
finally:
    checks.roll = real_roll
event = told_events[-1] if told_events else ""
check("the narrator gets the performance, with neither invented coins nor invented listeners (c201)",
      "play a song WORKS" in event and "clink" not in event and "Heads turn" not in event,
      event[:300])

# ---- a gift is decided before any coin moves
from llm.contracts import ActionIntent as A                      # noqa: E402
from engine import ledger, regard                                # noqa: E402
ws.enter("tilted_plough")
keeper = next(n for n in ws.present if n.role == "innkeeper")
c = ws.player.character


ASKED = []
for title in ("NPCReply", "NPCSpeech"):
    real = getattr(stub, f"a_{title}", None)
    if real is not None:
        setattr(stub, f"a_{title}", lambda u, k, _real=real: (ASKED.append(str(u)), _real(u, k))[1])


def give(npc, traits=None, trust=None):
    ASKED.clear()
    c.coins = 10 ** 4
    ledger.begin()
    if traits is not None:
        npc.traits = list(traits)
    if trust is not None:
        regard.meet(npc, ws.acting, ws.minutes).trust = trust
    ws.pending_check = ""
    ws.pay_with_coins(A(kind="give", target=npc.id, item="2 silver"), "I give her two silver, as a gift.", npc)
    return 10 ** 4 - c.coins


spent = give(keeper, traits=["fanatical"], trust=45)
check("a gift to one whose character spurns coin is refused before any coin moves: the purse is as it was", spent == 0, spent)
check("...and the person is told, before they answer, that they refuse it", any("do NOT take it" in u for u in ASKED), ASKED[-1:])
spent = give(keeper, traits=[], trust=10)
check("...as is one to someone who distrusts the player", spent == 0, spent)
check("...never kept as a step the game refused (the game acted: the person said no)", not any(r["kind"] == "refused" for r in ledger.this_turn()),
      ledger.this_turn())
check("...and the decision reaches the person, who is told they refuse it", any("do NOT take it" in u for u in ASKED), ASKED[-1:])
spent = give(keeper, traits=["proud"], trust=80)
check("a proud one who trusts the player well takes it: character weighs, it does not decide alone", spent == 200, spent)
spent = give(keeper, traits=[], trust=60)
check("a gift taken moves the coin", spent == 200, spent)
rows = [r for r in ledger.this_turn() if r.get("amount") == 200]
check("...and is in the turn's record, told as settled", rows and "settled" in rows[0].get("say", ""), ledger.this_turn())

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
