"""Training at the guild: drills for experience, tutoring for lasting check bonuses, and learning new abilities."""

from pathlib import Path

import yaml
from core import yamlio

from core.models import Passive
from engine import clock, leveling, money, purse
from engine import lessons
from llm.gateway import LLMError
from scenes import lesson_ask
from ui import console
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written
from engine import streams

ROOT = Path(__file__).resolve().parent.parent
T = yamlio.safe_load((ROOT / "data" / "rules" / "training.yaml").read_text(encoding="utf-8"))
DISCIPLINE_WORDS = {
    "wisdom": ("heal", "holy", "divine", "faith", "prayer", "nature", "druid", "spirit", "blessing", "mend"),
    "charisma": ("pact", "song", "bard", "charm", "voice", "performance", "hex", "warlock", "illusion"),
    "intelligence": ("arcane", "fire", "frost", "ice", "lightning", "wizard", "rune", "elemental", "conjur"),
}


class TrainingActions:

    def instructor_here(self):
        return next((n for n in self.present if n.role == "guild_instructor"), None)

    def fee(self, amount: float) -> int:
        return round(amount * (1 if self.player.guild_rank else T["outsider_multiplier"]))

    def tuition(self, have: int) -> tuple[int, int]:
        """(f952) A tutoring lesson's price and minutes for a skill already at `have`: the one source the menu, the charge, the clock and
        the narrator's line all read."""
        t = T["tutoring"]
        fee = self.fee((t["base_fee"] + t["fee_per_session"] * (have // t["bonus"])) * (1 - self.mech("arcane_tutor") / 100))
        return fee, t["hours"] * 60 // (2 if self.owns("meditative_study") else 1)

    def pay_for_training(self, fee: int, what: str, about: str = "") -> bool:
        """The fee taken, or the refusal said (in `what`'s words). (f804) `about` is what the narrator is told it paid for, when `what` is
        too bare for that."""
        c = self.player.character
        if c.coins < fee:
            self.refuse(f"{what.capitalize()} costs {money.words(fee)}; you have {money.words(c.coins)}.")
            return False
        purse.move(c, -fee, "fee", say=f"The player has paid {money.words(fee)} for {about or what}; it is settled.")   # (f804) no passage names it
        return True

    def ability_slots(self) -> int:
        a = T["abilities"]
        return a["starting"] + self.player.character.level // a["levels_per_new"]

    def on_train(self, intent, text: str) -> None:
        from engine import spells
        words = f"{intent.item} {text}".lower()
        if self.rank_teacher() and (spells.RANK_WORDS.search(words) or not self.instructor_here()):
            self.offer_ranks(self.rank_teacher(), text)                # (f397) the next rank of a spell (scenes/spell_actions.py)
            return
        teacher = self.instructor_here()
        if not teacher:
            self.refuse("Training is with the guild's instructor, at the guild house during working hours.")
            return
        words = f"{intent.item} {text}".lower()
        skill = next((s for s in T["tutoring"]["skills"] if s in words), None)
        if skill:
            self.tutor(teacher, skill, text)
        elif any(w in words for w in ("drill", "spar", "practice", "fight", "combat training", "experience", "exercise")):
            self.drill(teacher, text)
        elif self.asks_what(words):
            self.show_training()
        elif any(w in words for w in ("learn", "teach", "ability", "spell", "technique", "move", "magic", "trait", "passive", "talent", "knack", "instinct")):
            self.offer_abilities(teacher, intent.item or text)
        else:
            self.show_training()

    @staticmethod
    def asks_what(words: str) -> bool:
        """'What can you teach me?' - a question about training, not a request for something particular."""
        vague = ("what can you teach", "what do you teach", "what training", "what can i learn", "what do you offer",
                 "what lessons", "how does training")
        return any(v in words for v in vague)

    def show_training(self) -> None:
        c = self.player.character
        d, t = T["drills"], T["tutoring"]
        console.note("The instructor teaches:")
        console.note(f"  drills: {money.words(self.fee(d['fee_per_level'] * c.level))}, {d['hours']} hours, once a day")
        fee, minutes = self.tuition(0)
        (cost, time), (trait_cost, trait_time) = self.lesson_terms(False), self.lesson_terms(True)
        lesson = f"  a new ability or passive trait: {money.words(cost)}, {clock.describe_duration(time)}" \
            if (cost, time) == (trait_cost, trait_time) else \
            f"  a new ability: {money.words(cost)}, {clock.describe_duration(time)}; a passive trait: {money.words(trait_cost)}, " \
            f"{clock.describe_duration(trait_time)}"
        console.note(f"  tutoring in {', '.join(t['skills'])}: from {money.words(fee)}, "
                     f"{clock.describe_duration(minutes)}, +{t['bonus']}% each time up to +{t['cap']}%")
        console.note(f"{lesson} (you hold {len(c.actives)} of {self.ability_slots()} abilities "
                     f"and {len(c.passives)} of {self.passive_slots()} traits)")

    def drill(self, teacher, text: str) -> None:
        c, d = self.player.character, T["drills"]
        day = clock.day(self.minutes)
        if c.level >= d["max_level"]:
            self.refuse("You've learned everything the instructor's drills can teach.")
            return
        if c.last_drill_day == day:
            self.refuse("You've drilled today already. Come back tomorrow.")
            return
        fee = self.fee(d["fee_per_level"] * c.level)
        if not self.pay_for_training(fee, "a drill session"):
            return
        self.advance(d["hours"] * 60)
        xp = round(leveling.xp_to_next(c.level) * d["xp_share"] * (1 + (self.has("drillmaster") or 0) / 100))
        levels = leveling.gain_xp(c, xp)
        c.last_drill_day = day
        self.store.save_player(self.player)
        console.note(f"Drilled for {d['hours']} hours with {teacher.label(self.acting)}. Paid {money.fmt(fee)}. +{xp} XP.")
        if levels:
            console.note(f"LEVEL UP! You are now level {c.level}, with {c.unspent_points} points to spend. Type #allocate.")
        self.narrate(f"The player spends {d['hours']} hours sparring and drilling under {teacher.label(self.acting)}'s eye - "
                     "sweat, bruises, and a few hard-won lessons.", text)

    def tutor(self, teacher, skill: str, text: str) -> None:
        c, t = self.player.character, T["tutoring"]
        have = c.trained.get(skill, 0)
        if have >= t["cap"]:
            self.refuse(f"There's nothing more the instructor can teach you about {skill}.")
            return
        fee, minutes = self.tuition(have)
        if not self.pay_for_training(fee, f"a lesson in {skill}"):
            return
        self.advance(minutes)
        c.trained[skill] = min(t["cap"], have + t["bonus"])
        self.store.save_player(self.player)
        console.note(f"Studied {skill} with {teacher.label(self.acting)}. Paid {money.fmt(fee)}. "
                     f"{skill.capitalize()} +{c.trained[skill]}% from training.")
        self.narrate(f"The player spends {clock.describe_duration(minutes)} learning {skill} from {teacher.label(self.acting)} - practice, "
                     "correction, and the knack of it starting to settle in.", text)

    def passive_slots(self) -> int:
        p = T["passives"]
        return p["starting"] + self.player.character.level // p["levels_per_new"]

    def lesson_terms(self, passive: bool) -> tuple[int, int]:
        """(f981) An ability's or a trait's lesson: its price and minutes, the one source the menu, the offer, the charge, the clock and
        the narrator's line all read (as f952's tuition)."""
        c = self.player.character
        a = T["passives" if passive else "abilities"]
        discount = 0 if passive else self.mech("spell_scholar")
        fee = self.fee((a["base_fee"] + a["fee_per_level"] * c.level) * (1 - discount / 100))
        return fee, a["hours"] * 60 // (2 if not passive and self.owns("spell_scholar") else 1)

    def offer_abilities(self, teacher, request: str) -> None:
        """The instructor offers a few lessons - abilities and passive traits - leaning toward the request, plus a wildcard."""
        c, a, p = self.player.character, T["abilities"], T["passives"]
        from engine import spells
        can_a, can_p = spells.distinct(c.actives) < self.ability_slots(), len(c.passives) < self.passive_slots()   # (f397) a line counts once
        if not (can_a or can_p):
            nxt = min((spells.distinct(c.actives) - a["starting"] + 1) * a["levels_per_new"], (len(c.passives) - p["starting"] + 1) * p["levels_per_new"])
            self.refuse(f"You can't take on another ability or trait yet. You'll have room for one more at level {nxt}.")
            return
        console.wait(f"{cap_first(teacher.label(self.acting))} considers what to teach you.")
        want = lesson_ask.read_request(c, request)
        slots = lessons.plan(c, want, rng=streams.get("lessons"), can_active=can_a, can_passive=can_p)   # (f439) not the machine's entropy
        try:
            options = lesson_ask.write(c, request, slots)
        except (LLMError, ValueError, KeyError):
            self.refuse("The instructor can't settle on what to teach you right now. Ask again in a moment.")
            return
        self.learn_options = options
        self.learn_request = request
        console.show_lessons(options, c.level)
        costs = {}
        for passive in {isinstance(o, Passive) for o in options}:
            fee, minutes = self.lesson_terms(passive)
            costs[passive] = f"{money.words(fee)} and {clock.describe_duration(minutes)}"
        said = f"An ability costs {costs[False]}, a trait {costs[True]}" if len(set(costs.values())) > 1 else \
            f"Learning one costs {next(iter(costs.values()))}"
        console.note(f"{said}. Say which you'll learn.")

    def on_learn_ability(self, intent, text: str) -> None:
        if getattr(self, "rank_options", None) and self.take_rank_lesson(intent, text):
            return                                                  # (f397) a rank the teacher offered
        options = getattr(self, "learn_options", None)
        teacher = self.instructor_here()
        if not options or not teacher:
            self.refuse("Ask the instructor to teach you something first.")
            return
        import re
        words = f"{intent.item} {text}".lower()
        m = re.search(r"\b([1-9])\b", words)
        pick = options[int(m.group(1)) - 1] if m and int(m.group(1)) <= len(options) else \
            next((o for o in options if o.name.lower() in words), None)
        if not pick:
            self.refuse("Which one? Say its number or name.")
            return
        c = self.player.character
        passive = isinstance(pick, Passive)
        from engine import spells
        if (len(c.passives) >= self.passive_slots()) if passive else (spells.distinct(c.actives) >= self.ability_slots()):
            self.refuse(f"You have no room for another {'trait' if passive else 'ability'} yet.")
            return
        fee, minutes = self.lesson_terms(passive)
        if not self.pay_for_training(fee, f"learning {pick.name}"):
            return
        if not passive and pick.resource.value == "mana":
            req = (self.learn_request or "").lower() + " " + pick.description.lower()
            pick.attribute = next((attr for attr, ws in DISCIPLINE_WORDS.items() if any(w in req for w in ws)),
                                  c.casting_attribute or "intelligence")
        self.advance(minutes)
        (c.passives if passive else c.actives).append(pick)
        self.learn_options = None
        from engine.domain_events import Trained
        self.notice(Trained(minute=self.minutes, place=self.player.location, witnesses=(teacher.id,), npc=teacher.id, name=teacher.label(self.acting), ability=pick.name), teacher)
        self.store.save_player(self.player)
        uses = f" (uses {pick.attribute})" if not passive and pick.attribute else ""
        console.note(f"Learned {pick.name}{uses}. Paid {money.fmt(fee)}.")
        what = "the trait" if passive else ""
        self.narrate(f"The player spends {clock.describe_duration(minutes)} learning {what} {pick.name} from {teacher.label(self.acting)}: "
                     f"{pick.description}".replace("  ", " "), text)
