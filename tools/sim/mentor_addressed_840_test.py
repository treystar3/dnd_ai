"""(f840) Maren takes a line only when it is said to her. (f1059) She has no door of her own any more: a line typed beside her is read
by the one reader, and is for whoever the reader names, she one of the people here like any other.

Found by six blind plays (docs/design/46_blind_play_faults.md section B, row H3): sixteen lines meant for someone present were answered
by her, because three of her tests took a line before or against the reader: any line wholly in quotes, any line holding "maren" and a
"?", and a talk the reader aimed at someone else but whose words named no one.
Held here, for every line typed while she goes along with the character, not the sixteen alone:
- each of the sixteen recorded lines (docs/play/2026-11-24_blind_six/rc_addressing.md) is not taken ahead of the reader, and with the
  reader (stubbed) naming the person, that person answers and she does not;
- lines that are hers reach her through the reader: her name with a comma before or after, with none, in quotes and out of them;
- a line that says something to her and something to another: the one the reader names answers; a hire called by name is the hire's;
  a deed that names her is no line to her;
- a talk the reader aims at no one: the one the talk is open with; else the one last spoken to, when they are here, she too, whether the
  character spoke to her or she to them; else the first one here, she with no priority; she alone when nobody else is here;
- a second character, the scene's own: their line to the clerk, by a name only they know, is the clerk's, and what they say to her is
  kept of them by id and not of the first (doc 45);
- a save holding the older mark last_voice is brought to version 18 by the step v18 (storage/migrations.py), with a backup, the key gone.
Run: python tools/sim/mentor_addressed_840_test.py"""
import json
import sqlite3
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
import config
simlib.quiet_console(("narrate", "say", "dialogue", "npc_says", "note", "ledger", "status_block"))
config.TURN_LOG_PATH = str(simlib.saves_path("mentor_addressed_840_turns.jsonl"))
config.AUDIT_ENABLED = False                          # the plan runs as the stub reads it: what matters is who the line went to
from engine import mentor, regard, routines
from npc.models import NPC
from storage import migrations
from storage.campaign import CampaignStore, SaveTooNew

routines.away = lambda *a, **k: False                 # who is here is the test's to say
bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


HER = mentor.ID
PLACE = {"guild": "guild_house", "square": "trading_square", "street": "parth", "tower": "watch_tower"}
PEOPLE = {
    "guild": [("rosalisa_hill", "Rosalisa Hill", "guild_clerk"), ("gwess_salmere", "Gwess Salmere", "quartermaster"), ("halron_lyle", "Halron Lyle", "butcher")],
    "square": [("ima_hayton", "Ima Hayton", "baker"), ("denn_oakley", "Denn Oakley", "chandler"), ("mald_marhurst", "Mald Marhurst", "tinker")],
    "street": [("marton_vane", "Marton Vane", "smith"), ("tholm_penwell", "Tholm Penwell", "farmer")],
    "tower": [("lamrin_greenling", "Lamrin Greenling", "watch_captain"), ("berford_keane", "Berford Keane", "guard"), ("eda_frost", "Eda Frost", "guard")],
}


def game(name):
    g = simlib.campaign(name, cls="warrior", seed=5, minutes=2040, location="parth", char_seed=2)
    ws = g.scene
    ws.enter("parth")
    ws.maybe_encounter = lambda *a, **k: False
    return g, ws


def stand(ws, where, alone=False):
    """The character at one of the four places, with its people (made here: the stub world's square is empty at this hour), and her last."""
    ws.__dict__.pop("refresh_present", None)
    ws.enter(PLACE[where])
    her = next(n for n in ws.present if n.id == HER)
    folk = [NPC(id=pid, name=name, people="human", role=role, location=PLACE[where], traits=[], trust=50) for pid, name, role in PEOPLE[where]]
    for n in folk:
        ws.store.save_npc(n)
    ws.residents = ws.present = [her] if alone else [*folk, her]
    ws.refresh_present = lambda assign=True: None      # who is here stays as staged for the line
    ws.end_conversation()
    ws.last_spoken = ""
    return {n.id: n for n in ws.present}


def rows():
    p = Path(config.TURN_LOG_PATH)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def play(ws, text, *plan):
    """One whole turn as the game plays it, the reader stubbed to read `plan`: what the line was handled by, and who the talk is now with."""
    n = len(rows())
    stub.plan = list(plan)
    ws.play(text)
    stub.plan = None
    return (rows()[n:] or [{}])[-1].get("handled_by", "nothing"), (ws.partner.id if ws.partner else "")


def talk(to, speech="x"):
    return {"kind": "talk", "target": to, "speech": speech}


g, ws = game("mentor_addressed_840")
simlib.goes_along(ws)

# ---- the sixteen lines, each with who it was for (rc_addressing.md; the plays' own words)
SIXTEEN = [
    ("t1 #8", "guild", "what else can I do here? is there paid work that isn't hunting wolves?", "rosalisa_hill"),
    ("t1 #10", "guild", "before we go, is there a shop here? I want to buy something", "gwess_salmere"),
    ("t1 #12", "square", '"how much for a loaf of bread?"', "ima_hayton"),
    ("t2 #12", "street", '"Smith. Show me your best blade and armour."', "marton_vane"),
    ("t3 #11", "guild", 'I wait patiently and let him decide, and tell him "I\'ll be back to settle it, you have my word."', "gwess_salmere"),
    ("t3 #12", "guild", '"Quartermaster, a different offer: knock the wand down to what I carry, seven silver, and I\'ll bring you wolf pelts from the '
                        'Greywood for your shelves. You get free stock, I get a wand."', "gwess_salmere"),
    ("t3 #14", "square", '"Good morning. Are you the traveling tinker? I need a sturdier weapon or some armour and I\'m short of coin. What do you have, '
                         'and what do you ask for it?"', "mald_marhurst"),
    ("t3 #24", "tower", '"Morning, watchwoman. I\'m Rook, a newly registered hunter. Might I climb the tower for a look at the Greywood edge before I go '
                        'after the wolves? I\'ll touch nothing and come straight down."', "eda_frost"),
    ("t3 #29", "tower", '"A rule\'s a rule. Who is Greenling, and where would I find them? I\'ll ask them politely for the order."', "berford_keane"),
    ("t3 #30", "tower", '"Lamrin, then. Where is he? Sentry, would you take word to him that Rook, a registered hunter, asks a few minutes of his time '
                        'and offers a hunt\'s report in return?"', "berford_keane"),
    ("t4 #11", "street", '"Morning, smith. What are you asking for one of those longswords, and for the steel gauntlets?"', "marton_vane"),
    ("t4 #12", "street", 'I ignore Maren and step up to the soot-stained smith at his anvil. "What do you want for that steel gauntlet pair?"', "marton_vane"),
    ("t6 #12", "square", '"Fellow tinker here. What have you got that\'s worth having, and what would it cost me?"', "mald_marhurst"),
    ("t6 #13", "square", 'I turn away from Maren and speak to the grimy tinker man behind the cart: "Show me what you\'ve got for sale."', "mald_marhurst"),
    ("t6 #14", "square", '"Hey, you with the dented kettle! What\'s the best piece of gear on your cart and what do you want for it?"', "mald_marhurst"),
    ("t6 #15", "square", "I step past Maren to the chandler's stall and ask the chandler what a coil of rope, a torch and a lantern would cost.", "denn_oakley"),
]
check("(sixteen lines, four places)", len(SIXTEEN) == 16 and {w for _, w, _, _ in SIXTEEN} == set(PLACE))
for tag, where, text, to in SIXTEEN:
    folk = stand(ws, where)
    if tag == "t3 #11":                               # the record: talking with the quartermaster
        ws.partner = folk[to]
    took, partner = play(ws, text, talk(to, text.strip('"')))
    check(f"{tag}: the reader reads it, and the one it names answers ({to}), not she", took == "interpret" and partner == to, (took, partner, text))

# ---- lines that are hers reach her, through the reader
for text in ("Maren, what now?", "What now, Maren?", '"Maren, what now?"', "thanks maren", "Hey Maren what now", "Maren, buy me a coil of rope"):
    stand(ws, "square")
    took, partner = play(ws, text, talk(HER, text))
    check(f"{text!r}, read as said to her, is hers to answer", took == "interpret" and partner == HER, (took, partner))

# ---- a line that calls her and then someone else, a deed that names her, a hire called by name
stand(ws, "square")
took, partner = play(ws, "Maren, wait here. Tinker, how much for the kettle?", talk("mald_marhurst", "how much for the kettle?"))
check("a line that says something to her and something to the tinker: the tinker the reader names answers", took == "interpret" and partner == "mald_marhurst",
      (took, partner))
stand(ws, "square")
took, partner = play(ws, "I step past Maren and knock on the door", {"kind": "other", "summary": "I knock on the door."})
check("a deed that names her is no word to her", took == "interpret" and partner != HER, (took, partner))
ws.player.party.append({"id": "h1", "name": "Bram Voss", "role": "fighter", "level": 3, "permanent": True, "people": "human", "said": []})
ws.player.party_mode = "with"
HIRED = []
ws.hire_talk = lambda m, t, **k: HIRED.append(m["name"])
for text in ('"Bram, are you hurt?"', "Bram, what do you make of this town?"):
    stand(ws, "square")
    HIRED.clear()
    took, partner = play(ws, text, {"kind": "look"})
    check(f"{text!r} is the hire's, not hers", took == "hire" and HIRED == ["Bram Voss"] and partner != HER, (took, HIRED, partner))
ws.player.party.clear()
del ws.hire_talk

# ---- a talk the reader aims at no one, and says nothing to anyone
AFTER = "And after that?"
folk = stand(ws, "street")
ws.partner = folk["marton_vane"]
check("a talk open with the smith: an unaddressed one is his", play(ws, AFTER, talk("", AFTER))[1] == "marton_vane", ws.partner)
folk = stand(ws, "street")
ws.partner = folk["marton_vane"]
play(ws, "Maren, what do you make of his prices?", talk(HER))
check("...after a word to her it is hers, the talk being with her now", play(ws, AFTER, talk("", AFTER))[1] == HER, ws.partner)
stand(ws, "street")
ws.last_spoken = "tholm_penwell"
check("...the one last spoken to, when here, before the first one here", play(ws, AFTER, talk("", AFTER))[1] == "tholm_penwell", ws.partner)
stand(ws, "street")
check("...else the first one here, she given no priority", play(ws, AFTER, talk("", AFTER))[1] == "marton_vane", ws.partner)
stand(ws, "street", alone=True)
check("...and with nobody else here she is the one here", play(ws, AFTER, talk("", AFTER))[1] == HER, ws.partner)
g.close()
g = simlib.campaign("mentor_addressed_840_signs", seed=859, location="guild_house", minutes=240, never_mentor=False)     # noon, the clerk at the desk
ws = g.scene
ws.open_world()
simlib.notes_seen(ws)
ws.player.character.coins = 5000
ws.store.save_player(ws.player)
ws.enter("guild_house")
play(ws, "I look around.", {"kind": "look"})             # she comes over to them
ws.end_conversation()
ws.last_spoken = ""
play(ws, "I pay the fee and sign the register.", {"kind": "join_guild"})
check("...she speaks of her own accord as they sign, the clerk here before her: the next unaddressed talk is hers", ws.rank == "F" and ws.present[0].id != HER
      and play(ws, AFTER, talk("", AFTER))[1] == HER, (ws.rank, ws.last_spoken, [n.id for n in ws.present], ws.partner and ws.partner.id))
g.close()

# ---- a second character, the scene's own (ws.player swapped, as refused_thing_839 does): each kept by id
g, ws = game("mentor_addressed_840_acting")
first_rec = ws.player
second_rec = simlib.copy_for_guest(first_rec, "vessa")
ws.store.save_player(second_rec, "vessa")             # (c337) her talk belongs to her own row
ws.player = second_rec
with ws.store.character_rows("vessa") as bound:       # their own row, as a line of theirs is played
    simlib.goes_along(ws)                             # with the second, who is the one acting
    folk = stand(ws, "guild")
    regard.own(folk["rosalisa_hill"], "vessa").name_known = True      # the second knows the clerk's name; the first does not
    took, partner = play(ws, "Rosalisa, what work is there?", talk("rosalisa_hill", "what work is there?"))
    check("the second's line to the clerk, by a name only they know, is the clerk's", bound and ws.acting == "vessa" and took == "interpret"
          and partner == "rosalisa_hill", (bound, ws.acting, took, partner))
    took, partner = play(ws, "Maren, my mother was a tanner in Kelpmoor.", talk(HER, "my mother was a tanner in Kelpmoor"))
    her = ws.store.load_npc(HER)
    check("...their word to her is hers, and she has met them by it, by id", took == "interpret" and partner == HER and regard.of(her, "vessa").met,
          (took, partner))
    check("...and what she keeps of it is of them, never of the first", all(m.subject != first_rec.character.id for m in her.memories),
          [(m.subject, m.text) for m in her.memories])
ws.player = first_rec
ws.store.save_player(first_rec)
g.close()

# ---- an older save holding last_voice: the step v18 (storage/migrations.py) drops it
check("the step that drops the older mark is step 18, and the save's current version is at or past it", migrations.CURRENT >= 18
      and dict((v, f) for v, _, f in migrations.MIGRATIONS)[18].__name__ == "_v18_maren_talked", migrations.CURRENT)
OLD = "mentor_addressed_840_old"
g = simlib.campaign(OLD, cls="warrior", seed=5, location="parth", never_mentor=False)
mentor.set_stage(g.player, "invite")
g.store.save_player(g.player)
body = json.loads(g.store.player_text())
body["mentor"] = {**body["mentor"], "last_voice": True}
g.store._players.put(body)                            # as an older save holds it, raw
g.close()
path = simlib.saves_path(OLD) / "campaign.db"


def version_set(v):
    db = sqlite3.connect(path)
    db.execute(f"PRAGMA user_version = {v}")
    db.commit(); db.close()


def raw_player():
    con = sqlite3.connect(path)
    try:
        return con.execute("PRAGMA user_version").fetchone()[0], con.execute('SELECT json FROM "players"').fetchone()[0]
    finally:
        con.close()


version_set(17)
v, text = raw_player()
check("(the save is at 17, its player's mentor record holding last_voice: true as raw JSON)", v == 17 and json.loads(text)["mentor"].get("last_voice") is True)
st = CampaignStore.open_or_create(OLD)
back = st.load_player()
backs = sorted(b.name for b in (path.parent / "backups").glob("*.db"))
check("opened, it is brought to the current version, with a backup of it at 17 as for any step", st.version == migrations.CURRENT and len(backs) == 1 and "v17" in backs[0], (st.version, backs))
check("...the key is gone from the stored record", "last_voice" not in json.loads(st.player_text())["mentor"] and "last_voice" not in back.mentor
      and mentor.stage(back) == "met", back.mentor)
st.close()
was = raw_player()
st = CampaignStore.open_or_create(OLD)
st.close()
check("a second open changes nothing: the same version, the same record, no second backup", raw_player() == was and len(list((path.parent / "backups").glob("*.db"))) == 1)
st = CampaignStore.open_or_create(OLD)
migrations._v18_maren_talked(st)
body = json.loads(st.player_text())
body.pop("mentor")
st._players.put(body)
migrations._v18_maren_talked(st)
check("the step run again, and on a record with no mentor record, does nothing and stands", "mentor" not in json.loads(st.player_text()))
st.close()
empty = CampaignStore.open_or_create("mentor_addressed_840_noplayer")
migrations._v18_maren_talked(empty)
check("...the step stands on a save with no player", not empty.player_exists())
empty.close()
version_set(migrations.CURRENT + 1)
try:
    CampaignStore.open_or_create(OLD)
    refused = False
except SaveTooNew:
    refused = True
check("a save from a newer build is still refused", refused)

print(f"\n{'FAILED: ' + str(len(bad)) if bad else 'all passed'}", file=sys.__stdout__)
sys.exit(1 if bad else 0)
