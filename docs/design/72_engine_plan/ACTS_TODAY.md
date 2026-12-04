# Unfamiliar actions on today's code, 2026-12-03

**Why it was run.** Stage 4 of the plan is the first unfamiliar action, end to end (doc 72, section 7.1). Its first
case is not chosen yet. So that the choice rests on what the game does and not on a reading of the code, three
candidate cases were played on the trial branch as it stands: a way barred with a thing a character can carry, a
lantern hung in a dark place, and a snare rigged with a cord.

**How.** One script, `r14_acts_today.py` (below), run from the root of a clone of `codex/trial-62` at commit
`8e2d441` in a folder outside the repository. No game code differs between that commit and `88ac71d`: the commits
between change documents only `[measured]`. The stand-in model supplies each act's ruling, the way
`tools/sim/act_595_test.py` does, and every roll is made a success. No model, no card and no game were started.
Nothing ran in the worktree or in the main folder. The script calls the handler of an improvised act directly,
inside an operation; it does not play whole turns. One step is a shortcut: in P7 the things are set down in another
town by calling the store's own function (`objects.drop`), not by walking there and typing a drop.

**What this is not.** It does not measure what the real model would rule for these lines. The rulings here are the
ones a careful model could give. So each result is the most that today's code does with a good ruling, not what a
player would get on the night.

## Results `[measured]`

| Case | The line, and the ruling given | What today's game did |
|---|---|---|
| P1 | A coil of rope lying here is picked up | It becomes the pack item `rope`. The loose thing is gone. An act can name people, parts of the place, loose things and roads: nothing in a pack has a code, so no ruling can name that rope as what it relies on or changes |
| P0 | "I jam my quarterstaff through the side door's handles." Staff in the hand. Ruling: the door becomes barred; it relies on the staff and the door | The door is barred, with no end time. Walking to it is refused: "The way to the side door is barred." The staff is still in the hand that wedged it. The door keeps nothing that says a staff holds it |
| P2 | "I wedge my quarterstaff through the cellar door's handles." Staff in the hand. Ruling: the staff is moved to the door, and the door is barred on that | Both changes are dropped and the act ends "Your action could not be settled. Nothing was spent or moved." The first is dropped by the trial feature c201: "the declaration does not establish that effect on this object". The second because it needed the first |
| P3 | "I shove the boat pole through the slats of the yard gate." Pole lying here. The same ruling | The same refusal, for the same reason |
| P6 | "I put the oar on the cellar door." Oar lying here. The same ruling | Both changes land. The oar is at the door and the door is barred. Then the oar is picked up: the door stays barred, and the oar still records that it is at the door while it is carried |
| P4 | "I hang my lantern from the hook at the tunnel's mouth." Lantern in the hand. Ruling: the tunnel becomes lit | The tunnel is lit for eight hours by the clock. The lantern is still in the hand |
| P7 | The staff, the oar and the lantern are set down in another town; then ten hours pass | Both doors are still barred, at once and ten hours on. The tunnel stays lit with the lantern gone, and goes dark when its eight hours are up |
| P5 | "I rig a snare across the tunnel's mouth with the cord." Ruling: it works, and it proposes a change to the place (`rig`) | With the question switched off, as it ships: "Your action could not be settled. Nothing was spent or moved." Nothing is kept. With it switched on: the roll is shown as a success and nothing else happens in this script, which does not play the whole turn that c181's own test plays |
| P8 | The same act in other words. Ruling: it works, and it names no change | "Your action could not be settled." So P5's refusal is not about the proposal: a ruling that changes nothing is not settled |

## What the results say

1. **The change is made, and nothing holds it up.** A door barred by an act stays barred for good, wherever the
   thing that barred it goes. A place lit by an act is lit for eight hours, wherever the lantern goes. The ruling
   names what the act relies on (`uses`). That is used for the roll, for what a failure may break, and it is kept
   with the ruling; no part of the world reads it once the act is over
   `[measured for the two cases; read in engine/act.py for the rule]`.
2. **A thing in the hand cannot be put anywhere by an act.** The change `moved` lands only on a thing lying here
   (`engine/act.py`, the check that answers "a thing lying here is moved to a part of this place") `[read]`. So the
   natural line, wedging the staff you hold, can bar the door only by a ruling that leaves the staff in your hand
   (P0).
3. **A list of verbs decides whether a thing was moved.** The trial feature c201 lets `moved` through only when
   the typed line is one of eleven verbs, the thing, one of eight small words, and the part
   (`data/rules/act.yaml`, `object_methods`; `engine/act_object_scope.py`) `[read]`. "Put the oar on the door"
   passes; "shove the pole through the slats of the gate" and "wedge the staff through the handles" do not
   `[measured]`. That is a word list deciding meaning, which the owner's limits rule out, and it refuses honest
   lines. It is one of the 45 features still to be ruled on.
4. **Whether an act is refused or done turns on how the ruling is written.** The same intent succeeds when the
   ruling says only "the door is barred" (P0) and is refused outright when the ruling also says where the staff
   went (P2). The fuller ruling is the more truthful one, and it is the one the game throws away.
5. **A pack item cannot take part.** Rope, the commonest thing to improvise with, stops being nameable the moment
   it is picked up (P1).
6. **A snare cannot be set at all.** No change in the list says a trap or a made thing is now here
   (`data/rules/changes.yaml`) `[read]`, the place-wide route is switched off, and a ruling that changes nothing
   is not settled (P5, P8).
7. **A thing moved to a part keeps a stale record.** After P6 the oar still records the cellar door as where it
   is while it is carried, and that was the game's own pick-up. It still does so lying in another town, though
   that set-down was the script's shortcut. Whether any reader acts on the stale record was not checked.

## What this means for the choice of first case `[judgment]`

- **The barred way** shows the whole of stage 4 on the smallest ground: a change that a rule already owns
  (`barred`, with the walk already refused), one support, and the three things missing today, which are the link
  from the change to what holds it, the ending when that support is taken, and a support that is in a hand or a
  pack.
- **The hung lantern** is the same shape with one more question: today the light ends by the clock, and a fact that
  ends when its support leaves must say which of the two endings wins.
- **The snare** is the furthest case. It needs a new kind of change (a made thing left in a place) and something
  that fires when a person meets it, and section 7.1 already says people off the page do not walk through ways.
  It is a poor first case.

## The script

```python
"""Rehearsal 14: what TODAY's code (the trial branch as it stands) does with unfamiliar actions that lean on a thing. The stand-in
supplies each act's ruling, as tools/sim/act_595_test.py does, and every roll is a success. Nothing here is new game code.
argv[1] = "on" switches the trial branch's improvised-effect question on. Run from the root of a clone of the trial branch."""
import os
import sys
import types
if len(sys.argv) > 1 and sys.argv[1] == "on":
    os.environ["DND_IMPROVISED_EFFECT_CHOICES"] = "1"
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
import config
from engine import act, checks, features, objects, pulse, targets


def say(*a):
    print(*a, file=sys.__stdout__)


g = simlib.campaign("rehearsal_acts_today", seed=7, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
if not ws.present:
    ws.present = list(ws.residents[:2])
HERE, here, me = list(ws.present), ws.player.location, ws.acting
told = []
ws.narrate = lambda event, text="": told.append(str(event))
checks.roll = lambda odds, rng=None, c=None: ("success", 1)
say("the improvised-effect question is", "ON" if config.IMPROVISED_EFFECT_CHOICES else "off (the default)")

chain0 = act._chain
seen = {}


def chain(ws_, actor_id, T, r, **kw):
    out, dropped = chain0(ws_, actor_id, T, r, **kw)
    seen["kept"] = [(c.n, c.target, c.becomes, c.state or c.to) for c in out]
    seen["dropped"] = [((c.n, c.target, c.becomes, c.state or c.to), why) for c, why in dropped]
    return out, dropped


act._chain = chain

with ws.operation("test", "set the scene") as op:
    kind = features.kinds_here(ws.world.places[here])[0]
    door = features.register(ws, here, "the cellar door", kind, "a stout door under the steps", "known", "authored")
    side = features.register(ws, here, "the side door", kind, "a narrow door by the well", "known", "authored")
    gate = features.register(ws, here, "the yard gate", kind, "a slatted gate to the yard", "known", "authored")
    tunnel = features.register(ws, here, "the old tunnel", kind, "a low tunnel behind the stalls", "known", "authored")
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    staff = objects.make(store, here, "a quarterstaff", "ash, as tall as a man", minute=ws.minutes)
    pole = objects.make(store, here, "a boat pole", "long, iron shod", minute=ws.minutes)
    lantern = objects.make(store, here, "a lantern", "tin, with a horn pane", minute=ws.minutes)
    rope = objects.make(store, here, "a coil of rope", "hemp", minute=ws.minutes)
    rope2 = objects.make(store, here, "a length of cord", "tarred", minute=ws.minutes)
say("scene set:", op.state)


def rows_now():
    ws.present = list(HERE)
    return targets.targets_for(ws, me).rows


def code_of(ref):
    return next((t.code for t in rows_now() if t.ref == ref), None)


def take(e):
    del shown[:]
    with ws.operation("action:pick_up", "take") as o:
        ws.on_pick_up(types.SimpleNamespace(item=e.name, count=1), "I pick up " + e.name)
    return o.state, [(k, t[:100]) for k, t in shown]


def other(text):
    ws.present = list(HERE)
    del shown[:], told[:]
    seen.clear()
    with ws.operation("action:other", text) as o:
        ws.on_other(types.SimpleNamespace(kind="other", summary=text), text)
    rows = [{k: v for k, v in r.items() if k in ("kind", "to", "name", "say", "of", "facts", "ref")} for r in o.rows]
    return o, rows


def state_of(e):
    x = store.load_entity(e.ref)
    return None if x is None else (x.state, x.owner or "-", x.place, "part=" + str(x.data.get("part", "")))


def report(title, o, rows):
    say("\n==", title)
    say("   operation:", o.state, "| failure:", (o.failure or "-")[:160])
    say("   page:", [(k, t[:130]) for k, t in shown])
    say("   rows:", rows)
    say("   changes kept:", seen.get("kept"), "| dropped:", seen.get("dropped"))
    say("   the narrator is told:", [t[:260] for t in told][-1:])


def now(e):
    x = store.load_entity(e.ref)
    return features.now_of(x, ws.minutes), features.open_now(x, ws.minutes)


# ---- P1: a rope picked up
c = ws.player.character
before = sorted(i.name for i in c.inventory)
say("\n== P1  pick up the coil of rope:", take(rope))
say("   the loose thing afterwards:", state_of(rope), "| new in the pack:", sorted(set(i.name for i in ws.player.character.inventory) - set(before)))
say("   it has a code an act can name:", code_of(rope.ref), "| rows that name a rope:", [repr(t)[:160] for t in rows_now() if "rope" in repr(t).lower()])

# ---- P0: the staff in the hand; the ruling says only that the door is barred, and names the staff as what it relies on
say("\npick up the staff:", take(staff))
s, sd = code_of(staff.ref), code_of(side.ref)
say("kinds of thing an act can name:", sorted({t.kind for t in rows_now()}))
stub.act_ruling = {"sense": "cost", "why": "a stout staff through the handles holds a door", "works": "the staff holds the door shut",
                   "stakes": {"check": "athletics", "hard": "fair"}, "uses": [s, sd],
                   "changes": [{"target": sd, "becomes": "state", "state": "barred", "label": "barred with a staff"}]}
o, rows = other("I jam my quarterstaff through the side door's handles.")
report("P0  staff in the hand; ruling: the door barred, relying on the staff and the door", o, rows)
say("   the side door:", now(side), "| the staff:", state_of(staff))
say("   what the door keeps:", dict(store.load_entity(side.ref).data))
del shown[:]
with ws.operation("action:move", "walk") as o:
    ws.walk_to_part(store.load_entity(side.ref))
say("   walking to it:", o.state, [(k, t[:120]) for k, t in shown])

# ---- P2: the staff in the hand; the ruling moves it to the door and bars the door on that
s, d = code_of(staff.ref), code_of(door.ref)
stub.act_ruling = {"sense": "cost", "why": "a stout staff through the handles holds a door", "works": "the staff holds the door shut",
                   "stakes": {"check": "athletics", "hard": "fair"}, "uses": [s, d],
                   "changes": [{"target": s, "becomes": "moved", "to": d, "label": "through the handles"},
                               {"target": d, "becomes": "state", "state": "barred", "needs": [1], "because": "earlier", "label": "barred with a staff"}]}
o, rows = other("I wedge my quarterstaff through the cellar door's handles.")
report("P2  staff in the hand; ruling: the staff moved to the door, the door barred on that", o, rows)
say("   the door:", now(door), "| the staff:", state_of(staff))

# ---- P3: a pole lying on the ground; the same ruling, on the gate
p, gt = code_of(pole.ref), code_of(gate.ref)
stub.act_ruling = {"sense": "cost", "why": "a pole through the slats holds a gate", "works": "the pole holds the gate shut",
                   "stakes": {"check": "athletics", "hard": "fair"}, "uses": [p, gt],
                   "changes": [{"target": p, "becomes": "moved", "to": gt, "label": "through the slats"},
                               {"target": gt, "becomes": "state", "state": "barred", "needs": [1], "because": "earlier", "label": "barred with a pole"}]}
o, rows = other("I shove the boat pole through the slats of the yard gate.")
report("P3  pole lying here; ruling: the pole moved to the gate, the gate barred on that", o, rows)
say("   the gate:", now(gate), "| the pole:", state_of(pole))
say("   then I pick the pole up again:", take(pole), "| the pole:", state_of(pole), "| the gate:", now(gate))

# ---- P4: the lantern, rolled this time
with ws.operation("test", "dark"):
    features.change(ws, store.load_entity(tunnel.ref), "dark")
say("\npick up the lantern:", take(lantern))
l, t = code_of(lantern.ref), code_of(tunnel.ref)
stub.act_ruling = {"sense": "cost", "why": "a lantern lights a tunnel", "works": "the tunnel is lit", "stakes": {"check": "athletics", "hard": "easy"},
                   "uses": [l, t], "changes": [{"target": t, "becomes": "state", "state": "lit", "label": "lit by a hung lantern"}]}
o, rows = other("I hang my lantern from the hook at the tunnel's mouth.")
report("P4  the lantern, as an act that is rolled", o, rows)
say("   the tunnel:", now(tunnel), "| the lantern:", state_of(lantern))

# ---- P5: a snare rigged with a cord lying here (a change to the place, not to a part)
r2 = code_of(rope2.ref)
line = "I rig a snare across the tunnel's mouth with the cord."
stub.act_ruling = {"sense": "cost", "why": "a snare across the way", "works": "the snare is set", "stakes": {"check": "survival", "hard": "fair"},
                   "uses": [r2, t], "changes": [],
                   "place_effect": dict(effect="rig", target=t, subject="old tunnel", source=line, eligibility="unconditional")}
o, rows = other(line)
report("P5  " + line, o, rows)
ask = store.load_question(me)
say("   a question left waiting:", repr(ask)[:200], "| the tunnel:", now(tunnel), "| the cord:", state_of(rope2))
say("   marks and effects kept for this place:",
    {k: v for k, v in (store.load_world_state() or {}).items() if k in ("effects", "improv", "marks") and v})

# ---- P6: an oar lying here, the line in words the trial branch's word patterns know
with ws.operation("test", "an oar"):
    oar = objects.make(store, here, "an oar", "ash, long as a man", minute=ws.minutes)
oc, d = code_of(oar.ref), code_of(door.ref)
stub.act_ruling = {"sense": "cost", "why": "an oar across the door holds it", "works": "the oar holds the door shut",
                   "stakes": {"check": "athletics", "hard": "fair"}, "uses": [oc, d],
                   "changes": [{"target": oc, "becomes": "moved", "to": d, "label": "across the door"},
                               {"target": d, "becomes": "state", "state": "barred", "needs": [1], "because": "earlier", "label": "barred with an oar"}]}
o, rows = other("I put the oar on the cellar door.")
report("P6  I put the oar on the cellar door.  (oar lying here; ruling: the oar moved to the door, the door barred on that)", o, rows)
say("   the door:", now(door), "| the oar:", state_of(oar))
say("   then I pick the oar up:", take(oar), "| the oar:", state_of(oar), "| the door:", now(door))
with ws.operation("test", "carry things off"):
    elsewhere = next(p_ for p_ in ws.world.places if p_ != here and ws.world.places[p_].type not in ("road",))
    for x in (oar, lantern, staff):
        e = store.load_entity(x.ref)
        if e is not None and e.state == "carried":
            objects.drop(store, e, elsewhere, ws.minutes)
say("== P7  the oar, the lantern and the staff set down in another place:", state_of(oar), state_of(lantern), state_of(staff))
say("   the cellar door:", now(door), "| the side door:", now(side), "| the tunnel:", now(tunnel))
ws.advance(600)
say("   ten hours on: the cellar door:", now(door), "| the side door:", now(side), "| the tunnel:", now(tunnel))

# ---- P8: a control for P5: the same kind of ruling with no change to the place proposed, and no other change
line = "I string a snare over the tunnel's mouth with the tarred cord."
stub.act_ruling = {"sense": "cost", "why": "a snare across the way", "works": "the snare is set", "stakes": {"check": "survival", "hard": "fair"},
                   "uses": [code_of(rope2.ref), code_of(tunnel.ref)], "changes": []}
o, rows = other(line)
report("P8  " + line + "  (ruling: it works, and it names no change at all)", o, rows)
say("   the cord:", state_of(rope2), "| things lying here that name a snare:",
    [e.name for e in objects.here(store, here, ws.minutes) if "snare" in e.name.lower()])
```

## Its output, the question switched off

```text
the improvised-effect question is off (the default)
scene set: committed
== P1  pick up the coil of rope: ('committed', [])
   the loose thing afterwards: None | new in the pack: ['rope']
   it has a code an act can name: None | rows that name a rope: []
pick up the staff: ('committed', [])
kinds of thing an act can name: ['object', 'part', 'person', 'road']
== P0  staff in the hand; ruling: the door barred, relying on the staff and the door
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'changed', 'ref': 'feature:trading_square:side_door', 'name': 'the side door', 'to': 'barred', 'say': 'The side door is barred now.'}]
   changes kept: [(1, 'f3', 'state', 'barred')] | dropped: []
   the narrator is told: ['THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The side door is barred now.']
   the side door: ({'barred': 0}, (False, 'The way to the side door is barred.')) | the staff: ('carried', 'player', 'trading_square', 'part=')
   what the door keeps: {'kind': 'hollow', 'what': 'a narrow door by the well', 'depth': 0, 'links': [], 'origin': 'authored', 'made': 600, 'holds': 'none', 'now': {'barred': 0}}
   walking to it: committed [('note', 'The way to the side door is barred.')]
== P2  staff in the hand; ruling: the staff moved to the door, the door barred on that
   operation: committed | failure: -
   page: [('note', 'Your action could not be settled. Nothing was spent or moved.')]
   rows: [{'kind': 'refused', 'of': 'player', 'say': 'NOT DONE, never show it done: Your action could not be settled. Nothing was spent or moved.'}]
   changes kept: [] | dropped: [((1, 'o4', 'moved', 'f1'), 'the declaration does not establish that effect on this object'), ((2, 'f1', 'state', 'barred'), 'it needs a change that did not hold')]
   the narrator is told: ['WHAT DID NOT HAPPEN (the game refused it; never show it happening): the quarterstaff: moved; the cellar door: state barred.']
   the door: ({}, (True, '')) | the staff: ('carried', 'player', 'trading_square', 'part=')
== P3  pole lying here; ruling: the pole moved to the gate, the gate barred on that
   operation: committed | failure: -
   page: [('note', 'Your action could not be settled. Nothing was spent or moved.')]
   rows: [{'kind': 'refused', 'of': 'player', 'say': 'NOT DONE, never show it done: Your action could not be settled. Nothing was spent or moved.'}]
   changes kept: [] | dropped: [((1, 'o1', 'moved', 'f4'), 'the declaration does not establish that effect on this object'), ((2, 'f4', 'state', 'barred'), 'it needs a change that did not hold')]
   the narrator is told: ['WHAT DID NOT HAPPEN (the game refused it; never show it happening): the boat pole: moved; the yard gate: state barred.']
   the gate: ({}, (True, '')) | the pole: ('here', '-', 'trading_square', 'part=')
   then I pick the pole up again: ('committed', []) | the pole: ('carried', 'player', 'trading_square', 'part=') | the gate: ({}, (True, ''))
pick up the lantern: ('committed', [])
== P4  the lantern, as an act that is rolled
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'changed', 'ref': 'feature:trading_square:old_tunnel', 'name': 'the old tunnel', 'to': 'lit', 'say': 'The old tunnel is lit now, for a while.'}]
   changes kept: [(1, 'f2', 'state', 'lit')] | dropped: []
   the narrator is told: ['THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The old tunnel is lit now, for a while.']
   the tunnel: ({'lit': 1085}, (True, '')) | the lantern: ('carried', 'player', 'trading_square', 'part=')
== P5  I rig a snare across the tunnel's mouth with the cord.
   operation: committed | failure: -
   page: [('note', 'Your action could not be settled. Nothing was spent or moved.')]
   rows: [{'kind': 'refused', 'of': 'player', 'say': 'NOT DONE, never show it done: Your action could not be settled. Nothing was spent or moved.'}]
   changes kept: [] | dropped: []
   the narrator is told: []
   a question left waiting: None | the tunnel: ({'lit': 1085}, (True, '')) | the cord: ('here', '-', 'trading_square', 'part=')
   marks and effects kept for this place: {}
== P6  I put the oar on the cellar door.  (oar lying here; ruling: the oar moved to the door, the door barred on that)
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'changed', 'ref': 'feature:trading_square:cellar_door', 'name': 'the cellar door', 'to': 'barred', 'say': 'The cellar door is barred now.'}]
   changes kept: [(1, 'o2', 'moved', 'f1'), (2, 'f1', 'state', 'barred')] | dropped: []
   the narrator is told: ['THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): the oar is at the cellar door now. The cellar door is barred now.']
   the door: ({'barred': 0}, (False, 'The way to the cellar door is barred.')) | the oar: ('here', '-', 'trading_square', 'part=feature:trading_square:cellar_door')
   then I pick the oar up: ('committed', []) | the oar: ('carried', 'player', 'trading_square', 'part=feature:trading_square:cellar_door') | the door: ({'barred': 0}, (False, 'The way to the cellar door is barred.'))
== P7  the oar, the lantern and the staff set down in another place: ('here', '-', 'parth', 'part=feature:trading_square:cellar_door') ('here', '-', 'parth', 'part=') ('here', '-', 'parth', 'part=')
   the cellar door: ({'barred': 0}, (False, 'The way to the cellar door is barred.')) | the side door: ({'barred': 0}, (False, 'The way to the side door is barred.')) | the tunnel: ({'lit': 1085}, (True, ''))
   ten hours on: the cellar door: ({'barred': 0}, (False, 'The way to the cellar door is barred.')) | the side door: ({'barred': 0}, (False, 'The way to the side door is barred.')) | the tunnel: ({}, (True, ''))
== P8  I string a snare over the tunnel's mouth with the tarred cord.  (ruling: it works, and it names no change at all)
   operation: committed | failure: -
   page: [('note', 'Your action could not be settled. Nothing was spent or moved.')]
   rows: [{'kind': 'refused', 'of': 'player', 'say': 'NOT DONE, never show it done: Your action could not be settled. Nothing was spent or moved.'}]
   changes kept: [] | dropped: []
   the narrator is told: []
   the cord: ('here', '-', 'trading_square', 'part=') | things lying here that name a snare: []
```

## Its output for P5, the question switched on

```text
the improvised-effect question is ON
== P5  I rig a snare across the tunnel's mouth with the cord.
   operation: committed | failure: -
   page: [('ledger', 'Attempt: success')]
   rows: []
   changes kept: [] | dropped: []
   the narrator is told: []
   a question left waiting: None | the tunnel: ({'lit': 1085}, (True, '')) | the cord: ('here', '-', 'trading_square', 'part=')
   marks and effects kept for this place: {}
```

---

## Part 2. The owner's two lines, and three facts the design of stage 4 leans on

**Why it was run.** Later the same day the owner gave the first case for stage 4: a quarterstaff slid through the
two handles of a pair of doors, and a quarterstaff leaned beside them (doc 72, section 7.1). Both lines were played
word for word on today's code, and three facts were measured that the design in doc 73 leans on.

**How.** The same clone at the same commit, the same stand-in giving the rulings, every roll a success. Two
scripts, both below. `r15_owner_case_today.py` plays four cases, each in a fresh campaign, because the same line
typed twice in one place gets the ruling kept from the first time. `r16_facts_today.py` asks three things: whether
a barred part stops a walk to the part behind it, whether an act can name the character's own gear, and where gear
goes when it is set down.

**What was a shortcut, and so is weaker.** The staff is a loose thing made for the test and picked up, not a
weapon from the pack. The second character is the test library's stand-in record (`simlib.stood_beside`) acting
in the first character's scene, not a scene of their own. The second cause on the doors was written by calling
`features.change` directly, not by an act. The campaign of `r16` has an empty pack, so only worn gear was tried.

**Results `[measured]`.** The table is doc 73, section 2. In short: the first line is refused when the ruling says
where the staff goes, and bars the doors for good with the staff still in the hand when it does not. The second
line is refused. With words the verb list knows and the staff on the ground, the bar and the position are kept
across a close and an open; a second character is turned back at the doors, and can take the staff from anywhere
in the place, after which the doors are still barred. One `opened` change clears a bar and a blockage together. A
barred door does not stop a walk to the cellar behind it. Worn gear cannot be named by an act, and "drop" does not
find it.

### The script `r15_owner_case_today.py`

```python
"""Rehearsal 15: the owner's two lines for stage 4, word for word, on TODAY's code (the trial branch as it stands). The stand-in
supplies each ruling and every roll is a success. Nothing here is new game code. argv[1] picks the case, a to d: each case is a
fresh campaign, because the same line typed twice in one place reuses the ruling kept from the first time.
Run from the root of a clone of the trial branch."""
import sys
import types
sys.path.insert(0, ".")
import simlib
case = sys.argv[1]
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import act, checks, features, objects, pulse, targets

SLIDE = "I slide my quarterstaff through the two handles to keep the doors shut."
LEAN = "I lean my quarterstaff beside the doors."


def say(*a):
    print(*a, file=sys.__stdout__)


g = simlib.campaign("rehearsal_owner_case_" + case, seed=7, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
if not ws.present:
    ws.present = list(ws.residents[:2])
HERE, here = [n.id for n in ws.present], ws.player.location
told = []
checks.roll = lambda odds, rng=None, c=None: ("success", 1)
chain0 = act._chain
seen = {}


def chain(ws_, actor_id, T, r, **kw):
    out, dropped = chain0(ws_, actor_id, T, r, **kw)
    seen["kept"] = [(c.n, c.target, c.becomes, c.state or c.to) for c in out]
    seen["dropped"] = [((c.n, c.target, c.becomes, c.state or c.to), why) for c, why in dropped]
    return out, dropped


act._chain = chain


def quiet(scene):
    scene.narrate = lambda event, text="": told.append(str(event))


quiet(ws)
with ws.operation("test", "set the scene") as op:
    kind = features.kinds_here(ws.world.places[here])[0]
    doors = features.register(ws, here, "the doors", kind, "tall oak doors with two iron handles", "known", "authored")
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    staff = objects.make(store, here, "a quarterstaff", "ash, as tall as a man", minute=ws.minutes)
say("case", case, "| scene set:", op.state)


def code_of(ref):
    return next((t.code for t in targets.targets_for(ws, ws.acting).rows if t.ref == ref), None)


def take(e, scene=None):
    scene = scene or ws
    del shown[:]
    with scene.operation("action:pick_up", "take") as o:
        scene.on_pick_up(types.SimpleNamespace(item=e.name, count=1), "I pick up " + e.name)
    return o.state, (o.failure or "")[:120], [(k, t[:110]) for k, t in shown]


def other(text, scene=None):
    scene = scene or ws
    del shown[:], told[:]
    seen.clear()
    with scene.operation("action:other", text) as o:
        scene.on_other(types.SimpleNamespace(kind="other", summary=text), text)
    rows = [{k: v for k, v in r.items() if k in ("kind", "to", "name", "say", "of", "ref")} for r in o.rows]
    say("\n==", text)
    say("   operation:", o.state, "| failure:", (o.failure or "-")[:160])
    say("   page:", [(k, t[:130]) for k, t in shown])
    say("   rows:", rows)
    say("   changes kept:", seen.get("kept"), "| dropped:", seen.get("dropped"))
    say("   the narrator is told:", [t[:260] for t in told][-1:])


def staff_now(s=None):
    x = (s or store).load_entity(staff.ref)
    return None if x is None else (x.state, x.owner or "-", x.place, "part=" + str(x.data.get("part", "")))


def doors_now(scene=None):
    scene = scene or ws
    x = scene.store.load_entity(doors.ref)
    return features.now_of(x, scene.minutes), features.open_now(x, scene.minutes)


def walk(scene):
    del shown[:]
    with scene.operation("action:move", "walk") as o:
        scene.walk_to_part(scene.store.load_entity(doors.ref))
    return o.state, [(k, t[:120]) for k, t in shown], "spot=" + str(scene.player_of(scene.acting).spot)


FULL = lambda s, d: [{"target": s, "becomes": "moved", "to": d, "label": "through the handles"},
                     {"target": d, "becomes": "state", "state": "barred", "needs": [1], "because": "earlier", "label": "barred with a staff"}]

if case in "abc":
    say("pick up the staff:", take(staff)[0], staff_now())
s, d = code_of(staff.ref), code_of(doors.ref)
base = {"sense": "cost", "why": "a stout staff through the handles holds doors", "works": "the staff holds the doors shut",
        "stakes": {"check": "athletics", "hard": "fair"}, "uses": [s, d]}

if case == "a":      # the owner's first line; the ruling says where the staff goes and that the doors are barred on that
    stub.act_ruling = {**base, "changes": FULL(s, d)}
    other(SLIDE)
    say("   the doors:", doors_now(), "| the staff:", staff_now())

if case == "b":      # the owner's first line; the ruling says only that the doors are barred
    stub.act_ruling = {**base, "changes": [{"target": d, "becomes": "state", "state": "barred", "label": "barred with a staff"}]}
    other(SLIDE)
    say("   the doors:", doors_now(), "| the staff:", staff_now())

if case == "c":      # the owner's second line; the ruling says only where the staff goes
    stub.act_ruling = {**base, "why": "a staff can lean by a door", "works": "the staff leans beside the doors",
                       "changes": [{"target": s, "becomes": "moved", "to": d, "label": "beside the doors"}]}
    other(LEAN)
    say("   the doors:", doors_now(), "| the staff:", staff_now())

if case == "d":      # the staff lying here and words today's verb list knows; then save and load, a second character, and the rest
    stub.act_ruling = {**base, "changes": FULL(s, d)}
    other("I put my quarterstaff on the doors.")
    say("   the doors:", doors_now(), "| the staff:", staff_now())
    ws = g.reopen(opening=False)
    store = ws.store
    quiet(ws)
    say("\n== the game closed and opened again")
    say("   the doors:", doors_now(), "| the staff:", staff_now())
    second = simlib.stood_beside(ws, "second")
    mine = ws.player
    ws.player = second
    say("\n== a second character, acting:", ws.acting, "| their spot:", repr(second.spot))
    say("   they walk to the doors:", walk(ws))
    try:
        say("   they pick up the staff:", take(staff), "| the staff:", staff_now(), "| the doors:", doors_now())
    except Exception as ex:
        say("   they pick up the staff: raised", repr(ex)[:200])
    ws.player = mine
    del ws.player_of
    say("\n== back to the first character:", ws.acting)
    with ws.operation("test", "a second cause"):
        features.change(ws, store.load_entity(doors.ref), "blocked")
    say("   the doors, now also blocked by something else:", doors_now())
    d = code_of(doors.ref)
    stub.act_ruling = {"sense": "cost", "why": "the doors can be forced", "works": "the doors swing open", "uses": [d],
                       "stakes": {"check": "athletics", "hard": "fair"},
                       "changes": [{"target": d, "becomes": "state", "state": "opened", "label": "forced open"}]}
    other("I heave the doors open.")
    say("   the doors:", doors_now(), "| the staff:", staff_now())
```

### Its output, cases a to d

```text
case a | scene set: committed
pick up the staff: committed ('carried', 'player', 'trading_square', 'part=')
== I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('note', 'Your action could not be settled. Nothing was spent or moved.')]
   rows: [{'kind': 'refused', 'of': 'player', 'say': 'NOT DONE, never show it done: Your action could not be settled. Nothing was spent or moved.'}]
   changes kept: [] | dropped: [((1, 'o1', 'moved', 'f1'), 'the declaration does not establish that effect on this object'), ((2, 'f1', 'state', 'barred'), 'it needs a change that did not hold')]
   the narrator is told: ['WHAT DID NOT HAPPEN (the game refused it; never show it happening): the quarterstaff: moved; the doors: state barred.']
   the doors: ({}, (True, '')) | the staff: ('carried', 'player', 'trading_square', 'part=')
case b | scene set: committed
pick up the staff: committed ('carried', 'player', 'trading_square', 'part=')
== I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'changed', 'ref': 'feature:trading_square:doors', 'name': 'the doors', 'to': 'barred', 'say': 'The doors is barred now.'}]
   changes kept: [(1, 'f1', 'state', 'barred')] | dropped: []
   the narrator is told: ['THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The doors is barred now.']
   the doors: ({'barred': 0}, (False, 'The way to the doors is barred.')) | the staff: ('carried', 'player', 'trading_square', 'part=')
case c | scene set: committed
pick up the staff: committed ('carried', 'player', 'trading_square', 'part=')
== I lean my quarterstaff beside the doors.
   operation: committed | failure: -
   page: [('note', 'Your action could not be settled. Nothing was spent or moved.')]
   rows: [{'kind': 'refused', 'of': 'player', 'say': 'NOT DONE, never show it done: Your action could not be settled. Nothing was spent or moved.'}]
   changes kept: [] | dropped: [((1, 'o1', 'moved', 'f1'), 'the declaration does not establish that effect on this object')]
   the narrator is told: ['WHAT DID NOT HAPPEN (the game refused it; never show it happening): the quarterstaff: moved.']
   the doors: ({}, (True, '')) | the staff: ('carried', 'player', 'trading_square', 'part=')
case d | scene set: committed
== I put my quarterstaff on the doors.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'changed', 'ref': 'feature:trading_square:doors', 'name': 'the doors', 'to': 'barred', 'say': 'The doors is barred now.'}]
   changes kept: [(1, 'o1', 'moved', 'f1'), (2, 'f1', 'state', 'barred')] | dropped: []
   the narrator is told: ['THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): the quarterstaff is at the doors now. The doors is barred now.']
   the doors: ({'barred': 0}, (False, 'The way to the doors is barred.')) | the staff: ('here', '-', 'trading_square', 'part=feature:trading_square:doors')
== the game closed and opened again
   the doors: ({'barred': 0}, (False, 'The way to the doors is barred.')) | the staff: ('here', '-', 'trading_square', 'part=feature:trading_square:doors')
== a second character, acting: second | their spot: ''
   they walk to the doors: ('committed', [('note', 'The way to the doors is barred.')], 'spot=')
   they pick up the staff: ('committed', '', []) | the staff: ('carried', 'second', 'trading_square', 'part=feature:trading_square:doors') | the doors: ({'barred': 0}, (False, 'The way to the doors is barred.'))
== back to the first character: player
   the doors, now also blocked by something else: ({'barred': 0, 'blocked': 2045}, (False, 'The way to the doors is barred.'))
== I heave the doors open.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'changed', 'ref': 'feature:trading_square:doors', 'name': 'the doors', 'to': 'opened', 'say': 'The doors is opened now.'}]
   changes kept: [(1, 'f1', 'state', 'opened')] | dropped: []
   the narrator is told: ['THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The doors is opened now.']
   the doors: ({}, (True, '')) | the staff: ('carried', 'second', 'trading_square', 'part=feature:trading_square:doors')
```

### The script `r16_facts_today.py`

```python
"""Rehearsal 16: three facts about TODAY's code (the trial branch as it stands) that the design of stage 4 leans on.
1. Does a barred part stop a character walking to the part behind it?
2. Is a character's own gear (a weapon worn or in the pack) something an act can name?
3. Where does gear go when it is set down, and what is kept of it?
Run from the root of a clone of the trial branch."""
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import features, inventory as inv, objects, pulse, targets


def say(*a):
    print(*a, file=sys.__stdout__)


g = simlib.campaign("rehearsal_facts_today", seed=7, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
here = ws.player.location
ws.narrate = lambda event, text="": None
with ws.operation("test", "set the scene") as op:
    kind = features.kinds_here(ws.world.places[here])[0]
    doors = features.register(ws, here, "the doors", kind, "tall oak doors with two iron handles", "known", "authored", depth_=0)
    cellar = features.register(ws, here, "the wine cellar", kind, "a cold cellar behind the doors", "known", "authored", depth_=1,
                               links=[doors.ref])
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    features.change(ws, store.load_entity(doors.ref), "barred")
say("scene set:", op.state, "| the doors:", features.open_now(store.load_entity(doors.ref), ws.minutes),
    "| the cellar links to:", store.load_entity(cellar.ref).data.get("links"), "depth", features.depth(store.load_entity(cellar.ref)))


def walk(e):
    del shown[:]
    with ws.operation("action:move", "walk") as o:
        ws.walk_to_part(store.load_entity(e.ref))
    return o.state, [(k, t[:110]) for k, t in shown], "spot=" + str(ws.player_of(ws.acting).spot)


say("\n== 1. the doors are barred; the cellar lies behind them")
say("   walk to the doors:", walk(doors))
say("   walk to the cellar:", walk(cellar))

c = ws.player.character
worn = {slot: it.name for slot, it in (c.equipment or {}).items() if it is not None}
pack = [(it.name, it.quantity, bool(it.good)) for it in c.inventory]
say("\n== 2. the character's own gear")
say("   worn:", worn)
say("   pack:", pack[:12], "..." if len(pack) > 12 else "")
rows = targets.targets_for(ws, ws.acting).rows
say("   what an act can name here, by kind:", sorted({t.kind for t in rows}), "| rows:", [t.line[:50] for t in rows if t.kind == "object"])
names = [n.lower() for n in list(worn.values()) + [p[0] for p in pack]]
say("   any row that names a worn or packed thing:", [t.line[:60] for t in rows if any(n in t.line.lower() for n in names)])

say("\n== 3. gear set down")
weapon = worn.get("main_hand") or next(iter(worn.values()), "")
for name, where in ((weapon, "worn"), (next((p[0] for p in pack if not p[2]), ""), "pack gear"), (next((p[0] for p in pack if p[2]), ""), "pack good")):
    if not name:
        say("   no", where, "thing to try")
        continue
    del shown[:]
    with ws.operation("action:drop", "drop") as o:
        ws.on_drop(types.SimpleNamespace(item=name, count=1), "I drop my " + name)
    ground = store.load_place(here).ground
    say("   drop my", repr(name), "(" + where + "):", o.state, "| page:", [(k, t[:100]) for k, t in shown][:2])
    say("      entries on the ground now:", [{"keys": sorted(x.keys()), "name": x["item"]["name"], "uid": x["item"]["uid"][:8]} for x in ground])
say("   loose things lying here (the other kind of thing):", [e.name for e in objects.here(store, here, ws.minutes)])
say("   days before a ground entry vanishes:", inv.RULES["ground_days"], "| days before a loose thing fades:", objects.O.get("fade_days"),
    "| most loose things a place keeps:", objects.O.get("here_most") or objects.O.get("most") or [k for k in objects.O if "most" in k or "cap" in k])
```

### Its output

```text
scene set: committed | the doors: (False, 'The way to the doors is barred.') | the cellar links to: ['feature:trading_square:doors'] depth 1
== 1. the doors are barred; the cellar lies behind them
   walk to the doors: ('committed', [('note', 'The way to the doors is barred.')], 'spot=')
   walk to the cellar: ('committed', [], 'spot=feature:trading_square:wine_cellar')
== 2. the character's own gear
   worn: {'main_hand': 'copper longsword'}
   pack: [] 
   what an act can name here, by kind: ['part', 'road'] | rows: []
   any row that names a worn or packed thing: []
== 3. gear set down
   drop my 'copper longsword' (worn): committed | page: [('note', "You aren't carrying that.")]
      entries on the ground now: []
   no pack gear thing to try
   no pack good thing to try
   loose things lying here (the other kind of thing): []
   days before a ground entry vanishes: 3 | days before a loose thing fades: 30 | most loose things a place keeps: ['carried_most']
```
