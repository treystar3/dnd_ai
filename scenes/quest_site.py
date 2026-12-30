"""Investigation choices on an accepted quest, bound to the actor, site and price of one attempt."""
import random
import re

from engine import arcs, checks, clock, field
from engine.arcs import A
from ui import console


class QuestSiteActions:
    @staticmethod
    def site_key(arc, node):
        return f"quest-site:{arc['id']}:{node['id']}"

    def quest_site(self, actor_id, *, local=True):
        me = self.player_of(actor_id)
        if self.combat or not any(q.get("arc") for q in me.quests):
            return None
        data = self.arc_data()
        arc = self.owned_arc(actor_id, data)
        node = arcs.current(arc) if arc else None
        if node and node["kind"] == "site" and (not local or node["place"] == me.location):
            return data, arc, node
        return None

    def site_bodies(self, actor_id) -> list[str]:
        """(f1052) The bodies at this character's quest sites where they stand, in words: there from the arrival's note on, the clue won or not."""
        me = self.player_of(actor_id)
        arc = self.owned_arc(actor_id, self.arc_data()) if any(q.get("arc") for q in me.quests) else None
        return [f"a body (dead), at {self.site_landmark(arc)}" for n in (arc or {}).get("nodes", ())
                if n["place"] == me.location and n["status"] in ("known", "active", "done") and arcs.site_body(self.store.meta.seed, arc, n)]

    @staticmethod
    def site_landmark(arc):
        return arcs.TEMPLATES[arc["template"]]["site_landmark"]

    def site_reading(self, actor_id):
        site = self.quest_site(actor_id, local=False)
        if not site:
            return ""
        _, arc, node = site
        key = self.site_key(arc, node)
        here = self.player_of(actor_id).location == node["place"]
        lead = self.site_landmark(arc) if here else self.pname(node["place"])
        method = ", ".join(node.get("check") or arcs.TEMPLATES[arc["template"]]["site_checks"])
        lines = [f"Known contract lead at {self.pname(node['place'])}: {lead}.",
                 "For a deliberate search for evidence on this lead (including after an explicit move there), "
                 f"use search, seek={key}. Supported checks: {method}. Supply a check only for a chosen method. "
                 "Travel, questions to people, inspections of other things and hunts keep their own actions."]
        if here and node["attempts"] >= A["max_attempts"]:
            lines.append(f"If they elect the extra legwork to follow this lead another way, use search, seek={key}:legwork.")
        if here and arcs.site_body(self.store.meta.seed, arc, node):
            bodies = ", ".join(b["name"] for b in self.bodies_here())
            lines.append(f"A body lies at the quest site. For a chosen Speak with a Corpse ability on that body, "
                         f"use the prepared ability id, target={key}, item=the exact words naming the body. "
                         f"Other bodies that can answer here: {bodies or 'none'}. For those leave target empty and copy the body reference into item.")
        return "\n" + "\n".join(lines)

    def show_site(self, arc, node):
        console.note(f"Lead: {self.site_landmark(arc)}.")
        if arcs.site_body(self.store.meta.seed, arc, node):
            console.note("A body lies here. It could tell you something, if you had a way to make the dead speak.")
            from engine import loadout
            prepared = [a.name for a in loadout.prepared(self.player_of(self.acting).character) if a.field_use == "speak_corpse"]
            if prepared:
                console.note(", ".join(prepared))
        if node["attempts"] < A["max_attempts"]:
            skills = node.get("check") or arcs.TEMPLATES[arc["template"]]["site_checks"]
            console.note(self.search_terms(arc, " / ".join(s.title() for s in skills)) + "   #arc search")
        else:
            console.note(self.legwork_terms() + "   #arc legwork")

    @staticmethod
    def legwork_terms():
        return f"Pick up the trail another way ({clock.describe_duration(A['partial_cost_days'] * 1440)})"

    def search_terms(self, arc, skill=""):
        duration = clock.describe_duration(A["site"]["hours_per_try"] * 60)
        label = A["node_kinds"]["site"].capitalize()
        terms = (skill[:1].upper() + skill[1:] + ", ") if skill else ""
        return f"{label}: {self.site_landmark(arc)} ({terms}failure: {duration})"

    def site_body_result(self, data, arc, n, ability):
        """The field spell has selected and paid for this particular source."""
        sn = self.story_node(arc, n["id"])
        self.advance(field.F["speak_corpse"]["minutes"])
        n["clue_given"] = True
        console.note(f"{ability.name}: the dead tell you what the place was hiding.")
        self.advance_arc(data, arc, n, False, self.node_clue(arc, n))
        return f"The player questions the body at {self.pname(n['place'])}. The dead reveal only this: {sn.get('clue', '')}"

    def plain_site_search(self, text, arc, node):
        """Only a whole, unqualified site order can bypass the priced offer."""
        here = self.pname(node["place"]).casefold().removeprefix("the ")
        places = "|".join(re.escape(s) for s in (here, node["place"].replace("_", " ")))
        travel = rf"(?:(?:i |we )?(?:go|walk|travel|return)(?: back)? to (?:the )?(?:{places})(?:,? and|,? then) )?"
        landmark = re.sub(r"^(the|an?) ", "", self.site_landmark(arc).casefold())
        target = rf"(?:the |this )?(?:(?:quest |contract )?site|{re.escape(landmark)})"
        order = rf"(?:i |we )?(?:search|investigate) {target}(?: again)?(?: for (?:evidence|clues|a clue))?"
        return re.fullmatch(travel + order, " ".join(text.casefold().split()).rstrip(".!")) is not None

    def search_quest_site(self, intent, text, *, selected=False):
        seek = intent.seek.strip().casefold()
        keyed = seek.startswith("quest-site:")
        site = self.quest_site(self.acting)
        if not site:
            if keyed:
                self.refuse_for(self.acting, self.STALE_OFFER)
            return keyed
        data, arc, n = site
        key = self.site_key(arc, n)
        exhausted = n["attempts"] >= A["max_attempts"]
        if seek == key + ":legwork" and exhausted:
            self.ask_site(arc, n, legwork=True)
            return True
        if seek not in (key, "quest site", self.site_landmark(arc).casefold()):
            if keyed:
                self.refuse_for(self.acting, self.STALE_OFFER)
            return keyed
        if exhausted:
            self.show_site(arc, n)
            self.failed(self.acting, why="site search exhausted")
            self.halted = True
            return True
        tpl = arcs.TEMPLATES[arc["template"]]
        allowed = n.get("check") or tpl["site_checks"]
        if any(method not in allowed for method in intent.checks):
            self.refuse_for(self.acting, self.SILENT)
        elif selected or self.plain_site_search(getattr(self, "line_text", "") or text, arc, n):
            self.work_site(data, arc, n, tpl, text=text)
        else:
            skill, _ = self.best_of(intent.checks or allowed)
            self.ask_site(arc, n, skill=skill)
        return True

    def site_command(self, legwork):
        site = self.quest_site(self.acting)
        if not site:
            self.refuse_for(self.acting, self.STALE_OFFER)
            return
        from llm.contracts import ActionIntent
        _, arc, n = site
        seek = self.site_key(arc, n) + (":legwork" if legwork else "")
        self.search_quest_site(ActionIntent(kind="search", seek=seek), "", selected=True)

    def ask_site(self, arc, node, *, legwork=False, skill=""):
        minutes = A["partial_cost_days"] * 1440 if legwork else A["site"]["hours_per_try"] * 60
        offer = self.legwork_terms() if legwork else self.search_terms(arc, skill)
        self.ask_next("site_investigation", offer + "? (y/n)", actor=self.acting, site=self.site_key(arc, node),
                      place=node["place"], attempt=node["attempts"], legwork=legwork, minutes=minutes, skill=skill)

    def on_answer_site_investigation(self, asked, text):
        from engine import questions
        answer = " ".join(text.lower().split()).rstrip(".!")
        if answer in questions.Q["no"]:
            return True
        if answer not in questions.Q["yes"]:
            return None
        terms = asked["data"]
        site = self.quest_site(self.acting)
        if site:
            data, arc, node = site
            legwork = terms["legwork"]
            minutes = A["partial_cost_days"] * 1440 if legwork else A["site"]["hours_per_try"] * 60
            if (terms["actor"] == self.acting and terms["site"] == self.site_key(arc, node)
                    and terms["place"] == node["place"] and terms["minutes"] == minutes
                    and terms["attempt"] == node["attempts"] and legwork == (node["attempts"] >= A["max_attempts"])):
                if legwork:
                    node["clue_given"] = True
                    self.advance_arc(data, arc, node, True, self.node_clue(arc, node))
                else:
                    self.work_site(data, arc, node, arcs.TEMPLATES[arc["template"]], [terms["skill"]])
                return True
        self.refuse_for(self.acting, self.STALE_OFFER)
        return True

    def work_site(self, data, arc, n, tpl, methods=(), text=""):
        """One chosen attempt. A later attempt has its own stable die, including after reopening."""
        c = self.player_of(self.acting).character
        sn = self.story_node(arc, n["id"])
        rng = random.Random(f"{self.store.meta.seed}:site:{arc['id']}:{n['id']}:{n['attempts']}")
        allowed = n.get("check") or tpl["site_checks"]
        fitting = [method for method in methods if method in allowed]
        if methods and not fitting:
            self.refuse_for(self.acting, self.SILENT)
            return
        skill, odds = self.best_of(fitting or allowed)
        place = self.pname(n["place"])
        degree, _ = checks.roll(odds, rng, c=c)
        n["attempts"] += 1
        console.debug(f"arc site {n['id']}: {skill} {odds:.0f}% -> {degree} (try {n['attempts']})")
        if degree in ("success", "strong success"):
            n["clue_given"] = True
            self.narrate(f"The player searches at {place} ({self.site_landmark(arc)}), relying on {skill}, and finds something. "
                         f"Describe the search and what turns up: {sn.get('clue', '')}", text)
            console.note(f"{skill.capitalize()}: {degree}. You find what the place was hiding.")
            self.advance_arc(data, arc, n, False, self.node_clue(arc, n))
            return
        spent = A["site"]["hours_per_try"] * 60
        self.store.save_arcs(data)
        self.advance(spent)
        self.told("search_failed", hours=clock.describe_duration(spent), seek="a clue", place=place)
        self.failed(self.acting, after={"target": self.site_key(arc, n)}, why="no clue found")
        if n["attempts"] >= A["max_attempts"]:
            console.note(self.legwork_terms() + "   #arc legwork")
