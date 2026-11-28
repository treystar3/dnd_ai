"""Prisoners, interrogation and arcs in play.

The engine decides what is true: who yields, what each person knows, whether they will say it, which step comes next, how
the story ends. The model voices people and describes scenes. It can never add a step to an arc."""

import random
import re

from engine import arcs, checks, clock, field, leveling, money, pulse, purse, quests, worldstate
from engine import regard                                   # (f480)
from engine.arcs import A
from engine.arc_prompts import SYSTEM, user
from llm.contracts import ArcStory
from llm.gateway import LLMError, generate
from npc.life import _unique_id
from npc.models import NPC
from npc.traits import assign_traits, npc_rng
from ui import console
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written


def combat_who(f) -> str:
    from engine import combat
    return combat.who(f)

PR = A["prisoner"]


class ArcActions:
    # ---------- (f385) a foe that yielded waits on the player ----------

    YIELD_KILL = re.compile(r"\b(kill|finish|execute|slay|slaughter|end (it|them|him|her)|dispatch|behead|murder|stab|slit|crush|stomp|"
                            r"cut (its|their|his|her) throat|put (it|them|him|her) (down|out of)|no mercy|run (it|them|him|her) through|"
                            r"strike (it|them|him|her) down)\b", re.I)
    YIELD_SPARE = re.compile(r"\b(spare|mercy|release|go free|let (it|them|him|her) (go|live|leave|be)|send (it|them|him|her) (off|away)|"
                             r"leave (it|them|him|her)|wave (it|them|him|her) (off|away)|shoo)\b", re.I)
    YIELD_NOT = re.compile(r"\b(don'?t|do not|never|won'?t|will not|no need to)\b", re.I)
    BLOW = (r"attack|hit|swing|slash|smash|bash|cleave|hack|chop|shoot|fire at|loose at|club|bludgeon|pummel|kick|impale|skewer|"
            r"strike(?!\s+(?:a\s+deal|a\s+bargain|camp|up|out|a\s+light|a\s+match))|bring (?:my|the|his|her) \w+ down")

    def yield_blow(self, low: str):
        """(f657) A blow at a foe who yielded: a word of a blow, an attack verb of the action table, or a damaging ability of the acting
        character named. "Twin Hammer Strike on the centaur" let the centaur go."""
        from core.models import Effect
        from engine import actions, loadout
        verbs = {v for k in ("attack", "ability") for v in actions.BY_KIND[k].verbs + actions.BY_KIND[k].words if v not in ("cast", "heal")}
        names = [a.name.lower() for a in loadout.prepared(self.player_of(self.acting).character) if a.effect == Effect.DAMAGE]
        words = "|".join([self.BLOW] + [re.escape(v) for v in sorted(verbs)] + [re.escape(n) for n in names])
        return re.search(rf"\b(?:{words})", low)

    def hold_yielded(self, foes: list) -> None:
        """(f385) Foes who gave up the fight and are not taken as captives wait for the player to say: spare them, or finish them. A
        yielded sahuagin used to be let go with nobody asked, and a companion praised the mercy the player never chose."""
        if not foes:
            return
        one = len(foes) == 1
        names = ", ".join(combat_who(e) for e in foes)
        it = "it" if one else "them"
        self.ask_next("yield", f"{names[:1].upper() + names[1:]} {'has' if one else 'have'} given up the fight and {'waits' if one else 'wait'} "
                      f"for you to decide. Spare {it}, or finish {it}? Say what you do.",
                      foes=[e.model_dump(mode="json") for e in foes],      # (f758) the world's question, so a close or a crash keeps it
                      at=self.player_of(self.acting).location)

    def on_answer_yield(self, asked: dict, text: str) -> bool | None:
        """The line after a foe yielded: kill words finish them, mercy words let them go; anything else, a fight begun meanwhile or a
        walk away from where they yielded, and they slip away while the player turns to it (False: the line goes on to be read as usual)."""
        from engine import combat
        data = asked.get("data") or {}
        foes = [combat.Fighter.model_validate(d) for d in data.get("foes") or []]
        if not foes:
            return None
        one = len(foes) == 1
        names = ", ".join(combat_who(e) for e in foes)
        low = text.lower()
        kill, spare = self.YIELD_KILL.search(low) or self.yield_blow(low), self.YIELD_SPARE.search(low)
        if kill and self.YIELD_NOT.search(low[:kill.start()].rsplit(".", 1)[-1]):     # "don't kill it"
            kill, spare = None, spare or kill
        if self.combat or data.get("at") not in (None, self.player_of(self.acting).location):
            kill = spare = None                              # (f758) a fight begun meanwhile takes the line, and a walk away leaves them behind
        if kill and not (spare and spare.start() < kill.start()):
            self.finish_yielded(foes, names, one, text)
            return True
        from engine import quarry_evidence
        quarry_evidence.dispersed(self, foes)
        if spare:
            from engine.domain_events import Spared
            self.notice(Spared(minute=self.minutes, place=self.player.location))
            self.narrate(f"The player spares {names}, who had yielded, beaten. [THE GAME HAS DECIDED: {'it goes' if one else 'they go'} off "
                         f"alive and {'does' if one else 'do'} not come back.] Tell it as it happens.", text)
            return True
        console.note(f"While you turn to other things, {names} {'slips' if one else 'slip'} away.")
        return False

    def finish_yielded(self, foes: list, names: str, one: bool, text: str) -> None:
        """Killing what yielded: they are dead as any fallen foe is (a contract counts them, their remains can be skinned)."""
        from engine import loot
        for e in foes:
            e.hp = 0
        from engine import quarry_evidence
        quarry_evidence.after_fight(self, self.acting, foes)
        self.record_kills(foes)
        state = self.store.load_place(self.player.location)
        skinnable = 0
        for e in foes:
            if loot.has_remains(e):
                state.carcasses.append({"creature": e.creature, "level": e.level, "minute": self.minutes})
                skinnable += 1
        state.bodies = self.keep_bodies(state.bodies + [{"creature": e.creature, "name": e.name, "level": e.level, "category": e.category,
                                                          "rank": e.rank, "minute": self.minutes, "asked": False,
                                                          **({"quarry_ref": e.quarry_ref} if e.quarry_ref else {})} for e in foes])
        self.store.save_place(state)
        self.narrate(f"The player kills {names}, who had yielded and lay beaten. [THE GAME HAS DECIDED: {'it is' if one else 'they are'} "
                     "dead.] Tell it plainly, as it happens.", text)
        if skinnable:
            console.note(f"The fallen can be {loot.remains_words([e for e in foes if loot.has_remains(e)])}. Say so if you want to.")   # (f672)

    # ---------- the story's state ----------

    def arc_data(self) -> dict:
        return self.store.load_arcs()

    def my_arc(self, data: dict | None = None):
        data = data or self.arc_data()
        return data, arcs.active(data)

    def story_node(self, arc: dict, nid: str) -> dict:
        return next((n for n in (arc["story"] or {}).get("nodes", []) if n["id"] == nid), {})

    def pname(self, nid: str) -> str:
        return self.world.places[nid].name if nid in self.world.places else nid

    # ---------- starting: the engine decides what this contract really is ----------

    def start_arc(self, q: dict) -> None:
        data = self.arc_data()
        c = self.player.character
        hall = q.get("hall") or self.guild_place_id()
        tier = quests.hall_tier(self.world, hall)["tier"]
        size, why = arcs.roll_scale(self.world, data, q["id"], self.store.meta.seed, c.level, self.rank, hall, self.minutes, tier)
        arc = arcs.build(self.world, self.store, q, hall, c.level, size, why, self.minutes, self.store.meta.seed)
        console.debug(f"arc: {len(arc['nodes'])} steps, {size} - {why}")
        arc["story"] = self.dress_arc(arc, q)
        data["arcs"].append(arc)
        self.store.save_arcs(data)
        s = arc["story"]
        q["arc"] = arc["id"]
        q["title"] = s["hook_title"]
        q["multiplier"] = A["contract_mult"][size]
        q["rank_credit"] = A["rank_credit"][size]
        first = arcs.node(arc, "n1")
        tpl = arcs.TEMPLATES[arc["template"]]
        self.log_arc(arc, tpl["words"]["start"].format(name=self.mid_sentence(s["victim_name"]), looks=s["victim_looks"].rstrip("."),
                                                       place=self.pname(first["place"])))
        self.store.save_arcs(data)
        console.note(f"Lead: {arc['log'][-1]}")

    COMMON_OPENERS = {"a", "an", "the", "some", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "pieces",
                      "fragments", "several", "half", "one", "every", "all"}

    def mid_sentence(self, name: str) -> str:
        """(f406) A thing's name inside a sentence: 'Word of four pieces of a map...', not 'Word of Four pieces...'; a proper name
        (the Sunstone, Old Brannoch) keeps its capital."""
        first = (name or "").split(" ", 1)[0]
        return name[:1].lower() + name[1:] if first.lower() in self.COMMON_OPENERS and " " in (name or "") else name

    def dress_arc(self, arc: dict, q: dict) -> dict:
        """The one model call: names, clues and colour for a skeleton the engine already fixed."""
        nodes = []
        ns = arc["nodes"]
        for i, n in enumerate(ns):
            nodes.append({"id": n["id"], "kind": n["kind"], "role": n.get("role", ""), "people": n["people"],
                          "place_name": self.pname(n["place"]),
                          "next": self.pname(ns[i + 1]["place"]) if i + 1 < len(ns) else ""})
        taken = self.store.npc_names()
        tpl = arcs.TEMPLATES[arc["template"]]
        try:
            story = generate("arc_story", SYSTEM, user(tpl["truth"], arc["size"], arc["victim_phrase"], nodes, taken, tpl),
                             ArcStory, temperature=0.9, max_tokens=1800,
                             validation_context={"nodes": [n["id"] for n in ns], "taken": taken,
                                                 "named": [n["id"] for n in ns if n["kind"] != "site"]})
            out = story.model_dump()
        except LLMError as e:
            console.debug(f"arc story: model failed ({e}); using plain wording")
            out = self.plain_story(arc, nodes, taken)
            from engine import budget
            if isinstance(e, budget.Deferred):
                out["plain"] = True                             # (f469) plain for now: a later turn's tail dresses it (redress_arc)
                self.defer("arc", {"arc": arc["id"]})
        out["nodes"] = [{**n} for n in out["nodes"]]
        return out

    def redress_arc(self, arc_id: str) -> None:
        """(f469) An arc dressed in plain wording because its one call was deferred: dressed now, when the budget allows, and its contract
        retitled; deferred or dropped again, the plain wording stands."""
        data = self.arc_data()
        arc = next((a for a in data.get("arcs", []) if a.get("id") == arc_id), None)
        if arc is None or not (arc.get("story") or {}).get("plain"):
            return
        q = next((x for x in self.player.quests if x.get("arc") == arc_id), None)
        if q is None:
            return
        story = self.dress_arc(arc, q)
        if story.get("plain"):
            return
        arc["story"] = story
        self.store.save_arcs(data)
        q["title"] = story.get("hook_title") or q.get("title", "")
        self.store.save_player(self.player)

    def plain_story(self, arc: dict, nodes: list[dict], taken: list[str]) -> dict:
        from npc import names
        rng = random.Random(arc["id"])
        taken = list(taken)
        tpl = arcs.TEMPLATES[arc["template"]]
        victim = arc["victim_phrase"]
        out = []
        for i, n in enumerate(nodes):
            clue = f"The trail leads on to {n['next']}." if n["next"] else "This is where it ends, and it was all for coin."
            name = ""
            if n["kind"] != "site":
                name = names.pick(n["people"], taken, rng)[0]          # (f737) built for the step's people, apart from the save: never runs dry
                taken.append(name)
            out.append({"id": n["id"], "title": f"Step {i + 1}", "clue": clue, "npc_name": name,
                        "npc_looks": "" if n["kind"] == "site" else "A weathered figure.",
                        "npc_manner": "" if n["kind"] == "site" else "Guarded and short."})
        person = tpl["subject_kind"] == "person"
        return {"hook_title": f"Find {victim}" if person else victim[:1].upper() + victim[1:],
                "title": "A Hidden Trade", "victim_name": "the missing one" if person else victim,
                "victim_looks": "a person who should be home" if person else "the heart of the matter",
                "premise": tpl["truth"].strip().split(". ")[0].rstrip(".") + ".", "nodes": out}

    def log_arc(self, arc: dict, text: str) -> None:
        arc["log"].append(text)

    # ---------- arriving: contacts are there, camps fight ----------

    def arc_enter(self, place_id: str) -> None:
        data, arc = self.my_arc()
        if not arc:
            return
        n = arcs.current(arc)
        if not n or n["place"] != place_id or n["kind"] != "contact":
            return
        if not n.get("npc") or not self.store.npc_exists(n["npc"]):
            self.spawn_cast(arc, n)
            self.store.save_arcs(data)
        elif n["status"] == "known":
            pass
        if n["status"] == "known":
            n["status"] = "active"
            self.store.save_arcs(data)
        self.refresh_present()
        if not n["clue_given"]:                              # (f679) who here should know more, by their trade: never their secret (f486)
            console.note(self.contact_words(n))

    def contact_words(self, n: dict) -> str:
        """(f679) Whom to ask at a contact's place, by their trade. (f680) And by name once they are there: another of that trade may
        be about."""
        from engine import told
        role = f"the {n['role'].replace('_', ' ')}"
        who = f"{self.store.load_npc(n['npc']).name}, {role}" if n.get("npc") and self.store.npc_exists(n["npc"]) else role
        return told.say("arc_contact", self.store.meta.turn, who=who, place=self.pname(n["place"]))

    def open_contact(self) -> str:
        """(f679) The contact whose step is open where the acting character stands: there at any hour until they have told what
        they know. "" when there is none."""
        data, arc = self.my_arc()
        n = arcs.current(arc) if arc else None
        if not n or n["kind"] != "contact" or n["clue_given"] or n["place"] != self.player_of(self.acting).location:
            return ""
        return n.get("npc") or ""

    def spawn_cast(self, arc: dict, n: dict) -> NPC:
        sn = self.story_node(arc, n["id"])
        name = sn.get("npc_name") or "a stranger"
        npc = NPC(id=_unique_id(self.store, name), name=name, people=n["people"], role=n["role"], location=n["place"],
                  epithet=f"the {n['role'].replace('_', ' ')}", description=sn.get("npc_looks", ""),
                  activity="going about their work, a little too watchfully", protected=True,
                  personality=sn.get("npc_manner", ""), knowledge_groups=list(self.world.roles[n["role"]].knowledge_groups) + ["outlaws"])
        assign_traits(npc, self.catalog, npc_rng(self.store.meta.seed, npc.id))
        self.store.save_npc(npc)
        ps = self.store.load_place(n["place"])
        ps.residents.append(npc.id)
        self.store.save_place(ps)
        n["npc"] = npc.id
        if n["place"] == self.player.location:
            self.residents = self.residents + [npc]
        return npc

    def arc_arrival(self) -> bool:
        """Called after arriving somewhere. A hideout fights, a site is searched, a finale is faced."""
        if self.combat:
            return False
        data, arc = self.my_arc()
        n = arcs.current(arc) if arc else None
        if not n or n["kind"] not in ("lair", "boss", "site") or n["place"] != self.player.location:
            return False
        if n.get("spared_leader"):
            return False
        tpl = arcs.TEMPLATES[arc["template"]]
        n["status"] = "active"
        self.store.save_arcs(data)
        if n["kind"] == "site":
            if arcs.site_body(self.store.meta.seed, arc, n):
                if self.question_site_body(data, arc, n, tpl):
                    return False
                if not n.get("body_seen"):
                    n["body_seen"] = True
                    self.store.save_arcs(data)
                    console.note("A body lies here. It could tell you something, if you had a way to make the dead speak.")
            self.work_site(data, arc, n, tpl)
            return False
        if (n.get("camp") or {}).get("returning"):
            return self.camp_battle(data, arc, n, tpl)
        if n["kind"] == "boss" and tpl["finale"] == "confront":
            if self.confront(data, arc, n, tpl):
                return False
            n["camp"] = n.get("camp") or self.camp_build(arc, n, tpl)       # the confrontation failed: it comes to blades
            return self.camp_battle(data, arc, n, tpl)
        return self.camp_enter(data, arc, n, tpl)

    def best_of(self, names: list[str], extra=()) -> tuple[str, float]:
        c = self.player.character
        scored = [(k, checks.chance(c, k, self.conditions(), extra=list(extra))[0]) for k in names]
        return max(scored, key=lambda x: x[1])

    def question_site_body(self, data: dict, arc: dict, n: dict, tpl: dict) -> bool:
        """A body at a site, and a character who can Speak with a Corpse: the dead give up the clue, no search needed."""
        ab = self.pay_field_ability("speak_corpse")
        if not ab:
            return False
        sn = self.story_node(arc, n["id"])
        place = self.pname(n["place"])
        self.field_cooldown_start(ab)
        self.advance(field.F["speak_corpse"]["minutes"])
        n["clue_given"] = True
        self.narrate(f"The player finds a body at {place} ({tpl['site_desc']}) and uses {ab.name} to question it. Describe the dead giving "
                     f"up what they knew, adding nothing beyond this: {sn.get('clue', '')}", "")
        console.note(f"{ab.name}: the dead tell you what the place was hiding.")
        self.advance_arc(data, arc, n, False, self.secret_text({"kind": "arc", "node": n["id"], "arc": arc["id"], "victim": ""}))
        return True

    def work_site(self, data: dict, arc: dict, n: dict, tpl: dict) -> None:
        """Search a place with the best fitting skill. Failures cost hours; three and the thread turns up another way, at a cost of days."""
        c = self.player.character
        sn = self.story_node(arc, n["id"])
        rng = random.Random(f"{self.store.meta.seed}:site:{arc['id']}:{n['id']}")
        skill, odds = self.best_of(n.get("check") or tpl["site_checks"])
        place = self.pname(n["place"])
        while True:
            degree, _ = checks.roll(odds, rng, c=c)
            n["attempts"] += 1
            console.debug(f"arc site {n['id']}: {skill} {odds:.0f}% -> {degree} (try {n['attempts']})")
            if degree in ("success", "strong success"):
                n["clue_given"] = True
                self.narrate(f"The player searches at {place} ({tpl['site_desc']}), relying on {skill}, and finds something. "
                             f"Describe the search and what turns up: {sn.get('clue', '')}", "")
                console.note(f"{skill.capitalize()}: {degree}. You find what the place was hiding.")
                self.advance_arc(data, arc, n, False, self.secret_text({"kind": "arc", "node": n["id"], "arc": arc["id"], "victim": ""}))
                return
            self.advance(A["site"]["hours_per_try"] * 60)
            if n["attempts"] >= A["max_attempts"]:
                console.note(f"You search {place} for hours and find nothing. In the end you pick up the trail another way, but it takes longer.")
                n["clue_given"] = True
                self.advance_arc(data, arc, n, True, self.secret_text({"kind": "arc", "node": n["id"], "arc": arc["id"], "victim": ""}))
                return
            console.note(f"{skill.capitalize()}: {degree}. Nothing yet. You keep looking.")

    def confront(self, data: dict, arc: dict, n: dict, tpl: dict) -> bool:
        """The finale as a reckoning: evidence and a skill. True if it is settled without a fight."""
        C = A["confront"]
        proper = sum(1 for x in arc["nodes"] if x["status"] == "done" and not x["partial"])
        evidence = min(C["evidence_cap"], proper * C["evidence_per_step"])
        skill, odds = self.best_of(tpl["confront_checks"], [("evidence", evidence)])
        rng = random.Random(f"{self.store.meta.seed}:confront:{arc['id']}")
        degree, _ = checks.roll(odds, rng, c=self.player.character)
        sn = self.story_node(arc, n["id"])
        who = sn.get("npc_name") or "the one behind it"
        console.debug(f"arc confront: {skill} {odds:.0f}% (evidence +{evidence}) -> {degree}")
        if degree not in ("success", "strong success"):
            console.note(f"You lay out what you know, but {who} won't give in. It comes to a fight. ({skill.capitalize()}: {degree})")
            self.narrate(f"The player confronts {who} ({sn.get('npc_looks', '')}) with what they have learned, but it is not enough. "
                         "Describe the confrontation failing and the moment steel is drawn.", "")
            return False
        console.note(f"{skill.capitalize()}: {degree}. Faced with your proof, {who} gives way.")
        self.finish_arc(data, arc, None, yielded=True)
        return True

    # ---------- after a fight with outlaws ----------

    def search_spared_camp(self, seek: str) -> bool:
        state = self.player_of(self.acting)
        if seek and not re.search(r"\b(camp|hideout|clues?|evidence|lair)\b", seek, re.I):
            return False
        if not any(q.get("arc") for q in state.quests):
            return False
        data, arc = self.my_arc()
        node = arcs.current(arc) if arc else None
        if not node or not node.get("spared_leader") or node["clue_given"] or node["place"] != state.location:
            return False
        node["clue_given"] = True
        clue = self.secret_text({"kind": "arc", "node": node["id"], "arc": arc["id"], "victim": ""})
        self.advance_arc(data, arc, node, False, clue)
        return True

    def camp_fight_over(self, outcome: str, info: dict, dead: list, yielded: list = (), fighters: list = ()) -> None:
        """(f392) A prisoner is only ever someone who lived and yielded: a night's run had an outlaw narrated among the dead and then
        throwing down his weapon. A won fight's chance of a survivor who yields is rolled before anyone is told who fell
        (combat_scene.survivor_yields); an arc's camp leader is taken only if he yielded, and found on the body if he fell. (f765)
        `info` is the fight's purpose: the arc, its step, the leader and whether they are people."""
        if info:
            data, arc = self.my_arc()
            if arc and arc["id"] == info["arc"]:
                n = arcs.node(arc, info["node"])
                camp = n.get("camp") or {}
                recorded = camp.get("returning", {})
                if outcome != "victory":
                    if camp and (info.get("unconscious") or recorded):
                        self.remember_camp_fighters(camp, fighters)
                        self.store.save_arcs(data)
                    return
                spared = info.get("unconscious", {}).get(info["leader"])
                if not spared and not any(f.side == "enemy" and f.name == info["leader"] for f in fighters):
                    spared = recorded.get("e0", {}).get("ref")
                self.release_camp_fighters(n)
                lived = next((e for e in yielded if e.name == info["leader"] and e.alive and e.surrendered), None)
                sn = self.story_node(arc, n["id"])
                if n["kind"] == "boss":
                    self.finish_arc(data, arc, lived if info.get("people", True) else None)
                    return
                if spared and info.get("people", True):
                    n["spared_leader"] = spared
                    n.pop("camp", None)
                    self.standing_report("camp_cleared", None, self.pname(n["place"]))
                    self.store.save_arcs(data)
                    from engine import mercy
                    if "fallen:" + spared in mercy.custody_choices(self, self.acting):
                        console.note("You can bind the leader or search the camp for a clue.")
                    else:
                        console.note("You can search the camp for a clue.")
                    return
                if info.get("people", True) and lived is not None:
                    self.standing_report("camp_cleared", None, self.pname(n["place"]))
                    self.make_prisoner(sn.get("npc_name") or info["leader"], sn.get("npc_looks", ""), arc=arc["id"], node=n["id"], named=True,
                                       fighter=lived)
                    n["status"] = "active"
                    self.store.save_arcs(data)
                elif info.get("people", True):
                    self.standing_report("camp_cleared", None, self.pname(n["place"]))
                    console.note(f"{sn.get('npc_name') or info['leader']} won't be answering any questions. On the body and among what's left "
                                 "of the camp, you find what you came for.")
                    n["clue_given"] = True
                    self.advance_arc(data, arc, n, False, self.secret_text({"kind": "arc", "node": n["id"], "arc": arc["id"], "victim": ""}))
                else:
                    console.note("Among what is left, you find what you came for.")
                    n["clue_given"] = True
                    self.advance_arc(data, arc, n, False, self.secret_text({"kind": "arc", "node": n["id"], "arc": arc["id"], "victim": ""}))
            return

    def make_prisoner(self, name: str, looks: str, arc: str = "", node: str = "", tip: bool = False, named: bool = False,
                      kind: str = "outlaw", fighter=None, *, held: bool = False, npc=None) -> NPC:
        """(f392) A captive: a person who yielded, with a gender and a people of their own (a fight's captive brings both in its record,
        f746; otherwise the people their kind names, an orc war chief an orc, else the place's, and a gender rolled here), in the
        registry, escorted: they walk bound at the player's side until handed over, released, put to death, or they slip their bonds
        (data/rules/lifecycles.yaml captive)."""
        from engine import entities, look, quarry, quarry_evidence
        state = self.player_of(self.acting)
        folk = getattr(fighter, "people", "") or look.people_named(f"{getattr(fighter, 'creature', '')} {kind}",
                                                                   self.world.peoples_at(state.location))
        rng = random.Random(f"{self.store.meta.seed}:captive:{name}:{self.minutes}")
        gender = getattr(fighter, "gender", "") or rng.choice(["male", "female"])     # (f746) the one their name was built for
        epithet = "the captured leader" if named else "the captured " + re.sub(r" ?\d+$", "", kind)
        from engine import regard                           # (f480) the captive's view of the one who took them
        if npc is None:
            npc = NPC(id=_unique_id(self.store, f"prisoner {name}"), name=name, gender=gender, people=folk, role="prisoner",
                      location=state.location, epithet=epithet,
                      description=looks or ("Bound and bloodied." if held else "Bound, bloodied and watching you."), protected=True)
            regard.own(npc, self.acting).name_known = named
            regard.set_trust(npc, self.acting, max(0, min(100, PR["trust_start"] + state.outlaw_rep // 5)), cause="taken captive",
                             minute=self.minutes)
            assign_traits(npc, self.catalog, npc_rng(self.store.meta.seed, npc.id))
        elif npc.location != state.location:
            pulse.move_npc(self.store, npc, state.location)
        quarry_evidence.became_prisoner(self.store, fighter, npc.id, held=held)
        ps = self.store.load_place(state.location)
        if npc.id not in ps.residents:
            ps.residents.append(npc.id)
        self.store.save_place(ps)
        record = {"deal": False, "arc": arc, "node": node, "tip": tip, "asked": 0, "day": clock.day(self.minutes), "escort": not held}
        state.prisoners[npc.id] = record
        if held:
            record["held_at"] = [state.location, quarry.position_detail(state)]
        if fighter is not None:
            record.update(level=fighter.level, creature=fighter.creature)
        pronoun = entities.GENDER.get(npc.gender, "they")
        entities.begin(self.store, "captive", f"captive:{npc.id}", npc.name, self.minutes, initial="held" if held else "",
                       pronoun=pronoun, people=npc.people, place=state.location, owner=self.acting,
                       links={"npc": npc.id, "fighter": getattr(fighter, "id", ""), "creature": getattr(fighter, "creature", "")},
                       data={"note": "held here, bound" if held else "the player's captive, walking bound at their side"})
        npc.activity = "bound where you left them" if held else "walking bound at your side"
        self.store.save_npc(npc)
        self.store.save_player(state, self.acting)
        self.residents = [n for n in self.residents if n.id != npc.id] + [npc]
        self.refresh_present()
        if held:
            console.note(f"You bind {npc.label(self.acting)}. They are still unconscious.")
            return npc
        w = entities.WORDS[pronoun]
        console.note(f"{cap_first(npc.label(self.acting))} is your captive now, bound at your side. Question {w['them']}, let {w['them']} go, "
                     f"hand {w['them']} to the watch, or put an end to it.")   # (f681) the yielding itself was told in the round (f663)
        return npc

    def captives_lost(self, how: str) -> int:
        """(f392) Every captive the player held gets away (the player died). Returns how many."""
        n = 0
        for nid in list(self.escorted()):
            if self.store.npc_exists(nid):
                self.drop_prisoner(self.store.load_npc(nid), how, partial_node=True, state="escaped")
                n += 1
        return n

    def escorted(self) -> list[str]:
        """(f392) The captives walking bound at the player's side: wherever the player is, they are. (f493) In the order they were taken
        (the registry's), never a set's: walked to the next place in the hash seed's order, they reached its residents in an order a
        replay of the night could not repeat."""
        from engine import entities
        return list(dict.fromkeys(e.links.get("npc", "") for e in self.store.find_entities(
            kind="captive", state=tuple(entities.L["captive"]["present_with_player"]), owner=self.acting)))

    def prisoner_here(self, intent=None) -> NPC | None:
        mine = [n for n in self.present if n.id in self.player.prisoners]
        if not mine:
            return None
        if intent is not None:
            hit = next((n for n in mine if n.id == getattr(intent, "target", "")), None)
            if hit:
                return hit
        return mine[0]

    # ---------- the secret a person holds, and whether they give it up ----------

    def secret_for(self, npc) -> dict | None:
        """What this person knows that the player wants, if anything: {"clue", "arc", "node", "kind"}."""
        data, arc = self.my_arc()
        if arc:
            n = arcs.current(arc)
            if n and not n["clue_given"]:
                pr = self.player.prisoners.get(npc.id)
                if (n["kind"] == "contact" and n.get("npc") == npc.id) or (pr and pr.get("node") == n["id"]):
                    return {"kind": "arc", "arc": arc["id"], "node": n["id"], "victim": arc["story"]["victim_name"]}
        pr = self.player.prisoners.get(npc.id)
        if pr and pr["tip"] and not pr.get("tip_given"):
            return {"kind": "tip"}
        return None

    def secret_lines(self, npc, speech: str) -> tuple[list[str], dict | None]:
        secret = self.secret_for(npc)
        pr = self.player.prisoners.get(npc.id)
        lines = []
        if pr:
            lines.append("You are the stranger's prisoner: you lost a fight and they took you alive. " +
                         ("They promised to spare you if you talk. " if pr["deal"] else "") +
                         "Behave as your nature would - defiant, bargaining, frightened or sly.")
            if any(w in speech.lower() for w in PR["deal_words"]):
                pr["deal"] = True
                lines.append("They have just promised to spare you.")
        if not secret:
            return lines, None
        ls = getattr(self, "last_social", None)
        degree = ls[1] if ls and ls[2] == npc.id and ls[0] in PR["gate_checks"] else None
        pressed = bool(ls and ls[2] == npc.id)
        gate = PR["gate_trust"]
        rep_open = False
        if secret["kind"] == "arc":
            data, arc = self.my_arc()
            if arc and arcs.TEMPLATES[arc["template"]]["rep_matters"] and not pr:
                M = A["rep_matters"]
                rep_open = self.player.outlaw_rep >= M["open_at"]
                if self.player.outlaw_rep <= M["shut_at"]:
                    gate += M["shut_extra_trust"]
        open_ = (pr and pr["deal"]) or degree in ("success", "strong success") or regard.of(npc, self.acting).trust >= gate or rep_open
        what = f"what this is about and who is behind it" if secret["kind"] == "arc" else "something worth knowing about the roads"
        if open_:
            clue = self.secret_text(secret)
            lines.append(f"[THE GAME HAS DECIDED: they have won you over. You tell them what you know now, in your own manner "
                         f"and words: {clue} Say all of it; add no other facts.]")
        elif degree == "partial":
            lines.append(f"[THE GAME HAS DECIDED: you are shaken. You almost say too much - let slip that you DO know {what}, "
                         "and nothing more. Do not say it.]")
        # (f486, the owner's decision: someone may hold a secret without knowing it until its gate opens) while it is shut, nothing of
        # it reaches their brief: a line telling them to keep it was a line telling them there was something to keep
        return lines, {"open": bool(open_), "pressed": pressed, "secret": secret}

    def secret_text(self, secret: dict) -> str:
        if secret["kind"] == "tip":
            return "a way through the hills the locals do not know, or a place outlaws gather - one short, true sentence."
        data, arc = self.my_arc()
        n = arcs.node(arc, secret["node"])
        sn = self.story_node(arc, n["id"])
        nxt = arcs.node(arc, n["reveals"]) if n["reveals"] else None
        return sn.get("clue", "") + (f" (The next place is {self.pname(nxt['place'])}.)" if nxt else "")

    def secret_after(self, npc, pending: dict | None) -> None:
        self.last_social = None
        if not pending:
            return
        secret = pending["secret"]
        if pending["open"]:
            self.give_secret(npc, secret)
        elif pending["pressed"] and secret["kind"] == "arc":
            data, arc = self.my_arc()
            n = arcs.node(arc, secret["node"])
            n["attempts"] += 1
            if n["attempts"] >= A["max_attempts"]:
                self.trail_goes_cold(data, arc, n, npc)
            else:
                self.store.save_arcs(data)

    def give_secret(self, npc, secret: dict) -> None:
        if secret["kind"] == "tip":
            from engine import discovery
            data = self.store.load_discoveries()
            near = pulse.town_of(self.world, self.player.location)
            spot = next((p for p in self.world.neighbors(near) if p in self.world.places and self.world.places[p].danger), None) or self.player.location
            if discovery.add_lead(data, spot, "A way off the road the outlaws use, known to a captive.", self.minutes, random.Random(npc.id)):
                self.store.save_discoveries(data)
                console.note("You learn of a hidden way near here. (A lead: try exploring.)")
            self.player.prisoners[npc.id]["tip_given"] = True
            self.store.save_player(self.player)
            return
        data, arc = self.my_arc()
        n = arcs.node(arc, secret["node"])
        n["clue_given"] = True
        text = self.secret_text(secret)
        self.advance_arc(data, arc, n, False, text)
        self.store.save_player(self.player)

    def trail_goes_cold(self, data: dict, arc: dict, n: dict, npc) -> None:
        """They will not talk. The trail turns up another way - slower."""
        console.note(f"{cap_first(npc.label(self.acting))} won't say any more. You find the trail another way, but it costs you time.")
        n["clue_given"] = True
        text = self.secret_text({"kind": "arc", "node": n["id"], "arc": arc["id"], "victim": ""})
        self.advance_arc(data, arc, n, True, text)

    # ---------- moving the story along ----------

    def advance_arc(self, data: dict, arc: dict, n: dict, partial: bool, clue: str) -> None:
        self.release_camp_fighters(n)
        was_revealed = arc["revealed"]
        nxt = arcs.complete_node(arc, n["id"], partial)
        if partial:
            self.advance_quiet(A["partial_cost_days"] * 1440)      # a half-answer costs days of legwork, not a deadline
        coins, xp = arcs.node_pay(self.rank or "F")
        c = self.player.character
        if coins:                                                  # (f803) one purse: told, nothing else tells it
            purse.move(c, coins, "reward", say=f"The player has earned {money.words(coins)} on the contract for this step of the trail; "
                                                "it is settled.")
        levels = leveling.gain_xp(c, xp)
        line = clue + (f" Lead: {self.pname(nxt['place'])}." if nxt else "")
        self.log_arc(arc, line)
        console.note(f"You learn: {clue}")
        if nxt:
            console.note(f"Lead: {self.pname(nxt['place'])}.  (+{money.fmt(coins)}, +{xp} XP)")
        if levels:
            console.note(f"LEVEL UP! You are now level {c.level}, with {c.unspent_points} points to spend. Type #allocate.")
        if arc["revealed"] and not was_revealed:
            self.reveal_arc(arc)
        self.store.save_arcs(data)

    def reveal_arc(self, arc: dict) -> None:
        s = arc["story"]
        for q in self.player.quests:
            if q.get("arc") == arc["id"]:
                q["title"] = f"{s['title']}"
        total = len(arc["nodes"])
        console.note(f"This is bigger than it looked. Now you know what it is: {s['title']}. {total} steps to the end.")
        state = self.store.load_world_state() or pulse.empty_state(self.minutes)
        towns = sorted({n["place"] for n in arc["nodes"] if n["kind"] == "contact"})
        self.arc_effects(arc, state, towns, failure=False)
        if towns:
            pulse.add_news(state, f"Word along the roads of trouble that has a name now: {s['title']}.", towns[0], self.minutes, ["everyone"], certainty="they say")
        self.store.save_world_state(state)
        self.weight_hint = "rich"

    def arc_effects(self, arc: dict, state: dict, towns: list[str], failure: bool) -> None:
        """What the story does to the world: danger on the roads of its towns, or dearer goods in them, or nothing."""
        e = arcs.TEMPLATES[arc["template"]]["effect"]
        kind = e["kind"]
        if kind == "none" and not failure:
            return
        until = self.minutes + A["failure_days"] * 1440 if failure else self.minutes + A["effect_days"][arc["size"]] * 1440
        cause = f"{arc['story']['title']} ({arc['id']})" + (" grown bold" if failure else "") + " " + " ".join(arcs.TEMPLATES[arc["template"]].get("tags", []))
        if kind in ("danger", "none"):
            value = A["failure_danger"] if failure else round(e["value"] * A["effect_scale"].get(arc["size"], 0))
            if kind == "none" or not value:
                return
            for r in self.world.roads.values():
                if r.from_ in towns or r.to in towns:
                    worldstate.add_effect(state, {"kind": "danger", "place": self.road_key(r), "value": value, "until": until,
                                             "cause": cause, "arc": arc["id"]})
        elif kind == "prices":
            value = A["effects"]["failure_prices"] if failure else round(e["value"] * A["effect_scale"].get(arc["size"], 0))
            if not value:
                return
            for t in towns:
                worldstate.add_effect(state, {"kind": "prices", "place": t, "value": value, "until": until, "cause": cause, "arc": arc["id"]})

    def road_key(self, r) -> str:
        from engine import roads
        return roads.edge_key(self.world, r.from_, r.to)

    def finish_arc(self, data: dict, arc: dict, leader, yielded: bool = False) -> None:
        """The one behind it falls or gives way. The story is over."""
        s = arc["story"]
        tpl = arcs.TEMPLATES[arc["template"]]
        W = tpl["words"]
        last = arcs.node(arc, arc["nodes"][-1]["id"])
        last["status"] = "done"
        for n in arc["nodes"]:
            self.release_camp_fighters(n)
            if n["status"] != "done":
                n["status"] = "done"
        coins, xp = arcs.reward(arc, next((q["letter"] for q in self.player.quests if q.get("arc") == arc["id"]), "F"))
        c = self.player.character
        if coins:                                                  # (f803) one purse: told, the ending's passage names no coin
            purse.move(c, coins, "reward", say=f"The player has earned {money.words(coins)} for ending "
                                                f"'{s['title'] if arc['revealed'] else s['hook_title']}'; it is settled.")
        levels = leveling.gain_xp(c, xp)
        for q in self.player.quests:
            if q.get("arc") == arc["id"]:
                q["progress"] = 1
        arcs.finish(data, arc, "done", self.minutes)
        self.log_arc(arc, W["end"].format(name=s["victim_name"], premise=s["premise"]))
        state = self.store.load_world_state() or pulse.empty_state(self.minutes)
        for e in state["effects"]:
            if e.get("arc") == arc["id"]:
                e["until"] = self.minutes
        title = s["title"] if arc["revealed"] else s["hook_title"]
        pulse.add_news(state, W["news"].format(title=title, name=s["victim_name"]), self.player.location, self.minutes, ["everyone"])
        self.store.save_world_state(state)
        self.store.save_arcs(data)
        town = pulse.town_of(self.world, arc["hall"])
        self.reputation_add(town, 5 if arc["size"] != "simple" else 2)
        self.standing_report("arc_won", None, title)
        self.weight_hint = "major"
        console.note(f"{W['over'].format(name=s['victim_name'][:1].upper() + s['victim_name'][1:])} {title} is over. "
                     f"+{money.fmt(coins)}, +{xp} XP. Hand in the contract at the guild.")
        if levels:
            console.note(f"LEVEL UP! You are now level {c.level}, with {c.unspent_points} points to spend. Type #allocate.")
        gift = arcs.gift_companion(c, arc, self.world)
        if gift:
            c.companions.append(gift)
            console.note(f"{gift.description[:-1]}. It's yours now, and it will fight at your side, though it isn't a bonded companion.")
            console.note(f"  {gift.name}: {arcs.perk_text(gift)}")
            self.narrate(f"As the story ends, an animal attaches itself to the player for good: {gift.description} "
                         "Describe the moment it chooses them.", "")
        sn = self.story_node(arc, last["id"])
        who = leader.name if leader else sn.get("npc_name") or "the leader"
        surrendered = leader is not None and leader.alive and leader.surrendered and leader.category in A["people_categories"]
        people = surrendered or (yielded and tpl["leaders"] and
                                         self.world.bestiary[arcs.pick_creature(self.world, tpl["leaders"], c.level)].category in A["people_categories"])
        if people:
            self.make_prisoner(who, sn.get("npc_looks", ""), arc=arc["id"], node="", named=True, fighter=leader)
        key = "yield_win" if yielded or surrendered else "win"
        self.narrate(W[key].format(leader=who, name=s["victim_name"], looks=s["victim_looks"], premise=s["premise"]), "")
        self.party_disband(arc["id"], "the job is done")

    def fail_arc(self, arc: dict, why: str) -> None:
        data = self.arc_data()
        a = next((x for x in data["arcs"] if x["id"] == arc["id"]), None)
        if not a or a["state"] != "active":
            return
        for n in a["nodes"]:
            self.release_camp_fighters(n)
        arcs.finish(data, a, "failed", self.minutes)
        state = self.store.load_world_state() or pulse.empty_state(self.minutes)
        for e in state["effects"]:
            if e.get("arc") == a["id"]:
                e["until"] = self.minutes
        s = a["story"]
        if a["size"] != "simple":
            towns = sorted({n["place"] for n in a["nodes"] if n["kind"] == "contact"})
            self.arc_effects(a, state, towns, failure=True)
            pulse.add_news(state, f"{s['title'] if a['revealed'] else s['hook_title']} was never settled; things are worse for it.",
                           towns[0] if towns else "parth", self.minutes, ["everyone"])
        self.store.save_world_state(state)
        self.store.save_arcs(data)
        console.note(f"{s['title'] if a['revealed'] else s['hook_title']}: {why}. The trail is cold.")
        self.party_disband(a["id"], "the trail went cold")

    def arc_quest_gone(self, q: dict, why: str) -> None:
        if q.get("arc"):
            data = self.arc_data()
            a = next((x for x in data["arcs"] if x["id"] == q["arc"]), None)
            if a:
                self.fail_arc(a, why)

    def arc_tick(self) -> None:
        """(f392) Captives do not wait forever (data/rules/lifecycles.yaml captive.escape). One escorted works at their bonds: each day
        after the first, a chance they get free, growing with every day held. One left behind somewhere is gone after a few days. A
        night's run walked a berserker bound for a thousand turns; nothing could become of him but what the player chose."""
        from engine import entities
        X = entities.L["captive"]["escape"]
        for e in self.store.find_entities(kind="captive", state=("escorted", "held"), owner=self.acting):
            nid = e.links.get("npc", "")
            if not self.store.npc_exists(nid):
                self.player.prisoners.pop(nid, None)
                entities.move(self.store, e, "escaped", self.minutes, "gone from the world")
                continue
            npc = self.store.load_npc(nid)
            held = (self.minutes - e.since) / 1440
            if e.state == "held":
                if npc.location != self.player.location and held >= X["left_days"]:
                    self.drop_prisoner(npc, "slipped their bonds in the night", partial_node=True, state="escaped")
                continue
            day = int((self.minutes - e.since - X["grace_hours"] * 60) // 1440)
            if day < 0 or e.data.get("rolled", -1) >= day:
                continue
            e.data["rolled"] = day
            self.store.save_entity(e)
            chance = min(X["chance_most"], X["chance_per_day"] * (day + 1))
            if random.Random(f"{self.store.meta.seed}:{e.ref}:slip:{day}").random() < chance:
                w = entities.WORDS.get(e.pronoun, {"them": "them", "their": "their"})
                console.note(f"{cap_first(npc.label(self.acting))} has worked {w['their']} bonds loose and slipped away while you were not watching.")
                self.drop_prisoner(npc, "slipped their bonds and got away", partial_node=True, state="escaped")

    def bring_prisoners(self, who: str, place_id: str) -> None:
        """Bound prisoners you are escorting come with the character `who` to the next place, and so does anyone else walking with them.
        (f852) One going along within a range is set down outside it; (f864) one waiting anywhere in this place's town, this place
        within their range, is taken up again and carried here with the rest."""
        from engine import along, entities
        bound = self.escorted() if who == self.acting else []            # (f852) escorted() is the scene's own character's
        along.take_up(self.store, self.world, who, place_id, self.minutes)
        here = self.player_of(self.acting).location
        walking = []
        for e in entities.walking(self.store):                            # (f755) any kind, as leave_road spares them
            if e.owner != who or (e.kind == along.KIND and along.lost(self.store, e, self.minutes)):
                continue
            if e.kind == along.KIND and not along.in_range(self.world, e.data.get("range") or [], place_id):
                nid = e.links.get("npc", "")
                if not nid or not self.store.npc_exists(nid):
                    continue
                at = along.set_down(self.store, e, self.minutes)
                self.residents = [r for r in self.residents if r.id != nid] + ([self.store.load_npc(nid)] if at == here else [])
                continue
            walking.append(e.links.get("npc", ""))
        for nid in dict.fromkeys(bound + walking):
            if not nid or not self.store.npc_exists(nid):
                continue
            npc = self.store.load_npc(nid)
            if npc.location == place_id:
                continue
            old = self.store.load_place(npc.location)
            if nid in old.residents:
                old.residents.remove(nid)
                self.store.save_place(old)
            from engine import quarry_evidence
            quarry_evidence.left_tracks(self.store, npc, place_id)
            npc.location = place_id
            if nid in bound:
                npc.activity = "walking bound at your side"
            self.store.save_npc(npc)
            new = self.store.load_place(place_id)
            if nid not in new.residents:
                new.residents.append(nid)
                self.store.save_place(new)
            if place_id == here and all(r.id != nid for r in self.residents):
                self.residents = self.residents + [npc]
            elif place_id != here:
                self.residents = [r for r in self.residents if r.id != nid]    # (f852) walked away from where the scene stands
        self.refresh_present()

    def begin_going_along(self, who: str, npc_id: str, places: list[str], set_down: str):
        """(f852) A person goes along with the character `who` by their own choice, within `places`, set down at `set_down` when the
        character goes outside them (engine/along.py). Never the party: no hire, no companion, no party row."""
        from engine import along
        self.player_of(who)                                                # an id the scene holds no character for is refused
        if not self.store.npc_exists(npc_id) or self.store.load_npc(npc_id).gone:
            raise ValueError(f"no person {npc_id!r} to go along")
        e = along.begin(self.store, self.world, self.store.load_npc(npc_id), who, places, set_down, self.minutes)
        self.refresh_present()
        return e

    def end_going_along(self, who: str, npc_id: str, place: str = "") -> None:
        """(f852) The going-along of `npc_id` with the character `who` ends: parted, where they stand, or left at `place`."""
        from engine import along, entities
        e = self.store.load_entity(along.ref_of(npc_id))
        if e is None or entities.final(e) or e.owner != who:
            raise ValueError(f"{npc_id!r} does not go along with {who!r}")
        along.end(self.store, self.world, e, self.minutes, place)
        npc, here = self.store.load_npc(npc_id), self.player_of(self.acting).location
        self.residents = [n for n in self.residents if n.id != npc_id] + ([npc] if npc.location == here and not npc.gone else [])
        self.refresh_present()

    def on_hand_over(self, intent, text: str) -> None:
        """Hand a prisoner to the watch: a guard has to be here. Pays by the prisoner's level; a posted bounty on that kind of creature counts."""
        from engine import law
        npc = self.prisoner_here(intent)
        if not npc:
            self.refuse("There is no prisoner here to hand over.")
            return
        guard = next((n for n in self.present if n.role in law.L["heat"]["guard_roles"] and n.id not in self.player.prisoners), None)
        if not guard:
            self.refuse("There's no one from the watch here to take a prisoner. Find a guard or a watch captain.")
            return
        pr = self.player.prisoners.get(npc.id, {})
        coins = max(1, pr.get("level", 1)) * PR["turn_in"]["coin_per_level"]
        bounty = next((q for q in self.player.quests if q["kind"] in ("hunt", "bounty") and q.get("creature") == pr.get("creature")
                       and q["progress"] < q["count"]), None) if pr.get("creature") else None
        if bounty:
            bounty["progress"] += 1
        purse.move(self.player_of(self.acting).character, coins, "reward", by=guard.id,      # (f803) one purse: the handover's passage names no coin
                   say=f"{cap_first(guard.label(self.acting))} has paid the player {money.words(coins)} for the captive; it is settled.")
        node_pending = pr.get("node")
        self.end_conversation()
        self.drop_prisoner(npc, "handed over to the watch", partial_node=bool(node_pending), state="handed_over")
        self.standing_report("prisoner_handed_over", [guard], npc.label(self.acting))
        console.note(f"{cap_first(guard.label(self.acting))} takes {npc.label(self.acting)} into custody. Paid: {money.fmt(coins)}"
                     + (". It counts toward your bounty." if bounty else "."))
        self.weight_hint = "brief"
        self.narrate(f"The player hands the bound captive {npc.name} over to {guard.name}, {guard.label(self.acting)}. "
                     "Describe the handover.", text)
        self.store.save_player(self.player)

    def drop_prisoner(self, npc, how: str, partial_node: bool = False, state: str = "released") -> None:
        """The player no longer holds them: `state` is what became of them (data/rules/lifecycles.yaml captive), kept in the registry."""
        from engine import entities
        e = self.store.load_entity(f"captive:{npc.id}")
        if e is not None and not entities.final(e):
            entities.move(self.store, e, state, self.minutes, how)
        pr = self.player.prisoners.pop(npc.id, None)
        self.store.save_player(self.player)
        pulse.remove_npc(self.store, self.world, npc, how, self.minutes, dead=state == "executed", mourned=False)   # (f430)
        self.player = self.store.load_player()
        self.residents = [n for n in self.residents if n.id != npc.id]
        self.refresh_present()
        if pr and partial_node and pr.get("node"):
            data, arc = self.my_arc()
            n = arcs.node(arc, pr["node"]) if arc else None
            if n and n["status"] != "done" and not n["clue_given"]:
                n["clue_given"] = True
                self.advance_arc(data, arc, n, True, self.secret_text({"kind": "arc", "node": n["id"], "arc": arc["id"], "victim": ""}))

    # ---------- what you do with a prisoner ----------

    def on_release(self, intent, text: str) -> None:
        npc = self.prisoner_here(intent)
        if not npc:
            from engine import taming
            freed = taming.release(self.player.character, f"{intent.target} {intent.item} {text}")
            if freed:
                from engine import quarry_evidence
                quarry_evidence.released_companion(self, self.acting, freed)
                self.store.save_player(self.player)
                console.note(f"You release {freed.name} back to the wild.")
                self.narrate(f"The player lets their tamed companion {freed.name} go back to the wild. Describe the parting.", text)
                return
            self.refuse("There's no one here to let go.")
            return
        self.settle_prisoner(npc, "release", text)

    def execute_prisoner(self, npc, text: str) -> None:
        self.settle_prisoner(npc, "kill", text)

    def settle_prisoner(self, npc, how: str, text: str) -> None:
        R = A["outlaw_rep"]
        pr = self.player.prisoners.get(npc.id, {})
        if how == "release":
            delta = R["keep_deal"] if pr.get("deal") else R["spare"]
            verdict, tell = "let go", "slips away, glancing back once"
        else:
            delta = R["kill_after_deal"] if pr.get("deal") else R["kill_after_talk"] if pr.get("asked") else R["kill"]
            verdict, tell = "put to the sword", "falls"
        self.player.outlaw_rep = max(-100, min(100, self.player.outlaw_rep + delta))
        node_pending = pr.get("node")
        self.end_conversation()
        self.drop_prisoner(npc, f"{verdict} by the stranger", partial_node=bool(node_pending), state="released" if how == "release" else "executed")
        state = self.store.load_world_state() or pulse.empty_state(self.minutes)
        broke = how == "kill" and pr.get("deal")
        news = (f"A traveler spared a captured outlaw." if how == "release" else
                f"A traveler broke a promise of mercy and killed a captive." if broke else "A traveler put a captive outlaw to the sword.")
        pulse.add_news(state, news, pulse.town_of(self.world, self.player.location), self.minutes, ["outlaws", "hunters"])
        self.store.save_world_state(state)
        console.note(f"{cap_first(npc.label(self.acting))} is {verdict}. Outlaws will hear of it ({delta:+d} with them).")
        self.weight_hint = "brief"
        self.narrate(f"The player has {verdict} the captive {npc.name}, who {tell}. "
                     + ("They had been promised mercy. " if pr.get("deal") and how == "kill" else "")
                     + "Describe the moment.", text)
        self.store.save_player(self.player)

    # ---------- display ----------

    def arc_lines(self, q: dict) -> str | None:
        if not q.get("arc"):
            return None
        data, arc = self.my_arc()
        if not arc or arc["id"] != q["arc"]:
            return None
        return f"[{q['letter']}] {q['title']} - {arcs.step_text(arc)}"

    def show_arc(self) -> None:
        data, arc = self.my_arc()
        if not arc:
            console.note("You aren't following any trail right now.")
            return
        s = arc["story"]
        console.note(f"{s['title'] if arc['revealed'] else s['hook_title']}: {arcs.step_text(arc)}")
        for line in arc["log"]:
            console.note(f"  - {line}")
        n = arcs.current(arc)
        if n:
            console.note(f"Next: {self.pname(n['place'])}." + (f" {self.contact_words(n)}" if n["kind"] == "contact" and not n["clue_given"] else ""))
        camp = n.get("camp") if n else None
        if camp:
            mood = ("on its guard" if camp["alert"] >= 2 else "wary" if camp["alert"] else "unaware of you")
            up = sum(1 for g in camp["guards"] if g["state"] == "up")
            console.note(f"The hideout is {mood}." + (f" {up} guard{'s' if up != 1 else ''} still stand watch." if camp["scouted"] else ""))
