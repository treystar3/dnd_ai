"""(f476) The fence around Bundle D's pure modules: the builders that turn what was read from the save into a speaker's brief, a recall or
a conversation's next step, and decide nothing else. Each is a function of what it is given, so it may not reach the save, a scene or the
model, the clock or a uuid; may not draw dice except from its own keyed stream (engine/streams.py keyed); and may not let an order come
from a set's iteration or an object's id(), the orders that change from one process to the next and would part a replay.

    from tools import purity
    purity.problems(path)            # -> ["engine/brief.py:42: iterates a set unsorted", ...]

tools/sim/fence_476_test.py runs it on every module in PURE that exists; Bundle D adds each pure module to PURE as it is written."""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THING_FUNCTIONS = {"inventory": {"add", "take", "take_item", "move_lots", "remove_goods", "leave_on_ground",
                                 "take_from_ground"},
                   "objects": {"take", "drop", "change", "make", "keep", "hand_on"}, "equipment": {"equip", "unequip"}}
THING_STORES = {"engine/holding.py", *(f"engine/{name}.py" for name in THING_FUNCTIONS)}
THING_FIELDS = {"inventory", "pack", "stash", "key_items", "equipment"}
THING_MUTATORS = {"append", "remove", "pop", "insert", "extend", "clear"}
THING_EXEMPT = {
    ("character/kit.py", "give_starting_kit"): 2,
    ("engine/act.py", "apply"): 1,
    ("engine/act.py", "fail"): 1,
    ("engine/deed_marks.py", "execute"): 1,
    ("engine/folio_seal.py", "execute"): 1,
    ("engine/folio_seal.py", "stock"): 2,
    ("engine/markers.py", "place_marker"): 2,
    ("engine/physical_placement.py", "enroll_fixture"): 1,
    ("engine/physical_placement.py", "execute"): 2,
    ("engine/pulse.py", "apply_one"): 1,
    ("engine/pulse.py", "remove_npc"): 1,
    ("engine/purchase_writes.py", "Purchase.__init__"): 3,
    ("engine/ruling.py", "make_thing"): 1,
    ("engine/shared_support.py", "_reinforce"): 1,
    ("engine/shared_support.py", "bind_carrier"): 3,
    ("scenes/contract_ruling.py", "apply"): 1,
    ("scenes/custody_return.py", "execute"): 1,
    ("scenes/field_actions.py", "FieldActionsBase.ensure_light"): 1,
    ("scenes/field_actions.py", "FieldFunctions.field_salvage"): 1,
    ("scenes/gear_actions.py", "GearActions.gear_click"): 2,
    ("scenes/goddess.py", "ThresholdScene.body"): 1,
    ("scenes/guild_actions.py", "GuildActions.give_badge"): 2,
    ("scenes/guild_actions.py", "GuildActions.on_abandon_quest"): 1,
    ("scenes/guild_actions.py", "GuildActions.on_accept_quest"): 1,
    ("scenes/guild_actions.py", "GuildActions.take_personal"): 1,
    ("scenes/guild_actions.py", "GuildActions.turn_in"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.drop_object"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.give_goods"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.give_to_hire"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.on_answer_discard"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.on_craft"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.on_drop"): 2,
    ("scenes/inventory_actions.py", "InventoryActions.on_give"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.on_pick_up"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.on_retrieve"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.on_store"): 3,
    ("scenes/inventory_actions.py", "InventoryActions.on_use"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.receive_key_item"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.take_object"): 2,
    ("scenes/inventory_actions.py", "InventoryActions.tend_fallen"): 1,
    ("scenes/inventory_actions.py", "InventoryActions.to_pack"): 2,
    ("scenes/law_actions.py", "LawActions.take_loot"): 1,
    ("scenes/lodging_agreement.py", "lapse"): 1,
    ("scenes/orenna_actions.py", "OrennaActions.give_order_coin"): 1,
    ("scenes/road_actions.py", "RoadActions.loot_camp"): 1,
    ("scenes/road_actions.py", "RoadActions.stop_waits"): 1,
    ("scenes/shop_actions.py", "ShopActions.settle_sale"): 2,
    ("scenes/spell_actions.py", "SpellActions.read_codex"): 1,
    ("scenes/spell_actions.py", "SpellActions.read_spell_book"): 1,
    ("scenes/world.py", "WorldScene.equip_command"): 1,
    ("scenes/world.py", "WorldScene.unequip_command"): 1,
    ("services/fight.py", "FightService.use_item"): 1,
}
PURE = ["engine/brief.py", "engine/recall.py", "engine/conversation.py", "engine/time_words.py",   # grows as Bundle D writes them
        "engine/damage.py", "engine/effects.py", "engine/stacking.py", "engine/afflictions.py",     # (f510) Bundle E's rule modules:
        "engine/healing.py", "engine/relics.py", "engine/bosses.py", "engine/behaviors.py"]         # no store, scene, model or clock
FORBIDDEN_IMPORTS = ("storage", "scenes", "llm.gateway", "llm.backend", "time", "datetime", "uuid")   # (f518) nor the model's interface
RANDOM_OK = {"keyed"}                         # streams.keyed(...) is the one die a pure module may roll
# (f501) The DICE fence: the fight modules may roll only the streams (streams.get, keyed, fixed, new_id) and the two named constants, a
# scratch estimate's own die (engine/combat.py danger, Random(seed)) and the mentor probe's steady roll (Random(0)); never a die seeded by
# what was logged or by the clock (decision 5: nothing in play is seeded by what was logged). services/fight.py joins when f503 writes it.
DICE = ["engine/combat.py", "engine/combat_perks.py", "engine/spellcraft.py", "engine/behaviors.py", "engine/healing.py",
        "engine/afflictions.py", "engine/relics.py", "engine/bosses.py", "engine/summons.py", "engine/martial.py", "engine/movement.py",
        "engine/parley.py", "engine/party.py", "scenes/combat_scene.py", "services/fight.py",
        "engine/damage.py", "engine/stacking.py"]                                             # (f504) the declared stages and recipes
DICE_CONSTANTS = {("engine/combat.py", "random.Random(seed)"), ("engine/combat.py", "random.Random(0)")}
# (f503) The fight service (services/fight.py) under the dependency rule: scenes coordinate services; services use rules and
# repositories; a service writes nothing to the console, asks the model nothing, reads no clock, and names its dependencies once.
FIGHT = "services/fight.py"
FIGHT_FORBIDDEN = ("scenes", "ui", "llm.gateway", "llm.embed", "llm.backend", "time", "datetime")       # (f518)
FIGHT_DEPENDS = ("store", "bus", "party", "streams")
# (f503) The write-path rule (tools/sim/battlefield_test.py): nothing outside the battlefield law writes spatial state. The directories
# it reads include services/.
WRITE_SCAN_DIRS = ("engine", "scenes", "npc", "services")
SPATIAL = ("zone_id", "row", "engaged_with", "position_tags", "band", "elevated")
# (f505) The health write-path rule: the health bar is written by engine/damage.py (the declared paths) and engine/combat.py restore, and by
# the sites HP_EXEMPT names, each (file, the line as written): construction and scaling, unmaking and execution, floors and clamps outside
# a blow, heals outside restore, costs and drains, a trap's cut. The list may only shrink (tools/sim/hp_writes_505_test.py pins it).
EFFECT_ALLOWED_FILES = ("engine/effects.py",)      # (f507) the one writer of statuses, strengths, buffs, curses and ground effects
EFFECT_VIEWS = ("statuses", "status_from", "buffs", "curses", "zone_effects", "poison", "poison_fixed", "ignite", "bleed")
EFFECT_MUTATORS = ("pop", "clear", "setdefault", "update", "append", "extend", "remove", "insert")
HP_ALLOWED_FILES = ("engine/damage.py",)
HP_ALLOWED_FUNCTIONS = {("engine/combat.py", "restore")}
HP_EXEMPT = {
    # construction and scaling
    ("engine/combat.py", 'f.max_hp = f.hp = round(f.max_hp * g["health"])'),
    ("engine/combat.py", 'f.max_hp = f.hp = round(f.max_hp * (c["health"] + c["late_health"] * over))'),
    ("engine/bosses.py", 'g.max_hp = g.hp = max(1, round(e.max_hp * B["guard_share"]))'),
    ("engine/events.py", "f.max_hp = f.hp = max(1, round(f.max_hp * scale))"),
    ("engine/party.py", "f.hp = max(1.0, f.max_hp * health_now(member, minutes))"),
    # unmaking and execution: written to zero on purpose, no fall (f768: not a death the fall step tells or pays)
    ("engine/summons.py", "f.hp = 0"),
    ("engine/combat_perks.py", "f.hp = 0"),
    ("scenes/arc_actions.py", "e.hp = 0"),
    # floors and clamps outside a blow
    ("services/fight.py", "x.hp = 1"),
    ("engine/spellcraft.py", "dfn.hp = min(dfn.hp, dfn.max_hp)"),
    ("engine/bosses.py", 'f.hp = max(1, round(f.max_hp * cfg["hp_pct"] / 100))'),
    # heals outside restore
    ("engine/combat_perks.py", "target.hp = min(target.max_hp, target.hp + amount)"),
    ("engine/healing.py", 't.hp = max(1.0, t.max_hp * spec["revive"] * wither_factor(t))'),
    # costs and drains
    ("engine/spellcraft.py", 'att.hp = max(1.0, att.hp - taken * N("pct", 10) / 100)'),
    ("engine/combat.py", 'att.hp = max(1, att.hp - owed * am["overchannel"])'),
    ("engine/relics.py", "f.hp = max(1, f.hp - loss)"),
    ("engine/healing.py", "att.hp -= max(0.0, price)"),
    ("engine/combat_perks.py", "att.hp -= price"),
    # a trap's cut, laid before the fight
    ("scenes/field_actions.py", "e.hp = max(1, round(e.hp * (1 - cut)))"),
}
# (f757) The cause-first rule: damage outside a blow's own path goes through engine/combat.py side_damage, which places its caller's line
# before whatever the damage set off. Any other take_damage call stands here, (file, the line as written): a list that may only shrink
# (tools/sim/cause_first_757_test.py pins it).
TAKE_DAMAGE_ALLOWED_FUNCTIONS = {("engine/combat.py", "side_damage")}
TAKE_DAMAGE_EXEMPT = {
    ("engine/combat.py", "taken = take_damage(combat, dfn, taken, att, rng, att.damage_type, rec=rec, out=landed)"),    # the blow, its line at its own mark
}
# (f766) The one way out of a fight: a fighter is set fled, or taken off a fight's fighter list, by engine/combat.py leave alone, which
# releases every tie first. Any other such write stands here, (file, the line as written): a list that may only shrink
# (tools/sim/leaves_fight_766_test.py pins it). A fighter arriving (append, +=) is no leaving.
LEAVE_ALLOWED_FUNCTIONS = {("engine/combat.py", "leave")}
LEAVE_EXEMPT = {
    ("engine/combat.py", "t.hp, t.shield, t.fled = float(t.max_hp), 0.0, False"),      # a thrall raised: a new fighter made, not one leaving
}
# (f774) The side rule: which side a fighter fights for now is engine/battlefield.py's (is_foe, hostile, kin), the turned mark read
# there alone and written by the turning pair (engine/combat_perks.py turn_foe and turn_back). A comparison of two fighters' .side, or
# the mark named, anywhere else fails, with no list of exceptions. In the engine, where the rules of harm live, a side compared with
# "enemy" fails too (a foe turned keeps that name, so it is the one name turning changes the meaning of), but in a function named here
# with its reason. A side compared with "ally" or "player" names a kind turning never changes; the fight's books in scenes/ and
# services/ (who was killed, who yielded, what the narrator is shown) ask what a fighter came as.
SIDE_ALLOWED_FILES = ("engine/battlefield.py",)
SIDE_ALLOWED_FUNCTIONS = {("engine/combat_perks.py", "turn_foe"), ("engine/combat_perks.py", "turn_back")}
TURNED_MARKS = ("turned", "turned_until")
SIDE_NAME_DIRS = ("engine/",)
SIDE_KIND_FUNCTIONS = {
    ("engine/damage.py", "fall_line"): "the words of a fall follow what the fallen came as, not whom it fought for",
}


def _imports(tree: ast.AST) -> list[tuple[int, str]]:
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out += [(node.lineno, a.name) for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            out.append((node.lineno, mod))
            if mod in ("", "llm"):
                out += [(node.lineno, f"{mod}.{a.name}".lstrip(".")) for a in node.names]
    return out


def _is_set(node: ast.AST) -> bool:
    return isinstance(node, (ast.Set, ast.SetComp)) or (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                                                         and node.func.id in ("set", "frozenset"))


def problems_in(source: str, name: str = "<source>") -> list[str]:
    tree = ast.parse(source)
    bad = []
    for line, mod in _imports(tree):
        if any(mod == f or mod.startswith(f + ".") for f in FORBIDDEN_IMPORTS):
            bad.append(f"{name}:{line}: imports {mod}")
    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.comprehension)) and _is_set(node.iter):
            bad.append(f"{name}:{getattr(node, 'lineno', getattr(node.iter, 'lineno', 0))}: iterates a set unsorted")
        if isinstance(node, ast.Name) and node.id == "id" and isinstance(node.ctx, ast.Load):
            bad.append(f"{name}:{node.lineno}: orders by id()")              # called, or handed on as a sort key
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "random":
                bad.append(f"{name}:{node.lineno}: " + ("makes its own Random" if f.attr in ("Random", "SystemRandom") else f"rolls random.{f.attr}")
                           + " (draw from streams.keyed)")
            if isinstance(f, ast.Name) and f.id == "Random":
                bad.append(f"{name}:{node.lineno}: makes its own Random (draw from streams.keyed)")
            if isinstance(f, ast.Attribute) and f.attr in ("get", "new_id") and isinstance(f.value, ast.Name) and f.value.id == "streams":
                bad.append(f"{name}:{node.lineno}: draws streams.{f.attr} (a pure module draws only streams.keyed)")
        if isinstance(node, (ast.ListComp, ast.GeneratorExp)) and any(_is_set(g.iter) for g in node.generators):
            pass                                                      # reported once, through its comprehension
    return sorted(set(bad), key=lambda b: (int(b.split(":")[1]) if b.split(":")[1].isdigit() else 0, b))


def problems(path: str | Path) -> list[str]:
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    rel = p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else p.name
    return problems_in(p.read_text(encoding="utf-8"), rel)


def check_all() -> list[str]:
    """Every pure module that exists, fenced."""
    out = []
    for rel in PURE:
        if (ROOT / rel).exists():
            out += problems(rel)
    return out


def dice_problems_in(source: str, name: str = "<source>") -> list[str]:
    """(f501) Every die a fight module makes outside the streams: random.Random(...) and random.<roll>(...) calls, less the named constants."""
    tree = ast.parse(source)
    lines = source.splitlines()
    bad = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        is_random = isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "random"
        is_bare = isinstance(f, ast.Name) and f.id in ("Random", "SystemRandom")
        if not (is_random or is_bare):
            continue
        text = lines[node.lineno - 1][node.col_offset:].split(",")[0].split(")")[0] + ")"
        if (name, text) in DICE_CONSTANTS:
            continue
        what = "makes its own Random" if (is_bare or f.attr in ("Random", "SystemRandom")) else f"rolls random.{f.attr}"
        bad.append(f"{name}:{node.lineno}: {what} (draw from the streams: get, keyed, fixed or new_id)")
    return sorted(set(bad), key=lambda b: (int(b.split(":")[1]) if b.split(":")[1].isdigit() else 0, b))


def check_dice() -> list[str]:
    """(f501) Every fight module that exists, under the DICE rule."""
    out = []
    for rel in DICE:
        p = ROOT / rel
        if p.exists():
            out += dice_problems_in(p.read_text(encoding="utf-8"), rel)
    return out


def fight_problems_in(source: str, name: str = FIGHT) -> list[str]:
    """(f503) What the fight service may not do: import scenes, ui, the model's gateway or embedder, or the clock; write to the console;
    print; roll a die outside the streams; depend on anything but store, bus, party and streams (its DEPENDS tuple, read as written)."""
    tree = ast.parse(source)
    bad = []
    for line, mod in _imports(tree):
        if any(mod == f or mod.startswith(f + ".") for f in FIGHT_FORBIDDEN):
            bad.append(f"{name}:{line}: imports {mod}")
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "console":
            bad.append(f"{name}:{node.lineno}: writes to the console (console.{node.attr})")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print":
            bad.append(f"{name}:{node.lineno}: prints")
    bad += dice_problems_in(source, name)
    depends = [n for n in tree.body if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "DEPENDS" for t in n.targets)]
    try:
        names = tuple(ast.literal_eval(depends[0].value)) if depends else ()
    except Exception:
        names = ()
    if names != FIGHT_DEPENDS:
        bad.append(f"{name}: DEPENDS names {names or 'nothing'}; the service depends on {', '.join(FIGHT_DEPENDS)} and nothing else")
    return sorted(set(bad), key=lambda b: (int(b.split(":")[1]) if b.split(":")[1].isdigit() else 0, b))


def check_fight() -> list[str]:
    """(f503) The fight service, fenced."""
    p = ROOT / FIGHT
    return fight_problems_in(p.read_text(encoding="utf-8"), FIGHT) if p.exists() else [f"{FIGHT} is missing"]


def spatial_writes_in(text: str, rel: str) -> list[str]:
    """(f503) The write-path rule on one module's source: every write of a fighter's zone, row, engagement or position tags outside the
    battlefield law (engine/battlefield.py), less combat.enters, the one sanctioned writer (it places a mid-fight joiner)."""
    import re
    if rel == "engine/battlefield.py":
        return []
    out = []
    for m in re.finditer(r"\.(" + "|".join(SPATIAL) + r")\s*=(?!=)", text):
        line = text[:m.start()].count("\n") + 1
        if rel == "engine/combat.py" and "def enters" in text[max(0, m.start() - 800):m.start()] and m.group(1) in ("zone_id", "row", "engaged_with"):
            continue
        out.append(f"{rel}:{line} writes .{m.group(1)}")
    return out


def spatial_writes() -> list[str]:
    """(f503) The write-path rule over every game module (WRITE_SCAN_DIRS), services/ included."""
    out = []
    for d in WRITE_SCAN_DIRS:
        for py in sorted((ROOT / d).glob("*.py")):
            rel = py.relative_to(ROOT).as_posix()
            out += spatial_writes_in(py.read_text(encoding="utf-8"), rel)
    return out


def hp_writes_in(text: str, rel: str) -> list[str]:
    """(f505) Every write of a health bar in one module's source outside the law: the declared paths (engine/damage.py), restore, and the
    named exemptions. Returns 'file:line writes .hp' for each."""
    import re
    if rel in HP_ALLOWED_FILES:
        return []
    allowed_spans = []
    for f_rel, fn_name in HP_ALLOWED_FUNCTIONS:
        if f_rel == rel:
            tree = ast.parse(text)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and node.name == fn_name:
                    allowed_spans.append((node.lineno, node.end_lineno))
    out = []
    for i, line in enumerate(text.split("\n"), 1):
        code = line.split("#")[0]
        if not re.search(r"\.hp\s*(=|-=|\+=)(?!=)", code):
            continue
        if any(a <= i <= b for a, b in allowed_spans) or (rel, line.strip()) in HP_EXEMPT:
            continue
        out.append(f"{rel}:{i} writes .hp")
    return out


def hp_writes() -> list[str]:
    """(f505) The health write-path rule over every game module (WRITE_SCAN_DIRS)."""
    out = []
    for d in WRITE_SCAN_DIRS:
        for py in sorted((ROOT / d).glob("*.py")):
            rel = py.relative_to(ROOT).as_posix()
            out += hp_writes_in(py.read_text(encoding="utf-8"), rel)
    return out


def hp_exempt_missing() -> list[str]:
    """(f505) Every exemption whose line no longer exists in its file: the list may only shrink, and a site that went must leave it."""
    gone = []
    for rel, text in sorted(HP_EXEMPT):
        p = ROOT / rel
        if not p.exists() or not any(l.strip() == text for l in p.read_text(encoding="utf-8").split("\n")):
            gone.append(f"{rel}: {text}")
    return gone


def take_damage_calls_in(text: str, rel: str) -> list[str]:
    """(f757) Every take_damage call in one module's source outside side_damage and the named exemptions, read from the syntax tree.
    Returns 'file:line calls take_damage' for each."""
    tree = ast.parse(text)
    lines = text.split("\n")
    spans = [(n.lineno, n.end_lineno) for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and (rel, n.name) in TAKE_DAMAGE_ALLOWED_FUNCTIONS]
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if (f.id if isinstance(f, ast.Name) else getattr(f, "attr", "")) != "take_damage":
            continue
        if any(a <= node.lineno <= b for a, b in spans) or (rel, lines[node.lineno - 1].strip()) in TAKE_DAMAGE_EXEMPT:
            continue
        out.append(f"{rel}:{node.lineno} calls take_damage")
    return sorted(set(out), key=lambda l: int(l.split(":")[1].split(" ")[0]))


def take_damage_calls() -> list[str]:
    """(f757) The cause-first rule over every game module (WRITE_SCAN_DIRS)."""
    out = []
    for d in WRITE_SCAN_DIRS:
        for py in sorted((ROOT / d).glob("*.py")):
            rel = py.relative_to(ROOT).as_posix()
            out += take_damage_calls_in(py.read_text(encoding="utf-8"), rel)
    return out


def take_damage_exempt_missing() -> list[str]:
    """(f757) Every exempt take_damage call whose line no longer exists in its file: the list may only shrink."""
    return [f"{rel}: {text}" for rel, text in sorted(TAKE_DAMAGE_EXEMPT)
            if not (ROOT / rel).exists() or not any(l.strip() == text for l in (ROOT / rel).read_text(encoding="utf-8").split("\n"))]


def leave_writes_in(text: str, rel: str) -> list[str]:
    """(f766) Every write in one module's source that takes a fighter out of a fight outside engine/combat.py leave and the named
    exemptions, read from the syntax tree: an assignment to .fled (alone or in a tuple), and any write to a .fighters list but an
    arrival (an assignment to it or to an item or slice of it, an augmented assignment other than +=, a del of an item, a call of
    remove, pop or clear on it). Returns 'file:line writes .fled' or 'file:line takes a fighter off .fighters' for each."""
    tree = ast.parse(text)
    lines = text.split("\n")
    spans = [(n.lineno, n.end_lineno) for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and (rel, n.name) in LEAVE_ALLOWED_FUNCTIONS]

    def flat(t):
        if isinstance(t, (ast.Tuple, ast.List)):
            for e in t.elts:
                yield from flat(e)
        else:
            yield t

    def fighters(t) -> bool:
        return isinstance(t, ast.Attribute) and t.attr == "fighters"

    out = []
    for node in ast.walk(tree):
        found = ""
        if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            ts = [x for t in node.targets for x in flat(t)] if isinstance(node, ast.Assign) else list(flat(node.target))
            arrival = isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Add)
            for t in ts:
                if isinstance(t, ast.Attribute) and t.attr == "fled":
                    found = "writes .fled"
                elif not arrival and (fighters(t) or (isinstance(t, ast.Subscript) and fighters(t.value))):
                    found = "takes a fighter off .fighters"
        elif isinstance(node, ast.Delete) and any(isinstance(t, ast.Subscript) and fighters(t.value) for t in node.targets):
            found = "takes a fighter off .fighters"
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("remove", "pop", "clear") \
                and fighters(node.func.value):
            found = "takes a fighter off .fighters"
        if not found or any(a <= node.lineno <= b for a, b in spans) or (rel, lines[node.lineno - 1].strip()) in LEAVE_EXEMPT:
            continue
        out.append(f"{rel}:{node.lineno} {found}")
    return sorted(set(out), key=lambda l: int(l.split(":")[1].split(" ")[0]))


def leave_writes() -> list[str]:
    """(f766) The one-way-out rule over every game module (WRITE_SCAN_DIRS)."""
    out = []
    for d in WRITE_SCAN_DIRS:
        for py in sorted((ROOT / d).glob("*.py")):
            rel = py.relative_to(ROOT).as_posix()
            out += leave_writes_in(py.read_text(encoding="utf-8"), rel)
    return out


def leave_exempt_missing() -> list[str]:
    """(f766) Every exempt write whose line no longer exists in its file: the list may only shrink."""
    return [f"{rel}: {text}" for rel, text in sorted(LEAVE_EXEMPT)
            if not (ROOT / rel).exists() or not any(l.strip() == text for l in (ROOT / rel).read_text(encoding="utf-8").split("\n"))]


def _sided(node) -> bool:
    """(f774) A fighter's side, or a comparison made with one."""
    return (isinstance(node, ast.Attribute) and node.attr == "side") or \
        (isinstance(node, ast.Compare) and any(_sided(x) for x in [node.left, *node.comparators]))


def _names_enemy(node: ast.Compare) -> bool:
    """(f774) A fighter's .side compared with "enemy" (alone, or in a tuple, list or set)."""
    ops = [node.left, *node.comparators]
    lit = lambda x: isinstance(x, ast.Constant) and x.value == "enemy" or \
        isinstance(x, (ast.Tuple, ast.List, ast.Set)) and any(isinstance(e, ast.Constant) and e.value == "enemy" for e in x.elts)
    return any(isinstance(x, ast.Attribute) and x.attr == "side" for x in ops) and any(lit(x) for x in ops)


def side_problems_in(text: str, rel: str) -> list[str]:
    """(f774) Every comparison of two fighters' sides (a.side == b.side, or each side's name compared), every side compared with
    "enemy" in the engine outside the functions SIDE_KIND_FUNCTIONS names, and every naming of the turned mark, in one module's source
    outside engine/battlefield.py and the turning pair, read from the syntax tree. Returns one 'file:line ...' for each."""
    if rel in SIDE_ALLOWED_FILES:
        return []
    tree = ast.parse(text)
    spans = [(n.lineno, n.end_lineno) for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and (rel, n.name) in SIDE_ALLOWED_FUNCTIONS]
    kinds = [(n.lineno, n.end_lineno) for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and (rel, n.name) in SIDE_KIND_FUNCTIONS]
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare) and sum(1 for x in [node.left, *node.comparators] if _sided(x)) >= 2:
            out.append(f"{rel}:{node.lineno} compares two fighters' sides (ask engine/battlefield.py hostile)")
        elif isinstance(node, ast.Compare) and rel.startswith(SIDE_NAME_DIRS) and _names_enemy(node) \
                and not any(a <= node.lineno <= b for a, b in kinds):
            out.append(f"{rel}:{node.lineno} compares a side with \"enemy\" (ask engine/battlefield.py is_foe)")
        elif isinstance(node, ast.Constant) and node.value in TURNED_MARKS and not any(a <= node.lineno <= b for a, b in spans):
            out.append(f"{rel}:{node.lineno} names the turned mark (ask engine/battlefield.py turned)")
    return sorted(set(out), key=lambda l: int(l.split(":")[1].split(" ")[0]))


def side_problems() -> list[str]:
    """(f774) The side rule over every game module (WRITE_SCAN_DIRS)."""
    out = []
    for d in WRITE_SCAN_DIRS:
        for py in sorted((ROOT / d).glob("*.py")):
            rel = py.relative_to(ROOT).as_posix()
            out += side_problems_in(py.read_text(encoding="utf-8"), rel)
    return out


def _hp_target(t) -> bool:
    return isinstance(t, ast.Attribute) and t.attr == "hp"


def _standing(v) -> bool:
    """(f768) A value a floor writes that leaves the fighter standing: a number of 1 or more, max(1, ...), 1 + ..., or its most."""
    one = lambda n: isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and n.value >= 1
    return v is not None and (one(v) or (isinstance(v, ast.Attribute) and v.attr == "max_hp")
                              or (isinstance(v, ast.Call) and getattr(v.func, "id", "") == "max" and bool(v.args) and one(v.args[0]))
                              or (isinstance(v, ast.BinOp) and isinstance(v.op, ast.Add) and (one(v.left) or one(v.right))))


def unfallen_hp_writes_in(text: str, stages, health, floors) -> list[str]:
    """(f768) The fall's fence over the damage stages (engine/damage.py): a stage that writes a health bar is a health stage, which
    every path follows with `fall` (damage.HEALTH, held by engine/data_check.py); a floor whose every write leaves the fighter standing
    (damage.FLOORS); or a caller of fall_step. Returns 'name writes .hp with no fall' or 'name, a floor, may write .hp to zero'."""
    out = []
    for fn in (n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name in stages):
        written = []
        for node in ast.walk(fn):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Tuple) and isinstance(node.value, ast.Tuple):
                        written += [v for e, v in zip(t.elts, node.value.elts) if _hp_target(e)]
                    elif _hp_target(t) or (isinstance(t, ast.Tuple) and any(_hp_target(e) for e in t.elts)):
                        written.append(node.value if _hp_target(t) else None)
            elif isinstance(node, (ast.AugAssign, ast.AnnAssign)) and _hp_target(node.target):
                written.append(None)                                  # a write by a step: never a floor's
        if not written or fn.name in health:
            continue
        if fn.name in floors:
            if not all(_standing(v) for v in written):
                out.append(f"{fn.name}, a floor, may write .hp to zero")
        elif not any(isinstance(n, ast.Call) and (getattr(n.func, "id", "") or getattr(n.func, "attr", "")) == "fall_step"
                     for n in ast.walk(fn)):
            out.append(f"{fn.name} writes .hp with no fall")
    return out


def effect_writes_in(text: str, rel: str) -> list[str]:
    """(f507) Every write through one of the fighter's or the fight's effect views (statuses, status_from, ignite, poison, poison_fixed,
    bleed, buffs, curses, zone_effects) in one module's source outside engine/effects.py, read from the syntax tree: an assignment or an
    augmented assignment to the view or to an item of it (alone or in a tuple), or a call of a mutating method on it. A view is
    read-only, and such a write would change nothing or, worse, a dict the row holds behind the caller's back. Returns 'file:line
    writes .name' for each."""
    if rel in EFFECT_ALLOWED_FILES:
        return []

    def is_view(node) -> bool:
        return isinstance(node, ast.Attribute) and node.attr in EFFECT_VIEWS

    def targets(t):
        if isinstance(t, (ast.Tuple, ast.List)):
            for e in t.elts:
                yield from targets(e)
        else:
            yield t
    out = []
    for node in ast.walk(ast.parse(text)):
        ts = []
        if isinstance(node, ast.Assign):
            ts = [x for t in node.targets for x in targets(t)]
        elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
            ts = list(targets(node.target))
        for t in ts:
            view = t if is_view(t) else (t.value if isinstance(t, ast.Subscript) and is_view(t.value) else None)
            if view is not None:
                out.append(f"{rel}:{node.lineno} writes .{view.attr}")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in EFFECT_MUTATORS and is_view(node.func.value):
            out.append(f"{rel}:{node.lineno} writes .{node.func.value.attr}")
    return sorted(set(out), key=lambda l: int(l.split(":")[1].split(" ")[0]))


def effect_writes() -> list[str]:
    """(f507) The effect write rule over every game module (WRITE_SCAN_DIRS)."""
    out = []
    for d in WRITE_SCAN_DIRS:
        for py in sorted((ROOT / d).glob("*.py")):
            rel = py.relative_to(ROOT).as_posix()
            out += effect_writes_in(py.read_text(encoding="utf-8"), rel)
    return out


def thing_writes_in(source: str, rel: str) -> dict[str, list[int]]:
    """(c269) Count each named writer in its defining function, resolving imports in that scope."""
    if rel in THING_STORES:
        return {}
    writers = {f"engine.{module}.{name}" for module, names in THING_FUNCTIONS.items() for name in names}
    scopes = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    found = {}

    def members(scope):
        for node in ast.iter_child_nodes(scope):
            yield node
            if not isinstance(node, scopes):
                yield from members(node)

    def scan(scope, name, outer):
        nodes = list(members(scope))
        imports = outer.copy()
        if isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for arg in (*scope.args.posonlyargs, *scope.args.args, *scope.args.kwonlyargs):
                imports.pop(arg.arg, None)
        for node in nodes:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    imports[alias.asname or root] = alias.name if alias.asname else root
            elif isinstance(node, ast.ImportFrom):
                package = Path(rel).parts[:-node.level] if node.level else ()
                module = ".".join((*package, node.module)) if node.module else ".".join(package)
                for alias in node.names:
                    imports[alias.asname or alias.name] = f"{module}.{alias.name}"
        for node in nodes:
            if isinstance(node, scopes):
                scan(node, f"{name}.{node.name}" if name else node.name, imports)
                continue
            if isinstance(node, ast.Call):
                func, attrs = node.func, []
                while isinstance(func, ast.Attribute):
                    attrs.append(func.attr)
                    func = func.value
                qualified = ".".join([imports.get(func.id, ""), *reversed(attrs)]) if isinstance(func, ast.Name) else ""
                method = node.func
                writes = (qualified in writers or isinstance(method, ast.Attribute) and method.attr in THING_MUTATORS
                          and isinstance(method.value, ast.Attribute) and method.value.attr in THING_FIELDS)
            elif isinstance(node, (ast.Attribute, ast.Subscript)) and isinstance(node.ctx, (ast.Store, ast.Del)):
                target = node.value if isinstance(node, ast.Subscript) else node
                writes = isinstance(target, ast.Attribute) and target.attr in THING_FIELDS
            else:
                continue
            if writes:
                found.setdefault(name or "<module>", []).append(node.lineno)

    scan(ast.parse(source), "", {})
    return found


def thing_counts() -> dict[tuple[str, str], int]:
    counts = {}
    for directory in (*WRITE_SCAN_DIRS, "character"):
        for path in sorted((ROOT / directory).rglob("*.py")):
            rel = path.relative_to(ROOT).as_posix()
            for name, lines in thing_writes_in(path.read_text(encoding="utf-8"), rel).items():
                counts[rel, name] = len(lines)
    return counts


def thing_count_problems(actual, allowed):
    return [f"{file}::{name} has {actual.get((file, name), 0)} item writes, expected {allowed.get((file, name), 0)}"
            for file, name in sorted(actual.keys() | allowed.keys()) if actual.get((file, name), 0) != allowed.get((file, name), 0)]


def thing_writes() -> list[str]:
    return thing_count_problems(thing_counts(), THING_EXEMPT)
