"""The quest Orenna in play: the trigger, the contact, the ruin, the order, the three trails, the Executioner, the High Keeper
and the blessing. The rules and the state are in engine/orenna.py; every word shown is fixed in data/world/orenna.yaml."""
import re

from core.models import KeyItem
from engine import clock, combat, orenna, questions
from ui import console

O = orenna.O
SETTLED = ("town", "city", "village")


class OrennaActions:

    # ---------- small helpers ----------

    def orenna_say(self, speaker: str, lines) -> None:
        for line in ([lines] if isinstance(lines, str) else lines):
            console.say(line, speaker)
            self.hear_names(line)

    def orenna_lore(self, fact: str) -> None:
        known = self.player.character.knowledge
        if fact not in known:
            known.append(fact)

    def orenna_city(self, slot) -> str:
        return self.world.places[slot].name

    def orenna_settled(self) -> bool:
        p = self.world.places.get(self.player.location)
        return bool(p) and p.type in SETTLED and not p.danger and not self.combat and not self.player.delve

    # ---------- the trigger ----------

    def orenna_named(self, speech: str) -> None:
        """Called whenever the player speaks to someone. At level 50, saying her name starts the quest - it waits for the player
        to say it; nothing is ever offered unprompted."""
        if not orenna.name_said(speech) or not orenna.can_start(self.player):
            return
        cities = orenna.pick_cities(self.world, self.store.meta.seed)
        self.player.orenna.update(stage="named", due=orenna.due_minutes(self.minutes, self.store.meta.seed), evidence=0.0,
                                  meeting=cities["meeting"], trails=cities["trails"], trails_done=[], executioner=False)
        self.store.save_player(self.player)
        console.debug("orenna: the name was said; the contact will come")

    def orenna_tick(self) -> None:
        """After every action: has the next step of the quest come due?"""
        st = orenna.stage(self.player)
        if not st or st == "done" or self.combat or self.question_stands():       # (f1260) nothing is asked over a question that stands
            return
        if st == "leaving":
            self.orenna_leave()
            return
        o = self.player.orenna
        here = self.player.location
        if st in ("named", "contact") and self.minutes >= o.get("due", 0) and self.orenna_settled():
            self.orenna_contact()
        elif st == "order" and here == o["meeting"] and self.orenna_settled():
            self.orenna_order()
        elif st == "trails" and self.orenna_settled():
            for i, city in enumerate(o["trails"]):
                if city == here and i not in o["trails_done"]:
                    self.orenna_trail(i)
                    break
        elif st == "registry" and here == O["keeper_city"] and self.orenna_settled():
            self.orenna_registry()
        elif st == "confront" and here == O["keeper_city"] and self.orenna_settled() and self.minutes >= o.get("retry", 0):
            self.orenna_confront()

    # ---------- the contact and the ruin ----------

    def orenna_contact(self) -> None:
        C = O["contact"]
        orenna.set_stage(self.player, "contact")
        self.player.orenna["due"] = self.minutes + 24 * 60          # (f460) asked once a day, however the two questions below end
        self.store.save_player(self.player)
        self.tell(C["arrive"].strip())
        console.say(C["ask"], "The stranger")
        self.ask_next("orenna_name", C["ask"], show=False, speaker="The stranger")   # (f460) the stranger's question ends the turn; the next line answers it

    def on_answer_orenna_name(self, asked: dict, text: str):
        """(f460) However they came by the name, the stranger carries on, and asks the second question."""
        C = O["contact"]
        self.tell(C["after"].strip())
        self.orenna_say(O["contact_name"], C["speech"])
        self.ask_next("orenna_ruin", "Go with them to the ruin? (y/n)")
        return True

    def on_answer_orenna_ruin(self, asked: dict, text: str):
        """(f460) Yes goes to the ruin; no, or a line about something else, is taken as no, and the stranger comes back another day."""
        C = O["contact"]
        name = O["contact_name"]
        yes = questions.yes_no(text)
        if not yes:
            console.say(C["decline"], name)
            return yes is False
        console.say(C["go"], name)
        d = orenna.ruin_dungeon(self.world, self.player.character.level, self.minutes, self.store.meta.seed)
        known = [x for x in self.store.load_dungeons() if x["id"] != d["id"]]
        self.store.save_dungeons(known + [d])
        self.ensure_dungeons()
        self.advance(C["travel_minutes"])
        self.player.delve = None
        orenna.set_stage(self.player, "ruin")
        self.enter(d["entrance"])
        self.store.save_player(self.player)
        console.note(f"{name} brings you to {d['name']}. Go down when you are ready.")
        self.show_exits()
        return True

    def orenna_floor_done(self, d: dict, f: int) -> None:
        R = O["ruin"]
        spec = R["floors"][f]
        console.ledger(f"Floor {f + 1} cleared: {spec['title']}.")
        self.tell(spec["mural"].strip())
        self.orenna_lore(spec["lore"])
        if f + 1 < len(d["floors"]):
            console.note(f"Stairs lead down to floor {f + 2}.")
            return
        self.orenna_say(O["contact_name"], R["after_speech"])
        o = self.player.orenna
        city = self.orenna_city(o["meeting"])
        self.orenna_say(O["contact_name"], R["to_order"].format(city=city))
        self.give_order_coin()
        console.note(R["coin_given"])
        orenna.set_stage(self.player, "leaving")

    def orenna_leave(self) -> None:
        """Odrin leads the player out by a hidden road, so the walk back from a place no ordinary traveller could survive is not the player's to make."""
        o = self.player.orenna
        self.player.delve = None
        self.advance(O["contact"]["travel_minutes"])
        orenna.set_stage(self.player, "order")
        self.enter(o["meeting"])
        console.note(f"{O['contact_name']} leads you out by a road you could not have found alone, and you arrive in {self.orenna_city(o['meeting'])}.")
        self.store.save_player(self.player)
        self.orenna_order()

    def give_order_coin(self) -> None:
        c = self.player_of(self.acting).character
        coin = O["coin"]
        if not any(k.name == coin["name"] and k.source == O["contact_name"]
                   and (k.id == coin["id"] or k.id.startswith(coin["id"] + "-")) for k in c.key_items):
            coin_id = self.free_key_id(self.acting, coin["id"])
            c.key_items.append(KeyItem(id=coin_id, name=coin["name"], description=coin["description"], kind="key",
                                       source=O["contact_name"], day=clock.day(self.minutes)))

    # ---------- the order and the three trails ----------

    def orenna_order(self) -> None:
        S = O["order"]
        o = self.player.orenna
        self.tell(S["arrive"].strip())
        self.orenna_say("The eldest", S["speech"][:3])
        t1, t2, t3 = (self.orenna_city(c) for c in o["trails"])
        task = S["task"].format(t1=t1, t2=t2, t3=t3)
        console.note(task)
        self.hear_names(task)
        self.orenna_lore(S["lore"])
        orenna.set_stage(self.player, "trails")
        self.store.save_player(self.player)

    def orenna_trail(self, i: int) -> None:
        T = O["trails"][i]
        o = self.player.orenna
        city = self.orenna_city(o["trails"][i])
        self.tell(T["arrive"].format(city=city))
        degree = self.resolve(T["check"])
        self.tell(T["results"].get(degree, T["results"]["failure"]))
        orenna.add_evidence(self.player, degree)
        self.orenna_lore(T["lore"])
        o["trails_done"].append(i)
        if len(o["trails_done"]) >= 2 and not o["executioner"]:
            self.orenna_executioner()
        if len(o["trails_done"]) >= 3 and o["executioner"] and orenna.stage(self.player) == "trails":
            orenna.set_stage(self.player, "registry")
            console.note("The dead point one way. Lethoria keeps the register of bound services.")
        self.store.save_player(self.player)

    def orenna_executioner(self) -> None:
        E = O["executioner"]
        o = self.player.orenna
        o["executioner"] = True
        self.tell(E["arrive"].strip())
        self.orenna_say("The man in plain cloth", E["speech"])
        self.orenna_lore(E["lore"])
        self.ask_door("executioner", {"press": E["press"]}, "met")     # (f460) pressed or left, he is met only once

    def stands_executioner(self, asked: dict) -> str:
        """(f1237) He waits where he was met, and is gone when they are."""
        return "stands" if asked["data"]["door"]["place"] == self.player_of(self.acting).location else "gone"

    def settle_executioner(self, asked: dict, code: str, words: str):
        """(f460) Pressed, the fight begins; left, he walks out."""
        E = O["executioner"]
        if code == "leave":
            self.tell(E["leave"])
            return
        console.say(E["warn"], "The man in plain cloth")
        creature = self.world.bestiary["bound_executioner"]
        foe = combat.fighter_from_creature(creature, self.player_of(self.acting).character.level + 1, "elite", "e1", "the Bound Executioner", "near")
        foe.yields_at, foe.yield_text = E["yield_at"], E["yield_story"]
        from scenes.combat_scene import CombatScene, purpose
        self.tell(E["fight_intro"])
        self.combat = CombatScene.begin(self, creature, [foe], "Facing you,", purpose=purpose(self, "orenna", foe="executioner"))

    # ---------- the seal, in the fight with the High Keeper ----------

    def seal_ask(self) -> None:
        """(f460) The High Keeper was bloodied this round (engine/orenna.py seal_prompt marked him): the question of the seal is asked
        now that the round is told, and ends the turn; the next line answers it (on_answer_seal). The mark comes off the saved fight."""
        if not self.combat:
            return
        fight = self.combat.fight
        boss = next((e for e in fight.fighters if e.boss and e.boss.get("seal_ask")), None)
        if boss is None:
            return
        boss.boss.pop("seal_ask", None)
        if boss.alive and any(f.bound and f.alive for f in fight.enemies()):
            self.ask_next("seal", O["confront"]["seal"]["ask"], boss=boss.id)
        self.store.save_combat(self.combat.to_json())

    def on_answer_seal(self, asked: dict, text: str):
        """(f460) Yes wrests at the seal, free of a round (as the question was before, asked in the middle of one); no leaves it, and the
        narrator is told the Executioner fights on; a fight line instead says the same and is then fought as typed."""
        if not self.combat:
            return None
        fight = self.combat.fight
        boss = fight.get(asked["data"]["boss"])
        yes = questions.yes_no(text)
        if yes and boss is not None and boss.alive:
            orenna.seal_attempt(fight, boss)
            self.store.save_combat(self.combat.to_json())
            return True
        orenna.seal_declined(fight)
        return yes is False

    # ---------- the register and the High Keeper ----------

    def orenna_registry(self) -> None:
        R = O["registry"]
        self.tell(R["arrive"].strip())
        degree = self.resolve(R["check"])
        self.tell(R["results"].get(degree, R["results"]["failure"]))
        orenna.add_evidence(self.player, degree)
        self.orenna_lore(R["lore"])
        orenna.set_stage(self.player, "confront")
        self.store.save_player(self.player)
        self.orenna_confront()

    def orenna_confront(self) -> None:
        from engine import bosses
        K = O["confront"]
        o = self.player.orenna
        self.tell(K["arrive"].strip())
        self.orenna_say("The High Keeper", K["speech"])
        strong = orenna.evidence_text(self.player) == "strong"
        if strong:
            self.tell(K["strong_evidence"])
        self.tell(K["begin"])
        keeper_c = self.world.bestiary["high_keeper"]
        exec_c = self.world.bestiary["bound_executioner"]
        lvl = self.player.character.level + 2
        keeper = combat.fighter_from_creature(keeper_c, lvl, "boss", "e1", "the High Keeper", "near")
        keeper.boss = bosses.make("person", "leader", "the High Keeper", K["lines"])
        keeper.boss["seal"] = True
        keeper.boss["evidence"] = float(o.get("evidence", 0.0))
        if strong:
            keeper.boss["guards"] = bosses.B["max_guards"]      # his witnesses are gone: no one steps in to defend him
        bound = combat.fighter_from_creature(exec_c, lvl - 1, "elite", "e2", "the Bound Executioner", "near")
        bound.bound = True
        from scenes.combat_scene import CombatScene, purpose
        self.combat = CombatScene.begin(self, keeper_c, [keeper, bound], "Before you,", big="lair", purpose=purpose(self, "orenna", foe="keeper"))

    def orenna_fight_over(self, outcome: str, info: dict) -> None:
        """(f765) `info` is the fight's purpose: which of the quest's two fights it was."""
        if info.get("foe") == "executioner":
            if outcome == "victory":
                self.tell(O["executioner"]["yield"])
            return
        if outcome == "victory":
            self.orenna_finish()
        else:
            self.player.orenna["retry"] = self.minutes + 360
            self.store.save_player(self.player)

    # ---------- the blessing ----------

    def orenna_finish(self) -> None:
        B = O["blessing"]
        for line in O["confront"]["after"][1:]:
            self.tell(line)                                         # (f913) told, not said: no one speaks under a name here
        self.tell(O["confront"]["after"][0])
        self.advance(8 * 60)
        self.tell(B["arrive"].strip())
        console.say(B["line"], "Orenna")
        c = self.player.character
        c.orenna_breath = True
        self.orenna_lore(B["lore"])
        orenna.set_stage(self.player, "done")
        console.note(f"{B['gain']} {B['text']}")
        self.store.save_player(self.player)
