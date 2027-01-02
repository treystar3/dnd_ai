"""(c122) Choose a persona at the Threshold and meet the same watch under both names."""
import json
import random
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools/sim")]
import simlib
from character import creation
from engine import clock, items, law, public_identity, pulse, standing, streams
from llm.contracts import ActionIntent, ClassInterpretation
from npc.models import NPC
from prebuild import masked_cavalier_c122_test as patrol
from scenes.goddess import ThresholdScene
from storage import saves
from storage.campaign import DB_NAME
from ui import console

ALIAS = "Grey Heron"
CHARACTER = "Mira Fen"
KEY = "set-rogue-swashbuckler.02"
GOODS = ("sundial", "brooch", "locket")
GUARDS = ("ada", "bran", "sera")


def chosen_character():
    calling = ClassInterpretation(
        archetype="rogue", custom_class="Masked Swashbuckler", combat_identity="duelist",
        themes=["disguise", "reputation", "bounty"], summary="A masked duelist.",
        families=["rogue"], primary_attributes=["dexterity", "charisma"],
    )
    scene = ThresholdScene()
    page = {}

    def draw(data):
        page.clear()
        page.update(data)
        return True

    def answer(**kwargs):
        step = page["step"]
        if step == "passives":
            choices = list(enumerate(scene.passive_options, 1))
            gift = next((n for n, perk in choices if perk.mechanic == KEY), None)
            assert gift, "The seeded Swashbuckler menu did not offer the starting perk"
            affects_trial = {KEY, "all_or_nothing", "nobody", "above_the_law", "famous_face", "unremarkable"}
            normal = [n for n, perk in choices if perk.mechanic not in affects_trial]
            chosen = [gift, *normal[:2]]
            assert len(page["cards"]) == 15 and "disguise" in page["cards"][gift - 1]["text"].lower()
            return "create:picks " + " ".join(map(str, chosen))
        if step == "stats":
            return "create:stats " + json.dumps(page["body"]["suggested"])
        return {
            "who": 'create:who {"people":"human","pronoun":"she","look":{}}',
            "name": "create:name " + CHARACTER,
            "concept": "create:calling A masked duelist who keeps two names.",
            "confirm_class": "create:confirm",
            "actives": "create:picks 1 2 3",
        }[step]

    real_passives = creation.generate_passives

    def seeded_passives(interp, actives):
        for seed in range(32):
            menu = real_passives(interp, actives, random.Random(seed))
            if any(p.mechanic == KEY for p in menu):
                return menu
        raise AssertionError("No Swashbuckler menu offered Masked Cavalier")

    actives = simlib.make_character("ranger", random.Random(17))[0].actives
    console.put("creation", draw)
    console.put("ask", answer)
    console.put("creation_done", lambda: None)
    with (
        patch.object(creation, "interpret_concept", return_value=calling),
        patch.object(creation, "generate_actives", return_value=actives),
        patch.object(creation, "generate_passives", seeded_passives),
    ):
        character = scene.run()
    assert character and character.name == CHARACTER and len(character.passives) == 3
    assert sum(p.mechanic == KEY for p in character.passives) == 1
    print("PASS Threshold: selected the offered class perk among fifteen and finished with three chosen perks.")
    return character


def prepare(character, name):
    game = simlib.campaign(name, cls="ranger", seed=17, minutes=900, location="trading_square")
    try:
        state = game.store.load_player()
        state.character = character.model_copy(deep=True)
        state.character.coins = 40000
        hood = items.make("warded_hood", "common", 1)
        state.character.inventory.append(hood)
        game.store.save_player(state)
        scene = game.reopen(opening=False)
        actor = scene.acting
        assert scene.owns(KEY)
        scene.present = []
        scene.play("#equip " + hood.name)
        scene.play("#disguise head as " + ALIAS)
        assert public_identity.visible_ref(scene.player_of(actor), actor) == public_identity.alias_ref(actor), "The player could not adopt the alias"
        shop = NPC(id="maris", name="Maris", role="merchant", people="human", location=scene.player.location)
        shop.hidden = [{"name": item, "description": "Merchandise.", "worth": "ordinary"} for item in GOODS]
        guards = [NPC(id=i, name=i.title(), role="guard", people="human", location=scene.player.location) for i in GUARDS]
        guards[2].location = "willowmead"
        for npc in [shop, *guards]:
            game.store.save_npc(npc)
        scene.residents = scene.present = [shop, *guards[:2]]
        game.store.save_world_state(pulse.empty_state(scene.minutes))
        for item in GOODS:
            streams.get("checks").seed(12)
            with scene.operation("action", f"steal the {item}"):
                scene.on_steal(ActionIntent(kind="steal", target=shop.id, item=item), f"I steal the {item} from Maris.")
        thefts = [d for d in game.store.load_world_state()["deeds"] if d.get("offense") == "theft"]
        assert len(thefts) == 3
        assert all(d.get("took") and {"ada", "bran"} <= set(d["witnesses"]) for d in thefts), thefts
        assert all(d["by"] == actor for d in thefts)
        assert set(GOODS) <= {k.name for k in scene.player_of(actor).character.key_items}
        scene.present = [game.store.load_npc("ada")]
        scene.play("#unequip head")
        state = scene.player_of(actor)
        assert public_identity.visible_ref(state, actor)==actor
        assert [public_identity.linked(game.store.load_npc(i), actor) for i in GUARDS] == [True,False,False]
        town = scene.town_here()
        day = clock.day(scene.minutes)
        assert standing.value(state,town,"merchants",day,subject=actor)==0
        assert standing.value(state,town,"merchants",day,subject=public_identity.alias_ref(actor)) < 0
        print("PASS Three witnessed thefts are attributed to Grey Heron; only Ada saw the silent change.")
        return hood.name
    finally:
        game.close()


def returned_and_settled(name, hood):
    fork = name+"_return"
    shutil.copyfile(simlib.saves_path(name,DB_NAME), saves.scratch(fork)/DB_NAME)
    game = simlib.campaign(fork,fresh=False)
    try:
        scene = game.scene
        actor = scene.acting
        town = scene.town_here()
        alias = public_identity.alias_ref(actor)
        case = law.case_id(scene.player_of(actor),town,alias)
        assert case, "There is no outstanding case for the missing alias."
        guard = game.store.load_npc("bran")
        scene.present = [guard]
        scene.law_check()
        assert not game.store.load_question() and not public_identity.linked(guard,actor)
        scene.advance(30 * clock.MINUTES_PER_DAY, wait="rest")
        game.store.save_meta()
        game.store.save_player(scene.player_of(actor), actor)
        scene = game.reopen(opening=False)
        scene.present = [game.store.load_npc("bran")]
        assert not public_identity.linked(scene.present[0],actor)
        scene.law_check()
        assert not game.store.load_question()
        notices = scene.standing_data().get("notices", [])
        assert any(n["name"]==ALIAS and n["case"]==case for n in notices), notices
        scene.present = []
        scene.play("#equip " + hood)
        scene = game.reopen(opening=False)
        assert public_identity.visible_ref(scene.player_of(actor),actor)==alias
        assert law.case_id(scene.player_of(actor),town,alias)==case
        scene.present = [game.store.load_npc("bran")]
        scene.law_check()
        q = game.store.load_question()
        assert q and q["kind"]=="law" and q["data"]["guard"]=="bran"
        fee = q["data"]["fine"]
        before = scene.player_of(actor).character.coins
        scene.play("pay")
        scene = game.reopen(opening=False)
        assert scene.player_of(actor).character.coins == before-fee
        assert not law.case_id(scene.player_of(actor),town,alias)
        game.store.save_question(q, actor)                         # the case is settled: the same question again takes nothing
        read, scene.interpret = [], lambda text, hint="": read.append(text) or []
        scene.play("pay")
        del scene.interpret
        assert not game.store.load_question() and not read         # the line is spent on it: nothing else reads it
        assert scene.player_of(actor).character.coins == before-fee
        scene.present = []
        scene.play("#unequip head")
        scene.present = [game.store.load_npc("ada")]
        scene.law_check()
        assert not game.store.load_question()
        assert scene.player_of(actor).character.coins == before-fee
        print(f"PASS After 30 game days Bran still let Mira pass, then enforced the original case against Grey Heron. Paid once: {fee} copper.")
    finally:
        game.close()


def settled_by_witness(name, hood):
    fork = name + "_recognized"
    shutil.copyfile(simlib.saves_path(name, DB_NAME), saves.scratch(fork) / DB_NAME)
    game = simlib.campaign(fork, fresh=False)
    try:
        scene = game.scene
        actor = scene.acting
        state = scene.player_of(actor)
        alias = public_identity.alias_ref(actor)
        assert public_identity.visible_ref(state, actor) == actor
        scene.present = [game.store.load_npc("ada")]
        scene.law_check()
        question = game.store.load_question()
        assert question and question["data"]["subject"] == alias
        coins_after_payment = state.character.coins - question["data"]["fine"]
        scene.play("pay")
        scene.present = []
        scene.play("#equip " + hood)
        scene = game.reopen(opening=False)
        scene.present = [game.store.load_npc("bran")]
        scene.law_check()
        assert not game.store.load_question()
        assert not law.case_id(scene.player_of(actor), scene.town_here(), alias)
        assert scene.player_of(actor).character.coins == coins_after_payment
        print("PASS Ada accepted the fine from Mira. Bran had no case against Grey Heron after reload.")
    finally:
        game.close()


def good_deed(character):
    game = simlib.campaign("cavalier_good_deed", cls="ranger", seed=31)
    try:
        temple = next(p for p in game.world.places.values() if p.type=="temple")
        state = game.store.load_player()
        state.location = temple.id
        state.character = character.model_copy(deep=True)
        state.character.coins = 30000
        hood = items.make("warded_hood", "common", 1)
        state.character.inventory.append(hood)
        game.store.save_player(state)
        scene = game.reopen(opening=False)
        actor, town = scene.acting, scene.town_here()
        alias = public_identity.alias_ref(actor)
        scene.present = []
        scene.play("#equip " + hood.name)
        scene.play("#disguise head as " + ALIAS)
        with scene.operation("action", "Give one gold to the temple"):
            assert scene.tithe_box(ActionIntent(kind="give",item="1 gold"), "I leave one gold in the temple tithe box.")
        scene = game.reopen(opening=False)
        state, day = scene.player_of(actor), clock.day(scene.minutes)
        alias_goodwill = standing.value(state,town,"temple",day,subject=alias)
        assert alias_goodwill > 0 and standing.value(state,town,"temple",day,subject=actor)==0
        names = [entry["deed"]["who"] for entry in game.store.load_world_state()["news"]
                 if entry.get("deed", {}).get("kind")=="tithe"]
        assert names==[ALIAS] and state.character.coins==20000
        scene.play("#unequip head")
        scene = game.reopen(opening=False)
        assert standing.value(scene.player_of(actor),town,"temple",day,subject=alias)==alias_goodwill
        print(f"PASS The temple credited {ALIAS} for a one-gold donation. Plain-clothes standing stayed neutral after reload.")
    finally:
        game.close()


def journal_conversations(name, hood):
    from npc import life
    game = simlib.campaign(name, fresh=False)
    try:
        scene = game.scene
        actor = scene.acting
        witnesses = {nid: game.store.load_npc(nid) for nid in GUARDS}
        scene.present = list(witnesses.values())[:2]

        def attributed(npc):
            talk = scene.talk_request(npc, actor, "Do you recognize me?", convo=[], stance="")
            with patch.object(life, "generate", wraps=life.generate) as asked:
                life.converse(npc, game.store, game.world, scene.catalog, **talk.args)
            prompt = asked.call_args.args[2].render()
            return any(f"the stranger took {item}" in prompt for item in GOODS)

        assert not attributed(witnesses["bran"]), "A guard linked the crime to the plain face without seeing the unmasking."
        assert attributed(witnesses["ada"]), "An informed eyewitness lost the masked deed."
        assert not attributed(witnesses["sera"]), "An absent guard obtained eyewitness evidence."
        scene.present = []
        scene.play("#equip " + hood)
        assert public_identity.visible_ref(scene.player_of(actor), actor) == public_identity.alias_ref(actor)
        scene.present = [witnesses["bran"]]
        assert attributed(witnesses["bran"]), "The eyewitness failed to recognize the returning costume."
        thefts = [r for r in game.store.journal_tail(150) if r["kind"] == "theft"]
        assert len(thefts) == 3 and all(r["actor"] == actor and r["data"]["public_subject"] == public_identity.alias_ref(actor)
                                        for r in thefts)
    finally:
        game.close()


def main():
    simlib.install(simlib.Stub("ranger",17))
    simlib.quiet_console(kinds=("narrate","say","note","ledger","wait","out","dialogue","show_class","show_actives","show_passives","show_stat_rules"))
    character = chosen_character()
    name = "cavalier_player_trial"
    hood = prepare(character,name)
    args = SimpleNamespace(trial_save=simlib.saves_path(name), guards=GUARDS,alias=ALIAS,item=GOODS[0])
    assert patrol.player_trial(simlib.saves_path(),args)==0
    returned_and_settled(name,hood)
    settled_by_witness(name,hood)
    journal_conversations(name,hood)
    good_deed(character)


if __name__=="__main__":
    main()
