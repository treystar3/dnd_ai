"""(c122) A guest's borrowed invitation belongs to one host, one door, and the faces that answered the knock."""
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Companion, PublicPersona
from engine import court, items, magic_sense, memory, public_identity
from engine.domain_events import Theft


def check(label, ok):
    if not ok:
        raise AssertionError(label)
    print("PASS", label)


def run():
    from engine import invitations
    simlib.install(simlib.Stub("warlock", 122))
    simlib.quiet_console()
    palace = "lethoria_palace"
    with closing(simlib.campaign("expected_guest_palace_c122", cls="warlock", seed=122, minutes=120, location=palace)) as game:
        scene = game.scene
        scene.enter(palace)
        who = scene.acting
        state = scene.player_of(who)
        keeper = next(n for n in scene.present if n.role == "chamberlain")
        crown = next(n for n in scene.residents if n.role == "monarch")
        state.party += [{"id": "guest_ada", "name": "Ada", "active": True},
                        {"id": "stationed", "name": "Fern", "station": ["lethoria", ""]}]
        state.character.companions.append(Companion(id="hawk", name="Hawk"))
        hood = items.make("warded_hood", "common", 1)
        state.character.equipment["head"] = hood
        state.public_persona = PublicPersona(name="Grey Heron", disguise=hood.base)
        alias = public_identity.alias_ref(who)
        check("only the present keeper answers at this guarded door",
              invitations.hosts(scene, who) == [(keeper.id, keeper.label(who))] and invitations.refusal(scene, who, crown.id))
        state.character.casting_attribute = "intelligence"
        state.character.attributes.intelligence = 6
        state.character.attributes.charisma = 22
        with scene.operation("test", "resist"):
            with patch.object(scene.rng, "uniform", return_value=25):
                check("the keeper can resist a caster's weaker chosen stat", bool(invitations.knock(scene, who)))
        check("resistance opens no door and changes no memory", not game.store.load_invitations()
              and not court.admitted(scene, palace) and not memory.records(game.store, keeper.id))
        start = scene.minutes
        travelers = {}
        for friend in ("beside", "street", "road", "delve", "another_room", "unknown"):
            traveler = state.model_copy(deep=True)
            traveler.character.id = friend
            traveler.public_persona = None
            travelers[friend] = traveler
        travelers["street"].location = "lethoria"
        travelers["road"].road = {"id": "road"}
        travelers["delve"].delve = {"dungeon": "d"}
        travelers["another_room"].spot = "upstairs"
        state.character.attributes.intelligence = 22
        original = scene.player_of
        def lookup(key):
            return travelers[key] if key in travelers and key != "unknown" else original(key)
        with scene.operation("test", "knock"), patch.object(scene, "player_of", lookup), patch.object(
                scene, "characters", return_value=[state.character, *(s.character for s in travelers.values())]):
            with patch.object(scene.rng, "uniform", return_value=25):
                outcome = invitations.knock(scene, who, keeper.id)
            scene.store.save_player(state, who)
            check("a second adventurer standing there has admission under their own face",
                  invitations.until(scene, palace, "beside", keeper.id) > start)
        guests = set(game.store.load_invitations()[0]["guests"])
        check("only the face worn, the other character at the threshold, the nearby hire and the accompanying animal are admitted",
              bool(outcome) and guests == {alias, f"hire:{who}/guest_ada", f"companion:{who}/hawk", "beside"})
        check("a guest is known to the host and Detect Magic sees an effect on that host",
              keeper.label(who) in magic_sense.sources(scene, who) and invitations.refusal(scene, who, keeper.id))
        check("the guarded resident really becomes visible", crown.id in [n.id for n in scene.present])
        with scene.operation("test", "speak to the keeper"):
            with patch.object(court, "asks_audience", return_value=True):
                lines = court.keeper_lines(scene, keeper, "Please show me in.")
            check("asking the keeper to enter cannot stretch ten minutes into a regular audience",
                  any("invit" in line.lower() for line in lines) and not state.audiences.get(palace))
            scene.notice(Theft(minute=scene.minutes, place=palace, witnesses=(keeper.id,), item="the book", took=True), keeper)
            with patch.object(scene, "watchers", return_value=[]):
                with scene.outfit_change(who):
                    state.character.equipment.pop("head")
                check("an unknown face inherits no access and the crown disappears from view",
                      not court.admitted(scene, palace) and crown.id not in [n.id for n in scene.present])
                with scene.outfit_change(who):
                    state.character.equipment["head"] = hood
            scene.advance(9)
            game.store.save_player(state, who)
        scene = game.reopen(opening=False)
        check("the real permission survives reopening through minute nine", scene.minutes == start+9 and court.admitted(scene, palace))
        with scene.operation("test", "expiry offscreen"):
            scene.enter("lethoria")
            scene.advance(1)
        records = memory.records(game.store, keeper.id)
        doubts = [r for r in records if "never invited" in r["text"].lower()]
        check("at the tenth minute the keeper realizes the truth, even while offscreen",
              not game.store.load_invitations() and not court.admitted(scene, palace)
              and {row["subject"] for row in doubts} == guests and all(row["minute"] == start+10 for row in doubts))
        check("seeing the theft persists under the same face with no identity leak",
              any(r["kind"] == "witnessed" and "the book" in r["text"] and r["subject"] == alias for r in records)
              and all(r["subject"] != who for r in doubts))
        with scene.operation("test", "return"):
            scene.enter(palace)
            scene.advance(1)
        check("the audience closes and each correction was recorded only once",
              crown.id not in [n.id for n in scene.present] and len(doubts) == len(guests)
              and all(r["times"] == 1 for r in memory.records(game.store, keeper.id) if "never invited" in r["text"].lower())
              and keeper.label(who) not in magic_sense.sources(scene, who))
        with scene.operation("test", "a genuine summons"):
            court.grant(scene, palace, "a genuine summons", 60)
            with patch.object(scene.rng, "uniform", return_value=99):
                invitations.knock(scene, who, keeper.id)
            scene.advance(10)
        check("the spell expiring leaves a genuine summons intact", court.admitted(scene, palace)
              and scene.player_of(who).audiences[palace] - scene.minutes == 50)
    with closing(simlib.campaign("expected_guest_inn_c122", cls="warlock", seed=32, minutes=90, location="tilted_plough")) as game:
        scene = game.scene
        scene.enter("tilted_plough")
        who = scene.acting
        hosts = invitations.hosts(scene, who)
        check("a second, ordinary staffed building offers its residents at its entrance", len(hosts) > 1)
        host = next(n for n in scene.present if n.id == hosts[0][0])
        check("an ambiguous knock asks which host and rejects stale people",
              invitations.refusal(scene, who) and invitations.refusal(scene, who, "absent"))
        with scene.operation("test", "another door"):
            with patch.object(scene.rng, "uniform", return_value=99):
                invitations.knock(scene, who, host.id)
        check("only the chosen host remembers inviting this guest",
              bool(invitations.talk_lines(scene, host)) and not any(invitations.talk_lines(scene, n) for n in scene.present if n.id != host.id))
        scene.enter("parth")
        check("a street offers its doorways, and a stale indoor host cannot admit someone from there",
              all(token.startswith("threshold:") for token, _ in invitations.hosts(scene, who))
              and invitations.refusal(scene, who, host.id))


if __name__ == "__main__":
    run()
