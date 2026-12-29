"""(f1056) What the tests of the mentor's day share (day_1056, day_more_1056, after_1058): a campaign with her in it, played by whole
inputs (a line typed and read as the step it is given, a command as the pane sends it), and what reached the page of each, in order. The
call that would write her words is made to fail, so her written lines are said and each is known by its words."""
import io
import shutil
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 1056)
simlib.install(stub)
simlib.quiet_console()
import ui.console as uc                                                                    # noqa: E402
uc.put("status_block", lambda *a, **k: None)
uc.put("combat_state", lambda *a, **k: False)
sys.stdout = io.StringIO()                                   # the terminal's own view of a fight: the checks print past it
from engine import mentor, operation, regard, routines                                     # noqa: E402
from npc import unasked                                                                    # noqa: E402

M = mentor.M
HER, POTION = M["npc"]["id"], M["hunt"]["potion"]
SQUARE, HALL, WOOD, INN = "trading_square", "guild_house", "greywood", "tilted_plough"
DAY = 24 * 60
BAD = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        BAD.append(n)


def finish():
    print(f"\n{'FAILED: ' + str(len(BAD)) if BAD else 'ALL PASS'}", file=sys.__stdout__)
    sys.exit(1 if BAD else 0)


ORDER = []                                                   # what reached the page, in order: (kind, label, words); "says" in someone's card
uc.put("narrate", lambda t, speaker="", **k: ORDER.append(("says" if speaker else "narrate", speaker, str(t))))
uc.put("npc_says", lambda label, speech, gesture="": ORDER.append(("says", label, str(speech))))
uc.put("say", lambda t, s="", *a, **k: ORDER.append(("says", s, str(t))))
uc.put("dialogue", lambda b, s, t, a: ORDER.append(("says", s, str(t))))
uc.put("note", lambda m, *a, **k: ORDER.append(("note", "", str(m))))
ASKED = []                                                   # each call: its contract, the last thing asked, and the operation it was made inside, if any
SILENT = {"NPCVoice"}                                        # the contracts no call answers: her written lines are said, each known by its words
real = simlib.below()


def chat(**k):
    title, op = k["format"].get("title"), operation.current()
    ASKED.append(NS(title=title, text=k["messages"][-1]["content"], inside=op and op.kind))
    if title in SILENT:
        raise ConnectionError("the model server cannot be reached")
    return real.chat(**k)


simlib.stand_in(chat=chat, embed=None)
routines.away = lambda *a, **k: False                        # who is here is the test's to say
TOLD = [0]


def narration(u, k):
    TOLD[0] += 1                                             # a passage of its own each time, so none is sent back as said before
    return {"text": f"The day goes on around you, passage {TOLD[0]}."}


stub.a_Narration = narration
CHOICE = [{"kind": "attack", "target": "e0"}]
stub.bot = NS(combat_choice=lambda: dict(CHOICE[0]))


def game(name, location=SQUARE, minutes=240, quiet=True, **fields):          # (minute 0 is 08:00: noon, the clerk at the desk)
    g = simlib.campaign(name, seed=1056, location=location, minutes=minutes, never_mentor=False)
    ws = g.scene
    ws.open_world()
    simlib.notes_seen(ws)
    if quiet:
        ws.maybe_encounter = lambda *a, **k: False            # the road is no part of it, but where a check says so
    ws.player.character.coins = 5000
    for k, v in fields.items():
        setattr(ws.player, k, v)
    ws.store.save_player(ws.player)
    ws.enter(location)
    return g, ws


def copied(name, to):
    """The save of a campaign that is closed, once more under another name: that name."""
    folder = simlib.saves_path(to)
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    shutil.copyfile(simlib.saves_path(name, "campaign.db"), folder / "campaign.db")
    return to


def opened(name):
    """A campaign that is there already, opened as the game opens a save, up to its first prompt."""
    g = simlib.campaign(name, fresh=False, never_mentor=False)
    ws = g.scene
    ws.maybe_encounter = lambda *a, **k: False
    ws.opening()
    return g, ws


def line(ws, text="I look around.", **step):
    """One typed line, read as this step; what reached the page of it."""
    stub.plan, o = [step or {"kind": "look"}], len(ORDER)
    try:
        ws.play(text)
    finally:
        stub.plan = None
    return ORDER[o:]


def pane(ws, command):
    o = len(ORDER)
    ws.play(command)
    return ORDER[o:]


def fought(ws, text="I strike at the nearest one.", **choice):
    """One line of a fight, read as this choice."""
    CHOICE[0] = choice or {"kind": "attack", "target": next((e.id for e in ws.combat.fight.enemies()), "e0")}
    return line(ws, text)


def put(ws, change):
    """A change to the fight under way, saved as the game saves it."""
    with ws.operation("test", ""):
        change(ws.combat.fight)
        ws.store.save_combat(ws.combat.to_json())


def at(ws, minute):
    """The clock put to this minute, with the character where they are."""
    with ws.operation("test", ""):
        ws.store.meta.minutes = minute
        ws.refresh_present()


def words(got, kind=""):
    return " ".join(w for k, _, w in got if not kind or k == kind)


def hers(ws):
    return ws.store.load_npc(HER)


def told(ws, who=""):
    return list(regard.of(hers(ws), who or ws.acting).told)


def here(ws):
    """How many of her stand where the character stands: her record among the people present, and nothing of the old flow's."""
    return sum(n.id == HER for n in ws.present) + sum(m.get("story") == "maren" for m in ws.player.party)


def stage(ws, who=""):
    return mentor.stage(ws.player_of(who or ws.acting))


def draughts(ws, who=""):
    return sum(i.quantity for i in ws.player_of(who or ws.acting).character.inventory if i.good == POTION)


def row(i, **when):
    """The row of her day with this id whose `when` says this, and its written lines as they are said."""
    return next(r for r in M["day"] if r["id"] == i and all((r.get("when") or {}).get(k) == v for k, v in when.items()))


def lines_of(r, **slots):
    texts = [t["line"] for t in r.get("tells") or () if "line" in t] + ([r["asks"]["line"]] if r.get("asks") else [])
    return " ".join(unasked.fill(t, slots) for t in texts)


def by_her(got):
    """What she says, in her card's words: under her name, or under what is seen of her until they have it."""
    return words([x for x in got if x[0] == "says" and x[1].lower() in (M["name"].lower(), M["unnamed"].lower())])


def to_board(ws):
    line(ws)
    line(ws, "I go to the guild hall.", kind="move", destination=HALL)
    return line(ws, "I pay the fee and sign the register.", kind="join_guild")


def to_wood(ws):
    to_board(ws)
    line(ws, "I take the wolf hunt.", kind="accept_quest", item="1")
    return line(ws, "I head to the Greywood.", kind="move", destination=WOOD)


def find(ws):
    return line(ws, "I search for wolves.", kind="search", seek="wolves")


def win(ws, n=30, spare=0):
    """The fight under way won by the character's own blows, the foes at one health and their own going wide; `spare` left breathing."""
    def ready(f):
        for e in f.enemies():
            e.hp, e.always_miss = 1, True
        for e in f.enemies()[:spare]:
            e.hp, e.unconscious_round = 1, f.round
    put(ws, ready)
    o = len(ORDER)
    for _ in range(n):
        if ws.combat is None:
            break
        fought(ws)
    return ORDER[o:]


def until_held(ws, times):
    """Rounds with one health left, the foes past killing, until the floor has held in so many; what the last of them showed."""
    def frail(f):
        for me in f.player_fighters():
            me.hp = 1
        for e in f.enemies():
            e.hp = e.max_hp = 999
    got = []
    for _ in range(40):
        put(ws, frail)
        got = fought(ws)
        if len({x.round for x in ws.combat.fight.facts if x.kind == "held"}) >= times:
            return got
    return got


def skin(ws):
    return line(ws, "I skin the wolves.", kind="harvest")


def end_troll(ws, give=False):
    """The troll's fight from its first round to its end: her hurt, the draught or none, the word."""
    got = [fought(ws, "I set my guard.", kind="defend")]
    if give:
        got.append(fought(ws, "I give Maren the healing draught.", kind="item", item="healing draught", buff_for=HER))
    got.append(fought(ws, "I set my guard.", kind="defend"))
    if ws.combat is not None:
        put(ws, lambda f: setattr(f, "mentor_clear", [p.id for p in f.player_fighters()]))     # what they say to her that means they are clear (f1057, the reply's own field)
    for _ in range(5):
        if ws.combat is None:
            break
        got.append(fought(ws, "I set my guard.", kind="defend"))
    return got


def paid(ws):
    return line(ws, "The wolves are dead. Here is the contract.", kind="talk", target=ws.clerk_here().id)


def to_hall(ws):
    return line(ws, "I go to the guild hall.", kind="move", destination=HALL)


def visit(ws, minute):
    """Out, and back into the guild house at this minute."""
    line(ws, "I go out to the square.", kind="move", destination=SQUARE)
    at(ws, minute)
    return to_hall(ws)
