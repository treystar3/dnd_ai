"""(f1092) Keeping somebody company, as the deed it is (engine/company.py reads the line, data/rules/company.yaml holds the words). A line that
only sits, rests or stays with a person here is time spent with them, whoever they are, and never something said to them; one that says yes to
being asked to stay does it. What stands of it is kept with the character (PlayerState.company): with whom, where, since when, and how many
quiet stretches it has held."""
from __future__ import annotations

from engine import addressing, clock, company, entities, presence
from engine import mentor
from engine import party as rules
from scenes import plan_repairs

READ_AS = ("talk", "other", "look", "wait")          # what the reader makes of sitting with somebody


class CompanyActions:
    REPAIRS = (plan_repairs.Repair("keeping_company", 92, "keeping_company",
                                   "a line that only sits or stays with somebody is time spent with them, not words said to them (f1092)"),)

    # ---------- whom a line sits with

    def company_hires(self, who: str) -> dict[str, dict]:
        """(f1103) The companions who are up and with the character `who` where they stand, by id."""
        return {f"hire:{m['id']}": m for m in presence.hires(self, who) if m.get("permanent")}

    def company_here(self, who: str) -> dict[str, tuple[list[str], str]]:
        """Everyone the character `who` can sit with where they stand, by id: what they are called by, and their pronoun."""
        named = self.addressees_here(who)
        out = {n.id: ([*named.get(n.id, ()), *addressing.forms_of(n, who)], entities.GENDER.get(n.gender, "they")) for n in self.present}
        return out | {pid: (named.get(pid, ()), rules.pronoun_of(m)) for pid, m in self.company_hires(who).items()}

    def names_by(self, who: str, but: str) -> list[str]:
        """(f1119) What everyone where the character `who` stands is named, by each of their names, the companions with them too, and not this one person."""
        people = [n.name for n in self.present if n.id != but] + [m["name"] for m in self.company_hires(who).values()]
        return sorted({w for name in people for w in name.split() if w[:1].isupper() and len(w) > 2})

    def sits_with(self, who: str, line: str, read: str = "") -> tuple[str, str]:
        """(whom this line sits with, by id, and engine/company.py's ONLY or ALSO); ("", "") for nobody. Of several it may mean, the one the
        reader named, else the one being spoken with; else nobody."""
        found = {pid: how for pid, (forms, pronoun) in self.company_here(who).items() if (how := company.kept(line, forms, pronoun))}
        near = next((p for p in (read, self.spoken_with()[0]) if p in found), "") or (next(iter(found)) if len(found) == 1 else "")
        return (near, found[near]) if near else ("", "")

    def spoken_with(self) -> tuple[str, str]:
        """(who the character is in talk with, by id: the companion who spoke in the turn before, else the conversation's person, and the last
        thing they said)."""
        name, turn = getattr(self, "_hire_last", None) or ("", -1)
        hire = next((m for m in self.player_of(self.acting).party if name and m.get("name") == name), None)
        if hire and turn >= self.store.meta.turn - 1 and self.hire_by_id(f"hire:{hire['id']}"):
            last = (hire.get("talk") or [["", ""]])[-1]
            return f"hire:{hire['id']}", last[1] if last[0] == name.split()[0] else ""
        if self.partner is None:
            return "", ""
        return self.partner.id, self.convo[-1][1] if self.convo and self.convo[-1][0] == self.partner.name else ""

    def asked_to_stay(self, answered: bool = False) -> tuple[str, str]:
        """(who has just asked the character to stay with them, by id, and the words that did); ("", "") when the last thing said did not. (f1116) One
        written in data who has just asked a question that a wait answers has asked it, however they put it. `answered`: as a bare yes takes it."""
        from engine import public_identity, regard
        from npc import unasked
        pid, words = self.spoken_with()
        if pid not in self.company_here(self.acting) or [pid, words] == self.player_of(self.acting).took_up:      # (f1120) taken once, it asks for no more
            return "", ""
        if pid in self.player_of(self.acting).hushed and self.company_of(self.acting).get("with") != pid:      # (f1126) asked to leave them alone
            return "", ""
        if (npc := next((n for n in self.present if n.id == pid), None)) and "wait" in (
                q := unasked.open_to(regard.of(npc, public_identity.face_of(self, self.acting)), self.minutes)).get("deeds", {}) and q.get("aloud") and q["aloud"] in words:
            return (pid, company.asked(q["aloud"]) or q["aloud"]) if not answered or company.last_asked(words, q["aloud"]) else ("", "")
        return (pid, one) if pid and (one := company.asked(words, answered)) else ("", "")

    def keeping_company(self, text: str, plan: list) -> list | None:
        """The repair: a line that does nothing but sit with somebody, or sits down once asked to, is one wait with them. (f1102) Where nobody may
        rest it is left as it was read; so is one read as said to somebody else, unless it tells what the character does ("Stay with the clerk").
        (f1116) In a line that does something more, the wait it was read with is spent with whom it sits with, and every other step stands."""
        if self.combat or not plan or self.rest_barred():
            return None
        waits = next((a for a in plan if a.kind == "wait"), None)
        read = next((a.target for a in ([waits] if waits else plan) if a.target), "")
        pid, how = self.sits_with(self.acting, text, read)
        apart = company.rises(text) or company.parts(text, self.company_words(self.acting))       # (f1126) they go off by themselves
        now = "" if how or apart else self.company_of(self.acting).get("with", "")               # (f1120) or with whom they sit already
        if how != company.ONLY and not (not how and not apart and company.stays(text) and (pid := self.asked_to_stay()[0] or now)):
            called = waits and not how and waits.target in self.company_here(self.acting) and company.beside_somebody(text)      # by a name of the reader's own
            if waits and (with_ := waits.target if called else pid or now):
                waits.target = waits._beside = with_
                return plan
            return None
        to = next((a.target for a in plan if a.kind == "talk"), "")
        if any(a.kind not in READ_AS for a in plan) or to and to != pid and to in self.company_here(self.acting) and not company.told(text):
            return None
        step = plan[0]
        step.kind, step.target, step.speech, step._beside = "wait", pid, "", pid
        return [step]

    def asks_to_stay(self, text: str, plan: list) -> str:
        """(f1154) Whom the character asks in this line to stay with them a while ("can we just stay here a bit"), by id; "" when it asks nobody here."""
        if not company.invites(text) or company.rises(text) or company.parts(text, self.company_words(self.acting)):
            return ""
        pid = next((a.target for a in plan if a.kind == "talk" and a.target), "") or self.spoken_with()[0]
        return pid if pid in self.company_here(self.acting) else ""

    def nothing_said(self, text: str, step) -> bool:
        """(f1116) Whether nothing is said to anybody in the stretch this step is: by any step of the line, or in quotes; what comes after an answer, a
        step the line itself did not hold, is a stretch of its own."""
        plan = self.plan_now or ()
        return not any(a is step for a in plan) or not company.aloud(text) and not any(a.kind == "talk" for a in plan)

    def company_minutes(self, pid: str) -> int:
        """(f1103) How long a line that names no length sits with this person: as long as they have just asked for, else a few minutes."""
        who, words = self.asked_to_stay()
        return self.asked_minutes(words) if who == pid else company.R["minutes"]

    def asked_minutes(self, words: str) -> int:
        """The minutes that these words ask somebody to stay for: a few when they name no length, or one no one could wait."""
        stated = clock.stated(words, self.minutes) if clock.backs(words) == "length" else 0
        return stated if stated and stated <= clock.wait_rule("longest_minutes") else company.R["minutes"]

    # ---------- what stands of it

    def company_of(self, who: str) -> dict:
        """The company the character `who` is keeping now; {} once they have moved on, a fight has begun, or it has gone cold."""
        me = self.player_of(who)
        now = me.company
        if (not now or self.combat or now["at"] != me.location or self.minutes - now["last"] > company.R["lasts"]
                or now["with"] not in self.company_here(who)):
            return {}
        return now

    def take_up(self, pid: str) -> None:
        """(f1120) The acting character sits with this person: what they last said to ask it is taken up, and a later sitting is one of its own."""
        asker, words = self.spoken_with()
        if asker == pid and words:
            self.player_of(self.acting).took_up = [pid, words]

    def keep_company(self, who: str, pid: str, quiet: bool) -> dict:
        """The character `who` is with this person from here on; one more `quiet` stretch of it when nothing was said."""
        me, now = self.player_of(who), self.company_of(who)
        if now.get("with") != pid:
            now = {"with": pid, "at": me.location, "since": self.minutes, "quiet": 0}
        me.company = {**now, "last": self.minutes, "quiet": now["quiet"] + 1 if quiet else 0}       # (f1111) stretches since a word was last said
        self.save_company(who)
        return me.company

    # ---------- (f1108) asked for quiet

    def hush_whom(self, who: str, target: str = "") -> str:
        """Whom a line of the character `who` that asks for quiet asks it of, by id: the one it is said to, the one they sit with, the one they are
        in talk with, or whoever goes along with them. "" when there is nobody."""
        here = self.company_here(who)
        along = [self.mentor_along() == who and mentor.ID, *self.company_hires(who)]
        return next((p for p in (target, self.company_of(who).get("with"), self.spoken_with()[0], *along) if p and p in here), "")

    def hush(self, who: str, pid: str, quiet: bool, apart: bool = False) -> None:
        """The character `who` has asked this person for quiet, (f1148) and to be away from them (`apart`), or has spoken to them again."""
        me = self.player_of(who)
        away = [p for p in me.left_be if p != pid and p in me.hushed] + [pid] * bool(pid and quiet and (apart or pid in me.left_be))
        if away != me.left_be:
            me.left_be = away
            self.save_company(who)
        if pid and quiet != (pid in me.hushed):
            me.hushed = dict([*((k, v) for k, v in me.hushed.items() if k != pid), *([(pid, self.minutes)] if quiet else [])][-company.R["hushes_kept"]:])
            self.save_company(who)

    def out_of_hearing(self, who: str, pid: str, text: str) -> bool:
        """(f1181) Whether this person was asked by the character `who` to keep away, and nothing in the line calls them back or asks it again."""
        words = self.company_words(who)
        return pid in self.player_of(who).left_be and not company.calls_back(text, words) and not company.hushes(text, words)

    def lets_be(self, who: str, pid: str, text: str) -> str:
        """(f1168) What this line of the character `who` has got from this person, for their words to agree with: apart, quiet, or "" for neither."""
        me, words = self.player_of(who), self.company_words(who)
        if self.combat or pid not in me.hushed or not company.hushes(text, words):      # (f1184) in a fight it is the fight that is spoken of
            return ""
        return "apart" if pid in me.left_be and company.parts(text, words) else "quiet"

    def company_words(self, who: str) -> list[str]:
        """What everybody here is called by."""
        return [f for forms, _ in self.company_here(who).values() for f in forms]

    def company_quiet(self, who: str, text: str, step) -> None:
        """(f1095) A quiet stretch with somebody is over. The one person written in data who has something of her own to say of it (the mentor) may,
        and to nobody who has asked her for quiet: (f1111) nor to one who has not, with somebody by who has. It goes with the sitting it is of."""
        if company.hushes(text, self.company_words(who)):
            self.hush(who, self.company_of(who).get("with", ""), True, company.parts(text, self.company_words(who)))
        now = self.company_of(who)
        if now.get("with") != mentor.ID or not self.nothing_said(text, step):
            return
        by = [who, *(c.id for c in self.characters() if c.id != who and self.player_of(c.id).location == self.player_of(who).location)]      # (f1120) whoever can hear it
        if any(mentor.ID in self.player_of(cid).hushed for cid in by):
            return
        sit = [cid for cid in self.mentor_together(who) if self.company_of(cid).get("with") == mentor.ID]
        if self.mentor_event("beside", who, sit[1:], stretch=now["quiet"], opened=bool(now.get("opened")), several=len(by) > 1,
                             **mentor.kept_of_hunt(self.player_of(who))):
            self.player_of(who).company = {**now, "quiet": 0, "opened": True}
            self.save_company(who)

    def end_company(self, who: str) -> None:
        """It is over, and what was still to be said of the quiet with it."""
        self.remarks = [r for r in self.remarks if r["of"] != who or r["moment"].event != "beside"]
        if self.player_of(who).company:
            self.player_of(who).company = {}
            self.save_company(who)

    def answered_by_deed(self, who: str, deed: str, *people) -> None:
        """(f1103) A question that one of these people has open to the character `who` is answered by what they have just done, when its row says
        so (mentor.yaml asks `deeds`): sitting down is a yes to stopping a while."""
        from engine import public_identity, regard
        from npc import unasked
        for npc in people:
            mine = regard.of(npc, public_identity.face_of(self, who))
            asked = unasked.open_to(mine, self.minutes)
            if words := asked.get("deeds", {}).get(deed):
                mine.answers, mine.asked = {**mine.answers, asked["id"]: {"words": words, "minute": self.minutes}}, {}
                self.store.save_npc(npc)

    def save_company(self, who: str) -> None:
        """The character's record under its own id (f836)."""
        self.store.save_player(self.player_of(who), *([] if who == self.acting else [who]))

    def company_label(self, who: str, pid: str) -> str:
        """How the character `who` knows the one they are with."""
        npc = next((n for n in self.present if n.id == pid), None)
        return npc.label(who) if npc else self.company_hires(who).get(pid, {}).get("name", "")

    # ---------- the line

    def company_step(self, intent, text: str) -> None:
        """Before a step: getting up ends it, (f1154) and once it is done, so does going about something else (company_after). (f1095) Told to be quiet, whoever they are with starts nothing of
        their own until they are spoken to again."""
        who = self.acting
        if company.rises(text):
            self.end_company(who)
        if company.hushes(text, self.company_words(who)):
            self.hush(who, self.hush_whom(who, intent.target or ""), True, company.parts(text, self.company_words(who)))
            if company.parts(text, self.company_words(who)):      # (f1126) by themselves, and with nobody
                self.end_company(who)
        elif intent.kind == "talk" and not company.warns(text, self.company_words(who)):
            to = self.said_to(intent)
            if to not in self.player_of(who).left_be or company.calls_back(text, self.company_words(who)):      # (f1164, f1181) whether they walk on or stand there
                self.hush(who, to, False)
            if to and (pid := self.company_of(who).get("with")):      # (f1120) a word to anybody is a word said
                self.keep_company(who, pid, quiet=False)

        elif intent.kind == "move" and company.calls_along(text):
            for pid in list(self.player_of(who).left_be):
                self.hush(who, pid, False)

    def company_after(self, intent) -> None:
        """(f1154) After a step: one that goes about something else has ended it, and one that came to nothing has not."""
        from engine import operation
        if intent.kind not in company.R["keeps"] and operation.stood():
            self.end_company(self.acting)

    def said_to(self, intent) -> str:
        """(f1103) Whom a talk is said to, by id: the one it names, else the one they are in talk with."""
        return intent.target if intent.target and intent.target in self.company_here(self.acting) else self.spoken_with()[0]

    def company_also(self, intent, text: str) -> None:
        """(f1102) After a step that goes on beside somebody: a line that sat down with them and did some small thing as well has sat down, (f1116) and
        when it said nothing to anybody, that was a quiet stretch with them."""
        from engine import operation
        if self.combat or self.halted or intent.kind not in READ_AS or not operation.stood():
            return
        pid, how = self.sits_with(self.acting, text, intent.target or "")
        if how != company.ALSO or intent.kind == "wait" or intent.kind == "talk":
            return
        quiet, new = self.nothing_said(text, intent), self.company_of(self.acting).get("with") != pid
        self.take_up(pid)
        if quiet or new:
            self.keep_company(self.acting, pid, quiet=quiet)
        if new:
            self.answered_by_deed(self.acting, "wait", *(n for n in self.present if n.id == pid))
        if quiet:
            self.company_quiet(self.acting, text, intent)

    def going_said(self, intent, text: str) -> None:
        """(f1138) After a talk: a line that proposes to somebody who goes along that the two of them go sets out, where the reader made words of it and
        no step: to the one place it names, or the town by them. The walk is a move like any other, and refused like any other."""
        from engine import operation, pulse
        from llm.contracts import ActionIntent
        who, pid = self.acting, self.said_to(intent)
        if self.combat or self.halted or not operation.stood() or any(a.kind not in ("talk", "wait", "look") for a in self.plan_now or ()):
            return
        if not (pid in self.company_hires(who) or pid == mentor.ID and self.mentor_along() == who):
            return
        words = company.heads_off(self.words_said(intent, text) or text)
        if words is None:
            return
        at = self.player_of(who).location
        near = self.world.neighbors(at)
        named = {p if p in near else pulse.town_of(self.world, p) for p in company.named_in(words, {p.id: p.name for p in self.world.places.values()})}
        towns = {p for p in near if pulse.settled(self.world, p)} if not named and company.to_town(words) and not pulse.settled(self.world, pulse.town_of(self.world, at)) else set()
        if len(found := (named or towns) - {at}) == 1:
            self.on_move(ActionIntent(kind="move", destination=found.pop()), text)

    def company_said(self, intent, text: str, asked: tuple[str, str]) -> None:
        """After a talk: a line that sat down as it spoke has, and one that said yes to staying (`asked`, asked_to_stay's before the talk) does,
        for as long as that sentence asked for, or (f1101) a few minutes when it named no length, or one no one could wait."""
        from engine import operation
        who, pid = self.acting, self.said_to(intent)
        if self.combat or self.halted or not pid or not operation.stood():
            return
        by, words = self.spoken_with()
        if self.sits_with(who, text, pid) == (pid, company.ALSO):
            self.keep_company(who, pid, quiet=False)
        elif self.asks_to_stay(text, [intent]) == pid == by and words and self.answered_with not in ("refuse", "leave", "threaten") and not company.turned_down(words, text):
            self.keep_company(who, pid, quiet=False)                            # (f1154) asked, and not told no: what the line goes on to wait is with them
            for step in self.plan_now or ():
                if step.kind == "wait" and not step.target:
                    step.target = step._beside = pid
            self.answered_by_deed(who, "wait", *(n for n in self.present if n.id == pid))
        elif asked[0] == pid and company.takes_up(self.words_said(intent, text), asked[1], self.company_here(who)[pid][0] if pid in self.company_here(who) else ()):
            said = self.words_said(intent, text)
            step = intent.model_copy(update={"kind": "wait", "target": pid, "speech": ""})
            step._beside = pid
            self.on_wait(step, text, length=clock.backs(said) == "length" and clock.stated(said, self.minutes) or self.asked_minutes(asked[1]))     # (f1103) their own length, when they say one, (f1120) held to a wait's own rule
