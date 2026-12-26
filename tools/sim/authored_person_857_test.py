"""(f857) Maren's record is authored in data and made when a campaign opens, in no place yet (docs/design/48 row M6b; the owner's
decisions in "Who she is in the store"). The class is an authored person: a record made from a block of data (the `npc` block of
data/world/mentor.yaml) by one maker that knows nothing of her (npc/authored.py). Its other case is a person of the test's own, made by
the same maker from a block the test writes. Held here:
- a campaign whose character does not carry `never`, opened: one record "maren", of the visiting adventurer's role, "an armored woman",
  in no place, not gone, with no regard, no memories, protected, with the guild's knowledge, (f1054) her traits and what weighs on her
  the block's; opened again, still one; in no place's residents; the save's own check reports nothing;
- a campaign whose every character carries `never` has none; one with a character of each has her; a campaign with no character none;
- a save made before this (a kept one, `never` cleared), opened, gets her; one whose lesson is over keeps its record untouched;
- nothing finds her: a name typed, a reading aimed at her id (and at a townsperson of the test's own never met), the journal, the
  people elsewhere, any place's people, and the pulse over days of the world's clock;
- the old end of the lesson still ends as before from the record that is there: the same record, safe twice, and another character's
  regard and memories on it left as they were; her label by viewer (doc 45 rule 8);
- the join command takes no line;
- the startup check refuses a block with an unknown role, an empty epithet, a dash, a `knows` row with no id.
Run: python tools/sim/authored_person_857_test.py"""
import json
import shutil
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 857)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc
uc.put("status_block", lambda *a, **k: None)
uc.put("combat_state", lambda *a, **k: False)
from engine import data_check, mentor, pulse, regard, retrieval, routines
from npc import life
from llm.contracts import ActionIntent as A
from npc.models import NPC, Memory
from storage import invariants, saves
from storage.campaign import DB_NAME

try:
    from npc import authored
except ImportError:
    authored = None

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


M = mentor.M
VA = "visiting_adventurer"
N = M["npc"]
check("the block holds who she is before she has met anyone", N.get("id") == "maren" and N.get("name") == mentor.NAME and N.get("role") == VA
      and N.get("epithet") == "an armored woman" and N.get("people") == "human" and N.get("tier") == "significant" and N.get("protected") is True
      and bool(N.get("description")) and "gone" in N and "news" in N, {k: N.get(k) for k in ("id", "name", "role", "epithet")})
knows = N.get("knows") or []
check("...and what she is handed, K1 to K5, each with an id and its text; K5 the code's own words, with what it is about",
      [k.get("id") for k in knows] == ["K1", "K2", "K3", "K4", "K5"] and all(isinstance(k.get("text"), str) and k["text"].strip() for k in knows)
      and knows[0]["text"].startswith("Your party is out of the capital") and knows[3]["text"] == "You will not join anyone's party while you wait for your own."
      and "seen too many newcomers hurt or killed" in knows[4]["text"] and knows[4].get("about") == M["chat"]["motivation_about"], knows)
check("the maker exists (npc/authored.py)", authored is not None)


def maker(block, world, npc_id=None):
    return authored.make(block, world, npc_id) if authored is not None else None


def count_hers(store) -> int:
    return sum(1 for r in store.npc_rows() if r.id == "maren" or r.name == mentor.NAME)


def theirs(store) -> list:
    return [str(p) for p in invariants.validate_campaign(store, None)]


def second_row(store, never: bool) -> None:
    """A second character's row in the players table, as players_638 writes one, carrying `never` or not."""
    body = json.loads(store.player_text())
    body["character"]["id"], body["character"]["name"] = "second", "Second Traveller"
    body["mentor"] = {"never": True} if never else {}
    with store.transaction():
        store._players.put(body, "second")


# ---------------------------------------------------------------- 1. a campaign whose character does not carry `never`
g = simlib.campaign("authored_857", seed=857, location="parth", never_mentor=False)
ws = g.scene
store, world = g.store, ws.world
ws.open_world()
rec = store.load_npc("maren") if store.npc_exists("maren") else None
check("1. opened, the campaign holds her record", rec is not None)
if rec is not None:
    check("...one of her, of the visiting adventurer's role, 'an armored woman'", count_hers(store) == 1 and rec.role == VA
          and rec.epithet == "an armored woman" and rec.name == mentor.NAME, (count_hers(store), rec.role, rec.epithet))
    check("...in no place, not gone, no regard, no memories, no mood, no motive", rec.location == "" and rec.gone == "" and rec.regard == {}
          and rec.memories == [] and not simlib.remembered(store, "maren") and rec.mood == "" and rec.motive == "",
          rec.model_dump(include={"location", "gone", "regard", "mood", "motive"}))
    check("...(f1054) her traits and what weighs on her are the block's, never rolled", rec.traits == N["traits"] and rec.traits and rec.concern == N["concern"]
          and rec.concern_from == "written", (rec.traits, rec.concern, rec.concern_from))
    check("...protected, with the guild's knowledge as a person the world makes has their role's", rec.protected
          and set(world.roles[VA].knowledge_groups) <= set(rec.knowledge_groups) and "everyone" in rec.knowledge_groups, rec.knowledge_groups)
    check("...her description and voice are the block's", rec.description == " ".join(N["description"].split()) and rec.voice == N["voice"]
          and rec.rank == "A" and rec.gender == "female" and rec.tier == "significant")
before = rec.model_dump() if rec is not None else None
ws.open_world()
check("...opened again, still one, the same record", count_hers(store) == 1 and store.npc_exists("maren")
      and store.load_npc("maren").model_dump() == before)
ws = g.reopen(opening=False)
ws.open_world()
check("...and after a close and an open, still one", count_hers(store := g.store) == 1)
check("...in no place's residents", not [pid for pid in store.list_places() if "maren" in store.load_place(pid).residents])
check("...and the save's own check reports nothing", theirs(store) == [], theirs(store)[:4])
check("...and with the world, nothing of hers", not [p for p in invariants.validate_campaign(store, ws.world) if "maren" in str(p).lower()])

# ---------------------------------------------------------------- 4. nothing finds her
world = ws.world
SHOWN.clear()
check("4. a name typed finds nothing: seek_person is an ordinary search", ws.seek_person("Maren", "I look for Maren") is False)
here_town = pulse.town_of(world, ws.player.location)
far = next(p for p, pl in world.places.items() if pl.type in ("town", "village", "city") and pulse.town_of(world, p) != here_town and not pl.danger)
miller = NPC(id="m857", name="Garth Oaks", people="human", role="miller", location=far, epithet="the miller")
with ws.operation("test", "a townsperson of the test's own, far off, never met"):
    store.save_npc(miller)


def aimed(target: str) -> list:
    """A reading aimed at `target` through the talk's own handler: what was shown."""
    at = len(SHOWN)
    ws.halted = False
    with ws.operation("action:talk", "I talk to them"):
        talk = A(kind="talk", target=target, speech="Hello there.", summary="say hello")
        ws.step = talk
        ws.on_talk(talk, "I say hello")
        ws.step = None
    return [t for _, t in SHOWN[at:]]


OWN = {"id": "tamsin_857", "name": "Tamsin Reed", "people": "human", "role": "scout", "gender": "female", "tier": "significant",
       "epithet": "a courier in a green coat", "description": "A lean woman in a green riding coat, a satchel across her chest.",
       "protected": True, "personality": "Quick, curt and kind underneath.", "voice": "Short sentences.", "samples": ["Road's clear. Mostly."]}
tamsin = maker(OWN, world)
if tamsin is not None:
    with ws.operation("test", "a second authored person, not yet come"):
        store.save_npc(tamsin)


def four(nid: str, name: str) -> dict:
    """What finds a person by name or id: a townsperson's reply naming them (heard_of), the journal's heard list, a search by name, and
    a reading aimed at their id. Each as {what: (found, what was shown)}."""
    out = {}
    with ws.operation("test", "a reply that names them"):
        noted = life.note_mentions(miller, f"Have you met {name}? Everyone talks of {name}.", store, ws.acting)
    out["heard"] = (bool(noted) or bool(regard.of(store.load_npc(nid), ws.acting).heard_of), noted)
    heard = ws.journal_data().get("heard") or []
    out["journal"] = (any(h.get("name") == name for h in heard), heard)
    at = len(SHOWN)
    ws.halted = False
    with ws.operation("test", "a search by name"):
        found = ws.seek_person(name, f"I look for {name}")
    out["seek"] = (found, [t for _, t in SHOWN[at:]])
    told = aimed(nid)
    out["talk"] = (any(name in t or "isn't here" in t for t in told), told)
    return out


for nid, name in (("maren", mentor.NAME), ("tamsin_857", "Tamsin Reed")):
    if not store.npc_exists(nid):
        check(f"...{name}'s record is there to be looked for", False)
        continue
    got = four(nid, name)
    check(f"...a reply naming {name}, not yet come, gives no one word of them", not got["heard"][0], got["heard"])
    check(f"...the journal's heard list does not hold {name}", not got["journal"][0], got["journal"])
    check(f"...a search for {name} is an ordinary search, as for a name the game does not hold", not got["seek"][0], got["seek"])
    check(f"...a reading aimed at {name}'s id is cleared as an unknown id: nothing of them is told", not got["talk"][0]
          and not any("last saw" in t for t in got["talk"][1]), got["talk"])
if store.npc_exists("tamsin_857"):
    placed = store.load_npc("tamsin_857")
    placed.location = far
    with ws.operation("test", "Tamsin comes into the world, far off"):
        store.save_npc(placed)
    got = four("tamsin_857", "Tamsin Reed")
    check("...once she has a place, all four find her as they find anyone", all(v[0] for v in got.values()), got)
told = aimed(miller.id)
check("...a townsperson elsewhere, never met, is told as before (a debt: never seen, yet 'last saw')",
      f"the miller isn't here. You last saw them at {world.places[far].name}." in told, told)
left = NPC(id="g857", name="Wenna Sloe", people="human", role="farmer", location=far, epithet="the farmer's widow", gone="left for the coast")
with ws.operation("test", "a townsperson of the test's own, gone, never met"):
    store.save_npc(left)
told = aimed(left.id)
check("...and one gone, never met, as before", f"the farmer's widow isn't here. You last saw them at {world.places[far].name}." in told, told)
regard.meet(miller, ws.acting, 0)
with ws.operation("test", "the miller met once"):
    store.save_npc(miller)
told = aimed(miller.id)
check("...once met, they are told where they last saw them, as before", any("isn't here. You last saw them at" in t for t in told), told)
check("...nor is she in the journal", mentor.NAME not in json.dumps(ws.journal_data(), default=str))
check("...nor among the people elsewhere", "maren" not in {n.id for n in ws.people_elsewhere()})
check("...nor at any place", not [pid for pid in world.places if any(n.id == "maren" for n in retrieval.people_at(store, pid))]
      and "maren" not in {n.id for n in ws.present})

def with_record(ws, store, world):
    """The rest of 4, then 5 and 6: they need her record, which the unchanged code never makes."""
    global rec, c1, c2, hall
    check("...nor given a routine", routines.routine_for(world, store.meta.seed, store.load_npc("maren")) is None)
    held = store.load_npc("maren").model_dump()
    for _ in range(3):
        store.meta.minutes += 1440
        with ws.operation("test", "the world moves on a day"):
            ws.run_pulse()
    after = store.load_npc("maren").model_dump()
    check("...and three days of the pulse, its movers, drift and routines leave her record as it was", after == held,
          {k: (held[k], after[k]) for k in held if held[k] != after[k]})

    # ---------------------------------------------------------------- 5. the old end of the lesson, from the record that is there
    c1, c2 = simlib.two_characters(ws)
    rec = store.load_npc("maren")
    regard.meet(rec, c2.id, 0).name_known = True
    regard.own(rec, c2.id).trust = 41
    rec.memories.append(Memory(day=0, turn=0, text="Watched the second one haggle over a rope.", subject=c2.id))
    with ws.operation("test", "the second character knew her before"):
        store.save_npc(rec)
    theirs_before = store.load_npc("maren").regard[c2.id].model_dump()
    ws.player.mentor.update({"stage": "harvest", "chat": [("Player", "My father was a smith in the hills."), ("Maren", "Was he now.")]})
    hall = next(p.id for p in world.places.values() if p.type == "guild" and p.parent == "parth")
    with ws.operation("test", "the old goodbye"):
        ws.mentor_settle(ws.acting)
    mn = store.load_npc("maren")
    check("5. the old end keeps the record that was there, one of her", count_hers(store) == 1)
    check("...who remembers what the player told her", any("They told me" in m.text for m in mn.memories)
          and any("hire me" in m.text.lower() for m in mn.memories), [m.text for m in mn.memories])
    seen = regard.of(mn, c1.id)
    check("...likes them, and knows them by name", seen.trust >= 60 and seen.knows_as == c1.name and seen.name_known and mn.protected, seen)
    check("...has left Parth on the capital's work: gone, and not waiting at the hall", mn.gone and "capital" in mn.gone and mn.location == hall
          and "maren" not in store.load_place(hall).residents, (mn.gone, mn.location))
    check("...Parth heard she has gone", any("Maren Holt" in n["text"] and "left Parth" in n["text"] for n in store.load_world_state().get("news", [])))
    check("(rule 8) ...the second character's regard and memory on her are as they were", mn.regard.get(c2.id) is not None
          and mn.regard[c2.id].model_dump() == theirs_before and any(m.text.startswith("Watched the second one") for m in mn.memories))
    check("...and the save's own check, with the world, finds nothing of hers", not [p for p in invariants.validate_campaign(store, world)
                                                                                    if "maren" in str(p).lower()])
    kept = store.load_npc("maren").model_dump()
    rows = len(simlib.remembered(store, "maren"))
    with ws.operation("test", "the old goodbye again"):
        ws.mentor_settle(ws.acting)
    check("...run twice for one character, nothing changes", store.load_npc("maren").model_dump() == kept and len(simlib.remembered(store, "maren")) == rows)
    simlib.stood_beside(ws, c2.id, mentor={"stage": "harvest"})
    with ws.operation("test", "the old goodbye for the second"):
        ws.mentor_settle(c2.id)
    del ws.player_of
    check("...run for the second once she is gone, nothing changes either", store.load_npc("maren").model_dump() == kept)
    check("(f859) ...her journal lists her once: her record's own entry, so the lesson's extra entry is not added", ws.mentor_journal_entry() is None
          and [p["name"] for grp in ws.journal_data()["groups"] for p in grp["people"]].count(mentor.NAME) == 1)

    # her label, by viewer
    fresh_rec = maker(N, world)
    if fresh_rec is not None:
        regard.meet(fresh_rec, c1.id, 0).name_known = True
        check("(rule 8) the first, given her name, reads 'Maren Holt'; the second reads her look", fresh_rec.label(c1.id) == "Maren Holt"
              and fresh_rec.label(c2.id) == "an armored woman", (fresh_rec.label(c1.id), fresh_rec.label(c2.id)))
        check("...and her regard for the second is blank", c2.id not in fresh_rec.regard and not regard.of(fresh_rec, c2.id).met)

    # ---------------------------------------------------------------- 6. the join command takes no line
    mn = store.load_npc("maren")
    mn.gone = ""
    regard.own(mn, ws.acting).trust = 80
    with ws.operation("test", "she is back at the hall"):
        store.save_npc(mn)
        hp = store.load_place(hall)
        hp.residents.append("maren")
        store.save_place(hp)
    ws.enter(hall)
    ws.refresh_present()
    ws.player.party = []
    check("6. at the hall she is there", any(n.id == "maren" for n in ws.present), [n.id for n in ws.present])
    check("...a resident of the hall where her record stands, which the save's own check allows", not [p for p in invariants.validate_campaign(store, world)
                                                                                                  if "maren" in str(p).lower()])
    check("...'Maren, come with me' is not taken by her join command, and she stays where she is", ws.companion_join("Maren, come with me") is False
          and not ws.player.party and "maren" in store.load_place(hall).residents)


if store.npc_exists("maren"):
    with_record(ws, store, world)
else:
    check("4 to 6 need her record at the opening", False)
hall = next(p.id for p in world.places.values() if p.type == "guild" and p.parent == "parth")
c1, c2 = simlib.two_characters(ws)
g.close()

# ---------------------------------------------------------------- 2. who carries `never`
g = simlib.campaign("authored_857_never", seed=857, location="parth")
g.scene.open_world()
check("2. a campaign whose every character carries `never` has no record of her", not g.store.npc_exists("maren"))
second_row(g.store, never=True)
g.scene.open_world()
check("...nor with two characters who both carry it", not g.store.npc_exists("maren") and len(g.store.characters()) == 2)
second_row(g.store, never=False)
g.scene.open_world()
check("...a campaign with one of each has her, once", g.store.npc_exists("maren") and count_hers(g.store) == 1)
g.close()
empty = types.SimpleNamespace(characters=lambda: [], npc_exists=lambda i: False)
check("...a campaign with no character makes none", hasattr(mentor, "record_owed") and mentor.record_owed(empty) is False)

# ---------------------------------------------------------------- 3. saves made before this


def kept_save(name: str):
    folder = saves.folder_of() / name
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    shutil.copyfile("data/replay/saves_v16/stub_short.db", folder / DB_NAME)
    g_ = simlib.campaign(name, fresh=False)
    p = g_.store.load_player()
    p.mentor = {}
    g_.store.save_player(p)
    g_.player = p
    return g_


g = kept_save("authored_857_old")
check("3. a kept save holds no record of her", not g.store.npc_exists("maren"))
g.scene.open_world()
check("...opened, with `never` cleared, she is made", g.store.npc_exists("maren") and count_hers(g.store) == 1
      and g.store.load_npc("maren").location == "")
g.close()
g = kept_save("authored_857_over")
over = mentor.make_npc(g.player, g.store.meta.minutes, g.store.meta.turn, hall)
g.store.save_npc(over)
was = g.store.load_npc("maren").model_dump()
g.scene.open_world()
check("...one whose lesson is over keeps its record untouched", g.store.load_npc("maren").model_dump() == was and count_hers(g.store) == 1)
g.close()

# ---------------------------------------------------------------- 7. a second authored person, of the test's own
t = maker(OWN, world)
check("7. a person of the test's own, from a block the test writes, through the same maker", t is not None and t.id == "tamsin_857"
      and t.role == "scout" and t.location == "" and t.gone == "" and t.regard == {} and t.memories == [] and t.protected)
if t is not None:
    check("...labelled by its epithet", t.label("player") == "a courier in a green coat" and t.label(c1.id) == "a courier in a green coat")
    check("...with its role's knowledge groups", set(world.roles["scout"].knowledge_groups) <= set(t.knowledge_groups) and "guild" not in t.knowledge_groups,
          t.knowledge_groups)
    check("...and an id handed to it is the record's", maker(OWN, world, "tamsin_other").id == "tamsin_other")

# ---------------------------------------------------------------- 8. the startup check
fn = getattr(data_check, "authored_problems", None)
check("8. the startup check reads the block", fn is not None and fn() == [] and data_check.check() == [], fn and fn())
if fn is not None:
    for what, block, word in (("an unknown role", {**N, "role": "dragon_tamer"}, "role"),
                              ("an empty epithet", {**N, "epithet": " "}, "epithet"),
                              ("a dash in its description", {**N, "description": "A woman — tall."}, "dash"),
                              ("a dash in what she knows", {**N, "knows": [{"id": "K1", "text": "Late -- very late."}]}, "dash"),
                              ("a row of what she knows with no id", {**N, "knows": [{"text": "Something."}]}, "knows"),
                              ("an unknown people", {**N, "people": "giantkin"}, "people"),
                              ("a gender not allowed", {**N, "gender": "x"}, "gender")):
        got = fn(block)
        check(f"...refuses a block with {what}", any(word in p for p in got), got)

print("ALL PASS" if not bad else "FAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
