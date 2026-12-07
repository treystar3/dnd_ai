# Stage 4 of doc 72 as code that ran: the two scratch builds

**What this is.** Everything typed into the scratch copies for the runs of `RUN.md` and the tests of `SUITE.md`,
and the nine scripts. It is a rehearsal and not a build: no feature number, no tests of its own, no fence. Where it
and doc 72 (sections 8 and 9) differ, that is a fault in doc 72 to report.

**The map.** `apply_s4.py` makes the copy of stage 4 whole and makes every edit. It appends `features_add.py` to
`engine/features.py`, replaces `move` in `engine/holding.py` with the one in `holding_add.py`, and writes
`placing.py` as a new file `engine/placing.py`. It appends `magic_sense_add.py` to `engine/magic_sense.py`.
`mk_apply_s4a.py` makes `apply_s4a.py` from it, which builds stage 4a alone and writes `placing_4a.py` as
`engine/placing.py`. The nine scripts follow.

## `apply_s4.py`: the edits of stage 4 whole

```python
"""Stage 4, REHEARSAL ONLY. Makes run/s4, a copy of the scratch build of B1 to B5 (run/tree), and types doc 73's design into it:
exact one-match replacements, three appended source files and three data files. Run from the folder that holds `tree` and `s4_src`."""
import io
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, DST, ADD = os.path.join(HERE, "tree"), os.path.join(HERE, "s4"), os.path.join(HERE, "s4_src")
if os.path.exists(DST):
    shutil.rmtree(DST)
shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))


def read(p):
    return io.open(p, encoding="utf-8", newline="").read().replace("\r\n", "\n")


def write(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)


DONE = [0]


def edit(rel, pairs, append=""):
    DONE[0] += len(pairs)
    p = os.path.join(DST, rel)
    s = read(p)
    for old, new, *count in pairs:
        want = count[0] if count else 1
        n = s.count(old)
        if n != want:
            print("NOT %d BUT %d in %s: %s" % (want, n, rel, old[:100].replace("\n", "\\n")))
            sys.exit(1)
        s = s.replace(old, new)
    write(p, s + append)
    print("ok", rel, len(pairs), "edits", "+ appended" if append else "")


# ---------------------------------------------------------------- data
edit("data/rules/features.yaml", [
    ('  lit:       {hours: 8,  shows: "lit",       undoes: [dark]}',
     '  lit:       {hours: 8,  shows: "lit",       undoes: [dark], held: optional}'),
    ('  barred:    {hours: 0,  shows: "barred",    shuts: true, undoes: []}',
     '  barred:    {hours: 0,  shows: "barred",    shuts: true, undoes: [], held: optional}'),
], append='''
# (stage 4, REHEARSAL ONLY) `held` on a state above: a thing set down may keep a part in that state (optional), or the state needs one
# (required). The lines for it: {part} the part's name; {shows} the state as told; {what} the thing. No verb has to agree with a name.
held:
  made: "{shows}: {part}. {what} keeps it so."
  freed: "No longer {shows}: {part}."
  still: "{what} is free. Still {shows}: {part}."
  again: "{shows} again: {part}."
  way: "The way through {part} is {shows}. {what} keeps it so."
  way_far: "The way through {part} is {shows} from the other side."
  sensed: "{what} is sensed, not seen: they do not know just where it lies or what it touches, and cannot reach it from where they stand."
''')
edit("data/rules/changes.yaml", [
    ("kinds: [person, part, object, road, condition, resource, tie, evidence]",
     "kinds: [person, part, object, road, condition, resource, tie, evidence, item]"),
    ("  moved:      {lands_on: [resource, object]}", "  moved:      {lands_on: [resource, object, item]}"),
])
write(os.path.join(DST, "data/rules/moves.yaml"), '''# REHEARSAL ONLY (scratch copy). Doc 72b section 4.1, with stage 4's pairs. line_at: the line when the thing is put at a part.
moves:
  - {from: hand, to: lying, line: "Left lying here: {what}.", line_at: "Left at {part}: {what}."}
  - {from: pack, to: ground, line: "Left here: {what}. Items left behind vanish after {days} days.", line_at: "Left at {part}: {what}."}
  - {from: worn, to: ground, line: "Left here: {what}. Items left behind vanish after {days} days.", line_at: "Left at {part}: {what}."}
  - {from: ground, to: ground, line: "Now lying apart: {what}.", line_at: "Now at {part}: {what}."}
  - {from: lying, to: lying, line: "Now lying apart: {what}.", line_at: "Now at {part}: {what}."}
  - {from: lying, to: hand, line: "Now in hand: {what}."}
  - {from: lying, to: pack, line: ""}
  - {from: ground, to: pack, line: "Now in the pack: {what}."}
''')
print("ok data/rules/moves.yaml written")

# ---------------------------------------------------------------- the parts of a place
edit("engine/features.py", [
    ('def now_of(e, minutes: int) -> dict[str, int]:\n'
     '    """(f395) What an attempt has made of this part that still holds: {state: until} (0: until something undoes it)."""\n'
     '    return {k: int(u) for k, u in (e.data.get("now") or {}).items() if k in F["becomes"] and (not u or int(u) > minutes)}\n\n\n',
     ''),
    ('    for k, until in now_of(e, minutes).items():\n        if F["becomes"][k].get("shuts"):',
     '    for k, until in plain_now(e, minutes).items():            # (stage 4) the part itself: a state a thing keeps shuts the way across\n'
     '        if F["becomes"][k].get("shuts"):'),
    ('    if e is None or spec is None and not closing:\n        return ""\n',
     '    if e is None or spec is None and not closing:\n        return ""\n'
     '    if spec is not None and causes(e):                           # (stage 4) what a thing keeps here is not hidden or undone by a ruling\n'
     '        for k, _, c in effective(ws.store, e, ws.minutes):\n'
     '            if c is not None and (becomes in F["becomes"][k].get("undoes", [])\n'
     '                                  or not spec.get("shows") and k in spec.get("undoes", [])):\n'
     '                return ""\n'),
    ('for k in now_of(e, ws.minutes) if F["becomes"][k].get("shows")',
     'for k, _, c in effective(ws.store, e, ws.minutes) if c is None and F["becomes"][k].get("shows")'),
    ('+ ("" if ok else f" Closed now: {why}"))\n    return out',
     '+ ("" if ok else f" Closed now: {why}") + kept_line(ws, ws.acting, e))      # (stage 4) what a thing keeps here\n    return out'),
], append=read(os.path.join(ADD, "features_add.py")))

# ---------------------------------------------------------------- loose things, and items on the ground
edit("engine/objects.py", [
    ('    displace(store, e)\n    _unmark(store, e)\n    if config.LODGING_AGREEMENTS and e.state == "broken":',
     '    displace(store, e)\n    _unmark(store, e)\n'
     '    for k in ("face", "placed", "holds_until"):                   # (stage 4) a thing picked up is at no part\n'
     '        e.data.pop(k, None)\n'
     '    e.data["part"] = ""\n'
     '    if config.LODGING_AGREEMENTS and e.state == "broken":'),
    ('    e.owner, e.place = "", place\n    e.data["touched"] = minute\n    entities.move(store, e, "here", minute, "set down")',
     '    if not ("physical_item" in e.data and getattr(store, "contract_pilot", False)):\n'
     '        e.data["part"] = ""                                       # (stage 4) set down at no part; the mover writes a position after\n'
     '    for k in ("face", "placed", "holds_until"):\n'
     '        e.data.pop(k, None)\n'
     '    e.owner, e.place = "", place\n    e.data["touched"] = minute\n    entities.move(store, e, "here", minute, "set down")'),
    ('    displace(store, e)\n    if to in ("gone", "destroyed"):\n        _unmark(store, e)\n',
     '    if to != "here":                                          # (stage 4) no longer as it was put: it keeps nothing, for good\n'
     '        e.data.pop("placed", None)\n'
     '        e.data.pop("holds_until", None)\n'
     '    displace(store, e)\n    if to in ("gone", "destroyed"):\n        _unmark(store, e)\n'),
    ('def _faded(e, now: int) -> bool:\n'
     '    return (not e.owner and e.data.get("made_by") != "authored"\n'
     '            and now - int(e.data.get("touched", e.since)) >= int(O["fade_days"]) * 1440)\n',
     'def keeps(d: dict, now: int) -> bool:\n'
     '    """(stage 4) Whether a thing set down is keeping a part in a state now: then it does not age, and the cap does not take it."""\n'
     '    until = d.get("holds_until")\n'
     '    return until is not None and (int(until) == 0 or int(until) > now)\n\n\n'
     'def _faded(e, now: int) -> bool:\n'
     '    if keeps(e.data, now):\n'
     '        return False\n'
     '    since = int(e.data.get("touched", e.since))\n'
     '    if e.data.get("holds_until"):                              # it kept a state that has run out: it ages from then\n'
     '        since = max(since, int(e.data["holds_until"]))\n'
     '    return not e.owner and e.data.get("made_by") != "authored" and now - since >= int(O["fade_days"]) * 1440\n'),
    ('            if not e.owner and e.data.get("made_by") != "authored"]\n    gone = [e for e in rows if _faded(e, minute) and e.ref != keep]',
     '            if not e.owner and e.data.get("made_by") != "authored" and not keeps(e.data, minute)]\n'
     '    gone = [e for e in rows if _faded(e, minute) and e.ref != keep]'),
    ('    return [e for e in here(ws.store, ws.player_of(actor_id).location, ws.minutes)\n'
     '            if "physical_item" not in e.data or physical_placement.item_here(ws, actor_id, e)]',
     '    from engine import holding\n'
     '    return [e for e in here(ws.store, ws.player_of(actor_id).location, ws.minutes)\n'
     '            if ("physical_item" not in e.data or physical_placement.item_here(ws, actor_id, e))\n'
     '            and holding.gets_to(ws, actor_id, e.data.get("part", ""), e.data.get("face", ""))]   # (stage 4) a face they can get to'),
])
edit("engine/objects.py", [
    ('    out = []\n    for e in here(store, place, now):\n        if "physical_item" in e.data:\n',
     '    out = []\n    from engine import holding\n    for e in here(store, place, now):\n'
     '        if viewer is not None and not holding.gets_to(viewer, viewer.acting, e.data.get("part", ""), e.data.get("face", "")):\n'
     '            continue                                              # (stage 4) it lies where this character is not\n'
     '        if "physical_item" in e.data:\n'),
    ('''out.append(e.name + (f" ({condition})" if condition else "") + (f": {e.data['what']}" if e.data.get("what") else ""))''',
     '''at = store.load_entity(e.data["part"]) if e.data.get("part") else None      # (stage 4) where it is
            out.append(e.name + (f" ({condition})" if condition else "") + (f": {e.data['what']}" if e.data.get("what") else "")
                       + (f" (at {at.name})" if at is not None else ""))'''),
])
edit("engine/inventory.py", [
    ('    state.ground = [g for g in state.ground if now - g["minute"] < limit]',
     '    from engine import objects\n'
     '    state.ground = [g for g in state.ground                      # (stage 4) a thing keeping a part in a state does not age\n'
     '                    if objects.keeps(g, now)\n'
     '                    or now - (max(g["minute"], int(g["holds_until"])) if g.get("holds_until") else g["minute"]) < limit]'),
    ('def leave_on_ground(state, item: Item, now: int) -> None:', 'def leave_on_ground(state, item: Item, now: int, pos: dict | None = None) -> None:'),
    ('    state.ground.append({"item": item.model_dump(), "minute": now})',
     '    state.ground.append({"item": item.model_dump(), "minute": now, **(pos or {})})'),
])

# ---------------------------------------------------------------- the mover
p = os.path.join(DST, "engine/holding.py")
s = read(p)
a, b = s.index("\ndef move("), s.index("\n# ---------------------------------------------------------------- B4: binding")
s = s[:a] + "\n# (stage 4) `move` is at the end of this file, with the position it now carries.\n" + s[b:]
write(p, s)
edit("engine/holding.py", [
    ('PAIRS = {("hand", "lying"): ("what",), ("pack", "ground"): ("what", "days"), ("lying", "hand"): ("what",),\n'
     '         ("lying", "pack"): None, ("ground", "pack"): ("what",)}',
     'PAIRS = {("hand", "lying"): ("what", "part"), ("pack", "ground"): ("what", "days", "part"), ("worn", "ground"): ("what", "days", "part"),\n'
     '         ("ground", "ground"): ("what", "part"), ("lying", "lying"): ("what", "part"), ("lying", "hand"): ("what",),\n'
     '         ("lying", "pack"): None, ("ground", "pack"): ("what",)}'),
    ('        line = r.get("line") or ""\n', '        line = (r.get("line") or "") + (r.get("line_at") or "")\n'),
    ('def bind(ws, actor_id: str, kind: str, item, text: str, among) -> Bound:',
     'def bind(ws, actor_id: str, kind: str, item, text: str, among, only=None) -> Bound:'),
    ('    refs = reach(ws, actor_id, among)\n    refs = [r for r in refs if key(r) in just]',
     '    refs = [r for r in reach(ws, actor_id, among) if only is None or only(r)]   # (stage 4) only: a test each thing must pass\n'
     '    refs = [r for r in refs if key(r) in just]'),
    ('def line_of(rule, **facts) -> str:\n    return rule["line"].format(**facts) if rule["line"] else ""',
     'def line_of(rule, at: bool = False, **facts) -> str:\n'
     '    text = (rule.get("line_at") if at else "") or rule["line"]\n'
     '    return text.format(**facts) if text else ""'),
], append=read(os.path.join(ADD, "holding_add.py")) + '''

def told_of(ws, actor_id: str, part) -> str:
    """What a thing keeps at this part, in the words this character's side can know: for the list an act's model is shown."""
    from engine import features
    out = []
    for k, _, c in (features.effective(ws.store, part, ws.minutes) if features.causes(part) else []):
        if c is None:
            continue
        shows = cap(features.F["becomes"][k]["shows"])
        piece = (f" {shows}: {objects.name_of(c['what'])} keeps it so." if gets_to(ws, actor_id, part.ref, c["face"])
                 else f" {shows} from the other side.")
        if piece not in out:                                      # the same ending is not said twice
            out.append(piece)
    return "".join(out)
''')
shutil.copy(os.path.join(ADD, "placing.py"), os.path.join(DST, "engine/placing.py"))
print("ok engine/placing.py written")

# ---------------------------------------------------------------- the act
edit("llm/contracts.py", [
    ('    needs: list[int] = []\n    label: str = ""\n\n\nclass PlaceEffect(BaseModel):',
     '    needs: list[int] = []\n    label: str = ""\n'
     '    held_by: str = ""                              # (stage 4) the code of the thing that keeps this state in place, when one does\n'
     '\n\nclass PlaceEffect(BaseModel):'),
    ('            ch.who, ch.about, ch.to = code(ch.who), code(ch.about), code(ch.to)\n',
     '            ch.who, ch.about, ch.to = code(ch.who), code(ch.about), code(ch.to)\n'
     '            ch.held_by = code(ch.held_by)\n'),
    ('for x in (ch.target, ch.who, ch.about, ch.to) if codes and x and x not in codes]',
     'for x in (ch.target, ch.who, ch.about, ch.to, ch.held_by) if codes and x and x not in codes]'),
])
edit("engine/act.py", [
    ('                objects.change(ws.store, e, "broken", ws.minutes, "gave way")\n',
     '                from engine import holding\n'
     '                was = holding.position(ws.store, "lying", e.place, e.ref)\n'
     '                objects.change(ws.store, e, "broken", ws.minutes, "gave way")\n'
     '                if was is not None:                          # (stage 4) what it kept in place is over; its row says so\n'
     '                    holding.released(ws, actor_id, "lying", e.place, e.ref, was[2])\n'),
    ('        out += [x for x in (ch.target, ch.who, ch.about, ch.to) if x]', '        out += [x for x in (ch.target, ch.who, ch.about, ch.to, ch.held_by) if x]'),
    ('for k in ("target", "who", "about", "to"):', 'for k in ("target", "who", "about", "to", "held_by"):', 2),
    ('"maxItems": int(A["most_changes"])}, "label": text("label")}\n',
     '"maxItems": int(A["most_changes"])}, "label": text("label")}\n'
     '        props["held_by"] = (enum(kinds.get("object", []) + kinds.get("item", [])) if how == "state"      # (stage 4) what keeps a state\n'
     '                            else {"type": "string", "maxLength": 0})\n'),
    ('    T = targets.targets_for(ws, actor_id)\n    road = offered = None\n',
     '    T = targets.targets_for(ws, actor_id, text)             # (stage 4) with the gear the line speaks of\n    road = offered = None\n'),
    ('    v = validate(ws, actor_id, T, r, body.reading(ws, actor_id, body_source), source=text if not put else None)\n',
     '    from engine import placing\n'
     '    v = validate(ws, actor_id, T, r, body.reading(ws, actor_id, body_source), source=text if not put else None)\n'
     '    if v.ok:\n'
     '        v.ruling = placing.no_roll(T, v.ruling)             # (stage 4) how hard is the engine\'s, over the changes that stand\n'),
    ('        if t is None:\n            why = "no such target"\n        elif not targets.lands_on(ch.becomes, t.kind):',
     '        from engine import placing\n'
     '        staged = "" if t is None else placing.check(ws, actor_id, T, ch, t, source)   # (stage 4) a thing put at a part; a state it keeps\n'
     '        if staged and set(ch.needs) & gone:\n'
     '            why = "it needs a change that did not hold"\n'
     '        elif staged:\n'
     '            why = "" if staged == "ok" else staged\n'
     '        elif t is None:\n            why = "no such target"\n        elif not targets.lands_on(ch.becomes, t.kind):'),
    ('            why = "it only half worked" if ch.becomes != "state" else',
     '            why = "it only half worked" if ch.becomes != "state" or ch.held_by else'),
    ('check: str = "", *, effects=None, applied=None) -> list[str]:\n    \"\"\"Each checked change written',
     'check: str = "", *, effects=None, applied=None, receipts=None) -> list[str]:\n    \"\"\"Each checked change written'),
    ('    applied = []\n    told = apply(ws, actor_id, T, local, degree, check=r.stakes.check, effects=effects, applied=applied) if local else []\n',
     '    applied = []\n    receipts = []                                            # (stage 4) what a receipt has already said on the page\n'
     '    told = apply(ws, actor_id, T, local, degree, check=r.stakes.check, effects=effects, applied=applied, receipts=receipts) if local else []\n'),
    ('            if told or made:\n                console.note(" ".join(told + made))\n',
     '            if told or made:\n'
     '                unsaid = [x for x in told if x not in receipts] + made   # (stage 4) a receipt has said the rest\n'
     '                if unsaid:\n'
     '                    console.note(" ".join(unsaid))\n'),
    ('    told: list[str] = []\n    sits: dict[str, list] = {}\n    for ch in changes:\n        t = T.get(ch.target)\n        if t is None:\n            continue\n',
     '    told: list[str] = []\n    sits: dict[str, list] = {}\n'
     '    from engine import holding, placing\n'
     '    done: dict = {}                                          # (stage 4) the thing a change put somewhere: its transfer\n'
     '    for ch in changes:\n        t = T.get(ch.target)\n        if t is None:\n            continue\n'),
    ('            word = feature_state(ch)\n            said = features.change(ws, e, word, degree) if e is not None and word else ""\n',
     '            word = feature_state(ch)\n'
     '            if ch.held_by:                                   # (stage 4) the placing first; the cause only on a placing that came off\n'
     '                said = placing.hold(ws, actor_id, T, ch, e, word, done) if e is not None and word else ""\n'
     '                if said and receipts is not None:\n'
     '                    receipts.append(said)\n'
     '            else:\n'
     '                said = features.change(ws, e, word, degree) if e is not None and word else ""\n'),
    ('        elif t.kind == "object":\n            e = store.load_entity(t.ref)\n            if e is None:\n                continue\n',
     '        elif ch.becomes == "moved" and t.kind in ("item", "object"):     # (stage 4) put at a part by the mover, from wherever it is\n'
     '            tr = placing.put(ws, actor_id, T, ch, done)\n'
     '            if tr is not None and tr.status == "all":\n'
     '                told.append(placing.said_put(T, ch))\n'
     '                if receipts is not None:\n'
     '                    receipts.append(told[-1])\n'
     '        elif t.kind == "object":\n            e = store.load_entity(t.ref)\n            if e is None:\n                continue\n'),
    ('                    proof = objects.change(store, e, to, ws.minutes, "an act", actor_id=actor_id, effect=ch.becomes)\n',
     '                    was = holding.position(store, "lying", e.place, e.ref)\n'
     '                    proof = objects.change(store, e, to, ws.minutes, "an act", actor_id=actor_id, effect=ch.becomes)\n'
     '                    if was is not None:                      # (stage 4) what it kept in place is over, and is told\n'
     '                        freed = [row["say"] for row in holding.released(ws, actor_id, "lying", e.place, e.ref, was[2])]\n'
     '                        told += freed\n'
     '                        if receipts is not None:\n'
     '                            receipts.extend(freed)\n'),
])

# ---------------------------------------------------------------- what an act can name
edit("engine/targets.py", [
    ('def targets_for(ws, actor_id: str) -> Targets:', 'def targets_for(ws, actor_id: str, line: str = "") -> Targets:'),
    ('    from engine import features, objects, presence, pulse, road_rescue, roads, situation_parts\n',
     '    from engine import features, holding, objects, presence, pulse, road_rescue, roads, situation_parts\n'),
    ('        now = sorted(features.now_of(e, ws.minutes))\n', '        now = sorted(features.now_of(e, ws.minutes, store))\n'),
    ('''f"{e.name}: {e.data.get('what', '')}".rstrip(": "), state=_state(e.state, ",".join(now))))''',
     '''f"{e.name}: {e.data.get('what', '')}".rstrip(": ") + holding.told_of(ws, actor_id, e),
                          state=_state(e.state, ",".join(now))))                    # (stage 4) with what a thing keeps here'''),
    ('''        said = [x for x in (e.data.get("what", ""), objects.condition_of(e), how) if x]\n''',
     '''        at = store.load_entity(e.data["part"]) if e.state == "here" and e.data.get("part") else None     # (stage 4) where it is
        said = [x for x in (e.data.get("what", ""), objects.condition_of(e), how, f"at {at.name}" if at is not None else "") if x]\n'''),
    ('state=_state(e.state, e.owner, instance),\n', 'state=_state(e.state, e.owner, instance, e.data.get("part"), e.data.get("face"), e.data.get("placed")),\n'),
    ('    town = pulse.town_of(world, place) if place in world.places else ""\n',
     '''    spoken = holding.words(line)                              # (stage 4) the character's own gear, and gear lying here, that the line speaks of
    k = 0
    for r in (holding.reach(ws, actor_id, ("worn", "pack", "ground")) if spoken else []):
        if not spoken & (holding.words(r.name) | holding.words(r.extra)):
            continue
        pos = holding.position(store, "ground", place, r.id) if r.store == "ground" else None
        if r.store == "ground" and not holding.gets_to(ws, actor_id, pos[0], pos[1]):
            continue
        at = store.load_entity(pos[0]) if pos and pos[0] else None
        where = (f"worn, {r.slot.replace('_', ' ')}" if r.store == "worn" else "in your pack" if r.store == "pack"
                 else f"on the ground, at {at.name}" if at is not None else "on the ground")
        k += 1
        out.append(Target(f"i{k}", "item", f"item:{r.store}:{r.id}", f"{r.name} ({where})", state=_state(r.store, *(pos or ()))))
    town = pulse.town_of(world, place) if place in world.places else ""\n'''),
])

# ---------------------------------------------------------------- walking, and picking up
edit("scenes/part_actions.py", [
    ('    def walk_to_part(self, e) -> str:\n        ok, why = features.open_now(e, self.minutes)\n        if not ok:\n',
     '    def walk_to_part(self, e) -> str:\n        ok, why = features.open_now(e, self.minutes)\n'
     '        if ok:                                               # (stage 4) the way there: no shut part entered, no shut way crossed\n'
     '            me = self.player_of(self.acting)\n'
     '            ok, stopped, blocker = features.route(self.store, me.location, self.minutes, me.spot or "", e.ref)\n'
     '            if not ok and blocker is not None:\n'
     '                why = features.blocked_line(self, self.acting, blocker)\n'
     '                at = self.store.load_entity(stopped) if stopped else None\n'
     '                if at is not None and at.ref != me.spot and features.open_now(at, self.minutes)[0]:   # never up to a part shut in itself\n'
     '                    self.advance(features.F["budget"]["step_minutes"])\n'
     '                    self.reach_part(at)                      # they come up to what stops them, on their own side\n'
     '            elif not ok:\n'
     '                why = features.F["refused"]["unknown"]\n'
     '        if not ok:\n'),
    ('            ledger.add("closed", ref=e.ref, say=why)\n            self.halted = True\n            return ""\n        self.end_conversation()',
     '            ledger.add("closed", of=self.acting, ref=e.ref, say=why)     # (stage 4) whose walk was stopped\n'
     '            self.halted = True\n            return ""\n        self.end_conversation()'),
])
edit("scenes/inventory_actions.py", [
    ('            inv.leave_on_ground(state, leftover, self.minutes)\n',
     '            from engine import holding                        # (stage 4) what did not fit lies where they stand\n'
     '            inv.leave_on_ground(state, leftover, self.minutes, holding.where(self, self.acting))\n'),
    ('    def on_pick_up(self, intent, text: str) -> None:\n', '    def on_pick_up(self, intent, text: str, *, chosen=None) -> None:\n'),
    ('        return inv.ground_items(self.store.load_place(self.player.location), self.minutes)\n',
     '        from engine import holding                            # (stage 4) only what this character is with\n'
     '        here = self.player.location\n'
     '        return [i for i in inv.ground_items(self.store.load_place(here), self.minutes)\n'
     '                if holding.gets_to(self, self.acting, *(holding.position(self.store, "ground", here, i.uid) or ("", "", 0))[:2])]\n'
     '\n'
     '    def ground_lines(self) -> list[str]:\n'
     '        """(stage 4) What lies on the ground here that this character can see, each with where it is."""\n'
     '        from engine import holding\n'
     '        out = []\n'
     '        for i in self.ground_here():\n'
     '            pos = holding.position(self.store, "ground", self.player.location, i.uid)\n'
     '            part = self.store.load_entity(pos[0]) if pos and pos[0] else None\n'
     '            out.append(inv.label(i) + (f" (at {part.name})" if part is not None else ""))\n'
     '        return out\n'),
    ('        state = self.store.load_place(self.player.location)\n        item = inv.pick_up(state, intent.item or text, self.minutes)\n',
     '        from engine import holding, objects                   # (stage 4) on the mover: what this character can get to, nothing else\n'
     '        seen = lambda r: holding.in_view(self, self.acting, r)\n'
     '        ref = chosen\n'
     '        if ref is None:\n'
     '            ref = holding.bind(self, self.acting, "pick_up", intent.item, text, among=("ground", "lying"), only=seen).ref\n'
     '        if ref is not None:\n'
     '            if ref.store == "lying" and "physical_item" in ref.thing.data:    # the pilot\'s thing: refused in private, as today\n'
     '                from engine import physical_placement\n'
     '                self.refuse_for(self.acting, physical_placement.refusal()["text"], private=True)\n'
     '                return\n'
     '            good = ref.store == "lying" and inv.is_good(ref.name) in inv.GOODS\n'
     '            to = "pack" if ref.store == "ground" or good else "hand"\n'
     '            t = holding.move(self, self.acting, ref, to, n=1, room=self.pack_slots() if to == "pack" else None)\n'
     '            if t.status == "none":\n'
     '                self.failed(self.acting, why=t.why)\n'
     '                if t.why == "heavy":                          # told as today tells it\n'
     '                    self.narrate(f"The player tries to lift {ref.name}, but it is far too heavy to carry off; it stays where it lies.", text)\n'
     '                elif t.why == "full":\n'
     '                    held = ", ".join(o.name for o in objects.carried(self.store, self.acting))\n'
     '                    self.narrate(f"The player\'s hands are already full ({held}); {ref.name} stays where it lies.", text)\n'
     '                elif t.why != "no_room":                      # the mover has said that one itself\n'
     '                    self.refuse("You cannot get to that from here.")\n'
     '                return\n'
     '            freed = " ".join(r["shown"] for r in t.rows if r.get("to") == "freed")     # what taking it ended, for the telling\n'
     '            how = " and carries it" if to == "hand" else ""       # in the hand, not the pack: as today tells it\n'
     '            what = ref.name if ref.store == "lying" else next((r["facts"]["what"] for r in t.rows if r["kind"] == "gained"), ref.name)\n'
     '            self.narrate(f"The player picks up {what}{how}." + (" " + freed if freed else ""), text)\n'
     '            return\n'
     '        named = (intent.item or "").strip()\n'
     '        hidden = [r for r in holding.reach(self, self.acting, ("ground", "lying")) if not seen(r)]\n'
     '        if holding.resolve(hidden, named or text, whole_words=not named).ref is not None:\n'
     '            self.refuse("Nothing of that kind is within your reach here.")   # it lies where they cannot get to: not said where\n'
     '            return\n'
     '        state, item = None, None\n'),
    ('        if not item and self.take_object(intent.item or text, text):\n            return                                           # (f592) a thing lying here, made real by a ruling\n',
     ''),
])
edit("scenes/road_actions.py", [
    ('            inv.leave_on_ground(state, prize, self.minutes)\n',
     '            from engine import holding                        # (stage 4) a find lies where they stand\n'
     '            inv.leave_on_ground(state, prize, self.minutes, holding.where(self, self.acting))\n'),
])
edit("engine/purchase_writes.py", [
    ('            inventory.leave_on_ground(at, overflow, self.minute)\n',
     '            from engine import holding                        # (stage 4) what the pack could not hold lies where the buyer stands\n'
     '            inventory.leave_on_ground(at, overflow, self.minute, holding.spot_pos(store, buyer))\n'),
])
edit("engine/battlefield_builder.py", [
    ('features.now_of(part, ws.minutes)', 'features.now_of(part, ws.minutes, ws.store)'),
])
edit("engine/road_rescue.py", [
    ('features.now_of(feature, ws.minutes)', 'features.now_of(feature, ws.minutes, ws.store)'),
])
edit("scenes/part_actions.py", [
    ('    def reach_part(self, e):\n',
     '    def stopped_leaving(self) -> bool:\n'
     '        """(stage 4) Ordinary travel needs a way out of the place: True, with the refusal said, when a way a thing keeps\n'
     '        shut stands between this character and every way out."""\n'
     '        me = self.player_of(self.acting)\n'
     '        ok, part = features.way_out(self.store, me.location, self.minutes, me.spot or "")\n'
     '        if ok:\n'
     '            return False\n'
     '        why = features.blocked_line(self, self.acting, ("way", part))\n'
     '        console.note(why)\n'
     '        ledger.add("closed", of=self.acting, ref=part.ref, say=why)\n'
     '        self.halted = True\n'
     '        return True\n'
     '\n'
     '    def reach_part(self, e):\n'),
])
edit("scenes/world.py", [
    ('        found = self.world.path(self.player.location, dest) if dest in self.world.places else None\n',
     '        if not already and self.stopped_leaving():           # (stage 4) setting out: before any road time or encounter\n'
     '            return\n'
     '        found = self.world.path(self.player.location, dest) if dest in self.world.places else None\n'),
])
edit("scenes/explore_actions.py", [
    ('        seek = (intent.seek or intent.destination or text).strip()\n',
     '        if self.stopped_leaving():                           # (stage 4) searching beyond the place is leaving it\n'
     '            return\n'
     '        seek = (intent.seek or intent.destination or text).strip()\n'),
])
edit("scenes/exit_actions.py", [
    ('        fork = gp["fork_minutes"]\n        if shared_road.active(self):\n',
     '        if self.stopped_leaving():                           # (stage 4) setting out: before the walk to the fork\n'
     '            return\n'
     '        fork = gp["fork_minutes"]\n        if shared_road.active(self):\n'),
])
edit("scenes/field_actions.py", [
    ('        result = f"You sense magic coming from {places}." if places else "You sense no active magic nearby."\n'
     '        console.note(result)\n'
     '        return result\n',
     '        result = f"You sense magic coming from {places}." if places else "You sense no active magic nearby."\n'
     '        console.note(result)\n'
     '        from engine import features, holding, magic_sense\n'
     '        apart = magic_sense.apart(self, self.acting)         # (stage 4) sensed across a way a thing keeps shut:\n'
     '        if apart:                                            # the narrator is told what the sense does not tell\n'
     '            return result + " " + " ".join(features.H["sensed"].format(what=holding.cap(x)) for x in apart)\n'
     '        return result\n'),
])
# ---------------------------------------------------------------- the review of 2026-12-04 (round 12)
edit("engine/holding.py", [
    ('    slot: str = field(compare=False, default="")\n',
     '    slot: str = field(compare=False, default="")\n'
     '    at: str = field(compare=False, default="")          # (stage 4) the part a thing set down lies at, for ground and lying\n'
     '    where: str = field(compare=False, default="")       # (stage 4) that part\'s name\n'),
    ('        if not shared:\n            continue\n        full = bool(own) and own <= asked\n',
     '        if not shared:\n            continue\n'
     '        shared |= {w for w in asked if w in words(r.where)}   # (stage 4) where it lies counts, beside a word of its own\n'
     '        full = bool(own) and own <= asked\n'),
    ('            and (inventory.interchangeable_lots(a.thing, b.thing) or inventory.alike(a.thing, b.thing)))\n',
     '            and (inventory.interchangeable_lots(a.thing, b.thing) or inventory.alike(a.thing, b.thing)) and a.at == b.at)\n'),
    ('                    for e in objects.here(ws.store, player.location, ws.minutes)]\n    return out\n',
     '                    for e in objects.here(ws.store, player.location, ws.minutes)]\n'
     '    return [with_place(ws.store, r) for r in out]          # (stage 4) where a thing set down lies\n'),
])
edit("engine/objects.py", [
    ('def make(store, place: str, name: str, what: str = "", made_by: str = "ruled", minute: int = 0, part: str = "", owner: str = "",\n',
     'def _instance(store) -> int:\n'
     '    """(stage 4) The instance number every loose thing is made with: a ref can be used again once a thing is gone, this cannot."""\n'
     '    with store.transaction():\n'
     '        return store.next_object_incarnation()\n'
     '\n\n'
     'def make(store, place: str, name: str, what: str = "", made_by: str = "ruled", minute: int = 0, part: str = "", owner: str = "",\n'),
    ('"touched": minute, "how": made_by, "mark": mark})\n',
     '"touched": minute, "how": made_by, "mark": mark, "instance": _instance(store)})\n'),
])
edit("scenes/world_prompts.py", [
    ('habits: list[str] = (), exemplars: str = "", in_view: list[str] = ()) -> str:\n',
     'habits: list[str] = (), exemplars: str = "", in_view: list[str] = (), parts_shut: bool = False) -> str:\n'),
    ('        + (("THE PARTS OF THIS PLACE (real: the player can go to each; name no other part of it):\\n"',
     '        + ((("THE PARTS OF THIS PLACE (real: the player knows of each; name no other part of it):\\n" if parts_shut else '
     '"THE PARTS OF THIS PLACE (real: the player can go to each; name no other part of it):\\n")'),
])
edit("scenes/world.py", [
    ('                                       parts=features.lines(self),                                  # (f394) the parts of this place, real\n',
     '                                       parts=features.lines(self),                                  # (f394) the parts of this place, real\n'
     '                                       parts_shut=features.shut_here(self.store, self.player_of(self.acting).location, self.minutes),\n'),
])
edit("scenes/inventory_actions.py", [
    ('            ref = holding.bind(self, self.acting, "pick_up", intent.item, text, among=("ground", "lying"), only=seen).ref\n'
     '        if ref is not None:\n',
     '            b = holding.bind(self, self.acting, "pick_up", intent.item, text, among=("ground", "lying"), only=seen)\n'
     '            ref = b.ref\n'
     '            if ref is not None and b.also and len({r.at for r in (ref,) + tuple(b.also)}) > 1:      # (stage 4) a tie across places\n'
     '                where = lambda r: objects.name_of(r.name) + (" at " + self.store.load_entity(r.at).name if r.at else " in the open")\n'
     '                self.refuse("Which one: " + ", or ".join(where(r) for r in (ref,) + tuple(b.also)) + "?")\n'
     '                return\n'
     '        if ref is not None:\n'),
    ('                elif t.why != "no_room":                      # the mover has said that one itself\n'
     '                    self.refuse("You cannot get to that from here.")\n',
     '                elif t.why != "no_room":                      # the mover has said that one itself\n'
     '                    self.refuse("You cannot get to that from here.")\n'
     '                elif not t.rows:                             # (stage 4) a loose good the pack cannot take: no row has said it\n'
     '                    console.note(f"No room in your pack, so you leave {objects.name_of(ref.name)} where it lies.")\n'),
])
# ---------------------------------------------------------------- a review handoff of 2026-12-04 (round 14)
edit("engine/holding.py", [
    ('    where: str = field(compare=False, default="")       # (stage 4) that part\'s name\n',
     '    where: str = field(compare=False, default="")       # (stage 4) that part\'s name, and what it keeps it in\n'
     '    holds: bool = field(compare=False, default=False)   # (stage 4) it keeps that part in a state now\n'),
    ('and a.at == b.at)\n', 'and a.at == b.at and not a.holds and not b.holds)\n'),
    ('    return [with_place(ws.store, r) for r in out]', '    return [with_place(ws.store, r, ws.minutes) for r in out]'),
    ('        rank = (1 if full else 0, len(own) if full else 0, len(shared))\n',
     '        rank = (1 if full else 0, len(own) if full else 0, len(shared), 0 if r.holds else 1)   # (stage 4) a holder last\n'),
])
edit("data/rules/features.yaml", [
    ('undoes: [dark], held: optional}', 'undoes: [dark], held: optional, kept_by: light}'),
    ('shuts: true, undoes: [], held: optional}', 'shuts: true, undoes: [], held: optional, kept_by: brace}'),
], append="# (stage 4) what can keep a part in a state held: a state's kept_by names a list here, matched against the thing's own words\n"
          "keepers:\n"
          "  light: [torch, lantern, candle, brazier, lamp]\n"
          "  brace: [staff, quarterstaff, runestaff, pole, spear, pike, halberd, glaive, plank, beam, bar, rod, oar, broom, crowbar, branch,\n"
          "          log, post, stave, club, cudgel]\n")
edit("scenes/part_actions.py", [
    ('                why = features.blocked_line(self, self.acting, blocker)\n'
     '                at = self.store.load_entity(stopped) if stopped else None\n'
     '                if at is not None and at.ref != me.spot and features.open_now(at, self.minutes)[0]:   # never up to a part shut in itself\n'
     '                    self.advance(features.F["budget"]["step_minutes"])\n'
     '                    self.reach_part(at)                      # they come up to what stops them, on their own side\n',
     '                at = self.store.load_entity(stopped) if stopped else None\n'
     '                if at is not None and at.ref != me.spot and features.open_now(at, self.minutes)[0]:   # never up to a part shut in itself\n'
     '                    self.advance(features.F["budget"]["step_minutes"])\n'
     '                    self.reach_part(at)                      # they come up to what stops them, on their own side\n'
     '                why = features.blocked_line(self, self.acting, blocker)     # (stage 4) told from where they now stand\n'),
])
edit("scenes/inventory_actions.py", [
    ('                where = lambda r: objects.name_of(r.name) + (" at " + self.store.load_entity(r.at).name if r.at else " in the open")\n',
     '                where = lambda r: objects.name_of(r.name) + (" that keeps " + holding.kept_words(self.store, r, self.minutes) if r.holds\n'
     '                                                             else " at " + self.store.load_entity(r.at).name if r.at else " in the open")\n'),
    ('            inv.leave_on_ground(state, leftover, self.minutes, holding.where(self, self.acting))\n',
     '            if any(g["item"]["uid"] == leftover.uid for g in state.ground):     # (stage 4) one id, one pile: this one a fresh id\n'
     '                from engine import streams\n'
     '                taken = {g["item"]["uid"] for g in state.ground}\n'
     '                uid = streams.new_id(10)\n'
     '                while uid in taken:\n'
     '                    uid = streams.new_id(10)\n'
     '                leftover = leftover.model_copy(update={"uid": uid})\n'
     '            inv.leave_on_ground(state, leftover, self.minutes, holding.where(self, self.acting))\n'),
])
edit("engine/magic_sense.py", [], append=read(os.path.join(ADD, "magic_sense_add.py")))
io.open(os.path.join(HERE, "s4_count.txt"), "w").write(str(DONE[0]))
edit("scenes/world.py", [
    ('[inv.label(i) for i in self.ground_here()] + self.lying_here()', 'self.ground_lines() + self.lying_here()', 2),
])
print("stage 4 typed into", DST, "|", DONE[0], "replacements")
```

## `mk_apply_s4a.py`: what stage 4a alone leaves out

```python
"""Makes apply_s4a.py from apply_s4.py: stage 4a alone. What changes a model's request, or lets a ruling reach the placing, is left
out: the contract's field, the grammar, the kind `item`, gear in the act's list, the act's checks and its applying. Run in run/."""
import io

s = io.open("apply_s4.py", encoding="utf-8", newline="").read().replace("\r\n", "\n")


def cut(text, start, end, put=""):
    a = text.index(start)
    b = text.index(end, a)
    return text[:a] + put + text[b:]


def once(text, old, new):
    assert text.count(old) == 1, (old[:70], text.count(old))
    return text.replace(old, new)


s = once(s, 'os.path.join(HERE, "s4"), os.path.join(HERE, "s4_src")', 'os.path.join(HERE, "s4a"), os.path.join(HERE, "s4_src")')
s = cut(s, 'edit("data/rules/changes.yaml", [', 'write(os.path.join(DST, "data/rules/moves.yaml")')
s = once(s, 'shutil.copy(os.path.join(ADD, "placing.py"), os.path.join(DST, "engine/placing.py"))',
         'shutil.copy(os.path.join(ADD, "placing_4a.py"), os.path.join(DST, "engine/placing.py"))')
ACT = '''# ---------------------------------------------------------------- the act (4a: one call, where an act breaks or hides a thing)
edit("engine/act.py", [
    ('                    proof = objects.change(store, e, to, ws.minutes, "an act", actor_id=actor_id, effect=ch.becomes)\\n',
     '                    from engine import holding\\n'
     '                    was = holding.position(store, "lying", e.place, e.ref)\\n'
     '                    proof = objects.change(store, e, to, ws.minutes, "an act", actor_id=actor_id, effect=ch.becomes)\\n'
     '                    if was is not None:                      # (stage 4) what it kept in place is over; its row says so\\n'
     '                        holding.released(ws, actor_id, "lying", e.place, e.ref, was[2])\\n'),
    ('                objects.change(ws.store, e, "broken", ws.minutes, "gave way")\\n',
     '                from engine import holding\\n'
     '                was = holding.position(ws.store, "lying", e.place, e.ref)\\n'
     '                objects.change(ws.store, e, "broken", ws.minutes, "gave way")\\n'
     '                if was is not None:                          # (stage 4) what it kept in place is over; its row says so\\n'
     '                    holding.released(ws, actor_id, "lying", e.place, e.ref, was[2])\\n'),
    ('                objects.displace(store, e)\\n'
     '                e.data["part"], e.data["touched"] = to.ref, int(ws.minutes)\\n'
     '                store.save_entity(e)\\n',
     '                from engine import holding\\n'
     '                was = holding.position(store, "lying", e.place, e.ref)\\n'
     '                objects.displace(store, e)\\n'
     '                e.data["part"], e.data["touched"] = to.ref, int(ws.minutes)\\n'
     '                for k in ("face", "placed", "holds_until"):      # (stage 4) today\\'s own move: no longer as it was put\\n'
     '                    e.data.pop(k, None)\\n'
     '                store.save_entity(e)\\n'
     '                if was is not None:\\n'
     '                    holding.released(ws, actor_id, "lying", e.place, e.ref, was[2])\\n'),
])

'''
s = cut(s, '# ---------------------------------------------------------------- the act\n',
        '# ---------------------------------------------------------------- what an act can name\n', ACT)
s = once(s, "    ('def targets_for(ws, actor_id: str) -> Targets:', 'def targets_for(ws, actor_id: str, line: str = \"\") -> Targets:'),\n", "")
s = cut(s, "    ('    town = pulse.town_of(world, place) if place in world.places else \"\"\\n',\n", "])\n\n# ---------------------------------------------------------------- walking, and picking up")
s = once(s, '"s4_count.txt"', '"s4a_count.txt"')
io.open("apply_s4a.py", "w", encoding="utf-8", newline="").write(s)
print("ok apply_s4a.py")
```

## `features_add.py`: appended to `engine/features.py` (both builds)

```python
# ---------- (stage 4, REHEARSAL ONLY) what a thing set down keeps in place, and the two sides of a part

FIELD = "sustained"          # on a part: the causes a thing set down keeps in place. Never the string field "holds" (what a part holds).
HUB = ""                     # the open place: where a character with no spot stands
H = F["held"]                # the lines (features.yaml held)


def _store(store):
    if store is not None:
        return store
    from engine import actor
    return actor.current().clock._store


def causes(e) -> list:
    return list(e.data.get(FIELD) or [])


def plain_now(e, minutes: int) -> dict[str, int]:
    """The states written on the part itself that still hold: {state: until} (0: until something undoes it). No cause is read."""
    return {k: int(u) for k, u in (e.data.get("now") or {}).items() if k in F["becomes"] and (not u or int(u) > minutes)}


def live(store, e, minutes: int) -> list:
    """Every cause that keeps this part in a state now: (state, until, cause), the cause None for a plain state of data['now']."""
    from engine import holding
    out = [(k, u, None) for k, u in plain_now(e, minutes).items()]
    for c in causes(e):
        if c.get("until") and int(c["until"]) <= minutes:
            continue
        if holding.stands(store, c, e):
            out.append((c["state"], int(c.get("until") or 0), c))
    return out


def effective(store, e, minutes: int) -> list:
    """The causes that count now: a state a thing keeps in place masks the plain states it undoes, for as long as it stands."""
    rows = live(store, e, minutes)
    masked = {u for k, _, c in rows if c is not None for u in F["becomes"][k].get("undoes", [])}
    return [(k, u, c) for k, u, c in rows if c is not None or k not in masked]


def now_of(e, minutes: int, store=None) -> dict[str, int]:
    """(f395; stage 4) What this part is now: {state: until}. A part with causes needs the store, to see whether each still stands."""
    if not causes(e):
        return plain_now(e, minutes)
    out: dict[str, int] = {}
    for k, u, _ in effective(_store(store), e, minutes):
        out[k] = 0 if not u or out.get(k, 1) == 0 else max(out.get(k, 0), u)
    return out


def way_shut(store, e, minutes: int) -> list:
    """The standing causes that shut the way across this part: between it and the parts beyond it."""
    return [c for k, _, c in effective(store, e, minutes) if c is not None and F["becomes"][k].get("shuts")]


def _graph(store, place_id: str):
    parts = {e.ref: e for e in here(store, place_id)}
    edges: dict[str, set] = {HUB: set()}
    for ref, e in parts.items():
        near = {l for l in e.data.get("links", []) if l in parts}
        edges.setdefault(ref, set()).update(near)
        for n in near:
            edges.setdefault(n, set()).add(ref)
    for ref, e in parts.items():
        if depth(e) == 0 or e.data.get("entry") or not edges[ref]:       # the open place leads to it
            edges[HUB].add(ref)
            edges[ref].add(HUB)
    return parts, edges


def beyond(parts: dict, e) -> list:
    """The parts on the far side of a part: the ones it links to that lie deeper."""
    return [l for l in e.data.get("links", []) if l in parts and depth(parts[l]) > depth(e)]


def inside(parts: dict, e) -> set:
    """The inside of a part's way: the parts beyond it, and every part reached from those by links that stay deeper than
    the part itself, sideways at the same depth as well as down."""
    seen, todo, floor = set(), list(beyond(parts, e)), depth(e)
    while todo:
        n = todo.pop()
        if n not in seen:
            seen.add(n)
            todo += [l for l in parts[n].data.get("links", []) if l in parts and depth(parts[l]) > floor]
    return seen


def standing_face(store, e, spot: str) -> str:
    """Which face of `e` a character standing at `spot` is at: "far" when they stand inside its way, else "near"."""
    parts, _ = _graph(store, e.place)
    return "far" if spot in inside(parts, e) else "near"


def route(store, place_id: str, minutes: int, start: str, goal: str):
    """A walk from `start` (a part's ref, or HUB) to `goal` (a part's ref, or HUB) takes a shortest way through parts the character
    knows. It goes when one of the shortest ways crosses no way that a thing keeps shut. It never takes a longer way round by itself.
    A part not yet found ("unseen") is never stepped through; only the start and the goal may be one. Nothing kept shut, or no known
    way at all, is today's walk. (ok, where they are stopped, ("way", the part) or None). (stage 4; one search each way, no list of
    every shortest way)"""
    parts, edges = _graph(store, place_id)
    start = start if start in parts else HUB
    if goal != HUB and goal not in parts:
        return False, start, None
    if start == goal:
        return True, None, None
    shut = {ref for ref, e in parts.items() if causes(e) and way_shut(store, e, minutes)}
    if not shut:
        return True, None, None

    def blocked(a, b):
        for x, y in ((a, b), (b, a)):
            if x in shut and y in beyond(parts, parts[x]):
                return "way", parts[x]
        return None

    every = [False]

    def known(x):
        return every[0] or x in (start, goal, HUB) or parts[x].state != "unseen"

    def far(src, open_only):
        d, todo = {src: 0}, [src]
        while todo:
            x = todo.pop(0)
            for y in sorted(edges.get(x, ())):
                if y not in d and known(y) and not (open_only and blocked(x, y)):
                    d[y] = d[x] + 1
                    todo.append(y)
        return d

    dist = far(start, False)
    if goal not in dist:                                              # the parts they know give no way: every part, as before
        every[0] = True
        dist = far(start, False)
        if goal not in dist:
            return True, None, None                                   # the links give no way at all: as today
    if far(start, True).get(goal) == dist[goal]:
        return True, None, None                                       # an open way as short as any
    back = far(goal, False)
    x = start
    while x != goal:                                                  # the first shortest way, in sorted order: where it is stopped
        y = min(z for z in edges.get(x, ()) if known(z) and dist.get(z) == dist[x] + 1 and dist[z] + back.get(z, 10 ** 9) == dist[goal])
        why = blocked(x, y)
        if why:
            return False, x, why
        x = y
    return True, None, None


def shut_here(store, place_id: str, minutes: int) -> bool:
    """(stage 4) Whether a thing keeps any way of this place shut."""
    parts, _ = _graph(store, place_id)
    return any(causes(e) and way_shut(store, e, minutes) for e in parts.values())


def with_it(store, place_id: str, minutes: int, spot: str, part_ref: str, face: str) -> bool:
    """Whether a character standing at `spot` can see and take a thing lying at this face of this part (with no part: in the open
    place). No walking is counted. Each way that a thing keeps shut splits the place in two: its inside, and the rest. A thing is
    with a character when no shut way has them on opposite sides. A thing lying at a face of a shut way is on that face's side.
    Where no way is shut this is the whole place, as before stage 4."""
    parts, _ = _graph(store, place_id)
    s = spot if spot in parts else HUB
    if part_ref and part_ref not in parts:
        part_ref, face = "", ""                                           # the part it lay at is gone: it lies in the open place
    for ref, d in parts.items():
        if not (causes(d) and way_shut(store, d, minutes)):
            continue
        within = inside(parts, d)
        it = face == "far" if part_ref == ref else part_ref in within
        if (s in within) != it:
            return False
    return True


def kept_line(ws, actor_id: str, e) -> str:
    """What a thing keeps at this part, for the narrator's list of parts, in the words this character's side can know."""
    from engine import holding
    return holding.told_of(ws, actor_id, e)


def blocked_line(ws, actor_id: str, blocker) -> str:
    """Why a character is stopped, in the words their side can know."""
    kind, e = blocker
    from engine import holding
    cs = way_shut(ws.store, e, ws.minutes)
    shows = F["becomes"][cs[0]["state"]]["shows"]
    seen = [c for c in cs if holding.gets_to(ws, actor_id, e.ref, c["face"])]
    if seen:
        from engine import objects
        return H["way"].format(part=e.name, shows=shows, what=holding.cap(objects.name_of(seen[0]["what"])))
    return H["way_far"].format(part=e.name, shows=shows)


def way_out(store, place_id: str, minutes: int, spot: str):
    """Whether a character standing at `spot` can walk out of the place: (ok, the part whose way a thing keeps shut, or None).
    Asked only where a thing keeps a way shut. A way out is a part they can walk to, by any way that crosses no kept-shut way and
    passes no part they do not know, that joins the open place and is open in itself (or the part they already stand at).
    Where nothing is kept shut, or no kept-shut way stands between them and a way out, the answer is yes, as before stage 4."""
    parts, edges = _graph(store, place_id)
    shut = {ref for ref, e in parts.items() if causes(e) and way_shut(store, e, minutes)}
    s = spot if spot in parts else HUB
    if not shut or s == HUB:
        return True, None

    def stopped(a, b):
        for x, y in ((a, b), (b, a)):
            if x in shut and y in beyond(parts, parts[x]):
                return parts[x]
        return None

    seen, todo, first = {s}, [s], None
    while todo:
        a = todo.pop(0)
        if HUB in edges.get(a, ()) and (a == s or open_now(parts[a], minutes)[0]):
            return True, None
        for b in sorted(x for x in edges.get(a, ()) if x != HUB):
            if b in seen:
                continue
            why = stopped(a, b)
            if why is not None:
                first = first or why
                continue
            if parts[b].state == "unseen":
                continue
            seen.add(b)
            todo.append(b)
    return (False, first) if first is not None else (True, None)
```

## `holding_add.py`: appended to `engine/holding.py` (both builds)

```python
# ---------------------------------------------------------------- stage 4 (REHEARSAL ONLY): a position, and what a thing set down keeps

POSITION = ("part", "face", "placed", "holds_until")


def cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def _entry(state, uid: str):
    """The raw ground entry of an item: read without the cleanup that drops old entries."""
    return next((g for g in state.ground if g["item"]["uid"] == uid), None)


def position(store, kind: str, place: str, tid: str):
    """Where a thing set down is, read raw: (part, face, placed). None when it does not lie there."""
    if kind == "lying":
        e = store.load_entity(tid)
        if e is None or e.state not in objects.LYING or e.place != place or e.owner:    # it lies there, whole or broken
            return None
        d = e.data
    elif kind == "ground":
        d = _entry(store.load_place(place), tid)
        if d is None:
            return None
    else:
        return None
    return d.get("part", "") or "", d.get("face", "") or "", int(d.get("placed", 0) or 0)


def stands(store, cause: dict, part) -> bool:
    """A cause stands while the thing that sustains it is still in the very placement the cause was attached to."""
    kind, place, tid = cause["by"]
    if kind == "lying":
        e = store.load_entity(tid)
        if e is None or e.state != "here":
            return False                                              # a broken thing keeps nothing
    return place == part.place and position(store, kind, place, tid) == (part.ref, cause["face"], int(cause["placed"]))


def gets_to(ws, actor_id: str, part_ref: str, face: str) -> bool:
    """Whether this character, standing where they stand, is where a thing at this face of this part can be seen and taken."""
    from engine import features
    me = ws.player_of(actor_id)
    return features.with_it(ws.store, me.location, ws.minutes, me.spot or "", part_ref, face)


def in_view(ws, actor_id: str, ref: Ref) -> bool:
    """Whether a thing set down can be seen and reached by this character: they can get to the face it lies at."""
    pos = position(ws.store, ref.store, ref.place, ref.id)
    return pos is not None and gets_to(ws, actor_id, pos[0], pos[1])


def spot_pos(store, player) -> dict:
    """Where a thing lies when it is left for this character and no part is named: the part they stand at, or the open place.
    It reads only, and draws no number: a thing left this way keeps no state."""
    from engine import features
    spot = store.load_entity(player.spot) if getattr(player, "spot", "") else None
    if spot is not None and spot.kind == "feature" and spot.place == player.location and spot.state not in ("unseen", "gone"):
        return {"part": spot.ref, "face": features.standing_face(store, spot, player.spot)}
    return {"part": "", "face": ""}


def where(ws, actor_id: str) -> dict:
    return spot_pos(ws.store, ws.player_of(actor_id))


def _kept(store, part, r, now: int) -> list:
    """(stage 4) The causes on `part` that this thing keeps standing now."""
    from engine import features
    return [c for c in features.causes(part) if tuple(c["by"]) == (r.store, r.place, r.id) and stands(store, c, part)
            and not (c.get("until") and int(c["until"]) <= now)]


def kept_words(store, r, now: int) -> str:
    """(stage 4) "the doors barred": the part a thing keeps, and the states it keeps it in, joined by "and"."""
    from engine import features
    part = store.load_entity(r.at)
    shows = dict.fromkeys(features.F["becomes"][c["state"]]["shows"] for c in _kept(store, part, r, now))
    return part.name + " " + " and ".join(shows)


def can_keep(r, state: str) -> bool:
    """(stage 4) Whether this thing is of a kind that can keep a part in `state`: features.yaml `kept_by` names a list of its
    block `keepers`, matched against the thing's own words (a loose thing's name and what it is; an item's name, base, good)."""
    from engine import features
    need = (features.F["becomes"].get(state) or {}).get("kept_by")
    if not need:
        return True
    t = r.thing
    text = f"{t.name} {t.data.get('what', '')}" if hasattr(t, "data") else \
        f"{items.display_name(t)} {items.base_of(t).name} {(t.good or '').replace('_', ' ')}"
    return bool(words(text) & {stem(w) for w in (features.F.get("keepers") or {}).get(need, [])})


def with_place(store, r, now: int = 0):
    """(stage 4) A Ref of a thing lying at a part of its place: `at` is that part; `where` its name and, while the thing holds
    the part in a state, that state's word and the ruling's own words for it, which resolve counts beside the thing's own
    words, never alone; `holds` puts it after a thing that holds nothing, on a tie."""
    import dataclasses
    if r.store not in ("ground", "lying"):
        return r
    pos = position(store, r.store, r.place, r.id)
    part = store.load_entity(pos[0]) if pos and pos[0] else None
    if part is None or part.kind != "feature" or part.place != r.place or part.state == "gone":
        return r
    from engine import features
    held = _kept(store, part, r, now)
    said = [part.name] + [x for c in held for x in (features.F["becomes"][c["state"]]["shows"], c.get("text") or "")]
    return dataclasses.replace(r, at=part.ref, where=" ".join(x for x in said if x), holds=bool(held))


def _set_position(store, credit, pos: dict) -> None:
    if credit.store == "lying":
        e = store.load_entity(credit.id)
        for k in POSITION:
            e.data.pop(k, None)
        e.data.update(pos)
        store.save_entity(e)
    else:
        state = store.load_place(credit.place)
        g = _entry(state, credit.id)
        for k in POSITION:
            g.pop(k, None)
        g.update(pos)
        store.save_place(state)


def sustain(ws, actor_id: str, part, state: str, credit, text: str = ""):
    """A cause attached to the placement just credited: the part is in `state` while that thing stays as it was put. How long is the
    engine's (features.yaml hours). Returns (cause, row)."""
    from engine import features
    store, now = ws.store, ws.minutes
    spec = features.F["becomes"][state]
    part_ref, face, placed = position(store, credit.store, credit.place, credit.id)
    if part_ref != part.ref:
        raise ValueError("the thing is not at that part")
    hours = spec.get("hours", 0)
    until = int(now + hours * 60) if hours else 0
    thing = store.load_entity(credit.id).name if credit.store == "lying" else _entry(store.load_place(credit.place), credit.id)["item"]["name"]
    n = int(part.data.get("causes_made", 0)) + 1
    op = operation.current()
    alive = [c for c in features.causes(part) if stands(store, c, part) and not (c.get("until") and int(c["until"]) <= now)]
    cause = {"id": f"cause:{part.ref}:{n}", "holder": part.ref, "state": state, "by": [credit.store, credit.place, credit.id],
             "placed": placed, "face": face, "what": thing, "lasts": "while_supported", "until": until, "text": text,
             "perceptible": "present", "source": {"kind": "act", "operation": op.id if op else "", "actor": actor_id}}
    if not stands(store, cause, part):
        raise ValueError("that thing cannot keep a part in a state: it does not lie whole as it was put")
    mine = [c for c in alive + [cause] if tuple(c["by"]) == tuple(cause["by"]) and int(c["placed"]) == int(placed)]
    holds = 0 if any(not int(c["until"]) for c in mine) else max(int(c["until"]) for c in mine)
    part.data["causes_made"] = n
    part.data[features.FIELD] = alive + [cause]                       # (stage 4) a record that no longer stands goes when its part is written
    store.save_entity(part)
    _set_position(store, credit, {"part": part_ref, "face": face, "placed": placed, "holds_until": holds})   # it does not age while it holds
    line = features.H["made"].format(shows=cap(spec["shows"]), part=part.name, what=cap(objects.name_of(thing)))
    row = result("changed", {"what": thing, "state": state}, of=actor_id, ref=part.ref, name=part.name, to=state,
                 held_by=list(cause["by"]), line=line, say=line)
    return cause, row


def released(ws, actor_id: str, kind: str, place: str, tid: str, placed: int) -> list:
    """The causes that were attached to a placement that is no more: taken off their parts, and told. The state of the part is right
    without this call (features.live reads where the thing really is); this clears the record and says what changed."""
    from engine import features
    store, now = ws.store, ws.minutes
    B, rows = features.F["becomes"], []
    for part in features.here(store, place):
        mine = [c for c in features.causes(part) if tuple(c["by"]) == (kind, place, tid) and int(c["placed"]) == int(placed)]
        if not mine:
            continue
        part.data[features.FIELD] = [c for c in features.causes(part) if c not in mine and stands(store, c, part)
                                     and not (c.get("until") and int(c["until"]) <= now)]     # dead records go too
        store.save_entity(part)
        after = features.now_of(part, now, store)
        for c in mine:
            if c.get("until") and int(c["until"]) <= now:
                continue                                              # it had run out by itself: nothing changes now
            s, what = c["state"], cap(objects.name_of(c["what"]))
            if s in after:
                line = features.H["still"].format(what=what, shows=B[s]["shows"], part=part.name)
            else:
                line = features.H["freed"].format(shows=B[s]["shows"], part=part.name)
                back = [u for u in B[s].get("undoes", []) if u in after and B[u].get("shows")]
                line += "".join(" " + features.H["again"].format(shows=cap(B[u]["shows"]), part=part.name) for u in back)
                if B[s].get("shuts"):
                    other = features.way_shut(store, part, now)
                    ok, why = features.open_now(part, now)
                    if other:
                        line += " " + features.H["still"].format(what=what, shows=B[other[0]["state"]]["shows"], part=part.name)
                    elif not ok:
                        line += " " + why
            rows.append(result("changed", {"what": c["what"], "state": s}, of=actor_id, ref=part.ref, name=part.name, to="freed",
                               line=line, say=line))
    return rows


def _placement(ws, actor_id: str, to: str, at: str, face: str):
    """The position a thing set down will have, or None when the part is no part of this place the character can get to."""
    from engine import features
    store = ws.store
    me = ws.player_of(actor_id)
    if at:
        part = store.load_entity(at)
        if part is None or part.kind != "feature" or part.place != me.location or part.state in ("unseen", "gone"):
            return None
        face = face or features.standing_face(store, part, me.spot or "")
        if not gets_to(ws, actor_id, at, face):
            return None
    else:                                                              # no part named: it lies where the character stands
        spot = store.load_entity(me.spot) if me.spot else None
        if spot is not None and spot.kind == "feature" and spot.place == me.location and spot.state not in ("unseen", "gone"):
            at, face = spot.ref, features.standing_face(store, spot, me.spot)
    return {"part": at, "face": face if at else "", "placed": store.next_object_incarnation()}


def move(ws, actor_id: str, ref: Ref, to: str, n: int = 1, reach_to: str = "like", room=None, at: str = "", face: str = "") -> Transfer:
    """Doc 72b's mover, with stage 4's position: `at` is a part of the place a thing set down is put at, `face` the side of it."""
    import dataclasses
    if ref.owner not in ("", actor_id):
        raise ValueError("a thing in someone else's store")
    rule = MOVES.get((ref.store, to))
    if rule is None:
        raise ValueError(f"no move from {ref.store} to {to}")
    if (ref.store, to) not in PAIRS:
        raise ValueError(f"no branch for {ref.store} to {to}")
    if to == "pack" and room is None:
        raise ValueError("a move into the pack needs its size")
    if at and to not in ("ground", "lying"):
        raise ValueError("a position is for a thing set down")
    if n < 1:
        raise ValueError("a count below one")
    if reach_to not in REACHES:
        raise ValueError(f"no such reach: {reach_to}")
    op = operation.current()
    if op is not None and op.actor and op.actor != actor_id:
        raise ValueError("a move is made in the acting character's own operation")
    if not in_save(ws, actor_id):
        raise ValueError(f"the save holds no character {actor_id!r}")
    held = next((r for r in reach(ws, actor_id, (ref.store,)) if r.id == ref.id and r.place == ref.place), None)
    want = ref.n if ref.store == "ground" and to == "pack" else n      # a pick-up asks for the whole entry; a placing for n
    if held is None:
        return nothing(want, "gone")
    if ref.store in ("hand", "lying") and held.thing.data.get("instance") != getattr(ref.thing, "data", {}).get("instance"):
        return nothing(want, "gone")                                 # (stage 4) another thing under the same ref: the one chosen is gone
    player = ws.player_of(actor_id)
    c, here = player.character, player.location
    now, store, pair = ws.minutes, ws.store, (ref.store, to)
    was = position(store, ref.store, here, ref.id) if ref.store in ("ground", "lying") else None
    if was is not None and not gets_to(ws, actor_id, was[0], was[1]):
        return nothing(want, "out_of_reach")                          # it lies at a face this character cannot get to
    pos = None
    if to in ("ground", "lying"):
        pos = _placement(ws, actor_id, to, at, face)
        if pos is None:
            return nothing(want, "out_of_reach")
    where = store.load_entity(at).name if at else ""
    said = lambda **facts: line_of(rule, at=bool(at), part=where, **facts)

    if pair == ("pack", "ground"):
        got = take_lots(c.inventory, ref.id, n, reach_to)
        if not got:
            return nothing(n, "gone")
        debits = [Debit(actor_id, "pack", "", source, k) for piece, source, k in got]
        pieces = merged([piece for piece, source, k in got])
        state = store.load_place(here)
        for piece in pieces:
            inventory.leave_on_ground(state, piece, now, pos)
        store.save_place(state)
        save(ws, actor_id)
        rows = []
        for piece in pieces:
            operation.transfer(actor_id, "out", inventory.label(piece))
            rows.append(result("left", {"what": inventory.label(piece)}, of=actor_id, cause="set_down",
                               item=piece.uid, count=piece.quantity,
                               line=said(what=inventory.label(piece), days=inventory.RULES["ground_days"]),
                               say=inventory.label(piece) + " lies here now, set down by the player."))
        credits = [Credit("", "ground", here, piece.uid, piece.quantity) for piece in pieces]
        went = sum(cr.n for cr in credits)
        t = _transfer(n, went, debits, credits, pieces, "" if went == n else "short", rows)

    if pair == ("worn", "ground"):                                     # one debit: off the slot and onto the ground, never by way of the pack
        item = c.equipment.get(ref.slot)
        if item is None or item.uid != ref.id:
            return nothing(n, "gone")
        del c.equipment[ref.slot]
        state = store.load_place(here)
        inventory.leave_on_ground(state, item, now, pos)
        store.save_place(state)
        save(ws, actor_id)
        operation.transfer(actor_id, "out", inventory.label(item))
        row = result("left", {"what": inventory.label(item)}, of=actor_id, cause="set_down", item=item.uid, count=1,
                     line=said(what=inventory.label(item), days=inventory.RULES["ground_days"]),
                     say=inventory.label(item) + " lies here now, set down by the player.")
        t = _transfer(n, 1, [Debit(actor_id, "worn", "", item.uid, 1)], [Credit("", "ground", here, item.uid, 1)], [item],
                      "" if n == 1 else "short", [row])

    if pair == ("ground", "ground"):                                   # put somewhere else in the place: the same entry, a new placement
        state = store.load_place(here)
        g = _entry(state, ref.id)
        if g is None:
            return nothing(n, "gone")
        q = int(g["item"]["quantity"])
        k = min(n, q)
        if k < q:                                                      # (stage 4) n of a pile: a new lot; the rest keeps its id, place and age
            from engine import streams
            taken = {x["item"]["uid"] for x in state.ground}
            uid = streams.new_id(10)
            while uid in taken:
                uid = streams.new_id(10)
            g["item"]["quantity"] = q - k
            piece = held.thing.model_copy(deep=True, update={"uid": uid, "quantity": k})
            state.ground.append({"item": piece.model_dump(), "minute": now, **pos})
        else:
            for key_ in POSITION:
                g.pop(key_, None)
            g.update(pos)
            g["minute"] = now
            piece = held.thing
        store.save_place(state)
        what = inventory.label(piece)
        row = result("left", {"what": what}, of=actor_id, cause="put", item=piece.uid, count=k,
                     line=said(what=what), say=what + " lies " + (f"at {where}" if at else "here") + " now, put there by the player.")
        t = _transfer(n, k, [Debit("", "ground", here, ref.id, k)], [Credit("", "ground", here, piece.uid, k)], [piece],
                      "" if k == n else "short", [row])

    if pair == ("ground", "pack"):
        state = store.load_place(here)
        lying = next((it for it in inventory.ground_items(state, now) if it.uid == ref.id), None)
        if lying is None:
            return nothing(want, "gone")
        credited = {}
        if inventory.stack_size(lying) == 1:                           # a piece of gear comes back as itself, under its own id
            leftover = lying if len(c.inventory) >= room else None
            if leftover is None:
                c.inventory.append(lying)
                credited[lying.uid] = lying.quantity
        else:
            leftover = inventory.add(c.inventory, lying, room, credited=credited)
        delivered = sum(credited.values())
        rows = []
        if delivered:
            inventory.take_from_ground(state, ref.id, delivered, now)
            store.save_place(state)
            save(ws, actor_id)
            kept = lying.model_copy(update={"quantity": delivered})
            row = result("gained", {"what": inventory.label(kept)}, of=actor_id, item=next(iter(credited)),
                         count=delivered, lots=list(credited), quantities=credited,
                         line=line_of(rule, what=inventory.label(kept)),
                         say=inventory.label(kept) + " is in the player's pack now.")
            operation.transfer(actor_id, "in", inventory.label(kept), row)
            rows.append(row)
        if leftover is not None:
            rows.append(result("left", {"what": inventory.label(leftover)}, of=actor_id, cause="no_room",
                               item=ref.id, count=leftover.quantity,
                               note="No room in your pack, so you leave " + inventory.label(leftover) + " where it lies.",
                               say=inventory.label(leftover) + " is LEFT LYING here: there was no room in the "
                                   "player's pack. Never show it taken, pocketed or carried."))
            operation.transfer(actor_id, "left", inventory.label(leftover))
        t = _transfer(lying.quantity, delivered,
                      [Debit("", "ground", here, ref.id, delivered)] if delivered else [],
                      [Credit(actor_id, "pack", "", uid, k) for uid, k in credited.items()],
                      [it for it in c.inventory if it.uid in credited],
                      "" if leftover is None else "no_room", rows)

    if pair == ("lying", "hand"):
        why = objects.take(store, held.thing, actor_id, now)
        if why:
            return nothing(n, why)
        row = result("carried", {"what": ref.name}, of=actor_id, ref=ref.id, line=line_of(rule, what=ref.name),
                     say="The player carries " + ref.name + " now, in hand.")
        operation.transfer(actor_id, "in", ref.name, row)
        t = _transfer(n, 1, [Debit("", "lying", here, ref.id, 1)], [Credit(actor_id, "hand", "", ref.id, 1)],
                      [held.thing], "" if n == 1 else "short", [row])

    if pair == ("hand", "lying"):
        objects.drop(store, held.thing, here, now)
        operation.transfer(actor_id, "out", ref.name)
        row = result("left", {"what": ref.name}, of=actor_id, cause="set_down", ref=ref.id,
                     line=said(what=ref.name), say=ref.name + " lies here now, set down by the player.")
        t = _transfer(n, 1, [Debit(actor_id, "hand", "", ref.id, 1)], [Credit("", "lying", here, ref.id, 1)],
                      [held.thing], "" if n == 1 else "short", [row])

    if pair == ("lying", "lying"):                                     # put somewhere else in the place: the same thing, a new placement
        objects.displace(store, held.thing)                             # shoved, not carried: a heavy thing may be, as today
        held.thing.data["touched"] = now
        store.save_entity(held.thing)
        row = result("left", {"what": ref.name}, of=actor_id, cause="put", ref=ref.id, line=said(what=ref.name),
                     say=ref.name + " lies " + (f"at {where}" if at else "here") + " now, put there by the player.")
        t = _transfer(n, 1, [Debit("", "lying", here, ref.id, 1)], [Credit("", "lying", here, ref.id, 1)], [held.thing],
                      "" if n == 1 else "short", [row])

    if pair == ("lying", "pack"):
        good = inventory.is_good(ref.name)
        if good not in inventory.GOODS:
            raise ValueError("the caller chose the wrong pair")
        piece = inventory.make_good(good)
        if not inventory.fits(c.inventory, piece, room):
            return nothing(n, "no_room")
        objects.change(store, held.thing, "gone", now, "taken into the pack")
        credited = {}
        inventory.add(c.inventory, piece, room, credited=credited)
        save(ws, actor_id)
        row = result("gained", {"what": inventory.label(piece)}, of=actor_id, item=next(iter(credited)), count=1,
                     lots=list(credited), quantities=credited,
                     say=inventory.label(piece) + " is in the player's pack now.")
        operation.transfer(actor_id, "in", inventory.label(piece), row)
        t = _transfer(n, 1, [Debit("", "lying", here, ref.id, 1)],
                      [Credit(actor_id, "pack", "", uid, k) for uid, k in credited.items()],
                      [it for it in c.inventory if it.uid in credited], "" if n == 1 else "short", [row])

    if pos is not None:                                                # what now lies there has its position, and a placement of its own
        for cr in t.credits:
            if cr.store in ("ground", "lying"):
                _set_position(store, cr, pos)
    if was is not None and t.debits and position(store, ref.store, here, ref.id) != was:    # (stage 4) the placement is no more
        t = dataclasses.replace(t, rows=t.rows + tuple(released(ws, actor_id, ref.store, here, ref.id, was[2])))
    if op is not None and t.credits:
        op.moved.append(t)
    return t
```

## `magic_sense_add.py`: appended to `engine/magic_sense.py` (both builds)

```python
def apart(ws, actor_id: str) -> list[str]:
    """(stage 4) The magic things on the ground that this character senses and can neither see nor reach: they lie across a way
    that a thing keeps shut. Empty wherever nothing keeps a way shut."""
    from engine import holding, objects
    state = ws.player_of(actor_id)
    if state.delve or state.road:
        return []
    return [objects.name_of(r.name) for r in holding.reach(ws, actor_id, ("ground",))
            if carries_magic(r.thing) and not holding.in_view(ws, actor_id, r)]
```

## `placing_4a.py`: the new file `engine/placing.py` of stage 4a alone

```python
"""REHEARSAL ONLY (scratch copy). Stage 4a: the engine's entry for a placing. Nothing in play calls it: a test hands it a Placing.
Stage 4b is what lets a model's ruling reach it."""
from __future__ import annotations

from dataclasses import dataclass

from engine import features, holding


@dataclass(frozen=True)
class Placing:
    """What a ruling asks of the engine once it has been checked: this thing, put at this part, keeping this state or none."""
    thing: holding.Ref
    part: str                 # the part's ref
    keeps: str = ""           # "" (it is put there and keeps nothing), or a state of features.yaml that is marked `held`
    text: str = ""            # the ruling's few words for it


def place(ws, actor_id: str, p: Placing) -> list:
    """The thing is put at the part by the mover. Only when that came off whole, and the thing is at that part, is the state kept.
    Returns the rows written. Called inside the acting character's own operation."""
    spec = features.F["becomes"].get(p.keeps) if p.keeps else None
    if p.keeps and not (spec and spec.get("held")):
        raise ValueError(f"nothing set down keeps a part {p.keeps}")
    part = ws.store.load_entity(p.part)
    if part is None or part.kind != "feature":
        raise ValueError("no such part")
    if p.keeps and p.thing.store in ("hand", "lying"):
        e = ws.store.load_entity(p.thing.id)
        if e is not None and e.state not in ("here", "carried"):
            raise ValueError("a thing that is not whole keeps nothing")        # checked before anything moves
    if p.keeps and not holding.can_keep(p.thing, p.keeps):
        raise ValueError(f"{p.thing.name} is not a thing that can keep a part {p.keeps}")   # features.yaml kept_by
    if p.keeps and spec.get("shuts") and not features.beyond(features._graph(ws.store, part.place)[0], part):
        raise ValueError("nothing lies beyond that part: no way across it to shut")
    to = "ground" if p.thing.store in ("worn", "pack", "ground") else "lying"
    tr = holding.move(ws, actor_id, p.thing, to, at=p.part)
    rows = list(tr.rows)
    if tr.status != "all" or not tr.credits or not p.keeps:
        return rows                                               # nothing is shut by a placing that did not come off
    credit = tr.credits[0]
    pos = holding.position(ws.store, credit.store, credit.place, credit.id)
    if pos is None or pos[0] != p.part:
        return rows
    part = ws.store.load_entity(p.part)                           # read again: the move may have taken a cause off this very part
    _, row = holding.sustain(ws, actor_id, part, p.keeps, credit, text=p.text)
    return rows + [row]
```

## `placing.py`: the new file `engine/placing.py` of stage 4 whole

```python
"""REHEARSAL ONLY (scratch copy). Stage 4: what an act's ruling may do with a thing and a part, on the engine's side.
4a: given a ruling, the engine places the thing and keeps what it sustains. 4b: before that, the engine checks what it can of the
ruling against the player's own typed line: that the line names the thing, and names the part. What the line means beyond its names
(through or beside, done or only spoken of) is the model's reading, and the engine does not judge it."""
from __future__ import annotations

from engine import features, holding, objects


def ref_of(ws, actor_id: str, t):
    """The reference of a target that is a thing: an item worn, packed or on the ground, or a loose thing carried or lying."""
    if t is None:
        return None
    if t.kind == "item":
        _, kind, uid = t.ref.split(":", 2)
        return next((r for r in holding.reach(ws, actor_id, (kind,)) if r.id == uid), None)
    if t.kind != "object":
        return None
    e = ws.store.load_entity(t.ref)
    if e is None:
        return None
    kind = "hand" if e.state == "carried" else "lying"
    return next((r for r in holding.reach(ws, actor_id, (kind,)) if r.id == e.ref), None)


def named(line: str, *names: str) -> bool:
    """Whether the typed line holds a word of one of these names, by the one rule for words (holding.words)."""
    said = holding.words(line)
    return any(said & holding.words(n) for n in names if n)


def no_roll(T, r):
    """After the checks, over the changes that stand: how hard is the engine's. Putting a thing somewhere in reach, and a state a
    thing set down keeps, are done without a roll. A ruling with any other change, or with none left, is rolled as it was ruled."""
    placing = bool(r.changes) and all((ch.becomes == "moved" and T.kind_of(ch.target) in ("item", "object") and T.kind_of(ch.to) == "part")
                                      or (ch.becomes == "state" and ch.held_by) for ch in r.changes)
    return r.model_copy(update={"sense": "yes", "stakes": type(r.stakes)()}) if placing else r


def _thing(ws, actor_id: str, t, p, line) -> str:
    """Why this thing cannot be put at that part by this character on this line; "" when it can."""
    ref = ref_of(ws, actor_id, t)
    if ref is None:
        return "the thing is gone"
    if line is not None and not named(line, ref.name, ref.extra):
        return "the line does not name that thing"                     # (4b) the thing the ruling moves is one the player named
    part = ws.store.load_entity(p.ref)
    if part is None:
        return "that part is gone"
    if line is not None and not named(line, part.name):
        return "the line does not name that part"                      # (4b) and so is the part it is put at
    if ref.store in ("ground", "lying") and not holding.in_view(ws, actor_id, ref):
        return "the thing is out of reach"
    if not holding.gets_to(ws, actor_id, part.ref, features.standing_face(ws.store, part, ws.player_of(actor_id).spot or "")):
        return "that part is out of reach"
    return ""


def check(ws, actor_id: str, T, ch, t, line=None) -> str:
    """One change, against the world and against the typed line. "" when it is none of stage 4's and the older checks decide; "ok"
    when it may stand; else why not. `line` is the player's own words (None for a ruling no line stands behind). The verb list is not
    asked for a move (the owner, 2026-12-03)."""
    from engine import act
    B = features.F["becomes"]
    if ch.becomes == "moved" and t.kind in ("item", "object"):
        p = T.get(ch.to)
        if p is None or p.kind != "part":
            return "a thing is moved to a part of this place"
        return _thing(ws, actor_id, t, p, line) or "ok"
    if t.kind == "item":
        return "an act only moves an item of the pack"
    if t.kind == "part" and ch.becomes in ("state", "access"):
        state = act.feature_state(ch)
        e = ws.store.load_entity(t.ref)
        if ch.held_by:
            s = T.get(ch.held_by)
            if s is None or s.kind not in ("item", "object"):
                return "what keeps it so must be a thing"
            if not B.get(state, {}).get("held"):
                return f"nothing set down keeps a part {state}"
            if s.kind == "object":
                o = ws.store.load_entity(s.ref)
                if o is not None and o.state not in ("here", "carried"):
                    return "a thing that is not whole keeps nothing"
            kept = ref_of(ws, actor_id, s)                # a thing gone is left to _thing to say so
            if kept is not None and not holding.can_keep(kept, state):
                return f"{kept.name} is not a thing that can keep a part {state}"
            if B[state].get("shuts") and e is not None and not features.beyond(features._graph(ws.store, e.place)[0], e):
                return "nothing lies beyond that part: no way across it to shut"
            return _thing(ws, actor_id, s, t, line) or "ok"
        if state == "opened" and e is not None and features.way_shut(ws.store, e, ws.minutes):
            return "a thing holds it shut"
        if B.get(state, {}).get("held") == "required":
            return "it needs the thing that keeps it so"
    return ""


def put(ws, actor_id: str, T, ch, done: dict):
    """A thing put at a part: the move is the mover's. Returns the transfer (None when the thing is gone)."""
    t, p = T.get(ch.target), T.get(ch.to)
    return _place(ws, actor_id, t, p.ref, done)


def _place(ws, actor_id: str, t, part_ref: str, done: dict):
    ref = ref_of(ws, actor_id, t)
    if ref is None:
        return None
    to = "ground" if ref.store in ("worn", "pack", "ground") else "lying"
    tr = holding.move(ws, actor_id, ref, to, at=part_ref)
    done[t.ref] = tr
    return tr


def hold(ws, actor_id: str, T, ch, part, state: str, done: dict) -> str:
    """A state a thing keeps in place: the placing first, and the cause only on a placing that came off whole. Returns what the
    narrator is told, or "" when nothing is kept (and then nothing is shut). Only a change that names `held_by` comes here: a state
    that merely rests on an earlier move (its `needs`) is a plain state, and no thing keeps it."""
    s = T.get(ch.held_by)
    tr = done.get(s.ref) if s is not None else None
    if tr is None:
        tr = _place(ws, actor_id, s, part.ref, done)             # the engine does the placing
    if tr is None or tr.status != "all" or not tr.credits:
        return ""
    credit = tr.credits[0]
    pos = holding.position(ws.store, credit.store, credit.place, credit.id)
    if pos is None or pos[0] != part.ref:
        return ""                                                 # the thing went somewhere else: it keeps nothing here
    part = ws.store.load_entity(part.ref)                         # read again: the move may have taken a cause off this very part
    cause, row = holding.sustain(ws, actor_id, part, state, credit, text=ch.label)
    return f"{holding.cap(objects.name_of(cause['what']))} is at {part.name} now. " + row["say"]


def said_put(T, ch) -> str:
    """What the narrator is told of a thing put at a part."""
    name = T.get(ch.target).line.split(" (")[0]
    return f"{holding.cap(objects.name_of(name))} is at {T.get(ch.to).line.split(':')[0]} now."
```

## `s4a_1_supplied.py`

```python
"""Stage 4a, REHEARSAL ONLY. The scratch build run/s4a holds stage 4a alone: no request to a model is changed, and nothing in play
calls the placing. Here a correct ruling is supplied to the engine in the engine's own form, a Placing, by placing.place().
Part 1: the slide and the lean on one save with two characters. Part 2: what a typed line does in this build (today's act path).
Part 3: a doorway with a second way in. Part 4: placings that must fail. Run from the root of run/s4a."""
import contextlib
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
SENT = []                                      # every request sent for a narration, as the stand-in received it
_chat = simlib.below().chat


def chat(*a, **k):
    if (k.get("format") or {}).get("title") == "Narration":
        SENT.append(k["messages"][-1]["content"])
    return _chat(*a, **k)


spy = simlib.stand_in(chat=chat)
from engine import actor, features, holding, items, objects, placing, pulse, targets
from storage.playerstable import FIRST
from ui import console

SLIDE = "I slide my quarterstaff through the two handles to keep the doors shut."
LEAN = "I lean my quarterstaff beside the doors."
told = []


class Page(console.Channel):
    def __init__(self):
        self.lines = []

    def write(self, text, end=""):
        if text.strip():
            self.lines.append(text.strip())

    def emit(self, args, sep, end, flush):
        self.write(sep.join(str(a) for a in args), end)


PAGE = Page()


def say(*a):
    print(*a, file=sys.__stdout__)


def quiet(scene):
    scene.narrate = lambda event, text="": told.append(str(event))


def bound(scene):
    stack = contextlib.ExitStack()
    stack.enter_context(actor.bind(scene.actor))
    stack.enter_context(scene.store.character_rows(scene.acting))
    return stack


class Game:
    """One save, two characters, each in a scene of their own. `parts` is a list of (name, what, depth, links by name)."""
    def __init__(self, name, parts, guest_at):
        self.g = simlib.campaign(name, seed=7, location="trading_square")
        ws = self.g.scene
        ws.enter("trading_square")
        self.here = ws.player.location
        self.part = {}
        with ws.operation("test", "set the scene"):
            kind = features.kinds_here(ws.world.places[self.here])[0]
            for pname, what, depth, links in parts:
                self.part[pname] = features.register(ws, self.here, pname, kind, what, "known", "authored", depth_=depth,
                                                     links=[self.part[x].ref for x in links])
            ws.store.save_world_state({**pulse.empty_state(ws.minutes), **(ws.store.load_world_state() or {})})
            c = ws.player.character
            c.inventory.append(c.equipment.pop("main_hand"))
            staff = items.make("quarterstaff")
            c.equipment["main_hand"] = staff
            ws.player.spot = ""
            ws.store.save_player(ws.player)
            other = ws.player.model_copy(deep=True)
            other.character.id, other.character.name = "guest", "Lea"
            other.spot = self.part[guest_at].ref if guest_at else ""
            other.character.actives, other.party, other.character.companions = [], [], []
            other.character.equipment, other.character.inventory = {}, []
            ws.store.save_player(other, "guest")
        self.staff = staff.uid
        self.ws = ws
        quiet(ws)
        self.guest = self.g.session.scene(self.g.catalog, other, out=PAGE)
        quiet(self.guest)

    def reopen(self):
        self.ws = self.g.reopen(opening=False)
        quiet(self.ws)
        self.guest = self.g.session.scene(self.g.catalog, self.g.store.load_player("guest"), out=PAGE)
        quiet(self.guest)
        say("\n== the game closed and opened again")

    def play(self, scene, kind, text, fn):
        del shown[:], told[:], PAGE.lines[:]
        with bound(scene), scene.operation(kind, text) as o:
            fn()
        say(f"\n== [{scene.acting}] {text}")
        say("   operation:", o.state, "| failure:", (o.failure or "-")[:140])
        say("   page:", [(k, t[:150]) for k, t in shown] if scene.acting != "guest" else [t[:170] for t in PAGE.lines])
        say("   rows:", [{k: v for k, v in r.items() if k in ("kind", "to", "of", "shown", "cause")} for r in o.rows])
        if told:
            say("   the narrator is told:", told[-1][:330])
        return o

    def thing(self, scene):
        return next((r for r in holding.reach(scene, scene.acting, ("worn", "pack", "ground")) if r.id == self.staff), None)

    def supplied(self, scene, text, part, keeps=""):
        """A correct ruling, supplied in the engine's own form."""
        def fn():
            ref = self.thing(scene)
            rows = placing.place(scene, scene.acting, placing.Placing(ref, self.part[part].ref, keeps, text[:40]))
            say("   place() returned rows:", [(r["kind"], r.get("to") or r.get("cause")) for r in rows])
        return self.play(scene, "action:other", text, fn)

    def typed(self, scene, text, ruling):
        """A typed line through the act's own path, as play does it: the stand-in gives the ruling."""
        stub.act_ruling = ruling
        return self.play(scene, "action:other", text, lambda: scene.on_other(types.SimpleNamespace(kind="other", summary=text), text))

    def walk(self, scene, part):
        o = self.play(scene, "action:move", f"I go to {part}.", lambda: scene.walk_to_part(scene.store.load_entity(self.part[part].ref)))
        say("   now stands at:", (self.g.store.load_player(scene.acting if scene.acting == "guest" else FIRST).spot or "(the open place)").split(":")[-1])
        return o

    def take(self, scene, text="I take the quarterstaff."):
        return self.play(scene, "action:pick_up", text, lambda: scene.on_pick_up(types.SimpleNamespace(item="quarterstaff", count=1), text))

    def code(self, scene, part):
        with bound(scene):
            return next((t.code for t in targets.targets_for(scene, scene.acting).rows if t.ref == self.part[part].ref), None)

    def listed(self, scene):
        with bound(scene):
            return [f"{t.code} {t.line}" for t in targets.targets_for(scene, scene.acting).rows if t.kind in ("part", "object", "item")]

    def where(self):
        st = self.g.store
        for who, key in (("first", FIRST), ("guest", "guest")):
            c = st.load_player(key).character
            for slot, it in c.equipment.items():
                if it.uid == self.staff:
                    return f"worn by the {who} ({slot})"
            if any(it.uid == self.staff for it in c.inventory):
                return f"in the {who}'s pack"
        e = holding._entry(st.load_place(self.here), self.staff)
        if e is not None:
            return "on the ground: " + str({k: (v.split(":")[-1] if k == "part" and v else v) for k, v in e.items() if k != "item"})
        return "NOWHERE (or under another id)"

    def state(self, part="the doors"):
        st = self.g.store
        d, m = st.load_entity(self.part[part].ref), st.meta.minutes
        say("   the staff:", self.where())
        say(f"   {part}: causes", [(c["state"], c["what"], "face " + c["face"], "placed", c["placed"]) for c in features.causes(d)],
            "| plain", features.plain_now(d, m), "| now", features.now_of(d, m, st), "| way shut:", bool(features.way_shut(st, d, m)))


DOORS = ("the doors", "tall oak doors with two iron handles", 0, [])
CELLAR = ("the wine cellar", "a cold cellar behind the doors", 1, ["the doors"])

# ================================================================ part 1: the slide and the lean, the ruling supplied
say("################ PART 1: the ruling supplied as a Placing (stage 4a)")
G = Game("s4a_supplied", [DOORS, CELLAR], guest_at="the wine cellar")
G.supplied(G.ws, SLIDE, "the doors", keeps="barred")
G.state()
say("   the first character's list:", G.listed(G.ws))
G.reopen()
G.state()
say("   the second character's list, from the cellar:", G.listed(G.guest))
G.walk(G.guest, "the doors")
G.take(G.guest)
G.state()
G.walk(G.ws, "the wine cellar")

say("\n################ PART 2: what a typed line does in this build (the act's own path, the stand-in ruling)")
f1 = G.code(G.ws, "the doors")
G.typed(G.ws, "I heave the doors open.", {"sense": "cost", "why": "doors can be forced", "works": "the doors swing open", "uses": [f1],
                                          "stakes": {"check": "athletics", "hard": "fair"},
                                          "changes": [{"target": f1, "becomes": "state", "state": "opened"}]})
G.state()
G.take(G.ws, "I pull the quarterstaff free.")
G.state()
G.walk(G.guest, "the doors")
G.walk(G.guest, "the wine cellar")

# the lean, supplied; a reload; the second character takes it
G.supplied(G.ws, LEAN, "the doors", keeps="")
G.state()
G.reopen()
G.state()
say("   the second character's list:", G.listed(G.guest))
G.walk(G.guest, "the doors")
G.take(G.guest)
G.state()

# a typed slide line in this build: the ruling a model might give, with and without the field the contract does not have yet
G2 = Game("s4a_typed", [DOORS, CELLAR], guest_at="the wine cellar")
f1 = G2.code(G2.ws, "the doors")
say("\n   what the act's model is shown for the parts and things (no gear is listed, as today):", G2.listed(G2.ws))
G2.typed(G2.ws, SLIDE, {"sense": "yes", "why": "a staff through the handles holds doors", "works": "the staff holds the doors shut", "uses": [f1],
                        "changes": [{"target": f1, "becomes": "state", "state": "barred", "held_by": "i1"}]})
G2.state()
G2.walk(G2.ws, "the wine cellar")

# ================================================================ part 3: a second way in
say("\n################ PART 3: a doorway with a second way in, barred from within; the ruling supplied")
CHUTE = ("the coal chute", "an iron chute down from the yard", 0, [])
CELLAR2 = ("the wine cellar", "a cold cellar behind the doors", 1, ["the doors", "the coal chute"])
H = Game("s4a_second", [DOORS, CHUTE, CELLAR2], guest_at="")
H.walk(H.ws, "the coal chute")
H.walk(H.ws, "the wine cellar")
H.supplied(H.ws, SLIDE, "the doors", keeps="barred")
H.state()
H.reopen()
say("   the second character's list, from the open place:", H.listed(H.guest))
H.walk(H.guest, "the doors")
H.walk(H.guest, "the wine cellar")
H.take(H.guest)
H.walk(H.guest, "the coal chute")
H.take(H.guest)
H.walk(H.guest, "the wine cellar")
say("   the second character's list, from the cellar:", H.listed(H.guest))
H.take(H.guest)
H.state()

# ================================================================ part 4: placings that must fail
say("\n################ PART 4: placings that must leave nothing shut")
K = Game("s4a_fail", [DOORS, CELLAR], guest_at="the wine cellar")
stale = K.thing(K.ws)                                    # the staff as it was seen, worn
with bound(K.ws), K.ws.operation("test", "the staff is put in the pack behind the engine's back"):
    c = K.ws.player.character
    c.inventory.append(c.equipment.pop("main_hand"))
    K.ws.store.save_player(K.ws.player)


def gone():
    rows = placing.place(K.ws, K.ws.acting, placing.Placing(stale, K.part["the doors"].ref, "barred", "stale"))
    say("   place() returned rows:", rows)


K.play(K.ws, "action:other", "[a placing of a thing that is no longer where it was seen]", gone)
K.state()
K.supplied(K.ws, SLIDE, "the doors", keeps="barred")     # now from the pack: the doors are barred, the first character outside
K.state()


with bound(K.ws), K.ws.operation("test", "a pole"):
    pole = objects.make(K.ws.store, K.here, "a boat pole", "long, iron shod", minute=K.ws.minutes)


def beyond():
    ref = next(r for r in holding.reach(K.ws, K.ws.acting, ("lying",)) if r.id == pole.ref)
    rows = placing.place(K.ws, K.ws.acting, placing.Placing(ref, K.part["the wine cellar"].ref, "", "past the bar"))
    say("   place() returned rows:", rows, "| the pole is at:", K.ws.store.load_entity(pole.ref).data.get("part") or "(no part)")


K.play(K.ws, "action:other", "[a placing at a part on the other side of the barred doors]", beyond)


def not_held():
    try:
        placing.place(K.ws, K.ws.acting, placing.Placing(K.thing(K.ws), K.part["the doors"].ref, "blocked", "x"))
    except ValueError as e:
        say("   place() raised:", e)


K.play(K.ws, "action:other", "[a placing that asks for a state no thing may keep]", not_held)

# ================================================================ part 5: what the ordinary narrator is sent
say("")
say("################ PART 5: after a reload, a second character who only looks, on each side: the narrator's request, recorded")
for n, (side, at) in enumerate((("outside, in the open place", ""), ("inside, in the cellar", "the wine cellar"))):
    L = Game(f"s4a_look_{n}", [DOORS, CELLAR], guest_at=at)
    L.supplied(L.ws, SLIDE, "the doors", keeps="barred")
    L.g.reopen(opening=False)
    page = Page()
    looker = L.g.session.scene(L.g.catalog, L.g.store.load_player("guest"), out=page)     # its narrate is the game's own
    d = L.g.store.load_entity(L.part["the doors"].ref)
    say("")
    say(f"   -- the second character stands {side}")
    say("      the engine holds:", [(c["state"], c["what"], "face " + c["face"]) for c in features.causes(d)], "| the staff:",
        holding.position(L.g.store, "ground", L.here, L.staff)[:2])
    del SENT[:], page.lines[:]
    with bound(looker), looker.operation("action:look", "I look at the doors.") as o:
        looker.on_look(types.SimpleNamespace(kind="look", seek="", summary="look at the doors", target="", item=""), "I look at the doors.")
    say("      a look: operation", o.state, (o.failure or "")[:120], "| rows:", [r["kind"] for r in o.rows], "| requests sent to the narrator:", len(SENT))
    for req in SENT[-1:]:
        lines = req.splitlines()
        for i, l in enumerate(lines):
            if l.startswith("THE PARTS OF THIS PLACE"):
                say("        |", l)
                for m in lines[i + 1:]:
                    if not m.startswith("  - "):
                        break
                    say("        |", m)
            elif l.startswith(("LYING ON THE GROUND HERE", "WHAT THE GAME DID THIS TURN", "GAME EVENT", "PLAYER'S WORDS")):
                say("        |", l[:260])
        say("      the word 'quarterstaff' is in the request:", "quarterstaff" in req)
    say("      their page:", [t[:160] for t in page.lines])

# ================================================================ part 6: a thing set down with no part named
say("")
say("################ PART 6: a thing dropped the ordinary way lies where the character stands, on their side of a barred way")
from engine import inventory as inv
M = Game("s4a_drop", [DOORS, CELLAR], guest_at="the wine cellar")
with bound(M.guest), M.guest.operation("test", "a torch for the second character"):
    M.guest.player.character.inventory.append(inv.make_good("torch"))
    M.guest.store.save_player(M.guest.player)
M.supplied(M.ws, SLIDE, "the doors", keeps="barred")              # the first character, outside, bars the doors
drop = lambda scene, name, text: (lambda: scene.on_drop(types.SimpleNamespace(item=name, count=1), text))
M.play(M.guest, "action:drop", "I drop the torch.", drop(M.guest, "torch", "I drop the torch."))
say("   the ground, raw:", [{k: (v.split(":")[-1] if k == "part" and v else v) for k, v in g.items() if k != "item"} | {"item": g["item"]["name"]}
                             for g in M.g.store.load_place(M.here).ground])
with bound(M.guest):
    say("   the second character (in the cellar) is shown on the ground:", M.guest.ground_lines())
with bound(M.ws):
    say("   the first character (outside) is shown on the ground:", M.ws.ground_lines())
M.play(M.ws, "action:pick_up", "[first] I take the torch.", lambda: M.ws.on_pick_up(types.SimpleNamespace(item="torch", count=1), "I take the torch."))
M.play(M.guest, "action:pick_up", "I take the torch.", lambda: M.guest.on_pick_up(types.SimpleNamespace(item="torch", count=1), "I take the torch."))
M.play(M.ws, "action:drop", "[first, standing in the open place] I drop my old weapon.",
       lambda: M.ws.on_drop(types.SimpleNamespace(item=M.ws.player.character.inventory[0].name, count=1), "I drop it."))
say("   the ground, raw:", [{k: (v.split(":")[-1] if k == "part" and v else v) for k, v in g.items() if k != "item"} | {"item": g["item"]["name"]}
                             for g in M.g.store.load_place(M.here).ground])

# ================================================================ part 7: "it", handed on from the step just before
say("")
say("################ PART 7: the pick-up binds through bind: 'it' is the thing the step just before put down")
P = Game("s4a_it", [DOORS, CELLAR], guest_at="the wine cellar")
with bound(P.ws), P.ws.operation("test", "four torches"):
    t4 = inv.make_good("torch")
    t4.quantity = 4
    P.ws.player.character.inventory.append(t4)
    P.ws.store.save_player(P.ws.player)
step = lambda fn, **k: (lambda: fn(types.SimpleNamespace(**k), k.pop("text", "")))
P.play(P.ws, "action:drop", "I drop two torches", lambda: P.ws.on_drop(types.SimpleNamespace(item="torches", count=2), "I drop two torches, then pick it up"))
P.play(P.ws, "action:pick_up", "then pick it up", lambda: P.ws.on_pick_up(types.SimpleNamespace(item="it", count=1), "I drop two torches, then pick it up"))
say("   the pack's torches:", [(i.name, i.quantity) for i in P.g.store.load_player(FIRST).character.inventory if i.name == "torch"],
    "| on the ground:", [g["item"]["name"] for g in P.g.store.load_place(P.here).ground])
P.play(P.ws, "action:drop", "I drop a torch", lambda: P.ws.on_drop(types.SimpleNamespace(item="torch", count=1), "I drop a torch, look at the doors, then pick it up"))
P.play(P.ws, "action:look", "look at the doors (a step that moves nothing)", lambda: None)
P.play(P.ws, "action:pick_up", "then pick it up", lambda: P.ws.on_pick_up(types.SimpleNamespace(item="it", count=1), "I drop a torch, look at the doors, then pick it up"))
say("   on the ground still:", [g["item"]["name"] for g in P.g.store.load_place(P.here).ground])
P.play(P.ws, "action:pick_up", "I take the torch.", lambda: P.ws.on_pick_up(types.SimpleNamespace(item="torch", count=1), "I take the torch."))

# ================================================================ part 8: a broken thing
say("")
say("################ PART 8: a broken thing is still seen and taken, and keeps nothing")
Q = Game("s4a_broken", [DOORS, CELLAR], guest_at="the wine cellar")
with bound(Q.ws), Q.ws.operation("test", "a pole"):
    qpole = objects.make(Q.ws.store, Q.here, "a boat pole", "long, iron shod", minute=Q.ws.minutes)


def bar_with_pole():
    ref = next(r for r in holding.reach(Q.ws, Q.ws.acting, ("lying",)) if r.id == qpole.ref)
    rows = placing.place(Q.ws, Q.ws.acting, placing.Placing(ref, Q.part["the doors"].ref, "barred", "a pole through the handles"))
    say("   place() returned rows:", [(r["kind"], r.get("to") or r.get("cause")) for r in rows])


def doors_now(label):
    d, m = Q.g.store.load_entity(Q.part["the doors"].ref), Q.g.store.meta.minutes
    say(f"   {label}: causes on record {len(features.causes(d))} | way shut: {bool(features.way_shut(Q.g.store, d, m))} | now {features.now_of(d, m, Q.g.store)}"
        f" | the pole: {Q.g.store.load_entity(qpole.ref).state}, placed {Q.g.store.load_entity(qpole.ref).data.get('placed')}")


Q.play(Q.ws, "action:other", "[the pole is put through the handles: the placing supplied]", bar_with_pole)
doors_now("the pole through the handles")
with bound(Q.ws), Q.ws.operation("test", "a writer breaks the pole and tells nobody"):
    objects.change(Q.ws.store, Q.ws.store.load_entity(qpole.ref), "broken", Q.ws.minutes, "a raw write")
doors_now("the pole broken by a raw write, nothing told")
say("   the first character's list:", Q.listed(Q.ws))
with bound(Q.ws), Q.ws.operation("test", "the pole is mended where it lies"):
    objects.change(Q.ws.store, Q.ws.store.load_entity(qpole.ref), "here", Q.ws.minutes, "mended")
doors_now("the pole mended where it lies")
with bound(Q.ws), Q.ws.operation("test", "broken again"):
    objects.change(Q.ws.store, Q.ws.store.load_entity(qpole.ref), "broken", Q.ws.minutes, "a raw write")
Q.play(Q.ws, "action:pick_up", "I take the boat pole.", lambda: Q.ws.on_pick_up(types.SimpleNamespace(item="boat pole", count=1), "I take the boat pole."))
say("   the pole now:", Q.g.store.load_entity(qpole.ref).state, "| owner:", Q.g.store.load_entity(qpole.ref).owner)

# ================================================================ part 9: today's own act moves a thing that keeps a bar
say("")
say("################ PART 9: an act of today's kind moves the pole that keeps the doors barred (the act's own path, the stand-in ruling)")
BARREL = ("the rain barrel", "a stout barrel under the eaves", 0, [])
R = Game("s4a_actmove", [DOORS, BARREL, CELLAR], guest_at="the wine cellar")
with bound(R.ws), R.ws.operation("test", "a pole"):
    rpole = objects.make(R.ws.store, R.here, "a boat pole", "long, iron shod", minute=R.ws.minutes)


def bar_r():
    ref = next(r for r in holding.reach(R.ws, R.ws.acting, ("lying",)) if r.id == rpole.ref)
    placing.place(R.ws, R.ws.acting, placing.Placing(ref, R.part["the doors"].ref, "barred", "a pole through the handles"))


def r_now(label):
    d, m = R.g.store.load_entity(R.part["the doors"].ref), R.g.store.meta.minutes
    e = R.g.store.load_entity(rpole.ref)
    say(f"   {label}: causes on record {len(features.causes(d))} | way shut: {bool(features.way_shut(R.g.store, d, m))} | the pole: part "
        f"{(e.data.get('part') or '').split(':')[-1] or '-'}, face {e.data.get('face')}, placed {e.data.get('placed')}, holds_until {e.data.get('holds_until')}")


def pole_code():
    with bound(R.ws):
        return next(t.code for t in targets.targets_for(R.ws, R.ws.acting).rows if t.ref == rpole.ref)


R.play(R.ws, "action:other", "[the pole is put through the handles: the placing supplied]", bar_r)
r_now("barred by the pole")
R.typed(R.ws, "I put the boat pole on the rain barrel.", {"sense": "yes", "why": "a pole can be carried over", "works": "the pole rests on the barrel",
                                                          "uses": [pole_code(), R.code(R.ws, "the rain barrel")],
                                                          "changes": [{"target": pole_code(), "becomes": "moved", "to": R.code(R.ws, "the rain barrel")}]})
r_now("after the act moved it")
R.typed(R.ws, "I put the boat pole on the doors.", {"sense": "yes", "why": "a pole can be carried back", "works": "the pole rests at the doors",
                                                    "uses": [pole_code(), R.code(R.ws, "the doors")],
                                                    "changes": [{"target": pole_code(), "becomes": "moved", "to": R.code(R.ws, "the doors")}]})
r_now("after an act put it back at the doors")

# ================================================================ part 10: a kept state and a plain one
say("")
say("################ PART 10: a lantern keeps a dark tunnel lit; a ruling then says dark; the lantern is taken")
TUNNEL = ("the old tunnel", "a low brick tunnel", 0, [])
S = Game("s4a_lantern", [TUNNEL], guest_at="")
with bound(S.ws), S.ws.operation("test", "dark, and a lantern"):
    features.change(S.ws, S.ws.store.load_entity(S.part["the old tunnel"].ref), "dark")
    slamp = objects.make(S.ws.store, S.here, "a lantern", "tin, with a horn pane", minute=S.ws.minutes)


def tunnel_now(label):
    t, m = S.g.store.load_entity(S.part["the old tunnel"].ref), S.g.store.meta.minutes
    with bound(S.ws):
        line = next((l for l in features.lines(S.ws) if l.startswith("the old tunnel")), "")
    say(f"   {label}: plain {features.plain_now(t, m)} | causes {[(c['state'], c['until']) for c in features.causes(t)]} | now {features.now_of(t, m, S.g.store)}")
    say("      the narrator's line for it:", line)


def hang():
    ref = next(r for r in holding.reach(S.ws, S.ws.acting, ("lying",)) if r.id == slamp.ref)
    placing.place(S.ws, S.ws.acting, placing.Placing(ref, S.part["the old tunnel"].ref, "lit", "hung from a hook"))


tunnel_now("before")
S.play(S.ws, "action:other", "[the lantern is hung in the tunnel: the placing supplied]", hang)
tunnel_now("the lantern hangs")
tcode = S.code(S.ws, "the old tunnel")
S.typed(S.ws, "I throw my cloak over the light so the tunnel goes dark.", {"sense": "yes", "why": "a cloak hides a light", "works": "the tunnel is dark",
                                                                           "uses": [tcode], "changes": [{"target": tcode, "becomes": "state", "state": "dark"}]})
tunnel_now("after a ruling that says dark")
S.play(S.ws, "action:pick_up", "I take the lantern.", lambda: S.ws.on_pick_up(types.SimpleNamespace(item="lantern", count=1), "I take the lantern."))
tunnel_now("the lantern taken")

# ================================================================ part 11: barred by two things, and blocked in itself
say("")
say("################ PART 11: the doors barred by two things and blocked in themselves; a walk to the cellar; the far side's list")
U = Game("s4a_both", [DOORS, CELLAR], guest_at="the wine cellar")
with bound(U.ws), U.ws.operation("test", "a pole"):
    upole = objects.make(U.ws.store, U.here, "a boat pole", "long, iron shod", minute=U.ws.minutes)
U.supplied(U.ws, SLIDE, "the doors", keeps="barred")


def second_bar():
    ref = next(r for r in holding.reach(U.ws, U.ws.acting, ("lying",)) if r.id == upole.ref)
    placing.place(U.ws, U.ws.acting, placing.Placing(ref, U.part["the doors"].ref, "barred", "a pole as well"))


U.play(U.ws, "action:other", "[the pole is put through the handles too: the placing supplied]", second_bar)
with bound(U.ws), U.ws.operation("test", "crates fall against the doors"):
    features.change(U.ws, U.ws.store.load_entity(U.part["the doors"].ref), "blocked")
say("   the first character's list:", U.listed(U.ws))
say("   the second character's list, from the cellar:", U.listed(U.guest))
before = U.g.store.meta.minutes
U.walk(U.ws, "the wine cellar")
say("   minutes passed:", U.g.store.meta.minutes - before)
U.take(U.ws, "I take the boat pole.") if False else U.play(U.ws, "action:pick_up", "I take the boat pole.", lambda: U.ws.on_pick_up(types.SimpleNamespace(item="boat pole", count=1), "I take the boat pole."))
U.take(U.ws, "I take the quarterstaff.")
U.walk(U.ws, "the wine cellar")
U.walk(U.ws, "the doors")

# ================================================================ part 12: what a full pack leaves behind a barred way
say("")
say("################ PART 12: behind barred doors, a full pack leaves a find on the ground: it lies with the one it was left for")
V = Game("s4a_leftover", [DOORS, CELLAR], guest_at="the wine cellar")
V.supplied(V.ws, SLIDE, "the doors", keeps="barred")
with bound(V.guest), V.guest.operation("test", "a pack filled to its last slot"):
    gc = V.guest.player.character
    while len(gc.inventory) < V.guest.pack_slots():
        gc.inventory.append(items.make("quarterstaff"))
    V.guest.store.save_player(V.guest.player)
V.play(V.guest, "action:other", "[the second character, in the cellar, is handed a torch the pack cannot hold]",
       lambda: V.guest.to_pack(inv.make_good("torch")))
say("   the ground, raw:", [{k: (v.split(":")[-1] if k == "part" and v else v) for k, v in g.items() if k != "item"} | {"item": g["item"]["name"]}
                             for g in V.g.store.load_place(V.here).ground])
with bound(V.guest):
    say("   the second character (in the cellar) is shown on the ground:", V.guest.ground_lines())
with bound(V.ws):
    say("   the first character (outside) is shown on the ground:", V.ws.ground_lines())

# ================================================================ part 13: the same staff slid again where it already bars
say("")
say("################ PART 13: the staff already bars the doors, and the same placing is made again without lifting it")
X = Game("s4a_again", [DOORS, CELLAR], guest_at="the wine cellar")
X.supplied(X.ws, SLIDE, "the doors", keeps="barred")
X.supplied(X.ws, "I push the quarterstaff further through the handles.", "the doors", keeps="barred")
xd, xm = X.g.store.load_entity(X.part["the doors"].ref), X.g.store.meta.minutes
say("   the doors' record:", [(c["id"].split(":")[-1], c["state"], "placed", c["placed"], "stands" if holding.stands(X.g.store, c, xd) else "DEAD") for c in features.causes(xd)],
    "| way shut:", bool(features.way_shut(X.g.store, xd, xm)))
X.state()

# ================================================================ nothing in play calls the placing
import pathlib
hits = [str(p).replace("\\", "/") for d in ("engine", "scenes", "npc", "services", "llm", "ui", "storage", "core")
        for p in pathlib.Path(d).rglob("*.py") if "placing.place(" in p.read_text(encoding="utf-8") and p.name != "placing.py"]
say("\ncalls of placing.place outside engine/placing.py, in the game's own folders:", hits)
```

## `s4a_2_cellar.py`

```python
"""Stage 4a, REHEARSAL ONLY. One cellar, carried through the owner's three rulings of 2026-12-04 (D38 the Chalk Door, D39 ordinary
travel needs a usable exit, D40 Detect Magic through barred doors). The place: the doors (depth 0), the wine cellar behind them
(depth 1), and in some cases a coal chute (depth 0) that the cellar also links to. The staff is a magic one. Every bar is made by a
placing a test supplies (placing.place). Run from the root of run/s4a."""
import contextlib
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import actor, crossings, features, holding, items, placing, pulse, targets
from storage.playerstable import FIRST
from ui import console

told = []


class Page(console.Channel):
    def __init__(self):
        self.lines = []

    def write(self, text, end=""):
        if text.strip():
            self.lines.append(text.strip())

    def emit(self, args, sep, end, flush):
        self.write(sep.join(str(a) for a in args), end)


PAGE = Page()


def say(*a):
    print(*a, file=sys.__stdout__)


def bound(scene):
    stack = contextlib.ExitStack()
    stack.enter_context(actor.bind(scene.actor))
    stack.enter_context(scene.store.character_rows(scene.acting))
    return stack


N = [0]


class Cellar:
    """The doors and the wine cellar, with or without a coal chute. `one_at` and `two_at` are part names, or "" for the open place."""
    def __init__(self, chute="", one_at="", two_at=""):
        N[0] += 1
        self.g = simlib.campaign(f"s4a_cellar_{N[0]}", seed=7, location="trading_square")
        ws = self.g.scene
        ws.enter("trading_square")
        self.here = ws.player.location
        self.part = {}
        with ws.operation("test", "set the scene"):
            kind = features.kinds_here(ws.world.places[self.here])[0]
            reg = lambda name, what, depth, links, state="known": features.register(
                ws, self.here, name, kind, what, state, "authored", depth_=depth, links=[self.part[x].ref for x in links])
            self.part["the doors"] = reg("the doors", "tall oak doors with two iron handles", 0, [])
            if chute:
                self.part["the coal chute"] = reg("the coal chute", "an iron chute down from the yard", 0, [], "unseen" if chute == "unseen" else "known")
            self.part["the wine cellar"] = reg("the wine cellar", "a cold cellar behind the doors", 1, ["the doors"] + (["the coal chute"] if chute else []))
            d = ws.store.load_entity(self.part["the doors"].ref)              # read again: registering the cellar wrote the doors' link
            d.data["walls"] = {self.part["the wine cellar"].ref: {}}          # a wall beside the doors, with the cellar beyond it
            ws.store.save_entity(d)
            if chute == "blocked":
                features.change(ws, ws.store.load_entity(self.part["the coal chute"].ref), "blocked")
            ws.store.save_world_state({**pulse.empty_state(ws.minutes), **(ws.store.load_world_state() or {})})
            c = ws.player.character
            c.inventory.append(c.equipment.pop("main_hand"))
            staff = items.make("quarterstaff")
            staff.legendary_effect = "hums when a door is near"               # a magic staff
            c.equipment["main_hand"] = staff
            ws.player.spot = self.part[one_at].ref if one_at else ""
            ws.store.save_player(ws.player)
            other = ws.player.model_copy(deep=True)
            other.character.id, other.character.name = "guest", "Lea"
            other.spot = self.part[two_at].ref if two_at else ""
            other.character.actives, other.party, other.character.companions = [], [], []
            other.character.equipment, other.character.inventory = {}, []
            ws.store.save_player(other, "guest")
        self.staff = staff.uid
        self.one = ws
        self.two = self.g.session.scene(self.g.catalog, other, out=PAGE)
        for s in (self.one, self.two):
            s.narrate = lambda event, text="": told.append(str(event))

    def play(self, scene, kind, text, fn):
        del shown[:], told[:], PAGE.lines[:]
        before = self.g.store.meta.minutes
        with bound(scene), scene.operation(kind, text) as o:
            fn()
        who = "Two" if scene.acting == "guest" else "One"
        me = self.g.store.load_player("guest" if scene.acting == "guest" else FIRST)
        page = [t[:170] for t in PAGE.lines] if scene.acting == "guest" else [t[:170] for k, t in shown]
        say(f"   [{who}] {text}")
        say(f"        page: {page}")
        say(f"        rows: {[r['kind'] + ('>' + r['to'] if r.get('to') else '') for r in o.rows]} | minutes passed: {self.g.store.meta.minutes - before}"
            f" | now in: {me.location}, at {(me.spot or '(no part)').split(':')[-1]}")
        return o

    def bar(self, scene, label):
        def fn():
            ref = next(r for r in holding.reach(scene, scene.acting, ("worn", "pack", "ground")) if r.id == self.staff)
            placing.place(scene, scene.acting, placing.Placing(ref, self.part["the doors"].ref, "barred", "through the handles"))
        self.play(scene, "action:other", label, fn)

    def doors(self):
        d, m = self.g.store.load_entity(self.part["the doors"].ref), self.g.store.meta.minutes
        e = holding._entry(self.g.store.load_place(self.here), self.staff)
        where = f"on the ground at the doors, {e['face']} face" if e else "not on the ground"
        return f"barred: {bool(features.way_shut(self.g.store, d, m))} | the staff: {where}"

    def lists(self, scene):
        with bound(scene):
            door = next(t.line for t in targets.targets_for(scene, scene.acting).rows if t.ref == self.part["the doors"].ref)
            return f"the doors' line: '{door}' | on the ground: {scene.ground_lines()}"

    def travel(self, scene):
        dest = sorted(self.one.world.neighbors(self.here))[0]
        return self.play(scene, "action:go", f"I travel to {self.one.world.places[dest].name}.", lambda: scene.travel_route(dest, "I travel there."))

    def take(self, scene):
        return self.play(scene, "action:pick_up", "I take the quarterstaff.",
                         lambda: scene.on_pick_up(types.SimpleNamespace(item="quarterstaff", count=1), "I take the quarterstaff."))

    def walk(self, scene, part):
        return self.play(scene, "action:move", f"I go to {part}.", lambda: scene.walk_to_part(scene.store.load_entity(self.part[part].ref)))

    def typed(self, scene, text, ruling):
        stub.act_ruling = ruling
        return self.play(scene, "action:other", text, lambda: scene.on_other(types.SimpleNamespace(kind="other", summary=text), text))

    def code(self, scene, part):
        with bound(scene):
            return next(t.code for t in targets.targets_for(scene, scene.acting).rows if t.ref == self.part[part].ref)


# ================================================================ the cellar, barred from within
got = []


def sense(c, scene):
    del got[:]
    c.play(scene, "action:field", "I open my senses to magic.",
           lambda: got.append(scene.field_detect_magic(None, types.SimpleNamespace(), "I open my senses to magic.")))
    say(f"        the narrator is given: {got[0]!r}")


say("######## 1. One stands in the wine cellar and slides a magic staff through the doors' handles. Two stands outside, at the doors.")
C = Cellar(one_at="the wine cellar", two_at="the doors")
C.bar(C.one, "[One, in the cellar] the staff through the handles: the placing supplied")
say("   ", C.doors())

say("\n######## 2. D40: Two, outside, uses Detect Magic. Then One, inside, does.")
sense(C, C.two)
say("    Two's lists:", C.lists(C.two))
C.take(C.two)
sense(C, C.one)
say("    One's lists:", C.lists(C.one))

say("\n######## 3. D38: Two draws a chalk door on the wall beside the doors and steps through")
with bound(C.two):
    walls = crossings._at(C.two, "guest")
say("    walls Two could mark:", [(w.label, "warded" if w.warded else "unwarded", crossings._blocking(C.two, w) or "may be opened") for w in walls])
with bound(C.two), C.two.operation("test", "the door is drawn (the gift's own step, staged)"):
    crossings.draw(C.two, walls[0])
C.play(C.two, "action:move", "I step through the chalk door.", lambda: C.two.cross_chalk_door("guest", walls[0].id))
say("   ", C.doors())
say("    Two's lists:", C.lists(C.two))
C.take(C.two)
say("   ", C.doors())

say("\n######## 4. D38 the other way: One, outside, bars the doors. Two, in the cellar, has the gift and draws a door on the wall toward the doors.")
K = Cellar(one_at="the doors", two_at="the wine cellar")
K.bar(K.one, "[One, outside] the staff through the handles")
K.travel(K.two)
with bound(K.two):
    walls = crossings._at(K.two, "guest")
say("    walls Two could mark:", [(w.label, "warded" if w.warded else "unwarded", crossings._blocking(K.two, w) or "may be opened") for w in walls])
with bound(K.two), K.two.operation("test", "the door is drawn (the gift's own step, staged)"):
    crossings.draw(K.two, walls[0])
K.play(K.two, "action:move", "I step through the chalk door.", lambda: K.two.cross_chalk_door("guest", walls[0].id))
say("   ", K.doors())
K.travel(K.two)

# ================================================================ D39: leaving
say("\n######## 5. D39: One, in the cellar, barred the doors from within; no other way out. One types a travel command.")
D = Cellar(one_at="the wine cellar", two_at="the doors")
D.bar(D.one, "[One, in the cellar] the staff through the handles")
D.travel(D.one)
from engine import exits
forks = [g for g in exits.groups(D.one.world, D.one.here_top()) if len(g["members"]) > 1 and g.get("fork_minutes")]
say(f"    roads out of this town that fork: {len(forks)}")
if forks:
    D.play(D.one, "action:go", "I take the road that forks.", lambda: D.one.leave_by(forks[0], "I take the road."))
world = D.one.world
road = next(r for r in world.roads.values() if D.one.here_top() in (r.from_, r.to) and world.path(r.from_, r.to))
mark = {"id": "mark_cart", "a": road.from_, "b": road.to, "frac": 0.5, "title": "An overturned cart"}
n_places = len(world.places)
D.play(D.one, "action:go", "I go back to the overturned cart on the road.", lambda: D.one.go_landmark(mark, "I go back to the cart."))
say(f"    places on the map before the refused walk to the sight: {n_places} | after: {len(world.places)}")
D.play(D.one, "action:explore", "I look for an old shrine in the hills.",
       lambda: D.one.on_explore(types.SimpleNamespace(seek="an old shrine in the hills", destination="", part="", further=False),
                                "I look for an old shrine in the hills."))
say("    One pulls the staff free, then travels with one command:")
D.take(D.one)
D.travel(D.one)

say("\n######## 6. D39: the same, with a known, usable coal chute. One travels without touching the staff.")
E = Cellar(chute="known", one_at="the wine cellar", two_at="the doors")
E.bar(E.one, "[One, in the cellar] the staff through the handles")
E.travel(E.one)
say("   ", E.doors())

say("\n######## 7. D39: One's pack is full when One wants the staff back.")
P = Cellar(one_at="the wine cellar", two_at="the doors")
P.bar(P.one, "[One, in the cellar] the staff through the handles")
with P.one.operation("test", "the pack is filled"):
    c = P.one.player.character
    while len(c.inventory) < P.one.pack_slots():
        c.inventory.append(items.make("dagger"))
    P.one.store.save_player(P.one.player)
say(f"    in One's pack: {len(P.one.player.character.inventory)} of {P.one.pack_slots()}")
P.take(P.one)
P.travel(P.one)
P.play(P.one, "action:drop", "I drop a dagger.", lambda: P.one.on_drop(types.SimpleNamespace(item="dagger", count=1), "I drop a dagger."))
P.take(P.one)
P.travel(P.one)

say("\n######## 8. D39: a character with neither ability, shut in from the OTHER side. One, outside, bars the doors; Two is in the cellar.")
F = Cellar(one_at="the doors", two_at="the wine cellar")
F.bar(F.one, "[One, outside] the staff through the handles")
say("   ", F.doors())
say("    Two's lists:", F.lists(F.two))
F.travel(F.two)
F.walk(F.two, "the doors")
F.take(F.two)
f1 = F.code(F.two, "the doors")
F.typed(F.two, "I throw my shoulder against the doors until they give.", {"sense": "cost", "why": "doors can be forced", "works": "the doors burst open",
                                                                         "uses": [f1], "stakes": {"check": "athletics", "hard": "fair"},
                                                                         "changes": [{"target": f1, "becomes": "state", "state": "opened"}]})
F.play(F.two, "action:explore", "I look for an old shrine in the hills.",
       lambda: F.two.on_explore(types.SimpleNamespace(seek="an old shrine in the hills", destination="", part="", further=False),
                                "I look for an old shrine in the hills."))
with bound(F.two), F.two.operation("test", "the narrator names a coal hatch, and the game keeps it as a part of the place"):
    hatch = features.adopt(F.two, F.here, "the coal hatch", features.kinds_here(F.two.world.places[F.here])[0], "narrated")
parts, edges = features._graph(F.g.store, F.here)
say(f"    a part named into being: {hatch.name} | depth {features.depth(hatch)} | linked to {[x.split(':')[-1] for x in hatch.data.get('links', [])]}"
    f" | joins the open place: {features.HUB in edges[hatch.ref]}")
F.play(F.two, "action:move", "I go to the coal hatch.", lambda: F.two.walk_to_part(F.two.store.load_entity(hatch.ref)))
F.travel(F.two)
with bound(F.two), F.two.operation("test", "four days pass"):
    F.two.advance(4 * 1440)
say("    four days later:", F.doors())
F.travel(F.two)
say("    One, outside, takes the staff back:")
F.take(F.one)
F.travel(F.two)

say("\n######## 9. D39: the same, with a coal chute Two does not know of; then one Two knows of that is blocked by crates")
G = Cellar(chute="unseen", one_at="the doors", two_at="the wine cellar")
G.bar(G.one, "[One, outside] the staff through the handles")
G.travel(G.two)
H = Cellar(chute="blocked", one_at="the doors", two_at="the wine cellar")
H.bar(H.one, "[One, outside] the staff through the handles")
H.travel(H.two)
H.walk(H.two, "the coal chute")
c1 = H.code(H.two, "the coal chute")
H.typed(H.two, "I drag the crates out of the coal chute.", {"sense": "yes", "why": "crates can be moved", "works": "the chute is clear", "uses": [c1],
                                                           "changes": [{"target": c1, "becomes": "state", "state": "cleared"}]})
H.travel(H.two)
say("   ", H.doors())

say("\n######## 10. Nothing kept shut: travel from the cellar is as it is today, also when the doors are plainly blocked")
I = Cellar(one_at="the wine cellar", two_at="the doors")
I.travel(I.one)
J = Cellar(one_at="the wine cellar", two_at="the doors")
with J.one.operation("test", "the doors are blocked, by nothing a thing keeps"):
    features.change(J.one, J.one.store.load_entity(J.part["the doors"].ref), "blocked")
J.walk(J.one, "the doors")
J.travel(J.one)
```

## `s4a_3_beside.py`

```python
"""Stage 4a, REHEARSAL ONLY. A part named into being beside a part that lies behind barred doors, at that part's own depth
(doc 72, 8.3 and 8.15): One bars the doors from outside; Two, in the wine cellar, names "the cold spring" there
(features.adopt, a kind that does not lie deeper), walks to it, and tries to take the staff and to travel. Before
`inside` followed links sideways, the spring counted as outside the doors and both went. Every bar is made by a
placing the test supplies (placing.place). Run from the root of run/s4a."""
import contextlib
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import actor, crossings, features, holding, items, placing, pulse, targets
from storage.playerstable import FIRST
from ui import console

told = []


class Page(console.Channel):
    def __init__(self):
        self.lines = []

    def write(self, text, end=""):
        if text.strip():
            self.lines.append(text.strip())

    def emit(self, args, sep, end, flush):
        self.write(sep.join(str(a) for a in args), end)


PAGE = Page()


def say(*a):
    print(*a, file=sys.__stdout__)


def bound(scene):
    stack = contextlib.ExitStack()
    stack.enter_context(actor.bind(scene.actor))
    stack.enter_context(scene.store.character_rows(scene.acting))
    return stack


N = [0]


class Cellar:
    """The doors and the wine cellar, with or without a coal chute. `one_at` and `two_at` are part names, or "" for the open place."""
    def __init__(self, chute="", one_at="", two_at=""):
        N[0] += 1
        self.g = simlib.campaign(f"s4a_cellar_{N[0]}", seed=7, location="trading_square")
        ws = self.g.scene
        ws.enter("trading_square")
        self.here = ws.player.location
        self.part = {}
        with ws.operation("test", "set the scene"):
            kind = features.kinds_here(ws.world.places[self.here])[0]
            reg = lambda name, what, depth, links, state="known": features.register(
                ws, self.here, name, kind, what, state, "authored", depth_=depth, links=[self.part[x].ref for x in links])
            self.part["the doors"] = reg("the doors", "tall oak doors with two iron handles", 0, [])
            if chute:
                self.part["the coal chute"] = reg("the coal chute", "an iron chute down from the yard", 0, [], "unseen" if chute == "unseen" else "known")
            self.part["the wine cellar"] = reg("the wine cellar", "a cold cellar behind the doors", 1, ["the doors"] + (["the coal chute"] if chute else []))
            d = ws.store.load_entity(self.part["the doors"].ref)              # read again: registering the cellar wrote the doors' link
            d.data["walls"] = {self.part["the wine cellar"].ref: {}}          # a wall beside the doors, with the cellar beyond it
            ws.store.save_entity(d)
            if chute == "blocked":
                features.change(ws, ws.store.load_entity(self.part["the coal chute"].ref), "blocked")
            ws.store.save_world_state({**pulse.empty_state(ws.minutes), **(ws.store.load_world_state() or {})})
            c = ws.player.character
            c.inventory.append(c.equipment.pop("main_hand"))
            staff = items.make("quarterstaff")
            staff.legendary_effect = "hums when a door is near"               # a magic staff
            c.equipment["main_hand"] = staff
            ws.player.spot = self.part[one_at].ref if one_at else ""
            ws.store.save_player(ws.player)
            other = ws.player.model_copy(deep=True)
            other.character.id, other.character.name = "guest", "Lea"
            other.spot = self.part[two_at].ref if two_at else ""
            other.character.actives, other.party, other.character.companions = [], [], []
            other.character.equipment, other.character.inventory = {}, []
            ws.store.save_player(other, "guest")
        self.staff = staff.uid
        self.one = ws
        self.two = self.g.session.scene(self.g.catalog, other, out=PAGE)
        for s in (self.one, self.two):
            s.narrate = lambda event, text="": told.append(str(event))

    def play(self, scene, kind, text, fn):
        del shown[:], told[:], PAGE.lines[:]
        before = self.g.store.meta.minutes
        with bound(scene), scene.operation(kind, text) as o:
            fn()
        who = "Two" if scene.acting == "guest" else "One"
        me = self.g.store.load_player("guest" if scene.acting == "guest" else FIRST)
        page = [t[:170] for t in PAGE.lines] if scene.acting == "guest" else [t[:170] for k, t in shown]
        say(f"   [{who}] {text}")
        say(f"        page: {page}")
        say(f"        rows: {[r['kind'] + ('>' + r['to'] if r.get('to') else '') for r in o.rows]} | minutes passed: {self.g.store.meta.minutes - before}"
            f" | now in: {me.location}, at {(me.spot or '(no part)').split(':')[-1]}")
        return o

    def bar(self, scene, label):
        def fn():
            ref = next(r for r in holding.reach(scene, scene.acting, ("worn", "pack", "ground")) if r.id == self.staff)
            placing.place(scene, scene.acting, placing.Placing(ref, self.part["the doors"].ref, "barred", "through the handles"))
        self.play(scene, "action:other", label, fn)

    def doors(self):
        d, m = self.g.store.load_entity(self.part["the doors"].ref), self.g.store.meta.minutes
        e = holding._entry(self.g.store.load_place(self.here), self.staff)
        where = f"on the ground at the doors, {e['face']} face" if e else "not on the ground"
        return f"barred: {bool(features.way_shut(self.g.store, d, m))} | the staff: {where}"

    def lists(self, scene):
        with bound(scene):
            door = next(t.line for t in targets.targets_for(scene, scene.acting).rows if t.ref == self.part["the doors"].ref)
            return f"the doors' line: '{door}' | on the ground: {scene.ground_lines()}"

    def travel(self, scene):
        dest = sorted(self.one.world.neighbors(self.here))[0]
        return self.play(scene, "action:go", f"I travel to {self.one.world.places[dest].name}.", lambda: scene.travel_route(dest, "I travel there."))

    def take(self, scene):
        return self.play(scene, "action:pick_up", "I take the quarterstaff.",
                         lambda: scene.on_pick_up(types.SimpleNamespace(item="quarterstaff", count=1), "I take the quarterstaff."))

    def walk(self, scene, part):
        return self.play(scene, "action:move", f"I go to {part}.", lambda: scene.walk_to_part(scene.store.load_entity(self.part[part].ref)))

    def typed(self, scene, text, ruling):
        stub.act_ruling = ruling
        return self.play(scene, "action:other", text, lambda: scene.on_other(types.SimpleNamespace(kind="other", summary=text), text))

    def code(self, scene, part):
        with bound(scene):
            return next(t.code for t in targets.targets_for(scene, scene.acting).rows if t.ref == self.part[part].ref)


# ================================================================ a part beside the cellar, named into being at the cellar's depth
say("######## E. One bars the doors from outside; Two, in the cellar, names a spring beside the cellar, walks to it, and tries")
F = Cellar(one_at="the doors", two_at="the wine cellar")
F.bar(F.one, "[One, outside] the staff through the handles")
with bound(F.two), F.two.operation("test", "a spring is named beside the cellar"):
    spring = features.adopt(F.two, F.here, "the cold spring", "spring", "narrated")
parts, edges = features._graph(F.g.store, F.here)
doors = parts[F.part["the doors"].ref]
say(f"    the spring: depth {features.depth(spring)} | linked to {[x.split(':')[-1] for x in spring.data.get('links', [])]}"
    f" | inside the doors: {sorted(x.split(':')[-1] for x in features.inside(parts, doors))}")
F.play(F.two, "action:move", "I go to the cold spring.", lambda: F.two.walk_to_part(F.two.store.load_entity(spring.ref)))
say("    Two's lists:", F.lists(F.two))
F.take(F.two)
say("   ", F.doors())
F.travel(F.two)
```

## `s4a_4_review.py`

```python
"""Stage 4a, REHEARSAL ONLY. The cases a review of doc 72 found (2026-12-04), played on the scratch build of 4a alone. Every bar is
made by a placing the test supplies (placing.place). Run from the root of run/s4a.
A: two plain staffs, one keeping the doors barred, one at the barrel. B: one torch of a pile of five placed to keep a dark tunnel lit.
C: a broken pole put through the handles. D: a chute nobody has found, between the cellar and a yard. E: a loose thing chosen, gone,
and another made under the same ref. F: a bar on a part with nothing beyond it. G: a loose good and a full pack. H: one thing
keeping two states, attached in either order (sustain called itself: no thing in the run is on both lists of keepers)."""
import contextlib
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import actor, features, holding, inventory as inv, items, objects, placing, pulse
from storage.playerstable import FIRST

N = [0]


def say(*a):
    print(*a, file=sys.__stdout__)


def bound(ws):
    st = contextlib.ExitStack()
    st.enter_context(actor.bind(ws.actor))
    st.enter_context(ws.store.character_rows(ws.acting))
    return st


def place_map(parts, spot):
    """parts: (name, depth, links, state). The character stands at `spot`."""
    N[0] += 1
    g = simlib.campaign(f"s4a_review_{N[0]}", seed=7, location="trading_square")
    ws = g.scene
    ws.enter("trading_square")
    here = ws.player.location
    ref = {}
    with bound(ws), ws.operation("test", "set the scene"):
        kind = features.kinds_here(ws.world.places[here])[0]
        for name, d, links, state in parts:
            ref[name] = features.register(ws, here, name, kind, name, state, "authored", depth_=d, links=[ref[x] for x in links]).ref
        ws.store.save_world_state({**pulse.empty_state(ws.minutes), **(ws.store.load_world_state() or {})})
    ws.player.spot = ref[spot]
    ws.store.save_player(ws.player)
    return ws, here, ref


def op(ws, label, fn):
    """One operation, as the game makes them; what reached the page and the rows. A ValueError of the engine is printed."""
    del shown[:]
    out = None
    with bound(ws), ws.operation("action:other", label) as o:
        try:
            out = fn()
        except ValueError as x:
            say(f"   [{label}] refused by the engine: {x}")
            return None
    say(f"   [{label}] page: {[t[:150] for k, t in shown]}")
    say(f"        rows: {[r['kind'] + ('>' + r['to'] if r.get('to') else '') for r in o.rows]}")
    return out


def barred(ws, ref):
    return bool(features.way_shut(ws.store, ws.store.load_entity(ref), ws.minutes))


def ground(ws, here):
    return [(g["item"]["name"], g["item"]["quantity"], (g.get("part") or "").split(":")[-1] or "-") for g in ws.store.load_place(here).ground]


def take(ws, phrase, item):
    return lambda: ws.on_pick_up(types.SimpleNamespace(item=item, count=1), phrase)


def bar_with(ws, R, what, part="the doors", keeps="barred"):
    def fn():
        r = next(x for x in holding.reach(ws, ws.acting, ("worn", "pack", "ground", "hand", "lying")) if x.id == what)
        return placing.place(ws, ws.acting, placing.Placing(r, R[part], keeps, "through the handles"))
    return fn


# ================================================================ A
say("######## A. Two plain staffs: one keeps the doors barred, one lies at the barrel")
for first in ("the barring staff", "the barrel staff"):
    ws, here, R = place_map([("the doors", 0, [], "known"), ("the barrel", 0, [], "known"), ("the wine cellar", 1, ["the doors"], "known")], "the doors")

    def setup():
        c = ws.player.character
        a, b = items.make("quarterstaff"), items.make("quarterstaff")
        c.inventory.append(a)
        ws.store.save_player(ws.player)

        def at_barrel():
            st = ws.store.load_place(here)
            inv.leave_on_ground(st, b, ws.minutes, {"part": R["the barrel"], "face": "near"})
            ws.store.save_place(st)
        if first == "the barrel staff":
            at_barrel()
        bar_with(ws, R, a.uid)()
        if first == "the barring staff":
            at_barrel()
    say(f"  -- listed first: {first}")
    op(ws, "set up", setup)
    say("    ground:", ground(ws, here), "| barred:", barred(ws, R["the doors"]))
    op(ws, "I take the quarterstaff at the barrel.", take(ws, "I take the quarterstaff at the barrel.", "quarterstaff at the barrel"))
    say("    ground:", ground(ws, here), "| barred:", barred(ws, R["the doors"]))
ws, here, R = place_map([("the doors", 0, [], "known"), ("the barrel", 0, [], "known"), ("the wine cellar", 1, ["the doors"], "known")], "the doors")
op(ws, "set up again", lambda: (ws.player.character.inventory.append(items.make("quarterstaff")), ws.store.save_player(ws.player),
                               bar_with(ws, R, ws.player.character.inventory[-1].uid)(),
                               (lambda st: (inv.leave_on_ground(st, items.make("quarterstaff"), ws.minutes,
                                                                {"part": R["the barrel"], "face": "near"}), ws.store.save_place(st)))(
                                   ws.store.load_place(here))))
op(ws, "I take the quarterstaff.", take(ws, "I take the quarterstaff.", "quarterstaff"))
op(ws, "I take the cup at the barrel.", take(ws, "I take the cup at the barrel.", "cup at the barrel"))
say("    ground:", ground(ws, here), "| barred:", barred(ws, R["the doors"]))

# ================================================================ B
say("######## B. One torch of a pile of five on the ground is placed to keep a dark tunnel lit")
ws, here, R = place_map([("the old tunnel", 0, [], "known")], "the old tunnel")


def pile():
    features.change(ws, ws.store.load_entity(R["the old tunnel"]), "dark")
    t = inv.make_good("torch")
    t.quantity = 5
    st = ws.store.load_place(here)
    inv.leave_on_ground(st, t, ws.minutes)
    ws.store.save_place(st)
    return t.uid


uid = op(ws, "the tunnel dark; a pile of five torches, in the open", pile)
pile_before = next(g for g in ws.store.load_place(here).ground if g["item"]["uid"] == uid)
op(ws, "one torch hung to light the tunnel", bar_with(ws, R, uid, part="the old tunnel", keeps="lit"))
pile_after = next(g for g in ws.store.load_place(here).ground if g["item"]["uid"] == uid)
say("    the four: the same id:", pile_after["item"]["uid"] == uid, "| the same minute:", pile_after["minute"] == pile_before["minute"],
    "| at a part:", bool(pile_after.get("part")))
say("    ground:", ground(ws, here), "| the tunnel:", features.now_of(ws.store.load_entity(R["the old tunnel"]), ws.minutes, ws.store))
op(ws, "I take the torches.", take(ws, "I take the torches.", "torches"))
op(ws, "I take the torch at the old tunnel.", take(ws, "I take the torch at the old tunnel.", "torch at the old tunnel"))
say("    ground:", ground(ws, here), "| the tunnel:", features.now_of(ws.store.load_entity(R["the old tunnel"]), ws.minutes, ws.store))

# ================================================================ C
say("######## C. A broken pole is put through the handles")
ws, here, R = place_map([("the doors", 0, [], "known"), ("the wine cellar", 1, ["the doors"], "known")], "the doors")


def broken_pole():
    e = objects.make(ws.store, here, "a boat pole", "long, iron shod", minute=ws.minutes)
    objects.change(ws.store, e, "broken", ws.minutes, "an act")
    return e.ref


pole = op(ws, "a broken pole lies here", broken_pole)
op(ws, "the broken pole through the handles", bar_with(ws, R, pole))
op(ws, "the broken pole leaned at the doors", bar_with(ws, R, pole, keeps=""))
say("    barred:", barred(ws, R["the doors"]), "| the pole:", ws.store.load_entity(pole).state,
    "| at:", (ws.store.load_entity(pole).data.get("part") or "").split(":")[-1])
op(ws, "the pole mended where it lies", lambda: objects.change(ws.store, ws.store.load_entity(pole), "here", ws.minutes, "an act",
                                                               effect="mended"))
say("    barred:", barred(ws, R["the doors"]))

# ================================================================ D
say("######## D. A chute nobody has found joins the cellar to a yard; the doors are barred from outside")
ws, here, R = place_map([("the doors", 0, [], "known"), ("the yard", 0, [], "known"), ("the wine cellar", 1, ["the doors"], "known"),
                         ("the coal chute", 1, ["the wine cellar", "the yard"], "unseen")], "the doors")
staff = items.make("quarterstaff")
op(ws, "the staff through the handles, from outside",
   lambda: (ws.player.character.inventory.append(staff), ws.store.save_player(ws.player), bar_with(ws, R, staff.uid)()))
ws.player.spot = R["the wine cellar"]
ws.store.save_player(ws.player)
op(ws, "I go to the yard.", lambda: ws.walk_to_part(ws.store.load_entity(R["the yard"])))
say("    now at:", (ws.store.load_player(FIRST).spot or "").split(":")[-1])
dest = sorted(ws.world.neighbors(here))[0]
op(ws, "I travel on.", lambda: ws.travel_route(dest, "I travel on."))
say("    now in:", ws.store.load_player(FIRST).location)
op(ws, "(the chute is found) I go to the yard.",
   lambda: ((lambda e: (setattr(e, "state", "known"), ws.store.save_entity(e)))(ws.store.load_entity(R["the coal chute"])),
            ws.walk_to_part(ws.store.load_entity(R["the yard"]))))
say("    now at:", (ws.store.load_player(FIRST).spot or "").split(":")[-1])

# ================================================================ E
say("######## E. A loose pole is chosen; it is gone, and another is made under the same ref; the choice is then carried out")
ws, here, R = place_map([("the doors", 0, [], "known")], "the doors")
first = op(ws, "a boat pole lies here", lambda: objects.make(ws.store, here, "a boat pole", "long, iron shod", minute=ws.minutes))
chosen = next(x for x in holding.reach(ws, ws.acting, ("lying",)) if x.id == first.ref)


def swap():
    objects.change(ws.store, ws.store.load_entity(first.ref), "gone", ws.minutes, "faded")
    return objects.make(ws.store, here, "a boat pole", "long, iron shod", minute=ws.minutes)


second = op(ws, "the pole is gone; another is made", swap)
say("    the same ref:", second.ref == first.ref, "| instance numbers:", first.data.get("instance"), second.data.get("instance"))
t = op(ws, "the earlier choice is carried out", lambda: holding.move(ws, ws.acting, chosen, "hand"))
say("    the transfer:", t.status, t.why, "| the new pole:", ws.store.load_entity(second.ref).state)

# ================================================================ F
say("######## F. A bar on doors with nothing beyond them")
ws, here, R = place_map([("the doors", 0, [], "known"), ("the office", 0, ["the doors"], "known")], "the doors")
staff = items.make("quarterstaff")
op(ws, "the staff through the handles",
   lambda: (ws.player.character.inventory.append(staff), ws.store.save_player(ws.player), bar_with(ws, R, staff.uid)()))
say("    barred:", barred(ws, R["the doors"]), "| ground:", ground(ws, here))

# ================================================================ G
say("######## G. A loose torch and a full pack")
ws, here, R = place_map([("the doors", 0, [], "known")], "the doors")


def full():
    objects.make(ws.store, here, "a torch", "pitch-soaked", minute=ws.minutes)
    c = ws.player.character
    c.inventory = []
    while len(c.inventory) < ws.pack_slots():
        c.inventory.append(items.make("dagger"))
    ws.store.save_player(ws.player)


op(ws, "a loose torch; the pack full", full)
op(ws, "I take the torch.", take(ws, "I take the torch.", "torch"))
say("    loose things here:", [(e.name, e.state) for e in objects.here(ws.store, here, ws.minutes)])

# ================================================================ H
say("######## H. One staff keeps the doors barred (no end) and lit (eight hours), attached in either order")
for order in (("barred", "lit"), ("lit", "barred")):
    ws, here, R = place_map([("the doors", 0, [], "known"), ("the wine cellar", 1, ["the doors"], "known")], "the doors")
    staff = items.make("quarterstaff")

    def two():
        ws.player.character.inventory.append(staff)
        ws.store.save_player(ws.player)
        r = next(x for x in holding.reach(ws, ws.acting, ("pack",)) if x.id == staff.uid)
        tr = holding.move(ws, ws.acting, r, "ground", at=R["the doors"])
        for s in order:
            holding.sustain(ws, ws.acting, ws.store.load_entity(R["the doors"]), s, tr.credits[0])
        return tr.credits[0]
    credit = op(ws, f"{order[0]}, then {order[1]}", two)
    pos = holding._entry(ws.store.load_place(here), credit.id)
    say("    holds_until:", pos.get("holds_until"), "| ten days on it keeps (does not age):", objects.keeps(pos, ws.minutes + 14400))
```

## `s4a_5_handoff.py`

```python
"""Stage 4a, REHEARSAL ONLY. The cases a review handoff named (REVIEW_VERIFICATION.md, 2026-12-04), on the scratch build of 4a
alone (B1 to B5 are in it). Run from the root of run/s4a.
R1: a whole line with no thing named, "I set down the lamp", with raw griffon down in the pack (D9's cost). R2: one torch, then two, taken
from one box lot into a full pack. R3: a brace through the handles and a spare leaning at the same doors, in either order, each phrase on a fresh map;
R3b: a staff barring the doors and one at the barrel, in either order; then two staffs that hold nothing, at two parts
(D44's question).
R5: salt, a lantern and a staff put to keep a dark tunnel lit. R8: a line of two steps, a pick-up that stands and a drop of
something not held, with the passage lost."""
import contextlib
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import actor, features, holding, inventory as inv, items, objects, placing, pulse

N = [0]


def say(*a):
    print(*a, file=sys.__stdout__)


def place_map(parts, spot):
    N[0] += 1
    g = simlib.campaign(f"s4a_handoff_{N[0]}", seed=7, location="trading_square")
    ws = g.scene
    ws.enter("trading_square")
    here = ws.player.location
    ref = {}
    with bound(ws), ws.operation("test", "set the scene"):
        kind = features.kinds_here(ws.world.places[here])[0]
        for name, d, links, state in parts:
            ref[name] = features.register(ws, here, name, kind, name, state, "authored", depth_=d, links=[ref[x] for x in links]).ref
        ws.store.save_world_state({**pulse.empty_state(ws.minutes), **(ws.store.load_world_state() or {})})
    ws.player.spot = ref[spot]
    ws.store.save_player(ws.player)
    return ws, here, ref


def bound(ws):
    st = contextlib.ExitStack()
    st.enter_context(actor.bind(ws.actor))
    st.enter_context(ws.store.character_rows(ws.acting))
    return st


def op(ws, label, fn):
    del shown[:]
    out = None
    with bound(ws), ws.operation("action:other", label) as o:
        try:
            out = fn()
        except ValueError as x:
            say(f"   [{label}] refused by the engine: {x}")
            return None
    say(f"   [{label}] page: {[t[:150] for k, t in shown]}")
    say(f"        rows: {[r['kind'] + ('>' + r['to'] if r.get('to') else '') for r in o.rows]}")
    return out


def place_it(ws, R, uid, part, keeps, text="as the ruling says"):
    def fn():
        r = next(x for x in holding.reach(ws, ws.acting, ("worn", "pack", "ground", "hand", "lying")) if x.id == uid)
        return placing.place(ws, ws.acting, placing.Placing(r, R[part], keeps, text))
    return fn


def full_pack(ws, keep=()):
    c = ws.player.character
    c.inventory = list(keep)
    while len(c.inventory) < ws.pack_slots():
        c.inventory.append(items.make("dagger"))
    ws.store.save_player(ws.player)


# ================================================================ R1
say("######## R1. \"I set down the lamp.\", the reader naming no thing; raw griffon down in the pack")
ws, here, R = place_map([("the doors", 0, [], "known")], "the doors")
op(ws, "raw griffon down in the pack", lambda: (ws.player.character.inventory.append(items.make_raw("griffon_down")),
                                                ws.store.save_player(ws.player)))
op(ws, "I set down the lamp.", lambda: ws.on_drop(types.SimpleNamespace(item="", count=1), "I set down the lamp."))
op(ws, "I set down the raw griffon down.", lambda: ws.on_drop(types.SimpleNamespace(item="", count=1), "I set down the raw griffon down."))
say("    in the pack:", [i.name for i in ws.player_of(ws.acting).character.inventory if "griffon" in i.name],
    "| on the ground:", [g["item"]["name"] for g in ws.store.load_place(here).ground])

# ================================================================ R2
say("######## R2. One torch, then two, taken from one box lot into a full pack")
ws, here, R = place_map([("the doors", 0, [], "known")], "the doors")
box = inv.make_good("torch")
box.quantity = 5
op(ws, "five torches in the box; the pack full", lambda: (setattr(ws.player, "stash", [box]), full_pack(ws)))
ws.fld["box"] = {"until": ws.minutes + 600}
for n in (1, 2):
    op(ws, f"I take {n} from the item box.", lambda n=n: ws.on_retrieve(types.SimpleNamespace(item="torch", count=n),
                                                                          f"I take {n} torch from the item box."))
uids = [g["item"]["uid"] for g in ws.store.load_place(here).ground]
say("    ground:", [(g["item"]["quantity"], g["item"]["uid"] == box.uid) for g in ws.store.load_place(here).ground],
    "| piles sharing an id:", len(uids) - len(set(uids)))

# ================================================================ R3
say("######## R3. A brace through the handles and a spare leaning at the same face of the same doors; each phrase on a fresh map")
for first in ("the brace", "the spare"):
    for line, item in (("I take the quarterstaff.", "quarterstaff"), ("I take the quarterstaff from the handles.", "quarterstaff from the handles")):
        ws, here, R = place_map([("the doors", 0, [], "known"), ("the wine cellar", 1, ["the doors"], "known")], "the doors")
        a, b = items.make("quarterstaff"), items.make("quarterstaff")

        def setup():
            ws.player.character.inventory += [a, b]
            ws.store.save_player(ws.player)
            for it, keeps in ([(a, "barred"), (b, "")] if first == "the brace" else [(b, ""), (a, "barred")]):
                place_it(ws, R, it.uid, "the doors", keeps, "through the handles")()
        say(f"  -- listed first: {first}")
        op(ws, "the brace and the spare", setup)
        op(ws, line, lambda line=line, item=item: ws.on_pick_up(types.SimpleNamespace(item=item, count=1), line))
        say("    left lying:", ["brace" if g["item"]["uid"] == a.uid else "spare" for g in ws.store.load_place(here).ground],
            "| barred:", bool(features.way_shut(ws.store, ws.store.load_entity(R["the doors"]), ws.minutes)))

say("######## R3b. A staff barring the doors and a staff at the barrel, in either order; the cup at the barrel, then the quarterstaff")
for first in ("the barring staff", "the barrel staff"):
    ws, here, R = place_map([("the doors", 0, [], "known"), ("the barrel", 0, [], "known"), ("the wine cellar", 1, ["the doors"], "known")],
                            "the doors")
    a, b = items.make("quarterstaff"), items.make("quarterstaff")

    def setup():
        ws.player.character.inventory += [a, b]
        ws.store.save_player(ws.player)
        for it, part, keeps in ([(a, "the doors", "barred"), (b, "the barrel", "")] if first == "the barring staff"
                                else [(b, "the barrel", ""), (a, "the doors", "barred")]):
            place_it(ws, R, it.uid, part, keeps, "through the handles")()
    say(f"  -- listed first: {first}")
    op(ws, "the two staffs", setup)
    for line, item in (("I take the cup at the barrel.", "cup at the barrel"), ("I take the quarterstaff.", "quarterstaff")):
        op(ws, line, lambda line=line, item=item: ws.on_pick_up(types.SimpleNamespace(item=item, count=1), line))
        say("    left lying:", ["the barring staff" if g["item"]["uid"] == a.uid else "the barrel staff" for g in ws.store.load_place(here).ground],
            "| barred:", bool(features.way_shut(ws.store, ws.store.load_entity(R["the doors"]), ws.minutes)))

say("  -- two staffs that hold nothing, one leaning at the doors and one at the barrel (D44's question)")
ws, here, R = place_map([("the doors", 0, [], "known"), ("the barrel", 0, [], "known"), ("the wine cellar", 1, ["the doors"], "known")],
                        "the doors")
a, b = items.make("quarterstaff"), items.make("quarterstaff")
op(ws, "one leaned at the doors, one at the barrel", lambda: (ws.player.character.inventory.extend([a, b]), ws.store.save_player(ws.player),
                                                               place_it(ws, R, a.uid, "the doors", "")(), place_it(ws, R, b.uid, "the barrel", "")()))
for line, item in (("I take the quarterstaff.", "quarterstaff"), ("I take the quarterstaff at the barrel.", "quarterstaff at the barrel")):
    op(ws, line, lambda line=line, item=item: ws.on_pick_up(types.SimpleNamespace(item=item, count=1), line))
say("    left lying:", ["the one at the doors" if g["item"]["uid"] == a.uid else "the one at the barrel" for g in ws.store.load_place(here).ground])

# ================================================================ R5
say("######## R5. Salt, a lantern and a staff, each put to keep a dark tunnel lit")
for what in ("salt", "lantern", "staff"):
    ws, here, R = place_map([("the old tunnel", 0, [], "known")], "the old tunnel")

    def setup():
        features.change(ws, ws.store.load_entity(R["the old tunnel"]), "dark")
        if what == "lantern":
            return objects.make(ws.store, here, "a lantern", "a hooded tin lantern", minute=ws.minutes).ref
        it = inv.make_good("salt") if what == "salt" else items.make("quarterstaff")
        ws.player.character.inventory.append(it)
        ws.store.save_player(ws.player)
        return it.uid
    uid = op(ws, f"the tunnel dark; the {what} at hand", setup)
    op(ws, f"the {what} put to keep the tunnel lit", place_it(ws, R, uid, "the old tunnel", "lit"))
    say("    the tunnel:", features.now_of(ws.store.load_entity(R["the old tunnel"]), ws.minutes, ws.store))

# ================================================================ R8
say("######## R8. \"I pick up the silverleaf, then drop the brooch\", the passage lost")
for lose in (False, True):
    ws, here, R = place_map([("the doors", 0, [], "known")], "the doors")

    def setup():
        st = ws.store.load_place(here)
        inv.leave_on_ground(st, inv.make_good("silverleaf"), ws.minutes, {"part": R["the doors"], "face": "near"})
        ws.store.save_place(st)
    op(ws, "silverleaf lies at the doors", setup)
    real = stub.a_Narration

    def lost(u, k):
        raise RuntimeError("the passage could not be written")
    stub.plan = [{"kind": "pick_up", "item": "silverleaf"}, {"kind": "drop", "item": "brooch"}]
    if lose:
        stub.a_Narration = lost
    del shown[:]
    try:
        ws.turn("I pick up the silverleaf, then drop the brooch.")
    finally:
        stub.plan, stub.a_Narration = None, real
    say(f"   passage {'lost' if lose else 'written'}: page {[t[:120] for k, t in shown]}")
    say("    in the pack:", [i.name for i in ws.player_of(ws.acting).character.inventory if i.name == "silverleaf"])
```

## `s4_1_walkthrough.py`

```python
"""Stage 4, REHEARSAL ONLY. One continuous playthrough on the scratch build (run/s4): the owner's two lines with a correct ruling
supplied, the staff a real worn weapon, doors with two sides, and a second character in a scene of their own on the same save.
The stand-in supplies each ruling; nothing reads the player's intent. Run from the root of run/s4."""
import os
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import actor, features, holding, inventory as inv, items, objects, pulse, targets
from storage.playerstable import FIRST
from ui import console

MISSED = []                                   # reads of a part with causes that passed no store, recorded by this script only
_fallback = features._store


def _probe(store):
    if store is None:
        f = sys._getframe(2)
        MISSED.append(f"{f.f_code.co_filename.replace(chr(92), '/').split('/')[-1]}:{f.f_lineno}")
    return _fallback(store)


features._store = _probe

SLIDE = "I slide my quarterstaff through the two handles to keep the doors shut."
LEAN = "I lean my quarterstaff beside the doors."
told = []


class Page(console.Channel):
    """The second character's own page: what their channel is sent, kept as lines."""
    def __init__(self):
        self.lines = []

    def write(self, text, end=""):
        if text.strip():
            self.lines.append(text.strip())

    def emit(self, args, sep, end, flush):
        self.write(sep.join(str(a) for a in args), end)


PAGE = Page()


def say(*a):
    print(*a, file=sys.__stdout__)


def quiet(scene):
    scene.narrate = lambda event, text="": told.append(str(event))


g = simlib.campaign("s4_walkthrough", seed=7, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
here = ws.player.location
quiet(ws)
with ws.operation("test", "set the scene") as op:
    kind = features.kinds_here(ws.world.places[here])[0]
    doors = features.register(ws, here, "the doors", kind, "tall oak doors with two iron handles", "known", "authored", depth_=0)
    cellar = features.register(ws, here, "the wine cellar", kind, "a cold cellar behind the doors", "known", "authored", depth_=1,
                               links=[doors.ref])
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    c = ws.player.character
    old = c.equipment.pop("main_hand")
    c.inventory.append(old)
    staff = items.make("quarterstaff")
    c.equipment["main_hand"] = staff
    ws.player.spot = ""
    store.save_player(ws.player)
    other = ws.player.model_copy(deep=True)
    other.character.id, other.character.name, other.spot = "guest", "Lea", cellar.ref
    other.character.actives, other.party, other.character.companions = [], [], []
    other.character.equipment, other.character.inventory = {}, []
    store.save_player(other, "guest")
STAFF = staff.uid
say("scene set:", op.state, "| the first character wears:", {s: i.name for s, i in ws.player.character.equipment.items()},
    "| the staff's id:", STAFF[:8], "| the second character stands at:", other.spot.split(":")[-1])
guest = g.session.scene(g.catalog, other, out=PAGE)
quiet(guest)


def bound(scene):
    """A step as the game enters it: this character's actor bound, and the save's rows theirs."""
    import contextlib
    stack = contextlib.ExitStack()
    stack.enter_context(actor.bind(scene.actor))
    stack.enter_context(scene.store.character_rows(scene.acting))
    return stack


def code(scene, ref, line=""):
    return next((t.code for t in targets.targets_for(scene, scene.acting, line).rows if t.ref == ref), None)


def item_code(scene, line):
    return next((t.code for t in targets.targets_for(scene, scene.acting, line).rows if t.kind == "item" and t.ref.endswith(STAFF)), None)


def play(scene, kind, text, fn):
    del shown[:], told[:], PAGE.lines[:]
    with bound(scene), scene.operation(kind, text) as o:
        fn()
    say(f"\n== [{scene.acting}] {text}")
    say("   operation:", o.state, "| failure:", (o.failure or "-")[:140])
    say("   page:", [(k, t[:150]) for k, t in shown] if scene.acting != "guest" else [t[:170] for t in PAGE.lines])
    say("   rows:", [{k: v for k, v in r.items() if k in ("kind", "to", "of", "shown", "cause")} for r in o.rows])
    if told:
        say("   the narrator is told:", told[-1][:330])
    return o


def other_act(scene, text, ruling):
    stub.act_ruling = ruling
    return play(scene, "action:other", text, lambda: scene.on_other(types.SimpleNamespace(kind="other", summary=text), text))


def where_staff():
    c1, c2 = g.store.load_player(FIRST).character, g.store.load_player("guest").character
    for who, c in (("first", c1), ("guest", c2)):
        for slot, it in c.equipment.items():
            if it.uid == STAFF:
                return f"worn by the {who} ({slot})"
        if any(it.uid == STAFF for it in c.inventory):
            return f"in the {who}'s pack"
    e = holding._entry(g.store.load_place(here), STAFF)
    if e is not None:
        return "on the ground: " + str({k: (v.split(":")[-1] if k == "part" and v else v) for k, v in e.items() if k != "item"})
    return "NOWHERE (or under another id)"


def state():
    d = g.store.load_entity(doors.ref)
    m = g.store.meta.minutes
    say("   the staff:", where_staff())
    say("   the doors: causes", [(c["state"], c["what"], "face " + c["face"], "placed", c["placed"], "until", c["until"]) for c in features.causes(d)],
        "| plain", features.plain_now(d, m), "| now", features.now_of(d, m, g.store), "| way shut:", bool(features.way_shut(g.store, d, m)),
        "| the part itself open:", features.open_now(d, m)[0])


def shown_to(scene, line=""):
    with bound(scene):
        return [f"{t.code} {t.line}" for t in targets.targets_for(scene, scene.acting, line).rows if t.kind in ("part", "object", "item")]


walk = lambda scene, e: (lambda: scene.walk_to_part(scene.store.load_entity(e.ref)))
take = lambda scene, name, text: (lambda: scene.on_pick_up(types.SimpleNamespace(item=name, count=1), text))

# ---- 1. the slide line, the short form of the ruling: the doors barred, kept so by the staff
say("\nwhat the act's model would be shown for the slide line:", shown_to(ws, SLIDE))
i1, f1 = item_code(ws, SLIDE), code(ws, doors.ref)
other_act(ws, SLIDE, {"sense": "cost", "why": "a staff through the handles holds doors", "works": "the staff holds the doors shut",
                      "stakes": {"check": "athletics", "hard": "hard"}, "uses": [i1, f1],
                      "changes": [{"target": f1, "becomes": "state", "state": "barred", "held_by": i1, "label": "a staff through the handles"}]})
state()
say("   what the first character's own list shows now:", shown_to(ws, "my quarterstaff"))

# ---- 2. the game closed and opened again
ws = g.reopen(opening=False)
quiet(ws)
guest = g.session.scene(g.catalog, g.store.load_player("guest"), out=PAGE)
quiet(guest)
say("\n== the game closed and opened again")
state()

# ---- 3. the second character, in the cellar, in their own scene
say("\nwhat the second character's own list shows:", shown_to(guest, "I take the quarterstaff"))
play(guest, "action:move", "I go to the doors.", walk(guest, doors))
say("   the second character now stands at:", (g.store.load_player("guest").spot or "(the open place)").split(":")[-1])
play(guest, "action:pick_up", "I take the quarterstaff.", take(guest, "quarterstaff", "I take the quarterstaff."))
state()
play(ws, "action:move", "[first] I go down to the wine cellar.", walk(ws, cellar))
say("   the first character now stands at:", (g.store.load_player(FIRST).spot or "(the open place)").split(":")[-1])

# ---- 4. a second, separate cause, made by an act; then an attempt to open
f1 = code(ws, doors.ref)
other_act(ws, "I pile the crates against the doors.", {"sense": "yes", "why": "crates block doors", "works": "the crates block the doors",
                                                         "uses": [f1], "changes": [{"target": f1, "becomes": "state", "state": "blocked"}]})
state()
other_act(ws, "I heave the doors open.", {"sense": "cost", "why": "doors can be forced", "works": "the doors swing open", "uses": [f1],
                                          "stakes": {"check": "athletics", "hard": "fair"},
                                          "changes": [{"target": f1, "becomes": "state", "state": "opened"}]})
state()

# ---- 5. the first character, on the staff's side, takes it: the ordinary pick-up
play(ws, "action:pick_up", "I pull the quarterstaff free.", take(ws, "quarterstaff", "I pull the quarterstaff free."))
state()
play(guest, "action:move", "I go to the doors.", walk(guest, doors))

# ---- 6. the blockage is cleared; then the same staff is leaned beside the same doors
other_act(ws, "I drag the crates clear of the doors.", {"sense": "yes", "why": "crates can be moved", "works": "the way is clear", "uses": [f1],
                                                          "changes": [{"target": f1, "becomes": "state", "state": "cleared"}]})
state()
say("\nwhat the act's model would be shown for the lean line:", shown_to(ws, LEAN))
i1, f1 = item_code(ws, LEAN), code(ws, doors.ref)
other_act(ws, LEAN, {"sense": "yes", "why": "a staff can lean by a door", "works": "the staff leans beside the doors", "uses": [i1, f1],
                     "changes": [{"target": i1, "becomes": "moved", "to": f1, "label": "beside the doors"}]})
state()

# ---- 7. the game closed and opened again, with the staff leaning there
ws = g.reopen(opening=False)
quiet(ws)
guest = g.session.scene(g.catalog, g.store.load_player("guest"), out=PAGE)
quiet(guest)
say("\n== the game closed and opened again, after the lean")
state()
say("   what the second character's list shows, from the cellar:", shown_to(guest, "I take the quarterstaff"))

# ---- 8. the second character walks through and takes it
play(guest, "action:move", "I go to the doors.", walk(guest, doors))
say("   the second character now stands at:", (g.store.load_player("guest").spot or "(the open place)").split(":")[-1])
say("   what the second character's list shows now:", shown_to(guest, "I take the quarterstaff"))
play(guest, "action:pick_up", "I take the quarterstaff.", take(guest, "quarterstaff", "I take the quarterstaff."))
state()
say("\nreads of a part with causes that passed no store (call sites still to change):", sorted(set(MISSED)))
```

## `s4_3_second_entrance.py`

```python
"""Stage 4, REHEARSAL ONLY. The owner's sequence: one doorway with a second entrance. The doors are barred from within. A second
character, outside, comes up to the barred face, finds the crossing fails, cannot take the staff from there, walks round by the
other entrance, and pulls the staff from the inside. Then the mirror: barred from outside, and the one inside walks round.
The stand-in supplies each ruling. Run from the root of run/s4."""
import contextlib
import os
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import actor, features, holding, items, pulse, targets
from storage.playerstable import FIRST
from ui import console

MISSED = []                                   # reads of a part with causes that passed no store, recorded by this script only
_fallback = features._store


def _probe(store):
    if store is None:
        f = sys._getframe(2)
        MISSED.append(f"{f.f_code.co_filename.replace(chr(92), '/').split('/')[-1]}:{f.f_lineno}")
    return _fallback(store)


features._store = _probe

SLIDE = "I slide my quarterstaff through the two handles to keep the doors shut."


class Page(console.Channel):
    def __init__(self):
        self.lines = []

    def write(self, text, end=""):
        if text.strip():
            self.lines.append(text.strip())

    def emit(self, args, sep, end, flush):
        self.write(sep.join(str(a) for a in args), end)


def say(*a):
    print(*a, file=sys.__stdout__)


def bound(scene):
    stack = contextlib.ExitStack()
    stack.enter_context(actor.bind(scene.actor))
    stack.enter_context(scene.store.character_rows(scene.acting))
    return stack


def world(name, first_spot, guest_spot):
    """Doors, a cellar behind them, and a coal chute that also leads to the cellar. Who stands where is the caller's."""
    g = simlib.campaign(name, seed=7, location="trading_square")
    ws, store = g.scene, g.store
    ws.enter("trading_square")
    here = ws.player.location
    ws.narrate = lambda event, text="": None
    with ws.operation("test", "set the scene"):
        kind = features.kinds_here(ws.world.places[here])[0]
        doors = features.register(ws, here, "the doors", kind, "tall oak doors with two iron handles", "known", "authored", depth_=0)
        chute = features.register(ws, here, "the coal chute", kind, "a hatch in the yard wall, and a slide down", "known", "authored", depth_=0)
        cellar = features.register(ws, here, "the wine cellar", kind, "a cold cellar behind the doors", "known", "authored", depth_=1,
                                   links=[doors.ref, chute.ref])
        store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
        c = ws.player.character
        c.inventory.append(c.equipment.pop("main_hand"))
        staff = items.make("quarterstaff")
        c.equipment["main_hand"] = staff
        spots = {"open": "", "doors": doors.ref, "chute": chute.ref, "cellar": cellar.ref}
        ws.player.spot = spots[first_spot]
        store.save_player(ws.player)
        other = ws.player.model_copy(deep=True)
        other.character.id, other.character.name, other.spot = "guest", "Lea", spots[guest_spot]
        other.character.actives, other.party, other.character.companions = [], [], []
        other.character.equipment, other.character.inventory = {}, []
        store.save_player(other, "guest")
    page = Page()
    guest = g.session.scene(g.catalog, other, out=page)
    guest.narrate = lambda event, text="": None
    return types.SimpleNamespace(g=g, ws=ws, store=store, here=here, doors=doors, chute=chute, cellar=cellar, staff=staff, guest=guest, page=page)


def step(w, scene, kind, text, fn):
    del shown[:], w.page.lines[:]
    with bound(scene), scene.operation(kind, text) as o:
        fn()
    page = [t[:150] for k, t in shown] if scene.acting != "guest" else [t[:150] for t in w.page.lines]
    spot = (w.store.load_player("guest" if scene.acting == "guest" else FIRST).spot or "(the open place)").split(":")[-1]
    say(f"   [{scene.acting}] {text}  ->  {o.state}; page {page}; now stands at: {spot}")


def walk(w, scene, part):
    step(w, scene, "action:move", f"I go to {part.name}.", lambda: scene.walk_to_part(scene.store.load_entity(part.ref)))


def take(w, scene):
    step(w, scene, "action:pick_up", "I take the quarterstaff.",
         lambda: scene.on_pick_up(types.SimpleNamespace(item="quarterstaff", count=1), "I take the quarterstaff."))


def sees(w, scene):
    with bound(scene):
        rows = targets.targets_for(scene, scene.acting, "I take the quarterstaff").rows
    say(f"   [{scene.acting}] is shown:", [t.line for t in rows if t.kind in ("item", "object") or t.ref == w.doors.ref])


def slide(w, scene):
    with bound(scene):
        rows = targets.targets_for(scene, scene.acting, SLIDE).rows
    i = next(t.code for t in rows if t.kind == "item")
    f = next(t.code for t in rows if t.ref == w.doors.ref)
    stub.act_ruling = {"sense": "yes", "works": "the doors are held", "uses": [i, f],
                       "changes": [{"target": f, "becomes": "state", "state": "barred", "held_by": i}]}
    step(w, scene, "action:other", SLIDE, lambda: scene.on_other(types.SimpleNamespace(kind="other", summary=SLIDE), SLIDE))


def facts(w):
    d = w.store.load_entity(w.doors.ref)
    e = holding._entry(w.store.load_place(w.here), w.staff.uid)
    where = "on the ground " + str({k: (v.split(":")[-1] if k == "part" and v else v) for k, v in e.items() if k not in ("item", "minute")}) \
        if e else ("in the guest's pack" if any(i.uid == w.staff.uid for i in w.store.load_player("guest").character.inventory)
                   else "in the first character's pack" if any(i.uid == w.staff.uid for i in w.store.load_player(FIRST).character.inventory)
                   else "worn or gone")
    say("      the staff:", where, "| the doors' way shut:", bool(features.way_shut(w.store, d, w.store.meta.minutes)),
        "| causes:", [(c["state"], c["face"]) for c in features.causes(d)])


say("######## S1. Barred from within. The first character stands in the cellar; the second stands in the open place, outside.")
w = world("s4_second_entrance_1", "cellar", "open")
slide(w, w.ws)
facts(w)
sees(w, w.guest)
walk(w, w.guest, w.doors)
take(w, w.guest)
walk(w, w.guest, w.cellar)
take(w, w.guest)
sees(w, w.guest)
walk(w, w.guest, w.chute)
take(w, w.guest)
walk(w, w.guest, w.cellar)
sees(w, w.guest)
take(w, w.guest)
facts(w)
walk(w, w.guest, w.doors)

say("\n######## S2. The same, but the second character says 'I go to the wine cellar' from the open place, never trying the doors.")
w = world("s4_second_entrance_2", "cellar", "open")
slide(w, w.ws)
take(w, w.guest)
walk(w, w.guest, w.cellar)
take(w, w.guest)
facts(w)

say("\n######## S3. The mirror: barred from outside. The first character stands at the doors; the second stands in the cellar, inside.")
w = world("s4_second_entrance_3", "doors", "cellar")
slide(w, w.ws)
facts(w)
sees(w, w.guest)
walk(w, w.guest, w.doors)
take(w, w.guest)
walk(w, w.guest, w.chute)
take(w, w.guest)
walk(w, w.guest, w.doors)
sees(w, w.guest)
take(w, w.guest)
facts(w)
say("\nreads of a part with causes that passed no store:", sorted(set(MISSED)))
```

## `s4_2_edges.py`

```python
"""Stage 4, REHEARSAL ONLY. The edge cases, each in a fresh campaign on the scratch build (run/s4): the two forms of the ruling, a
partial and a failed roll, a part out of reach, a bar set from the far side, two things keeping one state, a dead record and the same
staff leaned again, a staff moved without being lifted, a full pack, age and the cap, the lantern, a rollback, a thing broken where it
lies, and a bare ruling. The stand-in supplies each ruling. Run from the root of run/s4."""
import os
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import actor, checks, features, holding, inventory as inv, items, objects, pulse, targets
from storage.playerstable import FIRST

MISSED = []                                   # reads of a part with causes that passed no store, recorded by this script only
_fallback = features._store


def _probe(store):
    if store is None:
        f = sys._getframe(2)
        MISSED.append(f"{f.f_code.co_filename.replace(chr(92), '/').split('/')[-1]}:{f.f_lineno}")
    return _fallback(store)


features._store = _probe

told, DEGREE, N = [], ["success"], [0]
checks.roll = lambda odds, rng=None, c=None: (DEGREE[0], 1)


def say(*a):
    print(*a, file=sys.__stdout__)


class W:
    """A fresh campaign: doors with a cellar behind them and an old tunnel, the first character with a quarterstaff worn."""
    def __init__(self, title, worn=True, far_end=False):
        N[0] += 1
        say(f"\n######## E{N[0]}. {title}")
        self.g = simlib.campaign(f"s4_edges_{N[0]}", seed=7, location="trading_square")
        self.ws, self.store = self.g.scene, self.g.store
        ws = self.ws
        ws.enter("trading_square")
        self.here = ws.player.location
        ws.narrate = lambda event, text="": told.append(str(event))
        with ws.operation("test", "set the scene"):
            kind = features.kinds_here(ws.world.places[self.here])[0]
            self.doors = features.register(ws, self.here, "the doors", kind, "tall oak doors with two iron handles", "known", "authored", depth_=0)
            self.cellar = features.register(ws, self.here, "the wine cellar", kind, "a cold cellar behind the doors", "known", "authored",
                                            depth_=1, links=[self.doors.ref])
            self.tunnel = features.register(ws, self.here, "the old tunnel", kind, "a low tunnel behind the stalls", "known", "authored", depth_=0)
            if far_end:                                    # (round 12) a way through the tunnel to shut: a bar needs a far side
                features.register(ws, self.here, "the far end", kind, "where the old tunnel comes out", "known", "authored", depth_=1,
                                  links=[self.tunnel.ref])
            self.store.save_world_state({**pulse.empty_state(ws.minutes), **(self.store.load_world_state() or {})})
            c = ws.player.character
            c.inventory.append(c.equipment.pop("main_hand"))
            self.staff = items.make("quarterstaff")
            if worn:
                c.equipment["main_hand"] = self.staff
            else:
                c.inventory.append(self.staff)
            ws.player.spot = ""
            self.store.save_player(ws.player)

    def code(self, ref, line=""):
        return next((t.code for t in targets.targets_for(self.ws, self.ws.acting, line).rows if t.ref == ref or t.ref.endswith(":" + ref)), None)

    def play(self, kind, text, fn, quiet=False):
        del shown[:], told[:]
        with actor.bind(self.ws.actor), self.store.character_rows(self.ws.acting):
            with self.ws.operation(kind, text) as o:
                fn()
        if not quiet:
            say(f"   [{text}] -> {o.state}" + (f", failure: {o.failure[:90]}" if o.failure else ""))
            say("      page:", [t[:140] for k, t in shown])
        return o

    def act(self, text, ruling, quiet=False):
        stub.act_ruling = ruling
        return self.play("action:other", text, lambda: self.ws.on_other(types.SimpleNamespace(kind="other", summary=text), text), quiet)

    def take(self, name, quiet=False):
        return self.play("action:pick_up", f"I take the {name}.", lambda: self.ws.on_pick_up(types.SimpleNamespace(item=name, count=1), f"I take the {name}."), quiet)

    def walk(self, part, quiet=False):
        return self.play("action:move", f"I go to {part.name}.", lambda: self.ws.walk_to_part(self.store.load_entity(part.ref)), quiet)

    def staff_at(self, uid=None):
        uid = uid or self.staff.uid
        c = self.store.load_player(FIRST).character
        if any(i.uid == uid for i in c.equipment.values()):
            return "worn"
        if any(i.uid == uid for i in c.inventory):
            return "in the pack"
        e = holding._entry(self.store.load_place(self.here), uid)
        return "gone" if e is None else "on the ground " + str({k: (v.split(":")[-1] if k == "part" and v else v) for k, v in e.items() if k not in ("item", "minute")})

    def part(self, p=None):
        d = self.store.load_entity((p or self.doors).ref)
        m = self.store.meta.minutes
        return {"causes": [(c["state"], c["what"], c["face"], c["placed"], "stands" if holding.stands(self.store, c, d) else "DEAD") for c in features.causes(d)],
                "plain": features.plain_now(d, m), "now": features.now_of(d, m, self.store), "way shut": bool(features.way_shut(self.store, d, m))}

    def slide(self, line="I slide my quarterstaff through the two handles to keep the doors shut.", quiet=True):
        i, f = self.code(self.staff.uid, line), self.code(self.doors.ref)
        return self.act(line, {"sense": "cost", "why": "a staff holds doors", "works": "the doors are held", "uses": [i, f],
                               "stakes": {"check": "athletics", "hard": "fair"},
                               "changes": [{"target": f, "becomes": "state", "state": "barred", "held_by": i}]}, quiet)


# ---------------------------------------------------------------- E1: the longer form of the ruling, and the other kind of thing
w = W("a loose pole lying in the place keeps the doors barred (the other kind of thing)")
with w.ws.operation("test", "a pole"):
    pole = objects.make(w.store, w.here, "a boat pole", "long, iron shod", minute=w.ws.minutes)
line = "I shove the boat pole through the handles of the doors."
p, f = w.code(pole.ref), w.code(w.doors.ref)
w.act(line, {"sense": "cost", "why": "a pole holds doors", "works": "the doors are held", "uses": [p, f], "stakes": {"check": "athletics", "hard": "fair"},
             "changes": [{"target": f, "becomes": "state", "state": "barred", "held_by": p}]})
e = w.store.load_entity(pole.ref)
say("   the pole:", (e.state, "part=" + e.data.get("part", "").split(":")[-1], e.data.get("face"), e.data.get("placed"), "holds_until", e.data.get("holds_until")), "| the doors:", w.part())
w.walk(w.cellar)
w.take("boat pole")
say("   the pole:", w.store.load_entity(pole.ref).state, "| the doors:", w.part())

# ---------------------------------------------------------------- E2, E3: a partial and a failed roll, both forms
for degree in ("partial", "failure"):
    for form in ("short",):
        w = W(f"a ruling that also marks the cellar, so it is rolled: the roll comes out {degree} ({form} form)")
        i, f, c2 = w.code(w.staff.uid, "my quarterstaff"), w.code(w.doors.ref), w.code(w.cellar.ref)
        held = ([{"target": f, "becomes": "state", "state": "barred", "held_by": i}] if form == "short" else
                [{"target": i, "becomes": "moved", "to": f}, {"target": f, "becomes": "state", "state": "barred", "needs": [1], "because": "earlier"}])
        DEGREE[0] = degree
        w.act("I slide my quarterstaff through the handles and chalk a mark on the cellar wall.",
              {"sense": "cost", "why": "it can be done", "works": "done", "uses": [i, f], "stakes": {"check": "athletics", "hard": "fair"},
               "fail": "time_lost", "changes": held + [{"target": c2, "becomes": "state", "state": "marked"}]})
        DEGREE[0] = "success"
        say("   the staff:", w.staff_at(), "| the doors:", w.part()["now"], "| the cellar:", w.part(w.cellar)["now"])

# ---------------------------------------------------------------- E4: the part cannot be got to
w = W("the doors cannot be got to (crates piled before them), and the staff is to be slid through")
f = w.code(w.doors.ref)
w.act("I pile the crates against the doors.", {"sense": "yes", "works": "blocked", "uses": [f], "changes": [{"target": f, "becomes": "state", "state": "blocked"}]}, quiet=True)
w.slide(quiet=False)
say("   the staff:", w.staff_at(), "| the doors:", w.part())

# ---------------------------------------------------------------- E5: barred from the far side
w = W("the first character stands in the cellar and bars the doors from within")
w.walk(w.cellar, quiet=True)
w.slide(quiet=False)
say("   the staff:", w.staff_at(), "| the doors:", w.part()["causes"])
w.ws.player.spot = ""                                   # (the harness lifts them back outside, to try the doors from the near side)
w.store.save_player(w.ws.player)
w.walk(w.cellar)
w.take("quarterstaff")

# ---------------------------------------------------------------- E6: two things keep one state
w = W("the staff and a pole both keep the doors barred; one is taken")
with w.ws.operation("test", "a pole"):
    pole = objects.make(w.store, w.here, "a boat pole", "long, iron shod", minute=w.ws.minutes)
w.slide()
p, f = w.code(pole.ref), w.code(w.doors.ref)
w.act("I shove the boat pole through the handles of the doors as well.", {"sense": "yes", "works": "held twice", "uses": [p, f],
                                                             "changes": [{"target": f, "becomes": "state", "state": "barred", "held_by": p}]}, quiet=True)
say("   the doors:", w.part()["causes"])
w.take("quarterstaff")
say("   the doors:", w.part())
w.take("boat pole")
say("   the doors:", w.part())

# ---------------------------------------------------------------- E7: a record nobody cleared, and the same staff leaned at the same doors
w = W("a writer forgets to clear the record: the staff is put back in the pack by a raw write; then the same staff is leaned there")
w.slide()
state = w.store.load_place(w.here)
entry = holding._entry(state, w.staff.uid)
state.ground.remove(entry)
w.store.save_place(state)
me = w.store.load_player(FIRST)
me.character.inventory.append(type(w.staff).model_validate(entry["item"]))
w.store.save_player(me)
w.ws.player.character.inventory.append(type(w.staff).model_validate(entry["item"]))
say("   after the raw write. the staff:", w.staff_at(), "| the doors:", w.part())
line = "I lean my quarterstaff beside the doors."
i, f = w.code(w.staff.uid, line), w.code(w.doors.ref)
w.act(line, {"sense": "yes", "works": "it leans there", "uses": [i, f], "changes": [{"target": i, "becomes": "moved", "to": f}]})
say("   the staff:", w.staff_at(), "| the doors:", w.part())
w.walk(w.cellar)
say("   the first character now stands at:", (w.store.load_player(FIRST).spot or "(the open place)").split(":")[-1])

# ---------------------------------------------------------------- E8: moved without being lifted
w = W("the staff that bars the doors is leaned beside them instead, without being picked up")
w.slide()
line = "I draw the quarterstaff out and lean it beside the doors."
i, f = w.code(w.staff.uid, line), w.code(w.doors.ref)
say("   shown to the act's model:", [t.line for t in targets.targets_for(w.ws, w.ws.acting, line).rows if t.kind == "item"])
w.act(line, {"sense": "yes", "works": "it leans there", "uses": [i, f], "changes": [{"target": i, "becomes": "moved", "to": f}]})
say("   the staff:", w.staff_at(), "| the doors:", w.part())

# ---------------------------------------------------------------- E9: no room in the pack
w = W("the pack is full when the staff is pulled free")
w.slide()
c = w.ws.player.character
while len(c.inventory) < w.ws.pack_slots():
    c.inventory.append(items.make("quarterstaff"))
w.store.save_player(w.ws.player)
w.take("quarterstaff")
say("   the staff:", w.staff_at(), "| the doors:", w.part())

# ---------------------------------------------------------------- E10: age and the cap
w = W("age and the cap: the staff bars the doors for five days; a pole bars the tunnel for forty, and ten more things are left there",
      far_end=True)
with w.ws.operation("test", "a pole"):
    pole = objects.make(w.store, w.here, "a boat pole", "long, iron shod", minute=w.ws.minutes)
w.slide()
p, t = w.code(pole.ref), w.code(w.tunnel.ref)
w.act("I wedge the boat pole across the old tunnel.", {"sense": "yes", "works": "wedged", "uses": [p, t],
                                                       "changes": [{"target": t, "becomes": "state", "state": "barred", "held_by": p}]}, quiet=True)
w.ws.advance(5 * 1440)
say("   five days on. the staff:", w.staff_at(), "| listed on the ground:", [i.name for i in inv.ground_items(w.store.load_place(w.here), w.ws.minutes)])
w.ws.advance(35 * 1440)
with w.ws.operation("test", "ten more things"):
    for k in range(10):
        objects.make(w.store, w.here, f"a crate numbered {k}", "", minute=w.ws.minutes)
lying = [e.name for e in objects.here(w.store, w.here, w.ws.minutes)]
say("   forty days on, ten things made. lying here:", len(lying), "| the pole among them:", "boat pole" in " ".join(lying), "| the tunnel:", w.part(w.tunnel)["now"],
    "| the doors:", w.part()["now"])
w.take("boat pole", quiet=True)
with w.ws.operation("test", "set it down plainly"):
    objects.drop(w.store, w.store.load_entity(pole.ref), w.here, w.ws.minutes)
w.ws.advance(31 * 1440)
say("   the pole, set down plainly and left 31 days: seen lying here:", any("pole" in e.name for e in objects.here(w.store, w.here, w.ws.minutes)))

# ---------------------------------------------------------------- E11: the lantern
w = W("the lantern: a dark tunnel lit while a lantern hangs there, for eight hours at most")
with w.ws.operation("test", "dark, and a lantern"):
    features.change(w.ws, w.store.load_entity(w.tunnel.ref), "dark")
    lantern = objects.make(w.store, w.here, "a lantern", "tin, with a horn pane", minute=w.ws.minutes)
w.take("lantern", quiet=True)
line = "I hang my lantern from the hook at the tunnel's mouth."


def hang():
    l, t = w.code(lantern.ref), w.code(w.tunnel.ref)
    return w.act(line, {"sense": "cost", "works": "the tunnel is lit", "uses": [l, t], "stakes": {"check": "athletics", "hard": "hard"},
                        "changes": [{"target": t, "becomes": "state", "state": "lit", "held_by": l}]})


m0 = w.ws.minutes
hang()
say("   the tunnel:", w.part(w.tunnel), "| what the narrator's list of parts says:", [x for x in features.lines(w.ws) if "tunnel" in x])
w.take("lantern")
say("   the tunnel:", w.part(w.tunnel)["now"])
w.ws.player.spot = ""
hang()
u = w.part(w.tunnel)["now"].get("lit", 0)
say("   hung again. lit until (hours from the first hanging):", round((u - m0) / 60, 1))
w.ws.advance(9 * 60)
e = w.store.load_entity(lantern.ref)
say("   nine hours on. the tunnel:", w.part(w.tunnel), "| the lantern still hangs there:", (e.state, e.data.get("part", "").split(":")[-1]))
w.take("lantern")

# ---------------------------------------------------------------- E12: the operation that takes the staff is rolled back
w = W("the operation that takes the staff fails after the move, and is rolled back")
w.slide()


def take_then_fail():
    w.ws.on_pick_up(types.SimpleNamespace(item="quarterstaff", count=1), "I take the quarterstaff.")
    raise RuntimeError("a fault after the move")


w.play("action:pick_up", "I take the quarterstaff. (a fault follows)", take_then_fail)
w.ws.player = w.store.load_player(FIRST)
say("   the staff:", w.staff_at(), "| the doors:", w.part())

# ---------------------------------------------------------------- E13: the thing is broken where it lies
w = W("the pole that bars the doors is broken where it lies")
with w.ws.operation("test", "a pole"):
    pole = objects.make(w.store, w.here, "a boat pole", "long, iron shod", minute=w.ws.minutes)
p, f = w.code(pole.ref), w.code(w.doors.ref)
w.act("I shove the boat pole through the handles of the doors.", {"sense": "yes", "works": "held", "uses": [p, f],
                                                     "changes": [{"target": f, "becomes": "state", "state": "barred", "held_by": p}]}, quiet=True)
p = w.code(pole.ref)
w.act("I break the boat pole.", {"sense": "yes", "works": "it snaps", "uses": [p], "changes": [{"target": p, "becomes": "broken", "because": "force"}]})
say("   the pole:", w.store.load_entity(pole.ref).state, "| the doors:", w.part())

# ---------------------------------------------------------------- E14: a bare ruling, both settings of the data
for setting in ("optional", "required"):
    w = W(f"a ruling that only says the doors are barred, and names no thing; features.yaml says a thing is {setting} for it")
    features.F["becomes"]["barred"]["held"] = setting
    i, f = w.code(w.staff.uid, "my quarterstaff"), w.code(w.doors.ref)
    w.act("I slide my quarterstaff through the two handles to keep the doors shut.",
          {"sense": "yes", "works": "the doors are held", "uses": [i, f], "changes": [{"target": f, "becomes": "state", "state": "barred"}]})
    say("   the staff:", w.staff_at(), "| the doors:", w.part())
features.F["becomes"]["barred"]["held"] = "optional"

# ---------------------------------------------------------------- E15: no roll is asked for
w = W("the die is made to raise if it is asked for; the slide line, then the lean line, each ruled as hard and at a cost")
asked = []


def no_roll(odds, rng=None, c=None):
    asked.append(odds)
    raise AssertionError("a roll was asked for")


real, checks.roll = checks.roll, no_roll
w.slide(quiet=False)
say("   the staff:", w.staff_at(), "| the doors:", w.part()["now"], "| rolls asked for:", len(asked))
w.take("quarterstaff", quiet=True)
line = "I lean my quarterstaff beside the doors."
i, f = w.code(w.staff.uid, line), w.code(w.doors.ref)
w.act(line, {"sense": "cost", "works": "it leans there", "uses": [i, f], "stakes": {"check": "athletics", "hard": "hard"},
             "changes": [{"target": i, "becomes": "moved", "to": f}]})
say("   the staff:", w.staff_at(), "| the doors:", w.part()["now"], "| rolls asked for:", len(asked))
checks.roll = real

# ---------------------------------------------------------------- E16: a part shut in itself, and the part behind it
w = W("no staff: crates are piled against the doors (a plain blocked state), and the first character walks to the cellar behind them")
f = w.code(w.doors.ref)
w.act("I pile the crates against the doors.", {"sense": "yes", "works": "blocked", "uses": [f],
                                              "changes": [{"target": f, "becomes": "state", "state": "blocked"}]}, quiet=True)
w.walk(w.cellar)
say("   the first character now stands at:", (w.store.load_player(FIRST).spot or "(the open place)").split(":")[-1], "| the doors:", w.part())

# ---------------------------------------------------------------- the longer form: a move, and a state that rests on it
for setting in ("optional", "required"):
    w = W(f"the pole is moved to the doors, and the doors barred as a state that rests on that move, with no held_by; a thing is {setting}")
    features.F["becomes"]["barred"]["held"] = setting
    with w.ws.operation("test", "a pole"):
        pole = objects.make(w.store, w.here, "a boat pole", "long, iron shod", minute=w.ws.minutes)
    p, f = w.code(pole.ref), w.code(w.doors.ref)
    w.act("I shove the boat pole through the handles of the doors.", {"sense": "yes", "works": "held", "uses": [p, f],
          "changes": [{"target": p, "becomes": "moved", "to": f},
                      {"target": f, "becomes": "state", "state": "barred", "needs": [1], "because": "earlier"}]})
    e = w.store.load_entity(pole.ref)
    say("   the pole:", (e.state, "part=" + e.data.get("part", "").split(":")[-1]), "| the doors:", w.part())
    if setting == "optional":
        w.take("boat pole")
        say("   the doors, the pole taken:", w.part())
features.F["becomes"]["barred"]["held"] = "optional"

# ---------------------------------------------------------------- a placing whose line names no part
w = W("the line names the thing and no part: I shove the boat pole through the handles.")
with w.ws.operation("test", "a pole"):
    pole = objects.make(w.store, w.here, "a boat pole", "long, iron shod", minute=w.ws.minutes)
p, f = w.code(pole.ref), w.code(w.doors.ref)
w.act("I shove the boat pole through the handles.", {"sense": "yes", "works": "held", "uses": [p, f],
      "changes": [{"target": f, "becomes": "state", "state": "barred", "held_by": p}]})
say("   the pole:", w.store.load_entity(pole.ref).state, "| the doors:", w.part())

say("\nreads of a part with causes that passed no store (call sites still to change):", sorted(set(MISSED)))
```

## `s4_4_cases.py`

```python
"""Stage 4, REHEARSAL ONLY. Four things the rewrite of doc 72 has to show, on the scratch build (run/s4):
A. A ruling that moves a thing to a part the line does not name ("I move the ivory plaque to the door").
B. A crate used to reach a fixed lamp: the lamp stays lit when the crate is taken away.
C. The map doors -> cellar -> corridor: who can see, take and walk to what, with everything open and with the doors barred from
   within and a coal chute as a second way in.
D. What the ordinary narrator is sent, on a later turn after a reload, for a second character on each side who only looks.
The stand-in supplies each ruling. Run from the root of run/s4."""
import contextlib
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import actor, features, holding, items, objects, pulse, targets
from storage.playerstable import FIRST
from ui import console

SLIDE = "I slide my quarterstaff through the two handles to keep the doors shut."
LEAN = "I lean my quarterstaff beside the doors."
SENT = []                                      # every request sent for a narration, as the stand-in received it
_chat = simlib.below().chat


def chat(*a, **k):
    if (k.get("format") or {}).get("title") == "Narration":
        SENT.append(k["messages"][-1]["content"])
    return _chat(*a, **k)


spy = simlib.stand_in(chat=chat)


class Page(console.Channel):
    def __init__(self):
        self.lines = []

    def write(self, text, end=""):
        if text.strip():
            self.lines.append(text.strip())

    def emit(self, args, sep, end, flush):
        self.write(sep.join(str(a) for a in args), end)


def say(*a):
    print(*a, file=sys.__stdout__)


def bound(scene):
    stack = contextlib.ExitStack()
    stack.enter_context(actor.bind(scene.actor))
    stack.enter_context(scene.store.character_rows(scene.acting))
    return stack


N = [0]


def campaign(parts):
    """A fresh campaign with these parts: (key, name, what, depth, [keys it links to])."""
    N[0] += 1
    g = simlib.campaign(f"s4_cases_{N[0]}", seed=7, location="trading_square")
    ws = g.scene
    ws.enter("trading_square")
    here = ws.player.location
    made = {}
    with ws.operation("test", "set the scene"):
        kind = features.kinds_here(ws.world.places[here])[0]
        for key, name, what, depth, links in parts:
            made[key] = features.register(ws, here, name, kind, what, "known", "authored", depth_=depth, links=[made[k].ref for k in links])
        g.store.save_world_state({**pulse.empty_state(ws.minutes), **(g.store.load_world_state() or {})})
        ws.player.spot = ""
        g.store.save_player(ws.player)
    return types.SimpleNamespace(g=g, ws=ws, store=g.store, here=here, **made)


def code(w, ref, line=""):
    return next((t.code for t in targets.targets_for(w.ws, w.ws.acting, line).rows if t.ref == ref or t.ref.endswith(":" + ref)), None)


def act(w, text, ruling, scene=None):
    scene = scene or w.ws
    stub.act_ruling = ruling
    del shown[:], SENT[:]
    with bound(scene), scene.operation("action:other", text) as o:
        scene.on_other(types.SimpleNamespace(kind="other", summary=text), text)
    say(f"   [{text}] -> {o.state}")
    say("      page:", [t[:150] for k, t in shown])
    say("      rows:", [{k: v for k, v in r.items() if k in ("kind", "to", "of", "shown")} for r in o.rows])
    for req in SENT[-1:]:
        say("      the narrator's GAME EVENT:", next((l[:330] for l in req.split("\n") if l.startswith("GAME EVENT")), "(none)"))
    return o


def sent_lines(req, *heads):
    out = []
    lines = req.split("\n")
    for i, l in enumerate(lines):
        if any(l.startswith(h) for h in heads):
            out.append(l[:300])
            j = i + 1
            while j < len(lines) and lines[j].startswith("  - "):
                out.append(lines[j][:300])
                j += 1
    return out


# ================================================================ A. the plaque, and a part the line does not name
say("######## A. A ruling that moves a thing to a part the line does not name")
w = campaign([("slab", "the slate slab", "A flat slab.", 0, [])])
with w.ws.operation("test", "a plaque"):
    plaque = objects.make(w.store, w.here, "the ivory plaque", "A plain object.", "authored", w.ws.minutes)
pc, sc = code(w, plaque.ref), code(w, w.slab.ref)
ruling = {"sense": "yes", "works": "The plaque is moved.", "uses": [pc], "changes": [{"target": pc, "becomes": "moved", "to": sc}], "fail": "time_lost"}
act(w, "I move the ivory plaque to the door.", ruling)
e = w.store.load_entity(plaque.ref)
say("      the plaque:", e.state, "| at:", e.data.get("part") or "(no part)")
act(w, "I move the ivory plaque to the slate slab.", ruling)
e = w.store.load_entity(plaque.ref)
say("      the plaque:", e.state, "| at:", e.data.get("part", "").split(":")[-1] or "(no part)")

# ================================================================ B. a crate to reach a fixed lamp
say("\n######## B. A crate used to reach a fixed lamp; then the crate is taken away")
w = campaign([("doors", "the doors", "tall oak doors with two iron handles", 0, []),
              ("lamp", "the wall lamp", "an iron lamp fixed high on the wall", 0, [])])
with w.ws.operation("test", "dark, and a crate"):
    features.change(w.ws, w.store.load_entity(w.lamp.ref), "dark")
    crate = objects.make(w.store, w.here, "a crate", "stout, of oak", minute=w.ws.minutes)
say("   the crate's tags:", w.store.load_entity(crate.ref).data.get("tags"))
cc, lc = code(w, crate.ref), code(w, w.lamp.ref)
m0 = w.ws.minutes
act(w, "I push the crate under the wall lamp, climb up and light it.",
    {"sense": "yes", "works": "The lamp is lit.", "uses": [cc, lc],
     "changes": [{"target": cc, "becomes": "moved", "to": lc},
                 {"target": lc, "becomes": "state", "state": "lit", "needs": [1], "because": "earlier"}]})
lamp = w.store.load_entity(w.lamp.ref)
say("      the lamp: plain", features.plain_now(lamp, w.ws.minutes), "| causes", features.causes(lamp), "| lit for (hours):",
    round((features.plain_now(lamp, w.ws.minutes).get("lit", m0) - m0) / 60, 1), "| the crate at:", w.store.load_entity(crate.ref).data.get("part", "").split(":")[-1])
cc, dc = code(w, crate.ref), code(w, w.doors.ref)
act(w, "I drag the crate over to the doors.", {"sense": "yes", "works": "The crate is moved.", "uses": [cc],
                                               "changes": [{"target": cc, "becomes": "moved", "to": dc}]})
lamp = w.store.load_entity(w.lamp.ref)
say("      the lamp, the crate gone from under it:", features.now_of(lamp, w.ws.minutes, w.store), "| the crate at:",
    w.store.load_entity(crate.ref).data.get("part", "").split(":")[-1])

# ================================================================ C. doors -> cellar -> corridor
MAP = [("doors", "the doors", "tall oak doors with two iron handles", 0, []), ("cellar", "the wine cellar", "a cold cellar behind the doors", 1, ["doors"]),
       ("corridor", "the long corridor", "a passage leading on from the cellar", 2, ["cellar"])]
CHUTE = [("doors", "the doors", "tall oak doors with two iron handles", 0, []), ("chute", "the coal chute", "a hatch in the yard wall", 0, []),
         ("cellar", "the wine cellar", "a cold cellar behind the doors", 1, ["doors", "chute"]),
         ("corridor", "the long corridor", "a passage leading on from the cellar", 2, ["cellar"])]


def give_staff(w):
    with w.ws.operation("test", "a staff"):
        c = w.ws.player.character
        c.inventory.append(c.equipment.pop("main_hand"))
        w.staff = items.make("quarterstaff")
        c.equipment["main_hand"] = w.staff
        w.store.save_player(w.ws.player)


def table(w, keys):
    """For a character standing at each place in turn: is the staff seen and in reach, and where does a walk go."""
    pos = holding.position(w.store, "ground", w.here, w.staff.uid)
    say("      the staff lies at:", (pos[0].split(":")[-1], pos[1]), "| the doors' way shut:", bool(features.way_shut(w.store, w.store.load_entity(w.doors.ref), w.ws.minutes)))
    spots = [("the open place", "")] + [(getattr(w, k).name, getattr(w, k).ref) for k in keys]
    for name, spot in spots:
        with_it = features.with_it(w.store, w.here, w.ws.minutes, spot, pos[0], pos[1])
        walks = []
        for k in keys:
            goal = getattr(w, k)
            if goal.ref == spot:
                continue
            ok, stopped, why = features.route(w.store, w.here, w.ws.minutes, spot, goal.ref)
            walks.append(f"{goal.name}: " + ("goes" if ok else "stopped at " + (w.store.load_entity(stopped).name if stopped else "the open place")))
        say(f"      standing at {name}: sees and can take the staff: {with_it} | walks: " + "; ".join(walks))


say("\n######## C1. doors -> cellar -> corridor, everything open, the staff leaning at the doors")
w = campaign(MAP)
give_staff(w)
i, f = code(w, w.staff.uid, LEAN), code(w, w.doors.ref)
act(w, LEAN, {"sense": "yes", "works": "it leans there", "uses": [i, f], "changes": [{"target": i, "becomes": "moved", "to": f}]})
table(w, ["doors", "cellar", "corridor"])
w.ws.player.spot = w.corridor.ref                      # (the harness stands the character in the corridor)
w.store.save_player(w.ws.player)
del shown[:]
with bound(w.ws), w.ws.operation("action:pick_up", "take") as o:
    w.ws.on_pick_up(types.SimpleNamespace(item="quarterstaff", count=1), "I take the quarterstaff.")
say("      from the corridor, the game's own pick-up:", [t[:120] for k, t in shown])

say("\n######## C2. The same map with a coal chute into the cellar; the doors barred from within")
w = campaign(CHUTE)
give_staff(w)
w.ws.player.spot = w.cellar.ref
w.store.save_player(w.ws.player)
i, f = code(w, w.staff.uid, SLIDE), code(w, w.doors.ref)
act(w, SLIDE, {"sense": "yes", "works": "the doors are held", "uses": [i, f], "changes": [{"target": f, "becomes": "state", "state": "barred", "held_by": i}]})
table(w, ["doors", "chute", "cellar", "corridor"])

# ================================================================ D. what the ordinary narrator is sent
say("\n######## D. A later turn after a reload: a second character who only looks, on each side")
for side, spot_key in (("outside, in the open place", ""), ("inside, in the cellar", "cellar")):
    w = campaign(MAP)
    give_staff(w)
    i, f = code(w, w.staff.uid, SLIDE), code(w, w.doors.ref)
    stub.act_ruling = {"sense": "yes", "works": "the doors are held", "uses": [i, f], "changes": [{"target": f, "becomes": "state", "state": "barred", "held_by": i}]}
    with bound(w.ws), w.ws.operation("action:other", SLIDE):
        w.ws.on_other(types.SimpleNamespace(kind="other", summary=SLIDE), SLIDE)
    other = w.ws.player.model_copy(deep=True)
    other.character.id, other.character.name = "guest", "Lea"
    other.spot = getattr(w, spot_key).ref if spot_key else ""
    other.character.actives, other.party, other.character.companions = [], [], []
    other.character.equipment, other.character.inventory = {}, []
    w.store.save_player(other, "guest")
    w.g.reopen(opening=False)
    page = Page()
    guest = w.g.session.scene(w.g.catalog, w.g.store.load_player("guest"), out=page)
    say(f"\n   -- the second character stands {side}. The first slid the staff from outside; the game was closed and opened.")
    d = w.g.store.load_entity(w.doors.ref)
    say("      the engine holds:", [(c["state"], c["what"], "face " + c["face"]) for c in features.causes(d)], "| the staff:",
        holding.position(w.g.store, "ground", w.here, w.staff.uid)[:2])
    with bound(guest):
        say("      what an act of theirs could name:", [t.line for t in targets.targets_for(guest, "guest", "I look at the doors").rows if t.kind in ("part", "item", "object")])
    del SENT[:], page.lines[:]
    with bound(guest), guest.operation("action:look", "I look at the doors.") as o:
        guest.on_look(types.SimpleNamespace(kind="look", seek="", summary="look at the doors", target="", item=""), "I look at the doors.")
    say("      a look: operation", o.state, (o.failure or "")[:120], "| requests sent to the narrator:", len(SENT))
    for req in SENT[-1:]:
        for l in sent_lines(req, "THE PARTS OF THIS PLACE", "LYING ON THE GROUND HERE", "WHAT THE GAME DID THIS TURN", "GAME EVENT"):
            say("        |", l)
    say("      their page:", [t[:160] for t in page.lines])
```
