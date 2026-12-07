"""(c177) A traveller's actual position governs help with a ruling and the abilities they lend."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from core.models import Ability, Companion, Passive
from engine import act, crossings, ledger, presence, ruling, targets, truth
from llm.contracts import Ruling
from npc.models import NPC


def run():
    stub = simlib.Stub("mage", 341)
    narration = stub.a_Narration

    def voice(prompt, options):
        if "Nobody comes." in prompt:
            return {"text": "Nobody comes."}
        return narration(prompt, options)

    stub.a_Narration = voice
    simlib.install(stub)
    shown = simlib.quiet_console()
    failures = []

    def check(label, valid):
        print(("PASS " if valid else "FAIL ") + label)
        if not valid:
            failures.append(label)

    with closing(simlib.campaign("physical_presence_c177", cls="mage", seed=341,
                                 location="tilted_plough", minutes=600)) as game:
        ws = game.scene
        ws.opening()
        who = ws.acting
        team = ws.player_of(who)
        chalk = Ability(id="chalk", name="Chalk Door", description="Draw a real door on a wall.",
                        effect="utility", field_use="chalk_door", context="out_of_combat", resource="mana",
                        reach="melee", tier="light", cost=0, cooldown=0)
        team.character.actives = [chalk]
        team.character.prepared = [chalk.id]
        team.character.attributes.wisdom = 8
        team.character.passives = [Passive(id="borrow", name="Borrowed Hands", description="Use another pair of eyes.",
                                           tier="light", mechanic="borrowed_hands", value=1)]
        team.party = [{"id": "ryn", "name": "Ryn", "role": "archer", "level": 1, "permanent": True}]
        team.character.companions = [Companion(id="swift", name="Swift", perks={"second_eyes": 9}),
                                     Companion(id="fern", name="Fern")]
        game.store.save_player(team, who)

        def play(line, **intent):
            stub.plan = [intent]
            shown.clear()
            ws.play(line)

        def check_helpers(scene, allowed):
            bonuses = dict(scene.check_bonuses("perception"))
            return (("borrowed hands (Ryn)" in bonuses) == allowed and
                    bonuses.get("second eyes", 0) == (9 if allowed else 0))

        check("a present hire and the current animal's own gift assist the check", check_helpers(ws, True))
        wall, = crossings.walls(ws, who)
        play("I draw a chalk door on this wall.", kind="ability", ability=chalk.id, item=wall["id"])
        play("I send Ryn through the chalk door.", kind="move", destination=wall["id"], target="ryn")
        play("Swift, go through the chalk door.", kind="move", destination=wall["id"], target="swift")
        ws = game.reopen()
        team = ws.player_of(who)
        check("after reopening the hire and gifted animal are outside", team.location == "tilted_plough" and
              all(crossings.traveler_position(team, ref) == ("parth", "") for ref in ("ryn", "swift")))
        check("the hire is absent from both the hearers and the act's offered targets",
              "hire:ryn" not in presence.hearers(ws) and "hire:ryn" not in {p[0] for p in ws.hire_people()}
              and "ryn" not in {t.ref for t in targets.targets_for(ws, who).rows})
        check("a second animal beside the actor lends neither the distant animal's gift nor the hire's hands",
              ws.companion_here() and check_helpers(ws, False))

        stub.act_ruling = {"sense": "yes", "why": "The pair could lift it together.",
                           "needs": [{"kind": "person", "name": "Ryn", "what": "a second pair of hands", "role": "laborer"}]}
        play("With Ryn holding the other end, I lower the fishing net.", kind="other", summary="lower the net with Ryn")
        check("the ruling refuses the absent helper and the refusal actually reaches the player",
              any(r["kind"] == "refused" and "Nobody comes." in r["say"] for r in ledger.last())
              and ("narrate", "Nobody comes.") in shown)
        check("the refusal neither summons the hire nor creates a substitute",
              crossings.traveler_position(team, "ryn") == ("parth", "") and ruling.appeared_today(ws, who) == 0)
        stub.a_Narration = narration

        guest = team.model_copy(deep=True)
        guest.character.id, guest.character.name, guest.location = "maud", "Maud", "parth"
        guest.party = [{"id": "orin", "name": "Orin", "role": "archer", "level": 1}]
        guest.character.companions = [Companion(id="bracken", name="Bracken", perks={"second_eyes": 4})]
        game.store.save_player(guest, "maud")
        second = game.session.scene(game.catalog, game.store.load_player("maud"))
        check("another actor in the same campaign receives only their own local helpers",
              second.acting == "maud" and {"borrowed hands (Orin)", "second eyes"} <= dict(second.check_bonuses("perception")).keys()
              and second.has("second_eyes") == 4 and "ryn" not in {t.ref for t in targets.targets_for(second, "maud").rows})
        check("checking the second actor has not made their skilled companion or hire available to the first", check_helpers(ws, False))

        def save_resident(ref, name, location):
            npc = NPC(id=ref, name=name, people="human", role="hermit", location=location, protected=True)
            game.store.save_npc(npc)
            home = game.store.load_place(location)
            home.residents.append(ref)
            game.store.save_place(home)
            return npc

        inside = save_resident("oren_netmaker", "Oren Netmaker", team.location)
        outside = save_resident("eda_walker", "Eda Walker", guest.location)
        ws.present.append(inside)
        stood = simlib.stood_beside(ws, guest.character.id, location=guest.location, party=guest.party)
        stood.character = guest.character
        try:
            def can_use(name):
                ask = Ruling(sense="yes", needs=[{"kind": "person", "name": name}])
                result = ruling.verdict(ws, stood.character.id, ask)
                return result["ok"] and not result["needs"]

            available = {t.ref for t in targets.targets_for(ws, stood.character.id).rows}
            check("an explicit foreign id on the same scene sees their local residents and hire",
                  {outside.id, "orin"} <= available and inside.id not in available and "ryn" not in available)
            check("an explicit foreign id can enlist their own resident but cannot enlist a person in the primary actor's inn",
                  can_use(outside.name) and not can_use(inside.name))
            check("physical help uses the named character when two records share a scene",
                  [m["id"] for m in presence.hires(ws, stood.character.id, assisting=True)] == ["orin"]
                  and not presence.hires(ws, who, assisting=True))
        finally:
            del ws.player_of

        team.character.companions[1].station = (team.location, "feature:tilted_plough:loft")
        check("the same place but a different spot is out of reach too", not ws.companion_here())
        team.character.bound_summon, team.character.bound_broken = "wolf", False
        check("the actor's intact bound summon still accompanies them", ws.companion_here())
        team.character.bound_broken = True
        check("a broken bond supplies no physical helper", not ws.companion_here())

        play("Ryn, come back through the chalk door.", kind="move", destination=wall["id"], target="ryn")
        check("once the hire returns, only their own assistance resumes",
              team.party[0].get("station") is None and "borrowed hands (Ryn)" in dict(ws.check_bonuses("perception"))
              and ws.has("second_eyes") is None)
        before = ws.minutes
        play("I pass Ryn the other end of the net.", kind="other", summary="pass the net to Ryn")
        check("the returned hire alone does not establish a net to hand over",
              any(line == act.A["unsettled"] for _, line in shown) and ws.minutes == before
              and not any("net" in obj.name for obj in ws.store.find_entities(kind="object")))
        play("I nod to Ryn.", kind="other", summary="nod to Ryn")
        check("the next ordinary act can use the returned hire", any(kind == "note" and "you nod" in line for kind, line in shown)
              and ruling.appeared_today(ws, who) == 0)
        def described_hire():
            return next((p for p in truth.scene_of(ws).present_people() if p.id == "hire:ryn"), None)

        check("the returned hire is described as travelling with the party", "travelling" in described_hire().doing)
        team.party[0]["held_at"] = team.location
        held = described_hire()
        check("a hire holding here remains an addressable hearer and the narrator receives the standing order at once",
              "hire:ryn" in presence.hearers(ws) and held and "holding" in held.doing and "travelling" not in held.note
              and "borrowed hands (Ryn)" not in dict(ws.check_bonuses("perception")))
        team.party[0]["held_at"] = "parth"
        ws.pious_hospitality()
        check("temple hospitality does not give a distant hire the mood of someone who ate there",
              not team.party[0].get("mood") and "hire:ryn" not in presence.hearers(ws) and not described_hire())
        team.party[0].pop("held_at")
        team.character.passives.clear()
        team.character.companions[0].perks["borrowed_hands"] = 1
        check("a distant animal cannot enable a different hire's borrowed-hands assistance",
              ws.has("borrowed_hands") is None and "borrowed hands (Ryn)" not in dict(ws.check_bonuses("perception")))

    if failures:
        raise AssertionError(failures)


if __name__ == "__main__":
    run()
