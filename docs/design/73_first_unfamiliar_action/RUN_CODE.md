# Doc 73's design as code that ran: the scratch build of stage 4

**What this is.** Everything typed into the scratch copy for the runs of `RUN.md` and the tests of `SUITE.md`, and
the three scripts. It is a rehearsal and not a build: no feature number, no tests of its own, no fence. Where it
and doc 73 differ, that is a fault in doc 73 to report.

**The map.** `apply_s4.py` makes the copy and makes every edit. It appends `features_add.py` to
`engine/features.py`, replaces `move` in `engine/holding.py` with the one in `holding_add.py`, and writes
`placing.py` as a new file `engine/placing.py`. The three scripts follow.

## `apply_s4.py`: the edits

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
     '    if becomes == "opened" and causes(e) and way_shut(ws.store, e, ws.minutes):\n'
     '        return ""                                               # (stage 4) a thing still keeps the way shut: nothing is opened\n'),
    ('for k in now_of(e, ws.minutes) if F["becomes"][k].get("shows")', 'for k in now_of(e, ws.minutes, ws.store) if F["becomes"][k].get("shows")'),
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
        out.append(f" {shows}: {objects.name_of(c['what'])} keeps it so." if gets_to(ws, actor_id, part.ref, c["face"])
                   else f" {shows} from the other side.")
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
     '    r = placing.one_form(r)                                 # (stage 4) the two forms of a kept state made one\n'
     '    v = validate(ws, actor_id, T, r, body.reading(ws, actor_id, body_source), source=text if not put else None)\n'
     '    if v.ok:\n'
     '        v.ruling = placing.no_roll(T, v.ruling)             # (stage 4) how hard is the engine\'s, over the changes that stand\n'),
    ('        if t is None:\n            why = "no such target"\n        elif not targets.lands_on(ch.becomes, t.kind):',
     '        from engine import placing\n'
     '        staged = "" if t is None else placing.check(ws, actor_id, T, ch, t)   # (stage 4) a thing put at a part; a state it keeps\n'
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
     '                if at is not None and at.ref != me.spot:\n'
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
    ('        state = self.store.load_place(self.player.location)\n        item = inv.pick_up(state, intent.item or text, self.minutes)\n',
     '        from engine import holding, objects                   # (stage 4) on the mover: what this character can get to, nothing else\n'
     '        every = holding.reach(self, self.acting, ("ground", "lying"))\n'
     '        refs = [r for r in every if holding.in_view(self, self.acting, r)]\n'
     '        named = (intent.item or "").strip()\n'
     '        found = holding.resolve(refs, named or text, whole_words=not named)\n'
     '        if found.ref is not None:\n'
     '            ref = found.ref\n'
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
     '            self.narrate(f"The player picks up {ref.name}{how}." + (" " + freed if freed else ""), text)\n'
     '            return\n'
     '        if holding.resolve([r for r in every if r not in refs], named or text, whole_words=not named).ref is not None:\n'
     '            self.refuse("Nothing of that kind is within your reach here.")   # it lies where they cannot get to: not said where\n'
     '            return\n'
     '        state, item = None, None\n'),
    ('        if not item and self.take_object(intent.item or text, text):\n            return                                           # (f592) a thing lying here, made real by a ruling\n',
     ''),
])
io.open(os.path.join(HERE, "s4_count.txt"), "w").write(str(DONE[0]))
print("stage 4 typed into", DST, "|", DONE[0], "replacements")
```

## `features_add.py`: appended to `engine/features.py`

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


def standing_face(store, e, spot: str) -> str:
    """Which face of `e` a character standing at `spot` is at: "far" when they stand on a part just beyond it, else "near"."""
    parts, _ = _graph(store, e.place)
    return "far" if spot in beyond(parts, e) else "near"


def before(parts: dict, edges: dict, e, minutes: int) -> set:
    """Where a character stands before the near face of a part: at it; and, when the open place leads to it, the open place and the
    other parts the open place leads to. When the part is shut in itself, only at it."""
    if not open_now(e, minutes)[0]:
        return {e.ref}
    if HUB in edges.get(e.ref, ()):
        return {e.ref, HUB} | set(edges[HUB])
    return {e.ref} | {n for n in edges.get(e.ref, ()) if n not in beyond(parts, e)}


def route(store, place_id: str, minutes: int, start: str, goal: str):
    """A walk from `start` (a part's ref, or HUB) to `goal` (a part's ref, or HUB) takes a shortest way the links give. It goes when
    one of the shortest ways crosses no way that is shut and enters no part that is shut. It never takes a longer way round by itself:
    a character who is stopped chooses another way. (ok, where they are stopped, what stops them: ("way", the part whose way is shut)
    or ("part", the shut part) or None)."""
    parts, edges = _graph(store, place_id)
    start = start if start in parts else HUB
    if goal != HUB and goal not in parts:
        return False, start, None
    if start == goal:
        return True, None, None
    shut = {ref for ref, e in parts.items() if causes(e) and way_shut(store, e, minutes)}

    def blocked(a, b):
        for x, y in ((a, b), (b, a)):
            if x in shut and y in beyond(parts, parts[x]):
                return "way", parts[x]
        if b in parts and not open_now(parts[b], minutes)[0]:
            return "part", parts[b]
        return None

    dist, todo = {start: 0}, [start]                                      # how far each part is, by the links alone
    while todo:
        a = todo.pop(0)
        for b in sorted(edges.get(a, ())):
            if b not in dist:
                dist[b] = dist[a] + 1
                todo.append(b)
    if goal not in dist:
        return True, None, None                                           # nothing says how the parts join: as before stage 4

    def ways(a):                                                          # every shortest way from a to the goal, in a fixed order
        if a == goal:
            yield [a]
            return
        for b in sorted(edges.get(a, ())):
            if dist.get(b) == dist[a] + 1 and dist[b] <= dist[goal]:
                for rest in ways(b):
                    yield [a] + rest

    first = None
    for path in ways(start):
        stop = next(((a, why) for a, b in zip(path, path[1:]) if (why := blocked(a, b))), None)
        if stop is None:
            return True, None, None
        first = first or stop
    return False, first[0], first[1]


def with_it(store, place_id: str, minutes: int, spot: str, part_ref: str, face: str) -> bool:
    """Whether a character standing at `spot` is where a thing lying at this face of this part can be seen and taken. No walking is
    counted: a way round does not put a thing in reach. A thing at a part with nothing beyond it, or in the open place, is in reach
    when the walk to it would go."""
    parts, edges = _graph(store, place_id)
    s = spot if spot in parts else HUB
    e = parts.get(part_ref) if part_ref else None
    if part_ref and e is None:
        return False
    far = set(beyond(parts, e)) if e is not None else set()
    if not far:
        return route(store, place_id, minutes, s, part_ref or HUB)[0]
    near = before(parts, edges, e, minutes)
    through = not way_shut(store, e, minutes)                              # an open way: each face can be reached from the other
    if face == "far":
        return s in far or (through and s in near)
    return s in near or (through and s in far)


def blocked_line(ws, actor_id: str, blocker) -> str:
    """Why a character is stopped, in the words their side can know."""
    kind, e = blocker
    if kind == "part":
        return open_now(e, ws.minutes)[1]
    from engine import holding
    cs = way_shut(ws.store, e, ws.minutes)
    shows = F["becomes"][cs[0]["state"]]["shows"]
    seen = [c for c in cs if holding.gets_to(ws, actor_id, e.ref, c["face"])]
    if seen:
        from engine import objects
        return H["way"].format(part=e.name, shows=shows, what=holding.cap(objects.name_of(seen[0]["what"])))
    return H["way_far"].format(part=e.name, shows=shows)
```

## `holding_add.py`: appended to `engine/holding.py`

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
        if e is None or e.state != "here" or e.place != place or e.owner:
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
    cause = {"id": f"cause:{part.ref}:{n}", "holder": part.ref, "state": state, "by": [credit.store, credit.place, credit.id],
             "placed": placed, "face": face, "what": thing, "lasts": "while_supported", "until": until, "text": text,
             "perceptible": "present", "source": {"kind": "act", "operation": op.id if op else "", "actor": actor_id}}
    part.data["causes_made"] = n
    part.data[features.FIELD] = features.causes(part) + [cause]
    store.save_entity(part)
    _set_position(store, credit, {"part": part_ref, "face": face, "placed": placed, "holds_until": until})   # it does not age while it holds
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
        part.data[features.FIELD] = [c for c in features.causes(part) if c not in mine]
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
    want = ref.n if ref.store == "ground" and to in ("pack", "ground") else n      # the whole entry is asked for there
    if held is None:
        return nothing(want, "gone")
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
        for k in POSITION:
            g.pop(k, None)
        g.update(pos)
        g["minute"] = now
        store.save_place(state)
        what = inventory.label(held.thing)
        row = result("left", {"what": what}, of=actor_id, cause="put", item=ref.id, count=held.thing.quantity,
                     line=said(what=what), say=what + " lies " + (f"at {where}" if at else "here") + " now, put there by the player.")
        q = held.thing.quantity                                        # the whole entry moves: `n` is not read
        t = _transfer(q, q, [Debit("", "ground", here, ref.id, q)], [Credit("", "ground", here, ref.id, q)], [held.thing], "", [row])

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
    if was is not None and t.debits:                                   # what was attached to the placement that is no more
        t = dataclasses.replace(t, rows=t.rows + tuple(released(ws, actor_id, ref.store, here, ref.id, was[2])))
    if op is not None and t.credits:
        op.moved.append(t)
    return t
```

## `placing.py`: the new file `engine/placing.py`

```python
"""REHEARSAL ONLY (scratch copy). Stage 4: what an act's ruling may do with a thing and a part, on the engine's side. The ruling is
taken as given: whether it reads the player rightly is a later stage (the owner, 2026-12-03)."""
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


def one_form(r):
    """Before anything is checked: a state that rests on an earlier move of a thing to that same part is a state that thing keeps
    in place. The ruling's two forms are one from here on."""
    moves = {ch.n: ch for ch in r.changes if ch.becomes == "moved" and ch.to}
    out = []
    for ch in r.changes:
        if (ch.becomes == "state" and not ch.held_by and ch.because == "earlier"
                and features.F["becomes"].get(ch.state, {}).get("held")):
            src = next((moves[m] for m in ch.needs if m in moves and moves[m].to == ch.target), None)
            if src is not None:
                ch = ch.model_copy(update={"held_by": src.target})
        out.append(ch)
    return r.model_copy(update={"changes": out})


def no_roll(T, r):
    """After the checks, over the changes that stand: how hard is the engine's. Putting a thing somewhere in reach, and a state a
    thing set down keeps, are done without a roll. A ruling with any other change, or with none left, is rolled as it was ruled."""
    placing = bool(r.changes) and all((ch.becomes == "moved" and T.kind_of(ch.target) in ("item", "object") and T.kind_of(ch.to) == "part")
                                      or (ch.becomes == "state" and ch.held_by) for ch in r.changes)
    return r.model_copy(update={"sense": "yes", "stakes": type(r.stakes)()}) if placing else r


def _thing(ws, actor_id: str, t, p) -> str:
    """Why this thing cannot be put at that part by this character; "" when it can."""
    ref = ref_of(ws, actor_id, t)
    if ref is None:
        return "the thing is gone"
    if ref.store in ("ground", "lying") and not holding.in_view(ws, actor_id, ref):
        return "the thing is out of reach"
    part = ws.store.load_entity(p.ref)
    if part is None or not holding.gets_to(ws, actor_id, part.ref, features.standing_face(ws.store, part, ws.player_of(actor_id).spot or "")):
        return "that part is out of reach"
    return ""


def check(ws, actor_id: str, T, ch, t) -> str:
    """One change, against the world. "" when it is none of stage 4's and the older checks decide; "ok" when it may stand; else why
    not. The verb list is not asked for a move (the owner, 2026-12-03)."""
    from engine import act
    B = features.F["becomes"]
    if ch.becomes == "moved" and t.kind in ("item", "object"):
        p = T.get(ch.to)
        if p is None or p.kind != "part":
            return "a thing is moved to a part of this place"
        return _thing(ws, actor_id, t, p) or "ok"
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
            return _thing(ws, actor_id, s, t) or "ok"
        if state == "opened" and e is not None and features.way_shut(ws.store, e, ws.minutes):
            return "a thing holds it shut"
        if B.get(state, {}).get("held") == "required":
            return "it needs the thing that keeps it so"
    return ""


def put(ws, actor_id: str, T, ch, done: dict):
    """A thing put at a part, once: the move is the mover's. Returns the transfer (None when the thing is gone)."""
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
    narrator is told, or "" when nothing is kept (and then nothing is shut)."""
    s = T.get(ch.held_by)
    tr = done.get(s.ref) if s is not None else None
    if tr is None:
        tr = _place(ws, actor_id, s, part.ref, done)             # the short form: the engine does the placing
    if tr is None or tr.status != "all" or not tr.credits:
        return ""
    credit = tr.credits[0]
    pos = holding.position(ws.store, credit.store, credit.place, credit.id)
    if pos is None or pos[0] != part.ref:
        return ""                                                 # the thing went somewhere else: it keeps nothing here
    cause, row = holding.sustain(ws, actor_id, part, state, credit, text=ch.label)
    return f"{holding.cap(objects.name_of(cause['what']))} is at {part.name} now. " + row["say"]


def said_put(T, ch) -> str:
    """What the narrator is told of a thing put at a part."""
    name = T.get(ch.target).line.split(" (")[0]
    return f"{holding.cap(objects.name_of(name))} is at {T.get(ch.to).line.split(':')[0]} now."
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
    def __init__(self, title, worn=True):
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
w = W("the longer form of the ruling, with a loose pole from the ground (the other kind of thing)")
with w.ws.operation("test", "a pole"):
    pole = objects.make(w.store, w.here, "a boat pole", "long, iron shod", minute=w.ws.minutes)
line = "I shove the boat pole through the handles of the doors."
p, f = w.code(pole.ref), w.code(w.doors.ref)
w.act(line, {"sense": "cost", "why": "a pole holds doors", "works": "the doors are held", "uses": [p, f], "stakes": {"check": "athletics", "hard": "fair"},
             "changes": [{"target": p, "becomes": "moved", "to": f}, {"target": f, "becomes": "state", "state": "barred", "needs": [1], "because": "earlier"}]})
e = w.store.load_entity(pole.ref)
say("   the pole:", (e.state, "part=" + e.data.get("part", "").split(":")[-1], e.data.get("face"), e.data.get("placed"), "holds_until", e.data.get("holds_until")), "| the doors:", w.part())
w.walk(w.cellar)
w.take("boat pole")
say("   the pole:", w.store.load_entity(pole.ref).state, "| the doors:", w.part())

# ---------------------------------------------------------------- E2, E3: a partial and a failed roll, both forms
for degree in ("partial", "failure"):
    for form in ("short", "longer"):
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
w.act("I shove the boat pole through the handles as well.", {"sense": "yes", "works": "held twice", "uses": [p, f],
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
w = W("age and the cap: the staff bars the doors for five days; a pole bars the tunnel for forty, and ten more things are left there")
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
w.act("I shove the boat pole through the handles.", {"sense": "yes", "works": "held", "uses": [p, f],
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

say("\nreads of a part with causes that passed no store (call sites still to change):", sorted(set(MISSED)))
```
