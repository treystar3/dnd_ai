"""(f844, doc 42 step 1h row H8) The reader's numbers: each bound once in data, never bent in silence; a length the line never gave is
the engine's own; a long wait asks. Found in six blind plays (docs/play/2026-11-24_blind_six/h8_counts.md): a villager's line named a
wage and no length, the model answered 6000000000000000 minutes, and the job ran eight hours; "wait for nightfall" in the morning became
an eleven hour sleep; "until the watchman's lantern swings away" at night became a sixteen hour sleep.
Held here:
- the sweep: every whole number a contract in llm/contracts.py lets the model write is in this test's table, as bounded in data (the
  file and key, and one past each end tried through the code that reads it), a place in a list the request offered, the engine's own,
  or left as it is with what a player would need to be told; a field added later with no row fails;
- the approved lines, two wordings a question, word for word from data (questions.yaml wait_lines), {hours} to the nearest hour;
- what backs a length (engine/clock.py backs): a quantity and a unit, outside a rate ("twenty coppers an hour" is none); a clock hour
  ("until 8pm" too); a part of the day in a time phrase ("until dusk", "all night"), never in a greeting, a name or a compound ("good
  morning", "the night watch", "the evening bell"); a span named with no length ("all day", "till dark") is asked, as an until is; a
  vague short span ("a while") is no length;
- waits through the real turn: a stated length under six hours runs as typed; six hours asks "Sleep or wait?", and the plain answers
  ("I sleep", "I'll sleep", "I'll wait", "I'll stay up", "sleep, please") answer it, each doing what it says with the clock and the rest
  checked; a real deed of the player's own lets it go in a line fit for an open question, and is done; an until-event asks "How many
  hours?" and a line that gives a length ("I wait three hours", "three hours, I guess", "until dawn", "1.5", "a couple", "sixteen")
  answers it with no line before; a made up number or a vague span takes the default; over the longest is refused with no time passing;
  a line that says sleep is not asked; "sleep until morning" read as dawn runs as the reader read it (a note kept of the engine's
  reading); a day part the line does not state is not used;
- a bare sleep read as a wait step: by day asked how long, at night until morning; read as an act of its own (f656), as before;
- a room taken by day with a bare sleep: paid for, asked how long, the answer slept in the room;
- work: an offer whose line states no length is the job's default whatever the model said (0, 60, 6000000000000000), a greeting or a
  rate backs none; a stated length stands; past the job's longest or under its shortest it is held to them (named: still bent);
- doc 45 rule 8: two characters, the second asked "How many hours?": the question is theirs, answered by them, the first's record
  untouched; the second character's question survives an unrelated line from the first.
Run: python tools/sim/reader_numbers_844_test.py"""
import inspect
import sys
import typing
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 5)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc
uc.put("status_block", lambda *a, **k: None)
from pydantic import BaseModel
from engine import clock, inventory as inv, needs, pools, questions, told
from llm import contracts
from llm.contracts import ActionIntent as A, WorkOffer
from scenes import work_actions

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


# ---- the sweep: every whole number the model may write, and what bounds it
def has_int(a) -> bool:
    return a is int or any(has_int(x) for x in typing.get_args(a))


found = set()
for name, cls in vars(contracts).items():
    if inspect.isclass(cls) and issubclass(cls, BaseModel) and cls.__module__ == contracts.__name__:
        for f, info in cls.model_fields.items():
            if has_int(info.annotation) and not any(f in getattr(b, "model_fields", {}) for b in cls.__mro__[1:] if b is not BaseModel):
                found.add(f"{name}.{f}")

BOUNDED = {                      # bounded once in data: (file, key path); one past each end is tried below, through the code that reads it
    "ActionIntent.wait_minutes": ("data/rules/time_words.yaml", ("wait", "longest_minutes")),
    "WorkOffer.minutes": ("data/rules/work.yaml", ("max_minutes",)),
    "ActionIntent.count": ("data/rules/inventory.yaml", ("most_at_once",)),
    "FeatSize.size": ("data/rules/body.yaml", ("most",)),
    "LeftCoin.count": ("data/rules/act.yaml", ("leaves", "coin_most")),      # (f1016) and no more than the purse holds: leaves_more_1016_test
    "StatValues.strength": ("data/rules/progression.yaml", ("starting_cap",)),
}
for s in ("dexterity", "constitution", "intelligence", "wisdom", "charisma"):
    BOUNDED[f"StatValues.{s}"] = BOUNDED["StatValues.strength"]
PLACES = {"SlotText.slot", "ResidentProposal.slot", "PlayerTurn.picks", "ActChange.needs", "RulingChange.part", "RulingChange.who",
          "RulingChange.about", "RulingChange.needs", "CanonCheck.which"}                    # a place in a list the request offered
ENGINE = {"ActiveProposal.cast_turns", "ActiveProposal.hits", "ActiveProposal.rank",           # engine-planned, built from the slots
          "ActChange.n", "RulingChange.n"}                                                   # numbered by the engine (f625)
LEFT = {                         # left as they are: bent in data's bounds, and what a player would need to be told
    "WorkOffer.pay": "held to the wage band (work.yaml wage_spread); the player is shown neither pay nor length before agreeing",
    "QuestOffer.count": "cut to guild.yaml request_count_most after the speaker was told the uncut count; no line tells the player",
    "NPCAnswer.trust_change": "clipped to trust.yaml talk.model_limit; never shown as a number",
    "NPCReply.trust_change": "clipped to trust.yaml talk.model_limit; never shown as a number",
    "NPCDecision.trust_change": "clipped to trust.yaml talk.model_limit; never shown as a number",
    "WorldEffect.value": "clipped to pulse.yaml effects; never shown as a number",
    "WorldEffect.days": "clipped to pulse.yaml effects max_days (its 3 by default a code literal: not the reader's); never shown",
}
known = set(BOUNDED) | PLACES | ENGINE | set(LEFT)
check("every whole number a contract lets the model write has its row here (a field added with no bound fails)", found <= known,
      sorted(found - known))
check("...and every row here is a field the contracts still have", known <= found, sorted(known - found))
from core import yamlio
from pathlib import Path
for field, (rel, path) in sorted(BOUNDED.items()):
    v = yamlio.safe_load(Path(rel).read_text(encoding="utf-8"))
    for k in path:
        v = (v or {}).get(k)
    check(f"{field}: its bound is in data ({rel} {'.'.join(path)})", isinstance(v, int) and v > 0, v)

from engine import body, stats
most = int(body.B["most"])
for size in (0, most + 1):
    try:
        contracts.FeatSize.model_validate({"size": size}, context={"most": most})
        cut = True
    except Exception:
        cut = False
    check(f"FeatSize.size {size}, one past an end: refused by the contract, never cut", not cut)
fair = {k: stats.BASE for k in stats.STAT_NAMES}
fair["strength"] = stats.CAP + 1
check("StatValues one past the cap: refused with a line (stats.check_allocation)", bool(stats.check_allocation(fair)))
fair["strength"] = stats.BASE - 1
check("...and one under the base", bool(stats.check_allocation(fair)))

# ---- the approved lines, word for word, from data
L = questions.Q["wait_lines"]
check("the approved lines, two a question, are questions.yaml's word for word",
      (L["asks"], L["how_long"], L["too_long"]) == (["That's {hours} hours. Sleep or wait?", "{hours} hours. Sleep, or stay up?"],
                                                   ["How many hours?", "How long?"],
                                                   ["Too long. {max} hours at most.", "The most you can wait is {max} hours."]), L)
check("...drawn by the turn: both wordings come", {questions.wait_line("how_long", n) for n in range(4)} == {"How many hours?", "How long?"})
check("...and a let-go line for an open question never speaks of a yes or a no",
      all("yes" not in l.lower() for l in questions.Q["dropped_open"]) and set(questions.Q["dropped_open"]) <= set(questions.Q["dropped"]))

# ---- what backs a length
for text, want in (("I wait two hours.", "length"), ("work for an hour", "length"), ("let me up the tower for ten minutes", "length"),
                   ("We sit under the pines for 2 hours", "length"), ("half an hour", "length"), ("a couple of hours", "length"),
                   ("We wait two and a half hours", "length"), ("I wait for nightfall", "length"), ("until dusk", "length"),
                   ("we rest until eight", "length"), ("I wait until 8pm", "length"), ("I sleep until morning", "length"),
                   ("I wait all night", "length"), ("I sleep through the night", "length"), ("I sleep overnight", "length"),
                   ("Help me till sundown and I'll pay you ten silver", "length"),
                   ("until the watchman's lantern swings away", "until"), ("I stay out of sight till the clerk leaves", "until"),
                   ("I wait the whole day", "until"), ("I sleep all day", "until"), ("I sleep the day away", "until"),
                   ("I wait till dark", "until"), ("I wait until it gets dark", "until"), ("I wait until the sun sets", "until"),
                   ("I wait until tomorrow", "until"), ("I wait until the evening bell", "until"),
                   ("I wait until he comes back from the night watch", "until"),
                   ("We wait in the evening shade until the smith returns", "until"),
                   ("I wait a while", ""), ("I wait a moment", ""), ("I wait a bit", ""), ("I wait for the stares to fade", ""),
                   ("Good morning to you. I wait for him here.", ""), ("I wait for him in the morning light", ""),
                   ("I wait while it is still morning", ""), ("Good evening! Help me with the barrels, I'll pay fair.", ""),
                   ("We've been at it since dawn, care to lend a hand? Twenty copper.", ""),
                   ("It'd be about twenty copper an hour for your time", ""), ("It'd be about twenty coppers an hour for your time", ""),
                   ("Ten copper each hour", ""), ("20 copper/hour", ""), ("two silver a day", ""), ("Thirty copper for the hour", ""),
                   ("five silver per day, and you start now", ""), ("I pay a copper a minute", ""),
                   ("I'll give you a silver for the morning's work", ""), ("Work the night shift for me", ""), ("I sleep", ""),
                   ("good night to you", ""), ("Morning to all of you, I wait here.", ""),
                   ("I wait for the night to pass", "length"), ("I wait for night to fall", "length")):
    check(f"{text!r} backs {want or 'no length'}", clock.backs(text) == want, clock.backs(text))
for text, want in (("3", 180), ("three", 180), ("about two hours", 120), ("an hour", 60), ("half an hour", 30), ("for 4 hours.", 240),
                   ("two and a half", 150), ("1.5", 90), ("a couple", 120), ("sixteen", 960), ("thirteen", 780), ("8h", 480),
                   ("three hours, I guess", 180), ("about two hours please", 120), ("I wait three hours", None), ("sleep", None),
                   ("a few", None), ("I walk for three hours to the guild house", None), ("I pray for an hour", None),
                   ("as long as it takes", None), ("I walk to the square", None)):
    check(f"the answer {text!r} is {want} minutes", clock.said_hours(text) == want, clock.said_hours(text))
check("the answer 'until dawn' is the time until dawn", clock.said_hours("until dawn", 600) == clock.minutes_until(600, "dawn"))
for text, want in (("until 8pm", (20, False)), ("till 8 pm", (20, False)), ("until 8:30pm", (20.5, False)), ("until 8:00", (8, True))):
    check(f"{text!r} is the clock hour {want}", clock.hour_named(text) == want, clock.hour_named(text))
for text, want in (("I sleep", "sleep"), ("I'll sleep", "sleep"), ("sleep, please", "sleep"), ("Sleep.", "sleep"), ("I wait", "wait"),
                   ("I'll wait", "wait"), ("I'll stay up", "wait"), ("stay up", "wait"), ("I keep watch", "wait"), ("both", ""),
                   ("I walk to the guild house", "")):
    check(f"{text!r} answers 'Sleep or wait?' with {want or 'nothing'}", questions.wait_answer(text) == want, questions.wait_answer(text))

# ---- waits through the real turn
g = simlib.campaign("reader_numbers_844", seed=5, location="trading_square")
ws = g.scene
store = ws.store


def me():
    return ws.player.character


def set_me(**k) -> None:
    for f, v in k.items():
        setattr(ws.player.character, f, v)
    store.save_player(ws.player)


def at(h: int) -> None:
    store.meta.minutes += (h * 60 - clock.absolute(store.meta.minutes) % 1440) % 1440


def play(text: str, plan: list) -> int:
    """The line through the game's one input path; the minutes it took."""
    stub.plan = [dict(p) for p in plan]
    t0 = ws.minutes
    shown_at = len(SHOWN)
    ws.play(text)
    play.shown = " | ".join(t for _, t in SHOWN[shown_at:])
    return ws.minutes - t0


def asked() -> dict:
    return store.load_question(ws.acting) or {}


DROPPED = set(questions.Q["dropped"])
ASKS = [l.split("{hours}")[1] for l in L["asks"]]
longest = clock.wait_rule("longest_minutes")
six = int(needs.N["sleep_after_minutes"])
check("the six hours have one home (needs.yaml sleep_after_minutes)", six == 360 and "asks_from_minutes" not in clock.time_words()["wait"])
at(9)
check("a stated length under six hours runs as typed", play("I wait two hours.", [{"kind": "wait", "wait_minutes": 120}]) == 120
      and not asked(), (play.shown, asked()))

for answer, how in (("I sleep", "sleep"), ("I'll sleep", "sleep"), ("sleep, please", "sleep"), ("I'll wait", "wait"),
                    ("I'll stay up", "wait"), ("I wait", "wait")):
    set_me(last_rest="elsewhere")
    top = pools.maximum(me(), "health")
    set_me(health=top // 2)
    at(9)
    took = play("I wait six hours.", [{"kind": "wait", "wait_minutes": six}])
    q = asked()
    check(f"six hours by a line that does not say sleep asks, nothing passing ({answer!r} to come)", took == 0
          and q.get("kind") == "wait_long" and (q.get("data") or {}).get("actor") == ws.acting and any(a in play.shown for a in ASKS),
          (took, q, play.shown))
    took = play(answer, [{"kind": "wait", "wait_minutes": 0}] if answer.lower().startswith("i") else [{"kind": "look"}])
    slept = me().last_rest == ws.player.location
    check(f"...{answer!r} answers it: {how}s the six hours, no let-go line before", took == six and not asked()
          and slept == (how == "sleep") and not any(d in play.shown for d in DROPPED)
          and pools.current(me(), "health") > top // 2, (took, me().last_rest, play.shown))
check("...a wait awake tells no rest without a bed", "only a rest" not in play.shown and "a rest, not a night" not in play.shown, play.shown)

set_me(last_rest="elsewhere")
at(9)
play("I wait six hours.", [{"kind": "wait", "wait_minutes": six}])
took = play("I walk to the guild house.", [{"kind": "move", "destination": "guild_house"}])
check("a real deed of the player's own lets it go: nothing waited, the deed done, said in a line fit for an open question",
      ws.player.location == "guild_house" and took < six and not asked() and me().last_rest == "elsewhere"
      and any(d in play.shown for d in questions.Q["dropped_open"]), (ws.player.location, took, play.shown))
ws.player.location = "trading_square"
store.save_player(ws.player)

at(21)
took = play("I wait until the watchman's lantern swings away.", [{"kind": "wait", "wait_until": "night"}])
check("an until-event is a length the game could not read: asked how long, and nothing passes", took == 0
      and asked().get("kind") == "wait_hours" and any(l in play.shown for l in L["how_long"]), (took, asked(), play.shown))
took = play("2", [{"kind": "look"}])
check("...answered '2', the two hours pass", took == 120 and not asked(), (took, asked(), play.shown))
for answer, want in (("I wait three hours.", 180), ("three hours, I guess", 180), ("1.5", 90), ("a couple", 120)):
    at(21)
    play("I wait until the lantern swings away.", [{"kind": "wait", "wait_until": "night"}])
    took = play(answer, [{"kind": "wait", "wait_minutes": want}] if answer.startswith("I") else [{"kind": "look"}])
    check(f"...{answer!r} answers it: {want} minutes, no let-go line before", took == want and not asked()
          and not any(d in play.shown for d in DROPPED), (took, play.shown))
at(21)
before = ws.minutes
play("I wait until the lantern swings away.", [{"kind": "wait"}])
took = play("until dawn", [{"kind": "look"}])
check("...'until dawn' answers it, and meets the six hour question", took == 0 and asked().get("kind") == "wait_long"
      and (asked().get("data") or {}).get("minutes") == clock.minutes_until(before, "dawn"), (took, asked()))
play("wait", [{"kind": "look"}])
at(9)
play("I wait until the lantern swings away.", [{"kind": "wait"}])
took = play("sixteen", [{"kind": "look"}])
check("...'sixteen' answers it, and meets the six hour question", took == 0 and (asked().get("data") or {}).get("minutes") == 960, asked())
play("wait", [{"kind": "look"}])
at(9)
play("I wait until the lantern swings away.", [{"kind": "wait"}])
took = play("twenty", [{"kind": "look"}])
check("...an answer over the longest is refused, no time passing", took == 0 and any(l.format(max=16) in play.shown for l in L["too_long"]),
      (took, play.shown))
at(9)
play("I wait until the lantern swings away.", [{"kind": "wait"}])
took = play("I walk to the guild house.", [{"kind": "move", "destination": "guild_house"}])
check("...a real deed lets it go, in a line fit for an open question, and is done", ws.player.location == "guild_house" and not asked()
      and any(d in play.shown for d in questions.Q["dropped_open"]), (ws.player.location, play.shown))
ws.player.location = "trading_square"
store.save_player(ws.player)
for deed, plan, did in (("I walk for three hours to the guild house", {"kind": "move", "destination": "guild_house"},
                         lambda took: ws.player.location == "guild_house" and took < 180),
                        ("I search the square for an hour", {"kind": "search"}, lambda took: took < 60),
                        ("I pray for an hour", {"kind": "pray"}, lambda took: took < 60)):
    at(21)
    play("I wait until the lantern swings away.", [{"kind": "wait", "wait_until": "night"}])
    took = play(deed, [plan])
    check(f"...{deed!r}, a deed that names a length, is no answer: the question let go and the deed done, no wait", did(took)
          and not asked() and any(d in play.shown for d in questions.Q["dropped_open"]), (took, ws.player.location, play.shown))
    ws.player.location = "trading_square"
    store.save_player(ws.player)

at(9)
for text, plan in (("I wait for the stares to fade.", {"wait_minutes": 240}), ("I wait a while.", {"wait_minutes": 240}),
                   ("I wait.", {"wait_minutes": 600}), ("I wait.", {}), ("Good morning to you. I wait for him here.", {"wait_minutes": 480}),
                   ("I wait for my friend.", {"wait_until": "evening"})):
    took = play(text, [{"kind": "wait", **plan}])
    check(f"{text!r} read as {plan or 'no length'}: the line states none, so the default", took == clock.wait_rule("default_minutes")
          and not asked(), (took, asked(), play.shown))
for text in ("I wait the whole day.", "I wait until it gets dark.", "I wait till dark."):
    at(9)
    took = play(text, [{"kind": "wait", "wait_minutes": 600}])
    check(f"{text!r}: a span with no length the engine can read is asked, not run", took == 0 and asked().get("kind") == "wait_hours",
          (took, asked()))
    store.clear_question()

at(9)
took = play("I wait twenty hours.", [{"kind": "wait", "wait_minutes": 1200}])
check("a stated length over the longest is refused with an approved line, and no time passes", took == 0 and not asked()
      and any(l.format(max=longest // 60) in play.shown for l in L["too_long"]), (took, play.shown))
at(9)
took = play("I wait 6 hours and 50 minutes.", [{"kind": "wait", "wait_minutes": 410}])
check("{hours} is the span to the nearest hour: 6 hours 50 is 7", took == 0 and any(l.format(hours=7) in play.shown for l in L["asks"]),
      play.shown)
store.clear_question()

at(21)
before = ws.minutes
took = play("I take a room and sleep until morning.", [{"kind": "wait", "wait_until": "dawn"}])
check("a line that says sleep is not asked; 'sleep until morning' read as dawn runs as the reader read it",
      took == clock.minutes_until(before, "dawn") and not asked(), (took, clock.minutes_until(before, "dawn"), play.shown))
check("...and the engine's other reading of the words is noted with the line's repairs, never put in its place",
      any(r.get("rule") == "length_read_otherwise" for r in ws.repairs or []), ws.repairs)

at(9)
before = ws.minutes
took = play("I wait until dusk.", [{"kind": "wait", "wait_until": "evening"}])
check("'until dusk' stated is used: eight hours, so asked", took == 0 and asked().get("kind") == "wait_long"
      and (asked().get("data") or {}).get("minutes") == clock.minutes_until(before, "evening"), asked())
play("wait", [{"kind": "look"}])
at(9)
took = play("I wait for nightfall.", [{"kind": "wait", "wait_until": "night"}])
check("'wait for nightfall' in the morning asks sleep or wait", took == 0 and asked().get("kind") == "wait_long", asked())
play("wait", [{"kind": "look"}])
at(9)
took = play("I wait until 8pm.", [{"kind": "wait", "wait_minutes": 600}])
check("'until 8pm' at nine is eleven hours, asked", took == 0 and (asked().get("data") or {}).get("minutes") == 660, asked())
play("wait", [{"kind": "look"}])

# ---- a bare sleep: read as a wait step, and read as an act of its own (f656)
at(12)
took = play("I go to sleep.", [{"kind": "wait", "wait_minutes": 480}])
check("a bare sleep by day, read as a wait step, is asked how long (not the reader's eight hours)", took == 0
      and asked().get("kind") == "wait_hours", (took, asked()))
took = play("I sleep", [{"kind": "wait"}])
check("...'I sleep' gives no length: the question stays as it is, asked once, with no let-go line before it",
      took == 0 and asked().get("kind") == "wait_hours" and not any(d in play.shown for d in DROPPED)
      and sum(play.shown.count(l) for l in L["how_long"]) == 1, (took, asked(), play.shown))
took = play("I go upstairs to sleep.", [{"kind": "move", "destination": "upstairs"}])
check("...nor 'I go upstairs to sleep.': asked once, no let-go line", took == 0 and asked().get("kind") == "wait_hours"
      and not any(d in play.shown for d in DROPPED), (took, play.shown))
took = play("eight hours", [{"kind": "look"}])
check("...answered, the eight hours are slept", took == 480 and not asked(), took)
at(21)
before = ws.minutes
took = play("I go to sleep.", [{"kind": "wait", "wait_minutes": 30}])
check("...at night, until morning, not asked", took == clock.minutes_until(before, "morning") and not asked(), (took, asked()))
at(12)
took = play("I go to sleep.", [{"kind": "other", "summary": "go to sleep"}])
check("read as an act of its own (f656's path, as at HEAD), a bare sleep by day is its hour's rest (and the act's own few minutes)",
      took - clock.wait_rule("rest_minutes") in (0, clock.OTHER_MINUTES) and not asked(), (took, asked()))

# ---- a room taken by day, and a bare sleep
g.close()
g = simlib.campaign("reader_numbers_844_room", cls="warrior", seed=3, location="tilted_plough")
ws, store = g.scene, g.store
ws.enter("tilted_plough")
seller = next((n for n in ws.present if any(w.kind == "room" for w in ws.wares_of(n))), None)
at(13)
set_me(coins=500, health=1)
stub.a_AuditVerdict = lambda u, k: {"matches": True, "reason": "it matches"}   # (f845) the stand-in agrees: its default no to every plan now stands on a repeated purchase
took = play("I take a room and sleep.", [{"kind": "buy", "target": seller.id, "ware": "room"}, {"kind": "wait", "wait_minutes": 480}])
check("a room taken at one in the afternoon and a bare sleep: the room paid for, then asked how long", me().coins < 500
      and asked().get("kind") == "wait_hours" and took == 0, (me().coins, asked(), play.shown))
took = play("8", [{"kind": "look"}])
check("...answered, slept in the room: the full rest", took == 480 and abs(pools.current(me(), "health") - pools.maximum(me(), "health")) < 1e-6,
      (took, play.shown))
g.close()

# ---- work
JUGS = "It'd be about twenty copper an hour for your time helping out with these jugs and keeping things organized while we move this gear."
W = work_actions.W
for m in (0, 60, 6000000000000000):
    for line in (JUGS, JUGS.replace("copper", "coppers"), "Good evening! Help me with the barrels, I'll pay fair."):
        got = work_actions.settled(WorkOffer(task="help with the jugs", minutes=m), line)
        check(f"an offer whose line states no length is the job's default, the model said {m}: {line[:40]!r}",
              got.minutes == W["default_minutes"], got)
got = work_actions.settled(WorkOffer(task="dig the ditch", minutes=120), "Two hours of digging, if you've the back for it.")
check("an offer whose line states a length keeps it", got.minutes == 120, got)
got = work_actions.settled(WorkOffer(task="haul stone", minutes=W["max_minutes"] + 1), "Nine hours of hauling stone, start to finish.")
check("one past the job's longest is held to it (named: still bent, the line is the model's own, there is no one to refuse)",
      got.minutes == W["max_minutes"], got)
got = work_actions.settled(WorkOffer(task="sweep up", minutes=W["min_minutes"] - 1), "Fourteen minutes of sweeping, no more.")
check("...and one under the job's shortest held to that", got.minutes == W["min_minutes"], got)

# ---- one past each end of the other bounds, through the code that reads them
g = simlib.campaign("reader_numbers_844_ends", seed=5, location="trading_square")
ws, store = g.scene, g.store
at(9)
took = play(f"I wait {longest + 1} minutes.", [{"kind": "wait", "wait_minutes": longest + 1}])
check("ActionIntent.wait_minutes one past the longest: refused, nothing passing", took == 0
      and any(l.format(max=longest // 60) in play.shown for l in L["too_long"]), (took, play.shown))
for n in (0, -1):
    took = play("I wait two hours.", [{"kind": "wait", "wait_minutes": n}])
    check(f"...{n}, under its least, with a line that states two hours: the engine's own value of the words, never the reader's",
          took == 120 and not asked(), (took, asked()))
ws.enter("parth")
trader = next((p for p in ws.present for w in ws.wares_of(p) if w.kind == "item"), None)
ware = next((w for w in ws.wares_of(trader) if w.kind == "item"), None) if trader else None
c0, n0 = me().coins, len(SHOWN)
bought = ws.buy_ware(trader, ware, "", count=inv.RULES["most_at_once"] + 1) if ware else True
check("ActionIntent.count one past the most at once: a purchase refused, nothing paid", ware is not None and bought is False
      and me().coins == c0 and any("more than" in t for _, t in SHOWN[n0:]), (ware, bought, SHOWN[n0:]))
check("...its lower end: a count of 0 or less is read as one (named here: bent, a purchase of none is one)",
      ws.count_asked(A(kind="buy", count=0)) == 1 and ws.count_asked(A(kind="buy", count=-1)) == 1)
g.close()

# ---- doc 45 rule 8: two characters, the second asked "How many hours?"
g = simlib.campaign("reader_numbers_844_two", seed=5, location="trading_square")
ws, store = g.scene, g.store
first = ws.player
second = simlib.stood_beside(ws, "another")
store.save_player(second, second.character.id)  # (c333) The guest answers from their own saved row.
both = ws.player_of
ws.player_of = lambda who: first if who == first.character.id else both(who)    # both records the scene's, by id
at(21)
ws.player = second                                         # the second character's line
took = play("I wait until the lantern swings away.", [{"kind": "wait", "wait_until": "night"}])
q = asked()
check("rule 8: the second character's wait asks them: the question's actor is theirs", took == 0 and q.get("kind") == "wait_hours"
      and (q.get("data") or {}).get("actor") == "another", q)
ws.player = first                                          # the scene's own again: the first character types an answer
took = play("3", [{"kind": "look"}])
check("rule 8: the first character's '3' is not the second's answer: no three hours pass", took < 180, (took, play.shown))
check("the first character has no question and the second's original question still stands",
      not asked() and store.load_question(second.character.id) == q, (asked(), store.load_question(second.character.id)))
ws.player = second
first_before = first.model_dump()
took = play("3", [{"kind": "look"}])
check("the second answers the original question and three hours pass", took == 180 and not asked(), (took, asked()))
check("...and the first character's record is untouched by the second's wait", first.model_dump() == first_before)
ws.player = first
store.save_player(first)
g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
