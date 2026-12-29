"""(f1092) Keeping somebody company, as the deed it is (engine/company.py reads the line, data/rules/company.yaml holds the words). A line that
only sits, rests or stays with a person here is time spent with them, whoever they are, and never something said to them; one that says yes to
being asked to stay does it. What stands of it is kept with the character (PlayerState.company): with whom, where, since when, and how many
quiet stretches it has held."""
from __future__ import annotations

from engine import addressing, clock, company, entities
from engine import party as rules
from scenes import plan_repairs

READ_AS = ("talk", "other", "look", "wait")          # what the reader makes of sitting with somebody


class CompanyActions:
    REPAIRS = (plan_repairs.Repair("keeping_company", 92, "keeping_company",
                                   "a line that only sits or stays with somebody is time spent with them, not words said to them (f1092)"),)

    # ---------- whom a line sits with

    def company_here(self, who: str) -> dict[str, tuple[list[str], str]]:
        """Everyone the character `who` can sit with where they stand, by id: what they are called by, and their pronoun."""
        named = self.addressees_here(who)
        out = {n.id: ([*named.get(n.id, ()), *addressing.forms_of(n, who)], entities.GENDER.get(n.gender, "they")) for n in self.present}
        return out | {pid: (forms, rules.pronoun_of(m)) for pid, forms in named.items() if pid not in out and (m := self.hire_by_id(pid))}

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

    def asked_to_stay(self) -> tuple[str, str]:
        """(who has just asked the character to stay with them, by id, and the sentence that did); ("", "") when the last thing said did not."""
        pid, words = self.spoken_with()
        return (pid, one) if pid and (one := company.asked(words)) else ("", "")

    def keeping_company(self, text: str, plan: list) -> list | None:
        """The repair: a line that does nothing but sit with somebody, or sits down once asked to, is one wait with them. (f1102) Where nobody may
        rest it is left as it was read; so is one read as said to somebody else, unless it tells what the character does ("Stay with the clerk")."""
        if self.combat or not plan or any(a.kind not in READ_AS for a in plan) or self.rest_barred():
            return None
        read = next((a.target for a in plan if a.target), "")
        pid, how = self.sits_with(self.acting, text, read)
        to = next((a.target for a in plan if a.kind == "talk"), "")
        if to and pid and to != pid and to in self.company_here(self.acting) and not company.told(text):
            return None
        if how != company.ONLY:
            pid = self.asked_to_stay()[0] if not how and company.stays(text) else ""
        if not pid:
            return None
        step = plan[0]
        step.kind, step.target, step.speech = "wait", pid, ""
        return [step]

    # ---------- what stands of it

    def company_of(self, who: str) -> dict:
        """The company the character `who` is keeping now; {} once they have moved on, a fight has begun, or it has gone cold."""
        me = self.player_of(who)
        now = me.company
        if (not now or self.combat or now["at"] != me.location or self.minutes - now["last"] > company.R["lasts"]
                or now["with"] not in self.company_here(who)):
            return {}
        return now

    def keep_company(self, who: str, pid: str, quiet: bool) -> dict:
        """The character `who` is with this person from here on; one more `quiet` stretch of it when nothing was said."""
        me, now = self.player_of(who), self.company_of(who)
        if now.get("with") != pid:
            was = me.company if me.company.get("hush") and me.company["at"] == me.location and self.minutes - me.company["last"] <= company.R["lasts"] else {}
            now = {"with": pid, "at": me.location, "since": self.minutes, "quiet": 0, **({"hush": True} if was else {})}
        me.company = {**now, "last": self.minutes, "quiet": now["quiet"] + bool(quiet)}
        self.save_company(who)
        return me.company

    def hush_company(self, who: str, hush: bool) -> None:
        """(f1095) Whether the one they are with is to start no talk of their own. (f1097) Asked before they sit with anybody, it holds for whom
        they sit with next."""
        me = self.player_of(who)
        now = self.company_of(who) or {"with": "", "at": me.location, "since": self.minutes, "last": self.minutes, "quiet": 0}
        if hush != bool(me.company.get("hush")):
            me.company = {**{k: v for k, v in now.items() if k != "hush"}, **({"hush": True} if hush else {})} if hush or now["with"] else {}
            self.save_company(who)

    def company_quiet(self, who: str, text: str) -> None:
        """(f1095) A quiet stretch with somebody is over: one written in data with something to say of it may, and to nobody who has asked to
        be left alone. Others sitting with them hear it as well."""
        from engine import mentor
        if company.hushes(text):
            self.hush_company(who, True)
        now = self.company_of(who)
        if now.get("with") != mentor.ID or now.get("hush"):
            return
        also = [cid for cid in self.mentor_together(who)[1:] if self.company_of(cid).get("with") == mentor.ID]
        self.mentor_event("beside", who, also, stretch=now["quiet"], **mentor.kept_of_hunt(self.player_of(who)))

    def end_company(self, who: str) -> None:
        if self.player_of(who).company:
            self.player_of(who).company = {}
            self.save_company(who)

    def save_company(self, who: str) -> None:
        """The character's record under its own id (f836)."""
        self.store.save_player(self.player_of(who), *([] if who == self.acting else [who]))

    def company_label(self, who: str, pid: str) -> str:
        """How the character `who` knows the one they are with."""
        npc = next((n for n in self.present if n.id == pid), None)
        return npc.label(who) if npc else (self.hire_by_id(pid) or {}).get("name", "")

    # ---------- the line

    def company_step(self, intent, text: str) -> None:
        """Before a step: getting up, or going about something else, ends it. (f1095) Told to be quiet, whoever they are with starts nothing of
        their own until they are spoken to again."""
        if company.rises(text) or intent.kind not in company.R["keeps"]:
            self.end_company(self.acting)
        elif intent.kind == "talk" or company.hushes(text):
            self.hush_company(self.acting, company.hushes(text))

    def company_also(self, intent, text: str) -> None:
        """(f1102) After a step that goes on beside somebody: a line that sat down with them and did some small thing as well has sat down."""
        from engine import operation
        if self.combat or self.halted or intent.kind not in READ_AS or not operation.stood():
            return
        pid, how = self.sits_with(self.acting, text, intent.target or "")
        if how == company.ALSO and self.company_of(self.acting).get("with") != pid:
            self.keep_company(self.acting, pid, quiet=False)

    def company_said(self, intent, text: str, asked: tuple[str, str]) -> None:
        """After a talk: a line that sat down as it spoke has, and one that said yes to staying (`asked`, asked_to_stay's before the talk) does,
        for as long as that sentence asked for, or (f1101) a few minutes when it named no length, or one no one could wait."""
        from engine import operation
        who, pid = self.acting, self.spoken_with()[0]
        if self.combat or self.halted or not pid or not operation.stood():
            return
        if self.sits_with(who, text, pid) == (pid, company.ALSO):
            self.keep_company(who, pid, quiet=False)
        elif asked[0] == pid and company.takes_up(self.words_said(intent, text), asked[1]):
            stated = clock.stated(asked[1], self.minutes) if clock.backs(asked[1]) == "length" else 0
            length = stated if stated and stated <= clock.wait_rule("longest_minutes") else company.R["minutes"]
            self.on_wait(intent.model_copy(update={"kind": "wait", "target": pid, "speech": ""}), text, length=length)
