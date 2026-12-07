"""(f856) A visiting adventurer is a role in data, with the guild's knowledge (docs/design/48 row M6a; the owner's answer 7, "Her role.
Answered: one of her own"). The class is a role whose holders are written in data and never made up: `invented: false` on the role
(data/world/roles.yaml) keeps the world and the model from making a holder of it, read through one helper (World.invented_roles).
Nobody holds the new role yet (row M6b gives it to Maren). Held here, on the new role and on a role of the test's own:
- the startup check passes with the role (data_check, doings, reach, routines, the loader), and it knows the key: a boolean, and a role
  that carries it false is in no place's residents;
- a person given the role is on shift from 8 to 22 and off outside it, is told the guild's rules and numbers when they answer
  (guild_knowledge, whose roles are read from the data) and holds the guild group's lore; their doings are the role's own, none the
  contractor's and none another role's word for word;
- the pulse's credit for a settled thread does not go to them, with a contractor present and with none;
- when they leave or die, no vacancy is opened for the role, no one is made to fill it, and a fallen town's refugees are not of it;
- every place that offers roles to the model (the act ruling, the ruling, the road, exploring, the pulse's role menu, a situation's
  trades) does not offer it, and every place that takes a role from the model and makes a person or a resident of it (a ruling's person,
  a road meeting, a discovered place, the pulse's arrival and camp, a situation's new person) does not make one of it;
- the request of each of the six menus is the same string with and without the new role in the data: what the model is asked today is
  unchanged byte for byte.
Run: python tools/sim/visiting_role_856_test.py"""
import json
import random
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 856)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc
uc.put("status_block", lambda *a, **k: None)
import llm.gateway as gateway
from engine import act, clock, data_check, discovery, doings, events, features, pulse, reach, retrieval, roads, routines, ruling, situations, targets, truth
from llm.contracts import DiscoveryProposal, RoadEvent, Ruling, SituationParts
from llm.errors import LLMError
from npc import life
from npc.models import NPC
from scenes import explore_actions, road_actions
from world import loader
from world.loader import Role

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


VA = "visiting_adventurer"
OWN = "moor_courier_856"                       # the test's own role: the guild's lore, held only by people written in data
HOME, HALL = "parth", "guild_house"

g = simlib.campaign("visiting_role_856", seed=856, location=HALL, minutes=600)
ws = g.scene
ws.enter(HALL)
store, world = g.store, ws.world
roles_at_start = dict(world.roles)

# ---- the role in data, and the startup check
role = world.roles.get(VA)
check("the role is in the world's data: hours 8 to 22, the guild's group, nothing sold or bought", role is not None and tuple(role.hours) == (8, 22)
      and role.knowledge_groups == ["guild"] and not role.sells and not role.buys and not role.stock, role)
check("...and it carries `invented: false`; no other role in the data does", role is not None and getattr(role, "invented", True) is False
      and [r for r, x in world.roles.items() if getattr(x, "invented", True) is False] == [VA],
      [r for r, x in world.roles.items() if getattr(x, "invented", True) is False])
check("...its description is one whole sentence with no dash", role is not None and role.description.endswith(".") and "-" not in role.description
      and "—" not in role.description and "–" not in role.description, role and role.description)
problems = data_check.check()
check("the startup check passes with the role", problems == [], problems[:6])
types_ = {p.type for p in world.places.values()} | {"road", "dungeon", "home"}
said_wrong = (doings.problems(set(world.roles), set(clock.PERIOD_NAMES), types_) + reach.problems(set(world.roles), types_)
              + routines.problems(types_, set(clock.PERIOD_NAMES), set(world.roles)))
check("...the doings' own check, the reach's and the routines' find nothing", VA in world.roles and not [p for p in said_wrong if VA in p], said_wrong)
try:
    Role(id="x_856", description="Someone.", invented="no")
    strict = False
except Exception:
    strict = True
check("the loader knows the key: a word in place of true or false is refused", strict)
w = {k: getattr(world, k) for k in loader.World.model_fields}
w["roles"] = {**world.roles}
if role is not None:
    w["roles"][VA] = role
place0 = world.places[HALL]
w["places"] = {**world.places, HALL: place0.model_copy(update={"residents": {**place0.residents, VA: 1}})}
found: list[str] = []
loader._check_references(w, found)
check("...and refuses a place that lists a role nobody may be made of as its residents", any(VA in p and HALL in p and "invented" in p for p in found), found)

# ---- a person given the role
contractor = next(n for n in ws.residents if n.role == "guild_contractor")


def person(nid: str, name: str, role_id: str, at: str = HALL) -> NPC:
    n = NPC(id=nid, name=name, gender="female", people="human", role=role_id, location=at, epithet="the armored stranger",
            description="A woman in mail, a long blade at her back.")
    if role_id in world.roles:                # (before the role is in the data, the checks below say so rather than break)
        life.inner_life(n, store, world)
    store.save_npc(n)
    p = store.load_place(at)
    p.residents.append(nid)
    store.save_place(p)
    return n


vis = person("ysolde_856", "Ysolde Marr", VA)
on = sorted(int(clock.hour(ws.minutes + k * 60)) for k in range(24) if clock.in_hours(ws.minutes + k * 60, world.roles[VA].hours)) if VA in world.roles else []
check("on shift from 8 to 22 and off outside it", on == list(range(8, 22)), on)
told = " ".join(ws.guild_knowledge(vis))
check("told the guild's rules and numbers when they answer, and not the register (that is the clerk's)", "Rank E: you must be level" in told
      and "joining costs" in told and "The stranger" not in told, told[:200])
check("...the guild's roles are read from the data: every role whose groups hold the guild, the five of today and this one",
      set(ws.GUILD_ROLES) == {r for r, x in world.roles.items() if "guild" in x.knowledge_groups}
      and {"guild_clerk", "guild_master", "guild_contractor", "guild_instructor", "quartermaster", VA} <= set(ws.GUILD_ROLES), ws.GUILD_ROLES)
check("...and a person of a role the data does not hold knows none of it, and nothing breaks",
      ws.guild_knowledge(NPC(id="nobody_856", name="Nobody", gender="male", people="human", role="no_such_role_856", location=HALL)) == [])
groups = truth.viewer_for_npc(vis, world).groups if VA in world.roles else frozenset()
lore = world.facts_known_by({"guild"})
check("holds the guild group's lore", "guild" in vis.knowledge_groups and "guild" in groups and lore
      and all(set(f.known_by) & set(groups) for f in lore), (vis.knowledge_groups, groups))
mine = [e["text"] for e in doings.entries(VA)]
theirs = {e["text"] for e in doings.entries("guild_contractor")}
others = {(e if isinstance(e, str) else e.get("text")) for r, raw in (doings.D.get("by_role") or {}).items() if r != VA for e in raw or []}
check("their doings are the role's own, none of the contractor's and none another role's word for word", VA in (doings.D.get("by_role") or {})
      and len(mine) >= 3 and not set(mine) & theirs and not set(mine) & others, (mine, set(mine) & others))
from engine import law
from scenes import passive_hooks
check("...and armed, for the law and the passive hooks, as the contractor is", VA in law.L["fight_back"]["armed_roles"] and VA in passive_hooks.ARMED_ROLES)

# ---- a role of the test's own, the guild's lore, held only by people written in data
world.roles[OWN] = Role(id=OWN, description="Carries the guild's letters over the moor.", knowledge_groups=["guild"], hours=(6, 20), invented=False)
courier = person("bran_856", "Bran Hollis", OWN)
check("a role of the test's own with the guild's group: its holder gets the guild's knowledge, with no line of code", "Rank E:" in " ".join(ws.guild_knowledge(courier)))

# ---- the pulse's credit for a settled thread
keep_anchor = pulse.P.get("anchor_settles", 0.5)
pulse.P["anchor_settles"] = 0.0
th = {"id": "t856", "title": "The Broken Bridge", "place": HOME, "times": [ws.minutes]}
said = [pulse.resolver(store, world, th, random.Random(i), ws.minutes) for i in range(40)]
check("the pulse's credit never goes to them, with a contractor present", not any("Ysolde" in s or "Bran" in s for s in said)
      and any("a guild contractor" in s for s in said), sorted(set(said))[:4])
contractors = [store.load_npc(r.id) for r in store.npc_rows(role="guild_contractor", gone=False)]
for c in contractors:
    c.gone = "away on a contract"
    store.save_npc(c)
said = [pulse.resolver(store, world, th, random.Random(i), ws.minutes) for i in range(40)]
check("...and with none", not any("Ysolde" in s or "Bran" in s or "guild contractor" in s for s in said), sorted(set(said))[:4])
for c in contractors:
    c.gone = ""
    store.save_npc(c)
pulse.P["anchor_settles"] = keep_anchor

# ---- the six menus: the role is not offered, and the request is the same string with and without it in the data
CAUGHT: list = []


def caught(*a, **k):
    CAUGHT.append((a[2] if len(a) > 2 else k.get("user", ""), dict(k.get("validation_context") or {})))
    raise LLMError("caught by the test")


def asked(fn) -> tuple[str, dict]:
    CAUGHT.clear()
    fn()
    return CAUGHT[-1] if CAUGHT else ("", {})


road = next(r for r in world.roads.values() if HOME in (r.from_, r.to))
KEEP_ROAD = {k: roads.R[k] for k in ("hostile", "kinds")}
roads.R.update(hostile=0.0, kinds={"meeting": 1})
real_gen, real_road, real_explore = gateway.generate, road_actions.generate, explore_actions.generate
gateway.generate = road_actions.generate = explore_actions.generate = caught
T = targets.targets_for(ws, ws.acting)
here = ws.player.location


def menus() -> dict:
    out = {"act": act.request(ws, ws.acting, T, "climb", "I climb onto the table."),
           "act_shape": json.dumps(act.shape(ws, T).model_json_schema(), sort_keys=True), "act_ctx": act.context(ws, T)["roles"],
           "ruling": ruling.request(ws, ws.acting, "climb", "I climb onto the table.")}
    out["act_asked"] = asked(lambda: act.ask(ws, ws.acting, T, "climb", "I climb onto the table."))
    out["ruling_asked"] = asked(lambda: ruling.ask(ws, ws.acting, "climb", "I climb onto the table."))
    out["road_asked"] = asked(lambda: ws.road_event([road.from_, road.to], road.from_, road.to, 300, 0.5, "We walk on.", []))
    out["explore_asked"] = asked(lambda: ws.invent_discovery(here, "a quiet hollow", None, store.load_discoveries()))
    out["pulse_menu"] = events.role_menu(world)
    m = situations.menus(store, world, store.load_world_state() or {}, world.places[here], ws.minutes)
    out["situation"] = [n.role for n in m["people"]] + ["|"] + list(m["written"]) + ["|"] + list(m["others"])
    out["situation_others"] = list(m["others"])          # (the people and written trades hold the two made here, by their rows)
    return out


try:
    now = menus()
    for key in ("act", "ruling", "act_shape", "pulse_menu"):
        text = now[key]
        check(f"the {key.replace('_', ' ')} does not offer the role, nor the test's own", VA not in text and OWN not in text)
    for key in ("act_asked", "ruling_asked", "road_asked", "explore_asked"):
        u, ctx = now[key]
        check(f"the {key.replace('_asked', '')} request does not offer the role, nor the test's own, and its answer is checked against the same list",
              u and "ROLES:" in u and VA not in u and OWN not in u and ctx.get("roles") and VA not in ctx["roles"] and OWN not in ctx["roles"],
              (u[:80], ctx.get("roles")))
    check("the act ruling's checked list leaves them out", VA not in now["act_ctx"] and OWN not in now["act_ctx"])
    check("a situation's people, written trades and other trades leave them out", VA not in now["situation"] and OWN not in now["situation"], now["situation"])
    held = {r: world.roles.pop(r) for r in (VA, OWN) if r in world.roles}
    try:
        before = menus()
    finally:
        world.roles.update(held)
    for key in ("act", "ruling", "act_shape", "act_ctx", "pulse_menu", "situation_others"):
        check(f"the {key.replace('_', ' ')} is the same with and without the role in the data", now[key] == before[key])
    for key in ("act_asked", "ruling_asked", "road_asked", "explore_asked"):
        check(f"the {key.replace('_asked', '')} request is the same string with and without the role in the data, and its list too",
              now[key][0] == before[key][0] and now[key][1].get("roles") == before[key][1].get("roles"))
finally:
    gateway.generate, road_actions.generate, explore_actions.generate = real_gen, real_road, real_explore

# ---- a person or a resident made of a role the model names: never of these
ruled_ctx = {"capabilities": list(ruling.C), "becomes": list(features.F["becomes"]),
             "roles": now["ruling_asked"][1].get("roles") or []}
for r in (VA, OWN):
    need = Ruling.model_validate({"answer": "", "sense": "yes", "needs": [{"kind": "person", "name": f"a {r.replace('_', ' ')}", "what": "come in off the road",
                                                                            "role": r}]}, context=ruled_ctx).needs[0]
    check(f"the ruling's check takes no {r} from the model", need.role != r, need.role)
    raw = Ruling.model_validate({"answer": "", "sense": "yes", "needs": [{"kind": "person", "name": f"a {r.replace('_', ' ')}", "what": "come in off the road",
                                                                           "role": r}]}, context={"capabilities": []}).needs[0]
    made = ruling.appear(ws, ws.acting, raw)
    check(f"...and a ruling's person named {r} is made of another role", made is not None and made.role not in (VA, OWN), made and made.role)

for r in (VA, OWN):
    try:
        RoadEvent.model_validate({"title": "A stranger", "journey": "You walk on.", "scene": "Someone waits by the milestone.", "kind": "meeting",
                                  "detail": "", "news": "", "meets_role": r, "effects": []},
                                 context={"hostile": False, "kind": "meeting", "want_journey": True, "stops": True, "roles": now["road_asked"][1].get("roles")})
        refused = False
    except ValueError:
        refused = True
    check(f"a road meeting's check refuses {r} as the one met", refused)


def meeting(r: str):
    ev = RoadEvent.model_validate({"title": "A stranger", "journey": "You walk on.", "scene": "Someone waits by the milestone.", "kind": "meeting",
                                   "detail": "", "news": "", "meets_role": r, "effects": []}, context={"kind": "meeting", "want_journey": True})
    return lambda *a, **k: ev


for r in (VA, OWN):
    road_actions.generate = meeting(r)
    try:
        ws.enter(HOME)
        ws.road_event([road.from_, road.to], road.from_, road.to, 300, 0.5, "We walk on.", [])
    finally:
        road_actions.generate = real_road
    stop = (ws.player.road or {}).get("place") or {}
    check(f"a road meeting with {r} named makes nobody of it there", stop and r not in (stop.get("residents") or {})
          and not [n for n in ws.present if n.role == r], stop.get("residents"))
    ws.leave_road(ws.player.road["id"]) if ws.player.road else None
    ws.player.road = None
    ws.enter(HOME)
roads.R.update(KEEP_ROAD)

for r in (VA, OWN):
    def found_place(*a, r=r, **k):
        raw = {"found": True, "kind": "place", "name": f"the Still Hollow {r[:4]}", "place_type": (k["validation_context"]["types"] or ["camp"])[0],
               "description": "A hollow out of the wind.", "residents": [r], "news": "Folk talk of it."}
        try:
            return DiscoveryProposal.model_validate(raw, context=k["validation_context"])
        except ValueError as e:
            raise LLMError(str(e))
    explore_actions.generate = found_place
    try:
        ws.invent_discovery(ws.player.location, "a quiet hollow", None, store.load_discoveries())
    finally:
        explore_actions.generate = real_explore
    check(f"a discovered place proposed with {r} living there is refused, as an unknown role is", not [p for p, x in world.places.items() if r in x.residents])
    prop = DiscoveryProposal.model_construct(found=True, kind="place", name=f"the Low Fold {r[:4]}", place_type=discovery.allowed_types(world, HOME)[0][0],
                                             description="A fold in the hill.", to="", residents=[r, "hunter"], news="Folk talk of it.")
    made = discovery.make_place(world, HOME, prop, random.Random(1), ws.minutes)
    check(f"...and a place made from such a proposal lists no {r} among its residents", made and r not in made["place"]["residents"]
          and "hunter" in made["place"]["residents"], made and made["place"]["residents"])

state = store.load_world_state() or pulse.empty_state(ws.minutes)
for r in (VA, OWN):
    before = dict(store.load_place(HOME).extra_roles)
    pulse.apply_one(store, world, g.catalog, state, {"kind": "arrive", "place": HOME, "role": r}, "rare", ws.minutes, "a test")
    check(f"the pulse's arrival of a {r} brings nobody", r not in store.load_place(HOME).extra_roles, store.load_place(HOME).extra_roles)
    check(f"...and a camp of one is not set up", events.add_camp(store, world, state, "t856", HOME, r, ws.minutes) is False
          and r not in store.load_place(HOME).extra_roles)
check("(the arrival is not broken for a role that may be made up)", events.add_camp(store, world, state, "t856", HOME, "tinker", ws.minutes) is True)

town = pulse.town_of(world, HALL)


def run_parts(people):
    return situations.check(SituationParts.model_validate({"people": people}), store, world, "rare", random.Random(7), town=town, ways=True,
                            now=ws.minutes, players=(ws.acting,))


for r, holder in ((VA, vis), (OWN, courier)):
    acc, dropped = run_parts([{"who": r, "stake": "blocks", "want": "safety"}])
    check(f"a situation casts no {r} by trade, new or found", not acc and dropped, (acc, dropped))
    acc, dropped = run_parts([{"who": holder.id, "stake": "blocks", "want": "safety"}])
    check(f"...nor the {r} written in data by their id", not acc and dropped, (acc, dropped))

# ---- they leave, they die: nobody fills the post
st = store.load_world_state() or pulse.empty_state(ws.minutes)
pulse.apply_one(store, world, g.catalog, st, {"kind": "leave", "npc": vis.id, "text": "rode on to the coast"}, "rare", ws.minutes, "a test")
events._vacancy(store, world, store.load_npc(vis.id), ws.minutes, random.Random(1))
check("when they leave, no vacancy is opened for the role", VA not in events.vacant_roles(store, HALL, ws.minutes) and store.load_npc(vis.id).gone)
check("...and the place wants nobody of it", VA not in life._wanted(store, world, HALL, store.load_place(HALL)))
life.populate_place(store, world, HALL, g.catalog)
check("...and nobody is made to fill it", [r.id for r in store.npc_rows(role=VA)] == [vis.id])

other = person("hale_856", "Hale Dunmore", "ferryman", at=HOME)
courier2 = person("wren_856", "Wren Ashby", VA, at=HOME)
TOLL = dict(events.C["toll"])
FLEE = events.C["flee_share"]
real_people = retrieval.people_in_town
events.C["toll"]["falls"], events.C["flee_share"] = 1.0, 0.0
retrieval.people_in_town = lambda s, w_, t, *a, **k: [x for x in real_people(s, w_, t, *a, **k) if x.id in (courier2.id, other.id)]
try:
    st = {**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})}
    fell = events._catch_people(store, world, st, {"title": "the burning", "antagonist": "raiders"}, HOME, True, "kelpmoor", ws.minutes, random.Random(3))
finally:
    retrieval.people_in_town = real_people
    events.C["toll"].update(TOLL)
    events.C["flee_share"] = FLEE
refuge = store.load_place("kelpmoor").extra_roles
check("when they die in a fallen town, no refugee of the role arrives elsewhere, while another trade's does", store.load_npc(courier2.id).gone
      and VA not in refuge and "ferryman" in refuge, (refuge, fell))

world.roles.pop(OWN, None)
check("(the test leaves the world's roles as it found them)", set(world.roles) == set(roles_at_start))
g.close()
print("ALL PASS" if not bad else "FAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
