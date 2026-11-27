"""The mentor in play: she comes over in Parth, finds out what you know of the guild, takes the player on a first contract, teaches
tracking and the fight, can be talked to throughout, and a troll that should not be there turns up. The rules and the state are in
engine/mentor.py; the fixed words are in data/world/mentor.yaml. Her free answers come from the model with a locked fact sheet, so
she can't invent a rule. The first hunt can't be lost: the player's health holds at 1."""
from engine import entities
from engine import actor, combat, encounters, inventory, mentor, money, pools, pulse, questions, regard, slots, voice_rules
from npc import authored
import config
import re
from llm.contracts import MentorLines, MentorReply, MentorSpeech
from llm.gateway import LLMError, generate
from ui import console

JOIN_WORDS = re.compile(r"\b(fee|pay|sign|register|join|enrol|enroll|silver|coin|coins)\b")      # at the clerk's desk, the player's business

M = mentor.M
NAME = mentor.NAME


class MentorActions:
    from scenes.intercepts import Intercept as _I
    INTERCEPTS = (_I("mentor_quoted", 60, "mentor_quoted_turn", "a line wholly in quotes said to her, as engine/addressing.py reads it",
                     kw=(("forms", False),)),
                  _I("mentor_named", 70, "mentor_named_turn", "any other line said to her, as engine/addressing.py reads it", kw=(("forms", False),)),
                  # (f841) said to her only by f841's forms: taken after every rule that took lines before, the leaving last of those
                  _I("mentor_quoted_late", 106, "mentor_quoted_turn", "a line wholly in quotes said to her only by f841's forms", kw=(("forms", True),)),
                  _I("mentor_named_late", 107, "mentor_named_turn", "any other line said to her only by f841's forms", kw=(("forms", True),)),
                  _I("mentor_hunt", 90, "mentor_go_hunt", "setting out for the hunt with her"))

    def mentor_view(self, text: str = ""):
        """Her view of the moment from the truth layer (engine/truth.py, f315): the same scene everyone reads, as she may know it - Parth's
        people by name, the board as it is, what the town has and lacks."""
        from engine import truth
        view = truth.scene_of(self).view(truth.MAREN, "maren").asking(text)                  # (f375) the streets when asked
        console.debug("truth view for Maren: " + ", ".join(f"{h.split(' (')[0].lower()} {len(l)}" for h, l in view.sections()))
        return view

    def mentor_label(self, who: str = "") -> str:
        """What her lines are shown under: her name once she has given it, and until then what you can see of her (f273). (f842) who:
        the character whose knowing it is, by id; none, the scene's own."""
        return NAME if self.knows_her_name(who or self.acting) else M["unnamed"]      # (f859) her record's regard for them

    def knows_her_name(self, who: str) -> bool:
        """(f859) Has the character `who` been given her name? Her record's regard for them says so (the remark sets it); for a save from
        before, the lesson's own mark (`introduced`) counts too."""
        nid = M["npc"]["id"]
        if self.store.npc_exists(nid) and regard.of(self.store.load_npc(nid), who).name_known:
            return True
        return bool(self.player_of(who).mentor.get("introduced"))

    def mentor_unplaced(self) -> bool:
        """(f859) The old flow's her stands beside a character only while her record stands in no place (doc 48 "Order"): there is
        none, it is in no place (npc/authored.py in_no_place), or she left alive at the old end (the campaign's mark, mentor.moved_on).
        Never once her record has died."""
        nid = M["npc"]["id"]
        if not self.store.npc_exists(nid):
            return True
        n = self.store.load_npc(nid)
        return authored.in_no_place(n) or (bool(n.gone) and mentor.moved_on_at(self.store) is not None)

    def mentor_show(self, speech: str, reply_to: str = "", gesture: str = "", who: str = "") -> None:
        """Her words on the page the way anyone else's are (f274): the narrator frames them with what she is doing as she speaks, a
        sentence or two before and after (scenes/world.py narrate_dialogue), under her label. Without the narrator, the words alone.
        (f374) Like anyone else's, a frame is the exception (f347): her first words, the first in each stage of the lesson in each place,
        and the first once she has stopped weighing a stranger. The first playthrough framed every line she said, thirty frames in half
        an hour, and her hands went to the pommel and her weight shifted in a third of them. (f847) who: the character she says it to
        (the acting one when none is named), whose knowing of her names her."""
        label = self.mentor_label(who)
        speech = speech.strip()
        introduced = self.knows_her_name(who or self.acting)
        moment = f"maren:{mentor.stage(self.player) or 'meeting'}:{introduced}"
        narrated = actor.prefs().dialogue and getattr(config, "VOICED_MENTOR", True) and not self.combat
        if narrated and moment in self.__dict__.setdefault("_framed_here", set()):         # (a new place clears it: scenes/world.py enter)
            g = voice_rules.short_gesture(gesture or "")
            console.npc_says(label, speech, g)
            self.remember_narration(f'{label}: "{speech}"', {"type": "says", "speaker": label, "speech": speech, "gesture": g})
            return
        if narrated:
            self._framed_here.add(moment)
            from llm.contracts import DialogueFrame
            from scenes import world_prompts as wp
            from scenes.voice import fresh
            looks = M["frame"]["looks"]
            manner = M["frame"]["manner_warm"] if introduced else M["frame"]["manner_cold"]
            doing = M["frame"]["doing"].get(mentor.stage(self.player) or "meeting", M["frame"]["doing"]["meeting"])
            others = [f"{self.seen_as(n)}: {n.activity}" for n in self.present][:5]
            from engine import reach                         # (f344) her own gear and the place's things; tense while she weighs a stranger
            within = reach.within("", self.place.type, carries=M["frame"].get("carries", []))
            moment = reach.moment(wary="" if introduced else M["frame"].get("wary", "she does not yet know whether the stranger is a bandit"),
                                  fight=bool(self.combat))
            try:
                frame = fresh("dialogue_frame", wp.DIALOGUE_SYSTEM,
                              wp.dialogue_request(self.time_label(), self.place, others, label, looks, doing, manner, not introduced,
                                                  reply_to or "(listening)", speech, gesture, False, self.recent_narration, M["frame"]["shows"],
                                                  reach=within, moment=moment, already=self.shown_lines(), in_view=self.in_view(),
                                                  why=["the first words between them" if not introduced else "a moment of her walking the player through the guild"],
                                                  who_is=entities.who_is_who(self, also=["maren"]),        # (f392)
                                                  exemplars=self.exemplars("narration")),
                              DialogueFrame, self.recent_narration, fields=("before", "after"), max_tokens=config.PROSE_MAX_TOKENS,
                              context={"speaker": [mentor.NAME, label, "the woman", "she"], "others": self.other_names(mentor.NAME), "speech": speech})
                before, after = frame.before, frame.after
                if not introduced:                            # she has not given her name: the frame must not either
                    before, after = (re.sub(r"\bMaren( Holt)?\b", "the woman", x) for x in (before, after))
                console.dialogue(before, label, speech, after)
                self.remember_narration(" ".join(t for t in (before, after) if t.strip()),
                                        {"type": "dialogue", "before": before, "speaker": label, "speech": speech, "after": after})
                return
            except LLMError:
                pass
        from engine import quirks
        console.say(speech, label, gesture=quirks.gesture_words(gesture, mentor.NAME, "she"), named=introduced)   # (f848) her label before her name

    def mentor_say(self, *parts, beat: str = "", reply_to: str = "", who: str = "") -> None:
        """Everything she says without being interrupted, as one block under one name: a line, a list of lines, or several of either.
        What she says is written for her; the model puts it in her own words for the moment, inside the limits the engine checks.
        Lines marked Fixed (the guild's rules and figures) and very short ones are said exactly as written. who: the character she says
        it to (the acting one when none is named), whose record her facts are read from."""
        out, written, words = [], [], {}
        for part in parts:
            for x in ([part] if isinstance(part, str) else list(part)):
                if x and str(x).strip():
                    out.append((str(x), isinstance(part, mentor.Fixed) or len(str(x).split()) < 5))
                    written.append(getattr(x, "source", "") or str(x))      # (f836) the line as written: a filled name never breaks a quote
                    words.update(getattr(x, "words", {}))
        if not out:
            return
        if getattr(config, "FREE_MENTOR", True) and not any(isinstance(part, mentor.Fixed) for part in parts) and sum(len(x.split()) for x, _ in out) >= 12:
            lines = [x for x, _ in out]
            as_written = " ".join(written)
            keep = list(dict.fromkeys(re.findall(r"#\w+", as_written) +
                                      [slots.put(q, words) for q in re.findall(r"(?<![A-Za-z])'([^']{3,60})'(?![A-Za-z])", as_written)]))
            if self.mentor_speak(lines, beat, must=keep, reply_to=reply_to, who=who):          # (f375) as many paragraphs, as long, as she needs
                return
        source = [x for x, fixed in out if not fixed]
        reply, voiced = self.mentor_voice(source, beat, reply_to, who) if source else ("", None)
        said, n = ([reply] if reply and voiced is not None else []), 0
        for x, fixed in out:
            if fixed or voiced is None:
                said.append(x)
            else:
                said.append(voiced[n])
                n += 1
        self.mentor_show("\n".join(said), reply_to, who=who)
        mentor.remember_said(self.player_of(who or self.acting), " ".join(said), at=self.mentor_at())

    def mentor_speak(self, points: list[str], beat: str, must=(), reply_to: str = "", ends: str = "", ends_question: bool = False,
                     ranks=None, who: str = "") -> bool:
        """She says this in her own paragraphs, not line by line: the points are what to cover, the must lines are said word for word, and
        the engine checks the facts. True if the model's speech was used; False means nothing was said and the written lines should be."""
        if not getattr(config, "VOICED_MENTOR", True):
            return False
        points = [str(x) for x in points if x and str(x).strip()]
        me = self.player_of(who or self.acting)                 # (f836) her facts are of the character she speaks to
        try:
            r = generate("mentor_speech", mentor.speech_system(me),
                         mentor.speech_request(me, self.place.name, beat, points, list(must), (reply_to or "").strip(), ends, minute=self.minutes),
                         MentorSpeech, temperature=0.8, max_tokens=config.PROSE_MAX_TOKENS, retries=1,
                         validation_context={"material": points, "must": list(must), "ends_question": ends_question, "ranks": ranks})
        except LLMError:
            return False
        self.mentor_show("\n\n".join(r.paragraphs), reply_to, who=who)
        mentor.remember_said(me, " ".join(r.paragraphs), at=self.mentor_at())
        return True

    def mentor_voice(self, source: list[str], beat: str, reply_to: str = "", who: str = "") -> tuple[str, list[str] | None]:
        """(her answer to what the player just said, the written lines in her words), or ("", None) to say them as written (a failed or
        refused answer never stops the scene)."""
        if not getattr(config, "VOICED_MENTOR", True):
            return "", None
        reply_to = (reply_to or "").strip()
        me = self.player_of(who or self.acting)                 # (f836) her facts are of the character she speaks to
        try:
            r = generate("mentor_voice", mentor.voice_system(me),
                         mentor.voice_request(me, self.place.name, beat, source, reply_to, minute=self.minutes),
                         MentorLines, temperature=0.8, max_tokens=config.PROSE_MAX_TOKENS, retries=1,
                         validation_context={"source": source, "want_reply": bool(reply_to)})
        except LLMError:
            return "", None
        return (r.reply if reply_to else ""), r.lines

    def mentor_settle(self, who: str = "") -> None:
        """The tutorial is over for the character `who` (the acting one when none): her record, the one the campaign holds (f857), keeps
        what she remembers of them, and (f382) she leaves Parth on the work the capital sent her to do; she is in no place, and the town
        hears she has gone. Once she has gone it does nothing."""
        from npc import authored
        me = self.player_of(who or self.acting)
        nid = M["npc"]["id"]
        npc = self.store.load_npc(nid) if self.store.npc_exists(nid) else authored.make(M["npc"], self.world)   # (f857) a save made before her record
        if npc.gone:
            return
        hall = mentor.hall_of(self.world) or me.location
        npc = mentor.lesson_ended(npc, me, self.minutes, self.store.meta.turn, hall)
        self.store.save_npc(npc)
        mentor.moved_on(self.store, self.world, npc, self.minutes)

    def mentor_journal_entry(self):
        """While the old flow carries the viewer's lesson her record is in no place, so the journal has her here, for a viewer given her
        name and only when her record's own entry is not listed for them (f859: one entry): (town, entry) or None."""
        me = self.player_of(self.acting)
        if mentor.stage(me) not in (*mentor.OLD_FLOW, "met") or not self.knows_her_name(self.acting):
            return None                                      # (f859) at `met` too: a save from before, her name kept by `introduced`
        nid = M["npc"]["id"]
        if self.store.npc_exists(nid):
            n = self.store.load_npc(nid)
            seen = regard.of(n, self.acting)
            if not authored.in_no_place(n) and seen.met and seen.name_known:
                return None                                  # (f859) her record's own entry is the one listed
        from engine import pulse
        town = pulse.town_of(self.world, M["gate"]["place"])
        return town, {"name": mentor.NAME, "role": "A-rank adventurer", "place": self.where_name(town) if town else "", "line": mentor.journal_text(me)}

    def mentor_look(self, interrupt: bool, said: str = "") -> None:
        """She notices the player and crosses to them. The narrator describes it from the facts about her; if the model fails or leaves out what
        matters (the sword, the crest), the written passage is used instead."""
        A = M["approach"]
        text = ""
        if getattr(config, "VOICED_MENTOR", True):
            from llm.contracts import Narration
            from scenes import world_prompts as wp
            from scenes.voice import fresh
            event = A["look_event"] + (" " + A["look_interrupt"] if interrupt else "")
            try:
                self.flush(self.last_text)
                r = fresh("narrate", wp.NARRATOR_SYSTEM,
                          wp.narration_request(self.time_label(), self.place, self.people_view(), event, (said or "").strip(), self.recent_narration, self.gear_line(),
                                               self.store.load_place(self.player.location).marks,
                                               exemplars=self.exemplars("narration"), in_view=self.in_view()),     # (f700)
                          Narration, self.recent_narration)
                text = r.text.strip()
            except LLMError:
                text = ""
            low = text.lower()
            if not (text and "greatsword" in low and ("crest" in low or "badge" in low) and " a " in f" {low} " and "maren" not in low):
                text = ""
        if text:
            self.mentor_narrate(text)
            self.remember_narration(text)
            return
        self.mentor_narrate(A["narrate"])
        if interrupt:
            console.narrate(A["interrupt"])

    def mentor_person(self):
        """She as one of the people here while the lesson runs (she is not an NPC of the world yet): (label, description, what she is doing) or None."""
        if not self.mentor_with_you() or self.combat:
            return None
        at_table = mentor.stage(self.player) == "board"
        return (self.mentor_label(self.acting), "(human) A broad-shouldered woman in her middle years in dark plate with gold detailing and a greatsword on her back, "
                             "an A-rank adventurer. Manner: warm and wry, self-assured, observant, gently teasing, with an obvious soft spot for newcomers.",
                "waiting at her table in the guild town" if at_table else "travelling with the player, keeping watch beside them")

    def mentor_in_party(self) -> bool:
        return any(m.get("story") == "maren" for m in self.player.party)

    def mentor_join_party(self, how: str = "") -> None:
        """She is in the party for the whole hunt, free. She sits out the wolves and fights in the troll fight after the first round."""
        if self.mentor_in_party():
            return
        lvl = max(1, self.player.character.level)
        self.party_service.join({"id": "npc_maren", "name": mentor.NAME, "role": "fighter", "level": M["troll_sheet"]["level_mentor"], "rank": "A", "blurb": "Maren Holt, an A-rank adventurer",
                                 "story": "maren", "tutorial": True, "free": True}, how="story")
        self.store.save_player(self.player)
        console.note(how or f"{self.mentor_label(self.acting)} joins your party. (Free: she is showing you how it works.)")   # (f859) as they know her

    def mentor_leave_party(self) -> None:
        if self.mentor_in_party():
            self.party_service.dismiss([m for m in self.player.party if m.get("story") == "maren"], how="home")
            self.store.save_player(self.player)

    def mentor_hire(self, text: str) -> bool:
        """'Hire Maren' at the guild hall, as practice: it costs nothing. True if this line was that."""
        import re
        if mentor.stage(self.player) not in ("board", "hunt") or self.combat or self.mentor_in_party():
            return False
        low = text.lower()
        if not re.search(r"\b(hire|recruit|take on|sign up|join (me|my party)|come with me|bring)\b", low):
            return False
        if not (mentor.named(text) or re.search(r"\b(you|me)\b", low)):
            return False
        self.mentor_join_party(f"You hire {self.mentor_label(self.acting)}, free of charge. She joins your party.")        # (f859) as they know her
        mentor.talked_to(self.player_of(self.acting))                 # (f840) the player's own "hire Maren": their last talk was to her
        taken = "they have already taken the wolf hunt from the board, so there is nothing left to take" if mentor.has_contract(self.player) else "they have not yet taken the wolf hunt from the board"
        self.mentor_say(M["board_step"]["hired"], beat=f"the player has hired you as practice for how hiring works, and you are in their party for the hunt; {taken}")
        return True

    def mentor_narrate(self, text: str) -> None:
        """Scene text written in several paragraphs: each is narrated on its own, so the window spaces them like any other passage. (f406)
        A paragraph that is all a quotation is her saying it, shown under her name ('"Good hunting."' was shown as narration)."""
        for para in str(text).strip().split("\n"):
            p = para.strip()
            if not p:
                continue
            spoken = re.fullmatch(r'["\u201c](.+)["\u201d]', p)
            if spoken:
                console.say(spoken.group(1).strip(), self.mentor_label())
            else:
                console.narrate(p)

    def mentor_in_town(self, who: str = "") -> bool:
        """In Parth or one of its parts, out of a fight and a delve: the character `who` (the acting one when none is named, f840)."""
        me = self.player_of(who or self.acting)
        p = self.world.places.get(me.location)
        return not self.combat and not me.delve and p is not None and not p.danger and M["gate"]["place"] in (p.id, p.parent)

    def mentor_with_you(self) -> bool:
        """Is she close enough to talk to? On the road with you, or at her table in Parth while she waits for you to join."""
        return self.mentor_with(self.acting)

    def mentor_with(self, who: str) -> bool:
        """(f840) mentor_with_you for the character `who`, read from their record alone: their stage, their delve, where they stand."""
        me = self.player_of(who)
        st = mentor.stage(me)
        if me.delve:
            return False
        if st in ("hunt", "harvest"):
            return self.mentor_unplaced()                  # (f859) one of her: only while her record stands nowhere
        return st == "board" and self.mentor_in_town(who) and self.mentor_unplaced()

    def mentor_seed(self):
        return self.store.meta.seed

    def mentor_line(self, key: str, seed, who: str = "") -> str:
        """(f836) A lesson's line for the character `who` (the acting one when none is named), its slots filled from their own record."""
        return mentor.line(self.player_of(who or self.acting), key, seed, minute=self.minutes)

    # ---------- talking to her ----------

    def mentor_talk(self, text: str, who: str = "") -> bool:
        """Anything the player says to her: the model answers as Maren from the engine's fact sheet. True if what they said meant they are
        ready to move on (the model's reading of it). who: the character speaking (the acting one when none is named)."""
        me = self.player_of(who or self.acting)                 # (f836) her facts, and what she remembers, are this character's
        text = (text or "").strip()
        reply, moves_on = "", False
        from engine import banter, quirks
        mine = [t for w, t in me.mentor.get("chat", []) if w == "Maren"]
        pm = me.mentor
        gesture = ""
        from engine import convo
        before = convo.find(pm, text)
        manner = "wryly; you are never unkind about anything painful"
        fix = ""
        view = self.mentor_view(text)
        for attempt in range(2):
            ctx = {"recent": convo.others_lately(mine, before), "gesture_state": quirks.gesture_state(pm, self.gesturers(pm)), "known": view.scene.known_words()}
            try:
                r = generate("mentor_chat", mentor.chat_system(),
                             mentor.chat_prompt(me, self.place.name, text, self.mentor_fight_facts(),
                                                unsaid=banter.unsaid_rule(mine, text) if not before else "",
                                                props=quirks.scene_props(None, self.place), leaned=quirks.leaned_on(pm),
                                                again=convo.again_fact(before) if before else "",
                                                again_how=convo.again_rule(manner) if before else "", fix=fix, truth_text=view.text(),
                                                minute=self.minutes),
                             MentorReply, temperature=0.8, max_tokens=config.PROSE_MAX_TOKENS, validation_context=ctx, relaxed_context=dict(ctx, recent=[] if before else mine[-1:]))
            except LLMError:
                topic = mentor.pick_topic(text)
                if topic:
                    reply = " ".join(mentor.topic_text(topic))
                break
            from engine import canon
            fix = canon.settle(mentor.read_claims(me, r.speech, text, self.minutes // 1440), attempt) or mentor.check_figures(text, r.speech)
            console.debug(f"talk -> Maren (stage {mentor.stage(me)!r}): moves_on={r.moves_on} topics={sorted(mentor.topics_in(text))}" + (f" redraft: {fix}" if fix else ""))
            if fix:
                if attempt == 1 and mentor.check_figures(text, r.speech):      # a rule she keeps getting wrong: the rule itself, as written
                    reply = " ".join(mentor.topic_text(mentor.pick_topic(text)))
                    break
                continue
            reply, gesture, moves_on = r.speech, r.gesture, r.moves_on
            break
        if reply:
            convo.record(pm, text, reply, self.minutes)
        reply = reply or M["chat"]["fallback"]
        self.mentor_show(reply, text, quirks.bare_gesture(" ".join((gesture or "").split()).rstrip("."), NAME), who=who)
        quirks.note_line(pm, gesture)
        mentor.remember_chat(me, text, reply)
        if (who or self.acting) == self.acting:
            self.store.save_player(me)
        else:
            self.store.save_player(me, who)                     # (f836) another character's record, under their own id (f736)
        return bool(moves_on)

    def mentor_fight_facts(self) -> str:
        """Who is in the fight and what is on them, so she can answer 'what does burning do?' about the thing the player is looking at."""
        if not self.combat:
            return ""
        f = self.combat.fight
        def line(x):
            states = ", ".join(f"{k} ({v} more round{'' if v == 1 else 's'})" if v < 99 else k for k, v in x.statuses.items())   # (f672)
            return f"{x.name} ({combat.condition(x)}{', ' + states if states else ''})"
        foes = "; ".join(line(e) for e in f.fighters if e.side == "enemy" and e.alive) or "none left"
        return f"round {f.round}. You: {line(f.player)}. Enemies: {foes}."

    FORMS = [NAME.lower(), NAME.split()[0].lower()]           # her name, whole and first, as addressing reads a name

    def mentor_addresses(self, text: str, who: str = "") -> list:
        """(f840) The clauses of the line said to someone, read by engine/addressing.py over the people here as the character `who` (the
        acting one when none is named) knows them, with her among them as "maren"."""
        from engine import addressing
        if (text or "").lstrip().startswith(("#", "/")):
            return []
        return addressing.addressed(text or "", {**self.addressees_here(who or self.acting), "maren": self.FORMS})

    def mentor_addressed(self, text: str, who: str = "") -> bool:
        """(f840) Is this line said to her? The one question, asked as the fight, the party, hiring and the leaving ask it: every clause
        the line says to someone is said to her alone. Never her name anywhere in the line, nor the shape of a quote. Whether she is here
        to hear it is the caller's (mentor_with)."""
        found = self.mentor_addresses(text, who)
        return bool(found) and all(a.who == ("maren",) for a in found)

    def mentor_at(self) -> int:
        """(f840) The line her words are said on, to tell the next line from a later one: in the tail the turn is already counted."""
        from engine import operation
        op = operation.current()
        # (f840) her words are said inside a line; said outside any, they would be stamped with the next line's number
        return self.store.meta.turn - (1 if op is not None and op.kind == "tail" else 0)

    def mentor_wants_talk(self, intent, text: str, who: str = "") -> bool:
        """Is this line, said as talk, meant for her? (f840) The one the reader names stands, she among them. Else the line is hers when
        all it says to anyone it says to her. A talk that names no one and says nothing to anyone: hers when the player's last talk was
        to her; else the open partner's; else hers when she spoke on the line just before; else the talk's own rule (on_talk: the one
        last spoken to, else the first one here), she one of those here and first only when nobody else is. (f847) who: the character
        whose line it is (the acting one when none is named)."""
        who = who or self.acting
        if not self.mentor_with(who):
            return False
        target = intent.target if intent.target not in ("", "none", "null") else ""
        if target == "maren":
            return True
        if target and (any(n.id == target for n in self.present) or self.hire_by_id(target) or self.store.npc_exists(target)):
            return False
        found = self.mentor_addresses(text, who)
        if found:
            return all(a.who == ("maren",) for a in found)
        m = self.player_of(who).mentor
        if mentor.talked_last(self.player_of(who)):
            return True
        if self.partner:
            return False
        if m.get("spoke_at") == self.store.meta.turn - 1:
            return True
        return not self.present

    # ---------- the steps ----------

    def mentor_tick(self, ids=None, approach: bool = True) -> None:
        """After every action: has the next step come due? (f859) First where she is, the campaign's (mentor_place); then, on a typed
        line's tail (`approach`), her approach to every character here she may come over to (mentor_comes_over); then the acting
        character's own step. `ids`: the characters of the scene (characters()) when none are handed."""
        ids = [c.id for c in self.characters()] if ids is None else list(ids)
        self.mentor_place(ids)
        self.mentor_known(ids)
        came = self.mentor_comes_over(ids) if approach else []
        if self.acting not in came:                        # (f859) approached this tail: her record stays beside them for her words
            self.mentor_step(self.acting)

    def mentor_step(self, who: str) -> None:
        """The old flow's next step for the character `who`, from `met` on. (f859) At `met`, the badge: her record out of its place and
        the old flow carries her from the signing (mentor_joined), or from the hunt already taken (mentor_taken)."""
        me = self.player_of(who)
        st = mentor.stage(me)
        if st in ("", "done") or self.combat or me.delve:
            return
        m = me.mentor
        if st == "met":
            if me.guild_rank and self.mentor_in_town(who):
                self.mentor_take_out()
                if mentor.has_contract(me):
                    self.mentor_taken()                    # (f859) the posting taken at `met`: she is put in the party as at `board`
                else:
                    self.mentor_joined(announce=False, lead=M["joined"]["speech"][0])
            return
        if st == "board":
            if mentor.has_contract(me):
                self.mentor_taken()
            elif self.mentor_in_town(who) and not self.partner:
                self.mentor_remind(who)
            return
        if st == "harvest":
            if self.mentor_in_town(who) and not self.partner:
                self.mentor_return()
            return
        if st == "hunt" and me.location == M["hunt"]["place"] and not m.get("briefed") and not m.get("found"):
            self.mentor_brief()

    def mentor_characters(self, ids) -> list:
        """(f859) Every character of the campaign, by record: the scene's own as the scene holds them (their stage is saved at the tail's
        end), then the rest from the save."""
        got = {}
        for cid in [self.acting, *ids]:
            if cid not in got:
                got[cid] = self.player_of(cid)
        for p in self.store.characters():
            got.setdefault(p.character.id, p)
        return list(got.values())

    def mentor_place(self, ids) -> None:
        """(f859) Where her record stands, the campaign's, each tail: out of its place while any character is at a stage the old flow
        carries (doc 48 "Order"); back at the hall when none is; and, standing where no character stands, gone back to the hall."""
        nid = M["npc"]["id"]
        if not self.store.npc_exists(nid):
            return
        npc = self.store.load_npc(nid)
        if npc.gone:
            self.mentor_released(ids)
            return
        them = self.mentor_characters(ids)
        if any(mentor.stage(p) in mentor.OLD_FLOW for p in them):
            if npc.location:
                self.mentor_take_out(npc)
            return
        hall = mentor.hall_of(self.world)
        if hall and npc.location != hall and (not npc.location or not any(p.location == npc.location for p in them)):
            self.mentor_put(npc, hall)                     # she stays while they stay, then goes to the hall

    def mentor_released(self, ids) -> None:
        """(f859) Her record gone (left, or dead): a character at `met` is released (doc 48 "After"): stage `done`, her posting dropped,
        the ordinary board, no line."""
        for cid in dict.fromkeys([self.acting, *ids]):
            me = self.player_of(cid)
            if mentor.stage(me) == "met":
                me.mentor.pop("posting", None)
                mentor.set_stage(me, "done")
                self.mentor_save(cid)

    def mentor_known(self, ids) -> None:
        """(f859) A character at stage "" she has already met (a talk begun without her approach: her record's regard has `met`) is not
        approached as a stranger: at `met`, or at `board` with a badge by the signing's own step, with no passage, row or remark."""
        nid = M["npc"]["id"]
        if not self.store.npc_exists(nid):
            return
        npc = self.store.load_npc(nid)
        for cid in dict.fromkeys([self.acting, *ids]):
            me = self.player_of(cid)
            if mentor.stage(me) or me.mentor.get("never") or me.mentor.get("skipped") or not regard.of(npc, cid).met:
                continue
            if me.guild_rank:
                self.mentor_signed(cid)
            else:
                mentor.set_stage(me, "met")
            self.mentor_save(cid)

    def mentor_save(self, cid: str) -> None:
        """(f859) A character's record saved under its own id (f836)."""
        me = self.player_of(cid)
        if cid == self.acting:
            self.store.save_player(me)
        else:
            self.store.save_player(me, cid)

    def mentor_put(self, npc, place_id: str) -> None:
        """(f859) Her record moved to a place, and the scene's people made right in the same operation."""
        was = npc.location
        pulse.move_npc(self.store, npc, place_id)
        self.mentor_moved(npc, was)

    def mentor_take_out(self, npc=None) -> None:
        """(f859) Her record taken out of its place (engine/pulse.py take_out) while the old flow carries her, the scene made right."""
        nid = M["npc"]["id"]
        npc = npc if npc is not None else (self.store.load_npc(nid) if self.store.npc_exists(nid) else None)
        if npc is None or not npc.location:
            return
        was = npc.location
        pulse.take_out(self.store, npc)
        self.mentor_moved(npc, was)

    def mentor_moved(self, npc, was: str) -> None:
        """(f859) The people here after her record moved: gone from here, the talk with her ends without a word (she has not left the
        page: the old flow stands her there, or nobody was with her); come here, she is among them."""
        here = self.player_of(self.acting).location
        if was != here and npc.location != here:
            return
        if npc.location != here:
            if self.partner is not None and self.partner.id == npc.id:
                self.end_conversation()
            if self.last_spoken == npc.id:
                self.last_spoken = None
            self.residents = [n for n in self.residents if n.id != npc.id]
        self.reread_here()
        self.refresh_present()

    def mentor_may_approach(self, who: str) -> bool:
        """(f859) May she come over to the character `who` now: one she may approach (mentor.may_appear), in Parth or a part of it, out
        of a fight and a delve."""
        me = self.player_of(who)
        p = self.world.places.get(me.location)
        if self.store.npc_exists(M["npc"]["id"]) and regard.of(self.store.load_npc(M["npc"]["id"]), who).met:
            return False                                   # (f859) met already: no stranger's approach (mentor_known)
        return self.mentor_in_town(who) and mentor.may_appear(me, self.minutes, me.location, p.parent if p else None)

    def mentor_comes_over(self, ids) -> list:
        """(f859) Her one approach (doc 48 beat 1), at the end of a typed line, while she is about and free and the one here is not in
        the middle of a talk: she comes over once to every character standing together whom she may approach (bring_over), the remark
        hers to write from E1 with her name; F1 only where its words are true (no badge on any of them, not in the hall). Each is at
        `met` on their own record, or at `board` with a badge, the posting made as at the signing. The ids approached."""
        nid = M["npc"]["id"]
        if self.combat or self.partner is not None or not self.store.npc_exists(nid):
            return []
        npc = self.store.load_npc(nid)
        if not mentor.about_and_free(npc, self.minutes, self.world):
            return []
        may = [cid for cid in ids if self.mentor_may_approach(cid)]
        if not may:
            return []
        at = self.player_of(may[0]).location
        them = [cid for cid in may if self.player_of(cid).location == at]
        fact, fallback = mentor.meeting_lines(self.player_of(them[0]), self.world.places[at].type, [self.player_of(c) for c in them[1:]])
        self.bring_over(nid, them[0], brief=M["approach"]["look_event"], fact=fact, gives_name=True, fallback=fallback,
                        say=M["meeting"]["arrived"], also=them[1:])
        for cid in them:
            me = self.player_of(cid)
            if me.guild_rank:
                self.mentor_signed(cid)
            else:
                mentor.set_stage(me, "met")
            self.mentor_save(cid)
        return them

    def mentor_signed(self, who: str) -> None:
        """(f859) What the signing does for the engine, without her words (mentor_joined): the hunt posted for the character `who`, the
        places she reminded them in cleared, stage `board`; or `hunt` when they hold it already."""
        me = self.player_of(who)
        if mentor.has_contract(me):
            me.mentor.pop("posting", None)
            mentor.set_stage(me, "hunt")
            me.mentor.update({"briefed": False, "found": False})
            return
        me.mentor["posting"] = mentor.make_contract(self.minutes)
        me.mentor.update({"waited": 0, "waited_at": "", "reminded": []})
        mentor.set_stage(me, "board")

    def mentor_remind(self, who: str) -> None:
        """(f840) Her reminder that the hunt is on the board, for the character `who`: once in a place, after the lines she waits there
        (mentor.yaml board_step.remind_after, counted from arriving), and never in the guild hall, where the board is. The places she has
        said it in are that character's own (mentor.reminded), capped from data; at the cap she says it no more this stage."""
        me = self.player_of(who)
        m = me.mentor
        told = m.setdefault("reminded", [])
        place = self.world.places.get(me.location)
        if m.get("waited_at") != me.location:                # (f840) the wait is the place's: arriving anywhere begins it again
            m["waited_at"], m["waited"] = me.location, 0
        if me.location in told or len(told) >= mentor.reminded_cap() or (place is not None and place.type == "guild"):
            return
        m["waited"] = m.get("waited", 0) + 1
        if m["waited"] < int(M["board_step"]["remind_after"]):
            return
        told.append(me.location)
        self.mentor_say(mentor.line_from(me, M["board_step"]["waiting"], self.minutes), who=who,
                        beat="the player has not yet taken the wolf hunt from the board; nudge them to do so")

    def mentor_intercept(self, text: str) -> bool:
        """The first thing the player does in Parth: she steps into their path and whatever they meant to do waits. True if she did."""
        if text.lstrip().startswith(("#", "/")) or self.combat or self.player.delve or mentor.stage(self.player):
            return False
        asked = self.store.load_question() or {}
        if asked.get("kind") == "mentor" and (asked.get("data") or {}).get("actor", self.acting) == self.acting:
            return False                                     # (f846) her question to this character stands: she is there already
        if self.partner or not self.mentor_in_town() or not mentor.may_appear(self.player, self.minutes, self.player.location, self.place.parent):
            return False
        self.mentor_approach(interrupt=True, said=text)
        return True

    def mentor_approach(self, interrupt: bool = False, said: str = "") -> None:
        """(f461) She steps over and asks what brings them to Parth, and the question ends the line. The meeting goes on from answer to
        answer (on_answer_mentor: the stages first, proof, know, sure, lecture and waiting), each of her questions ending the line it is
        asked in, until she walks them to the hall (mentor_escort) or lets them go. Her words at every stage are the ones the meeting had
        when it read the keyboard in the middle of a turn (f273, f279, f276); only the turns are new, so a player can quit on any of her
        questions and find it asked again when they come back, and a recording of the meeting is main inputs only."""
        A = M["approach"]
        self.mentor_look(interrupt, said)
        self.mentor_say(A["ask_first"], beat="you have just walked up to an armed stranger with no guild badge, and you ask what brings them to Parth", )                     # her first words are spoken, in her colour, under her name
        self.mentor_ask("first", A["ask_first"])

    PROOF_QUESTION = "So tell me: where did you come by that, and what do you do for a living?"

    def mentor_ask(self, stage: str, question, **data) -> None:
        """(f461) One of her questions ends the line; the next line is its answer, read by on_answer_mentor at `stage`. The question is kept
        under her label for the re-ask when a save opens on it (scenes/world.py run); "" when her last paragraph was the question."""
        q = question if isinstance(question, str) else " ".join(str(x) for x in question)
        self.ask_next("mentor", q, show=False, speaker=self.mentor_label(), stage=stage, actor=self.acting, **data)   # (f846) whose it is

    def on_answer_mentor(self, asked: dict, text: str):
        """(f461) The line after one of her questions is hers, whatever it says, as every line of the meeting was when it read the keyboard:
        the stage it answers carries her on. True always: the meeting takes the line."""
        d = asked["data"]
        if d.get("actor", self.acting) != self.acting:          # (f846) her question to another character: theirs still, the line read as new
            self.store.save_question({**asked, "data": {k: v for k, v in d.items() if k != "letting"}})
            return False
        row = questions.deed_row(asked)
        leaves = questions.leaves_alone(text) if isinstance(row, list) and "deed" not in row else ""
        if leaves:
            self.store.clear_question()                     # (f846) a leaving said of her: she lets them by on the words
            self.mentor_let_by(asked, self.acting)
            self.let_go = "mentor"                          # (f846) her question went: the row says so
            return leaves == "alone"                        # (f846) with a way after it, the line goes on to the turn and the going is tried
        self.said_aloud(None, text or "")                        # (f825) what the answer said aloud, decided once for what she keeps
        getattr(self, f"mentor_stage_{d['stage']}")((text or "").strip(), d)
        return True

    def claims_mentor(self, asked: dict, text: str) -> bool:
        """(f833) A line that opens on the player's own doing that is still hers, before the turn's rule lets her question go: going on,
        going to her hall, her name, talk (PartyActions.SAYING, Listening.SPEAKING), a gesture (Listening.GESTURE), or her subjects
        by their words (mentor.topics_by_words: joining, ranks, the board). The code's own word tests: no model, no embedder."""
        low = " ".join((text or "").lower().split()).strip(" .!?,;:\"'")
        if self.mentor_addressed(text, self.acting):
            return True                                               # (f846) a line she is called in ("go to the market, Maren") is hers first
        if re.search(r"\bfollow", low) or re.search(r"\bwith (?:you|her|me|us)\b", low):
            return True                                               # (f846) following her, or going with her: on with her, hers
        going, to_hall = self.mentor_going(text)
        if going:                                                     # (f833) going is hers only to her hall, or on with her: never "I go north"
            return to_hall or "go on" in low or (len(low.split()) <= 3 and low.endswith("go"))   # (f846) "Fine, go"
        return (mentor.wants_to_go_on(text) or mentor.named(text) or bool(self.SAYING.match(low))
                or bool(self.SPEAKING.search(text or "")) or bool(self.GESTURE.search(text or ""))
                or bool(mentor.topics_by_words(text) & {"joining", "ranks", "board"}))

    def on_let_go_mentor(self, asked: dict):
        """(f833) A line that lets her question go (questions.yaml deed): she lets them go as she does when they walk out on her (_mentor_wait),
        and the line is read in the same turn. A member is not told to get signed in: she only walks off, and finds them on a later line
        (mentor_tick). (f846) At a stage whose row lets only a going and a command go (her first two, which ask what the player does): a
        going is a walk-off (mentor_let_by); a command that goes nowhere ("check my pack") lets that line go only, and her question stands
        for the next. False: no dropped line."""
        row = questions.deed_row(asked)
        first_two = isinstance(row, list) and "deed" not in row
        self.store.save_question({**asked, "data": {**(asked.get("data") or {}), **({"letting": ""} if first_two else {})}})   # (f846) she stands
        self.letting = {"text": self.last_text, "asked": asked, "at": self.player_of(self.acting).location}   # (f846) settled by the turn
        return False

    def settle_mentor(self, asked: dict, due: dict) -> bool:
        """(f846) Her question let go, settled by the turn (scenes/world.py let_go_spent), inside the operation in hand. At her first two,
        by what happened: the acting character stands in another place than the one she asked in, so she lets them by (mentor_let_by);
        else nothing, and her question stands, asked again after the line (mentor_tick). From her third on she lets them go as when they
        walk out on her (_mentor_wait, f833). True when settled."""
        row = questions.deed_row(asked)
        first_two = isinstance(row, list) and "deed" not in row
        if first_two and self.player_of(self.acting).location == due.get("at"):
            return False                                    # (f846) nobody left: she is still standing there
        now = self.store.load_question() or {}
        if now.get("kind") == "mentor" and (now.get("data") or {}).get("actor", self.acting) == self.acting:
            self.store.clear_question()                     # (f846) hers, still standing; a question the line itself asked since is left
        if first_two:
            self.mentor_let_by(asked, self.acting)
            return True
        self._mentor_wait(M["approach"], say=not self.rank)
        return True

    def mentor_let_by(self, asked: dict, who: str) -> None:
        """(f846) The character `who` walked off at her first two questions (the owner, 2026-11-25: "she will stay a stranger", and she
        does not stop them again): one line of narration (mentor.yaml approach.let_by), nothing said by her, no name given. Her lesson is
        over for them (stage done: no second stop, no lesson, no hunt with her), and the mark is in their own record for a later way back."""
        me = self.player_of(who)
        console.narrate(mentor.line_from(me, M["approach"]["let_by"], self.minutes))
        me.mentor["walked_off"] = (asked.get("data") or {}).get("stage", "")
        mentor.set_stage(me, "done")
        if who == self.acting:
            self.store.save_player(me)
        else:
            self.store.save_player(me, who)                  # (f846) another character's record, under their own id (f736)

    def mentor_stage_first(self, answer: str, d: dict) -> None:
        """What brings them to Parth: whatever they say, an armed stranger with no badge gets her cold, pointed question first (f273)."""
        A = M["approach"]
        c = self.player.character
        if answer:
            mentor.remember_chat(self.player, answer, "")
        from engine import items
        weapon = c.equipment.get("main_hand")
        wname = items.base_of(weapon).name.lower() if weapon else ""
        gear = A["info_weapon"].format(weapon=wname) if weapon else A["info_no_weapon"]
        beat_p = "you are sizing up an armed stranger; you are cold and guarded, giving nothing away, and whatever they said about why they are in Parth has not yet shown you whether they are a bandit"
        probe = [gear, *(A["info_probe_badged"] if self.rank else A["info_probe_unbadged"])]
        if not self.mentor_speak(probe, beat_p, reply_to=answer, ends_question=True, ends="the last paragraph asks the one pointed question"):
            self.mentor_say(A["speech_unbadged"][2:4] if not self.rank else A["speech_badged"], self.PROOF_QUESTION, reply_to=answer, beat=beat_p)
        self.mentor_ask("proof", self.PROOF_QUESTION, pressed=0)

    def mentor_stage_proof(self, proof: str, d: dict) -> None:
        """Where they came by the weapon and what they do. A question back, a hostile word or nothing at all is no answer: still cold, she
        presses, up to three times (f279); then, or on an answer that settles her, the cold goes out of her (mentor_thaw)."""
        A = M["approach"]
        if proof:
            mentor.remember_chat(self.player, proof, "")
        pressed = d.get("pressed", 0)
        if pressed < 3:
            if mentor.asks_back(proof):                         # (f846) a question back only when the whole line asks
                beat_q = "the stranger answered your question with a question of their own; you are still cold: give them a word or two, no name and nothing about yourself, and put your question to them again"
                if not self.mentor_speak(A["info_probe_question"], beat_q, reply_to=proof, ends_question=True, ends="the last paragraph puts your question again"):
                    self.mentor_say("Someone who asks the questions in this town. I asked first: where did you come by that, and what do you do?", beat=beat_q, reply_to=proof)
                return self.mentor_ask("proof", self.PROOF_QUESTION, pressed=pressed + 1)
            if self.mentor_read(proof)[1] or not proof:
                beat_q = "the stranger's answer did not settle you; still cold, press them once more"
                if not self.mentor_speak(A["info_probe_again"], beat_q, reply_to=proof, ends_question=True, ends="the last paragraph presses them once more"):
                    self.mentor_say("That is not much of an answer. Are you a bandit, or not?", beat=beat_q, reply_to=proof)
                return self.mentor_ask("proof", self.PROOF_QUESTION, pressed=pressed + 1)
        self.mentor_thaw(proof)

    def mentor_thaw(self, proof: str) -> None:
        """Satisfied they are no bandit: the cold goes out of her, she gives her name, and asks how well they know the guild."""
        A = M["approach"]
        c = self.player.character
        from engine import items
        weapon = c.equipment.get("main_hand")
        if weapon:
            weapon_line = mentor.text(A["weapon_line"]).format(weapon=items.base_of(weapon).name.lower())     # "a lute", not "a crude ash lute"
        else:
            weapon_line = mentor.text(A["no_weapon_line"])
        beat_a = ("the stranger has answered you and you are satisfied they are no bandit; the cold goes out of you, you react to what they said with your dry warmth, introduce yourself, and ask how well they know the guild")
        info = [*(A["info_thaw_badged"] if self.rank else A["info_thaw_unbadged"]), A["info_ask_know"]]
        self.player.mentor["introduced"] = True                 # from here her lines carry her name (f273)
        if not self.mentor_speak(info, beat_a, reply_to=proof, ends_question=True, ends="the last paragraph asks how well they know the guild (its ranks and the contract board)"):
            intro = [line.format(weapon_line=weapon_line) for line in A["speech_intro"] if line.strip() != "{weapon_line}" or weapon_line]
            badge = A["speech_badged"] if self.rank else A["speech_unbadged"]
            self.mentor_say(intro, badge, A["ask_know"], reply_to=proof, beat=beat_a)
        self.store.save_player(self.player)
        self.mentor_ask("know", A["ask_know"])

    def mentor_stage_know(self, know: str, d: dict) -> None:
        """How new they are to the guild: a yes is checked once more; anything else gets the walkthrough."""
        A = M["approach"]
        if know:
            mentor.remember_chat(self.player, know, "")
        if mentor.says_yes(know):
            self.mentor_say(A["ask_sure"], beat="they say they know the guild; you check once more", reply_to=know)
            return self.mentor_ask("sure", A["ask_sure"], know=know)
        self.mentor_lecture_chunk(0, know)

    def mentor_stage_sure(self, sure: str, d: dict) -> None:
        """Two yeses skip the tutorial and she leaves them to it; a doubt after a yes gets the walkthrough all the same."""
        A = M["approach"]
        if sure:
            mentor.remember_chat(self.player, sure, "")
        if mentor.says_yes(sure):
            self.mentor_say(A["skip_leave"], beat="they know the guild, so you wish them well and leave them to it", reply_to=sure)
            self.mentor_narrate(A["skip_narrate"])
            self.player.mentor["skipped"] = True
            mentor.set_stage(self.player, "done")
            self.store.save_player(self.player)
            return
        self.mentor_lecture_chunk(0, d.get("know", sure))

    HOSTILE = r"\b(i am|i'm|im|yes)\b.*\bbandit|\brob(bed|bing)?\b|\bkill you\b|\bmind your own\b|\bnone of your\b|\bsteal|\bthreat|\bshut up\b|\bget lost\b|\bback off\b"

    def mentor_read(self, said: str) -> tuple[bool, bool]:
        """(settled, hostile): does what the stranger said put her at ease, and is it hostile. The model reads it; if it cannot, a plain
        fallback: hostile words are hostile, a word or two is not an answer, anything else settles her."""
        said = (said or "").strip()
        if not said:
            return False, False
        if getattr(config, "VOICED_MENTOR", True):
            from llm.contracts import StrangerRead
            try:
                r = generate("stranger_read", M["approach"]["read_system"], f'MAREN ASKED: what brings you to Parth, and what do you do?\nTHE STRANGER SAID: "{said[:300]}"',
                             StrangerRead, temperature=0.1, max_tokens=60, retries=1)
                return (r.settled and not r.hostile), r.hostile
            except LLMError:
                pass
        hostile = bool(re.search(self.HOSTILE, said.lower()))
        return (not hostile and len(said.split()) > 2), hostile

    def mentor_lecture_steps(self) -> list:
        """The guild, a piece at a time: (facts, beat, must, ends) for each piece. (f302) The board is shown at the hall itself (board_step),
        not lectured on in the street; (f294) joining is no lesson of its own: she takes them to sign in."""
        A = M["approach"]
        return [([*A["info_chunk_ranks"], A["lesson_ranks"]], "you tell a newcomer, warmly, how the guild's ranks go", [], A["info_chunk_after"])]

    def mentor_lecture_chunk(self, k: int, reply: str) -> None:
        """(f461) Piece k of the lecture, in her words, ending the line on her question (mentor_stage_lecture reads the answer); past the
        last piece, the closing: she will take them to the hall and help them get registered, and they may ask anything first, and she
        waits (mentor_stage_waiting). The ranks are checked rank by rank (engine/mentor.py check_speech ranks:) rather than recited word
        for word (f275)."""
        A = M["approach"]
        steps = self.mentor_lecture_steps()
        if k < len(steps):
            facts, beat, must, ends = steps[k]
            flat = [str(x) for part in facts for x in ([part] if isinstance(part, str) else part) if str(x).strip()]
            if not self.mentor_speak(flat, beat, must=must, reply_to=reply, ends=ends):
                self.mentor_say(*facts, reply_to=reply, beat=beat)
            return self.mentor_ask("lecture", "", k=k)
        fee = money.words(mentor.G["joining_fee"])
        flat = [x.format(fee=fee) for x in (A["info_chunk_end"] if not self.rank else A["info_chunk_end_member"])]
        if not self.mentor_speak(flat, "you have finished explaining the guild; you will take them to the hall and help them get registered, and they may ask you anything first",
                                 must=[fee] if not self.rank else [], reply_to=reply,
                                 ends="invites questions; it does not tell them what to say or type"):
            self.mentor_say(M["guild_talk"]["ask_anything"].format(fee=fee) if not self.rank else flat, beat="you have finished explaining the guild and will take them to the hall", reply_to=reply)
        self.mentor_ask("waiting", "", tries=0)

    def mentor_stage_lecture(self, text: str, d: dict) -> None:
        """The answer to a piece of the lecture: 'go on' and the like take the next piece; a question is answered before she goes on (f270);
        anything else (a nod, a remark, a move) is answered inside the next piece (f276); a line that means they are making for the hall
        cuts the rest short, and she goes with them."""
        k = d.get("k", 0)
        if text:
            mentor.remember_chat(self.player, text, "")
        if mentor.wants_to_go_on(text):
            return self.mentor_lecture_chunk(k + 1, "")
        if mentor.is_question(text):
            if self.mentor_talk(text):
                return self.mentor_escort()
            return self.mentor_lecture_chunk(k + 1, "")
        if self.mentor_talk_means_go(text):
            return self.mentor_escort()
        self.mentor_lecture_chunk(k + 1, text)

    def mentor_stage_waiting(self, text: str, d: dict) -> None:
        """The lesson has run its course and she waits for them to ask, or to make a move (f276): 'go on', or a line that means they are
        ready, takes them to the hall; a question or a remark she answers in her own voice (f270), up to eight lines, then she takes them."""
        tries = d.get("tries", 0) + 1
        if mentor.wants_to_go_on(text) or self.mentor_goes_to_hall(text) or self.mentor_talk(text) or tries >= 8:   # (f833) her hall, as claimed
            return self.mentor_escort()
        self.mentor_ask("waiting", "", tries=tries)

    READY_WORDS = r"step|let'?s go|lets go|get going|i'?m ready|lead the way|take me"   # (f846) her own beside GO_WORDS, f833's "step" kept
    HALL_WORDS = r"inside|hall|guild|clerk|register|sign"        # (f833) the hall's own words, apart from the filler (in, on, go) below

    def mentor_talk_means_go(self, text: str) -> bool:
        """Does this line, said while she is explaining the guild, mean they are making for the hall? (f488) No second whole call to read
        it: anything else she answers (mentor_lecture_chunk), as one call does. (f846) By f833's test alone (mentor_goes_to_hall): a going
        word with the hall's own words or name; "go to the market" never took to her hall."""
        return self.mentor_goes_to_hall(text)

    def mentor_going(self, text: str) -> tuple[bool, bool]:
        """(f833) (a line of going, going to her hall): a going word; and the hall's own words or the hall's name (the gate place's guild hall)."""
        import re as _re
        from engine import candidates
        low = (text or "").lower()
        from engine import actions
        if not (actions.GO_WORDS.search(low) or _re.search(rf"\b({self.READY_WORDS})\b", low)):    # (f846) the one list of going words
            return False, False
        hall = self.world.places.get(mentor.hall_of(self.world) or "")
        return True, bool(_re.search(rf"\b({self.HALL_WORDS})\b", low)) or (hall is not None and candidates.names_in(low, hall.name))

    def mentor_goes_to_hall(self, text: str) -> bool:
        """(f833) Plainly going to her hall (mentor_going)."""
        return self.mentor_going(text)[1]

    def mentor_escort(self) -> None:
        """She walks them to the guild hall herself, sees them signed into the register, and shows them the board there."""
        from llm.contracts import ActionIntent
        E = M["escort"]
        A = M["approach"]
        G = mentor.G
        was_member = bool(self.rank)
        self.mentor_say(E["member_say"] if was_member else E["say"], beat="you say you will walk them to the guild hall yourself")
        hall = mentor.hall_of(self.world)
        found = self.world.path(self.player.location, hall) if hall else None
        if not found:
            self._mentor_wait(A)
            return
        console.narrate(E["walk"].strip())
        self.advance_quiet(max(1, found[1]))
        self.enter(hall)
        self.narrate(f"The player walks into {self.place.name} with Maren Holt, a broad woman in plate with a greatsword on her back, at their "
                     "side. Describe the hall and the people in it. Maren does not speak in this passage.")
        if not self.rank:
            if not self.clerk_here():
                self.mentor_say(E["closed"], beat="the guild hall clerk is not in, so you tell them to come back when it is open and sign in then")
                self._mentor_wait(A, say=False)
                return
            if self.player.character.coins < G["joining_fee"]:
                self.mentor_say(E["short"], beat="they cannot afford the joining fee, so you tell them to earn it and come back")
                self._mentor_wait(A, say=False)
                return
            clerk = self.clerk_here()
            self.mentor_clerk_exchange(clerk)
            from engine import banter as _bn
            manner = {"warm": "the clerk was kind to them", "cold": "the clerk was cold and rude to them and you put the clerk in their place",
                      "neutral": "the clerk was businesslike"}[_bn.manner(clerk)]
            fee = money.words(G["joining_fee"])
            beat = f"{manner}; now the register is out and you turn to the newcomer: it is their turn to pay the fee of {fee} and sign, and they may ask you anything first"
            if not self.mentor_speak([E["your_turn"].format(fee=fee)], beat, must=[fee]):
                self.mentor_say(E["your_turn"].format(fee=fee), beat=beat)
            mentor.set_stage(self.player, "sign")         # (f271) the player pays and signs themselves, or asks first; mentor_tick carries on
            self.store.save_player(self.player)
            return
        self.mentor_joined(announce=False, lead=[] if was_member else M["joined"]["speech"][0])

    def _mentor_wait(self, A, say: bool = True) -> None:
        """Could not do it today: she says where to go and waits in town."""
        if say:
            self.mentor_say(A["close"], beat="you tell them where to go to sign in at the guild hall, and that you will wait")
        console.narrate(A["leave"])
        mentor.set_stage(self.player, "invite")
        self.store.save_player(self.player)

    def mentor_spoken_to(self, text: str, who: str, forms: bool = True) -> bool:
        """(f840) Is the line of the character `who` hers to take ahead of the reader? She is with them (mentor_with), it is said to her
        (mentor_addressed), and it is only words, as a line to a hire is (words_only), with no step put to her; setting out on the hunt
        is the hunt's. Its handlers hand it the acting character."""
        if not self.mentor_with(who) or self.combat or not self.mentor_addressed(text, who):
            return False
        found = self.mentor_addresses(text, who)
        if found.by_forms and not forms:
            return False                                     # (f841) said to her only by f841's forms: taken after every rule that took lines before
        if not self.words_only(text, found, who) or self.mentor_sets_out(text, who):
            return False
        said = " ".join(a.said for a in found)
        if "?" not in said and self.TALK_ACTIONS.search(said):
            return False                                     # (f840) a step put to her ("Maren, let's search for wolves"): the reader reads it
        return True

    def mentor_quoted_turn(self, text: str, forms: bool = True) -> bool:
        """A line said to her (mentor_spoken_to) that is wholly in quotes: she is told the words inside them."""
        said = text.strip()
        if not (len(said) > 2 and said[0] in "\"\u201c" and said[-1] in "\"\u201d"
                and said.count(chr(34)) + said.count("\u201c") + said.count("\u201d") == 2 and self.mentor_spoken_to(said, self.acting, forms)):
            return False
        from engine import clock
        self.advance(clock.TALK_MINUTES)
        self.said_aloud(None, text)                              # (f825) decided once: its quoted words
        self.mentor_talk(said[1:-1].strip())
        return True

    def mentor_named_turn(self, text: str, forms: bool = True) -> bool:
        """Any other line said to her (mentor_spoken_to): she is told the line."""
        if not self.mentor_spoken_to(text, self.acting, forms):
            return False
        from engine import clock
        self.advance(clock.TALK_MINUTES)
        self.said_aloud(None, text)                              # (f825) decided once, for what she keeps of it
        self.mentor_talk(text)
        return True

    def mentor_go_hunt(self, text: str) -> bool:
        """With the hunt taken, 'let's go' (or naming the Greywood and a going word) sets out, whatever the interpreter makes of it."""
        from llm.contracts import ActionIntent
        if not self.mentor_sets_out(text, self.acting):
            return False
        self.on_move(ActionIntent(kind="move", destination=M["hunt"]["place"], summary=text), text)
        return True

    def mentor_sets_out(self, text: str, who: str) -> bool:
        """Does the line of the character `who` set out on the hunt with her (mentor_go_hunt)? Read only, from their record (f840)."""
        import re
        from engine import addressing
        me = self.player_of(who)
        if mentor.stage(me) != "hunt" or self.combat or me.location == M["hunt"]["place"] or not self.mentor_in_town(who):
            return False
        low = text.lower()
        going = re.search(r"\b(head|go|walk|travel|set (out|off)|off to|let'?s go|lets go|let us go|get going|(i am|i'm|im|we are|we're|am i|are we|are you) ready)\b", low)
        if not going or not ("greywood" in low or (mentor.named(text) or re.search(r"\blet'?s\b|\bready\b", low))):
            return False
        forms = self.mentor_addresses(text, who).by_forms           # (f841) said to another only by f841's forms: the hunt keeps the line
        if not forms and any(a.who != (addressing.PARTY,) and "maren" not in a.who for a in self.mentor_addresses(text, who)):
            return False                                             # (f840) said to someone else here: theirs, as the reader reads it
        if re.search(r"\bwhen\b|\bwill (it|he|she|they)\b|\bready (yet|by|for)\b", low) and "greywood" not in low and "let" not in low:
            return False
        if "greywood" not in low:
            if re.search(r"\b(first|before|later|not yet|afterwards|after that)\b", low):      # "let's go to the market first" is not the hunt
                return False
            from engine import candidates, mapview
            town = mapview.top_of(self.world, me.location)
            if any(candidates.names_in(low, p.name) for pid, p in self.world.places.items()          # a line naming another place is a trip there
                   if pid != M["hunt"]["place"] and mapview.top_of(self.world, pid) != town):
                return False
        return True

    def mentor_joined(self, announce: bool = True, lead=None) -> None:
        """They are in the guild. She tells them where the hunt is posted and waits for them to take it themselves."""
        J = M["joined"]
        B = M["board_step"]
        if announce:
            console.narrate(J["narrate"].strip() if self.place.type == "guild" else mentor.at(J, "narrate", self.place.type).strip())
        if mentor.has_contract(self.player):                  # they took the hunt from the board before she came to find them
            self.player.mentor.pop("posting", None)
            mentor.set_stage(self.player, "hunt")
            self.player.mentor.update({"briefed": False, "found": False})
            self.store.save_player(self.player)
            self.mentor_say(J["speech"][0] if announce else [], lead or [], B["already"], B["go"], beat="they have already taken the wolf hunt from the board; you are ready to go")
            return
        self.mentor_say(J["speech"][0] if announce else [], lead or [], B["explain"], beat="they have signed into the guild; you tell them to take the wolf hunt from the board, which is the only contract on it, and that you will wait until they have")
        self.player.mentor["posting"] = mentor.make_contract(self.minutes)
        self.player_of(self.acting).mentor.update({"waited": 0, "waited_at": "", "reminded": []})     # (f840) no place told yet this stage
        mentor.set_stage(self.player, "board")
        self.store.save_player(self.player)

    def mentor_taken(self) -> None:
        """The hunt is in their hands: now she walks with them."""
        B = M["board_step"]
        self.player.mentor.pop("posting", None)
        for k in ("reminded", "waited_at"):
            self.player_of(self.acting).mentor.pop(k, None)                  # (f840) the places told go with the stage
        mentor.set_stage(self.player, "hunt")
        self.player.mentor.update({"briefed": False, "found": False})
        self.store.save_player(self.player)
        if not self.mentor_in_party():
            self.mentor_join_party(f"{self.mentor_label(self.acting)} falls in beside you and joins your party for the hunt. (Free.)")   # (f859)
        self.mentor_say(B["taken"], B["go"], beat="they have taken the wolf hunt; you tell them where the Greywood is and that you will keep pace")

    # ---------- tracking and the wolves ----------

    def mentor_brief(self) -> None:
        """Arriving in the Greywood: how to find what you are hunting."""
        console.narrate(M["arrive"]["narrate"].strip())
        self.mentor_say(self.mentor_line("track", self.mentor_seed()), beat="you teach them to track wolves by searching the ground")
        self.player.mentor["briefed"] = True
        self.store.save_player(self.player)

    def mentor_search(self) -> bool:
        """The first search in the Greywood finds the wolves, as she taught. True if this search was the one."""
        m = self.player.mentor
        if mentor.stage(self.player) != "hunt" or self.player.location != M["hunt"]["place"] or m.get("found") or self.combat:
            return False
        if not m.get("briefed"):
            self.mentor_brief()
        self.advance(encounters.E["search_minutes"])
        m["found"] = True
        self.mentor_wolves()
        return True

    def mentor_wolves(self) -> None:
        from scenes.combat_scene import CombatScene
        H = M["hunt"]
        if not mentor.has_contract(self.player):
            q = mentor.make_contract(self.minutes)
            self.player.quests.append(q)
            from engine import obligations                                  # (f481) Maren's contract, held like any other
            obligations.open_(self.store, "contract", "maren", self.acting, q["title"], self.minutes, terms={"quest": q["id"]}, key=str(q["id"]))
        console.narrate(M["arrive"]["found_narrate"].strip())
        self.mentor_say(self.mentor_line("found", self.mentor_seed()), beat="the wolves have been found and are coming")
        creature = self.world.bestiary[H["creature"]]
        level = max(1, self.player.character.level)
        foes = [combat.fighter_from_creature(creature, level, "normal", f"e{i}", name=f"wolf {i + 1}") for i in range(H["count"])]
        for f in foes:
            f.yields_at = 0                       # these wolves fight to the end: the hunt is for killing all three
            f.behaviors = {**f.behaviors, "fearless": 1}          # ...and a pack that loses heart is still a wolf the hunt has not killed
        scene = CombatScene.begin(self, creature, foes, M["arrive"]["fight_how"], told=M["arrive"]["found_narrate"].strip(),   # (f672) told once
                                  prepare=lambda fight: setattr(fight, "mentor", True))          # (f847) hers from its first showing
        self.combat = scene
        self.store.save_combat(scene.to_json())
        self.mentor_say(mentor.Fixed([self.mentor_line("yours", self.mentor_seed())]),               # (f847) approved: said as written, first
                        beat="the wolves are on them; you tell them this fight is theirs alone and you step in only if they are dying")
        self.mentor_say(self.mentor_line("start", self.mentor_seed()), beat="the wolves are on them; you tell them how to fight")

    def mentor_round(self, scene) -> None:
        """After each round of the scripted fight: the draught, the floor, and the lessons."""
        f = scene.fight
        if f.mentor_troll:
            if f.over or not f.mentor_in:
                return
            C = M["troll_combat"]
            if f.mentor_phase >= 1 and "hurt" not in f.mentor_beats:              # the blow landed on her: tell them to use a draught on her
                f.mentor_beats.append("hurt")
                if not any(i.good == M["hunt"]["potion"] for i in self.player.character.inventory):
                    self.to_pack(inventory.make_good(M["hunt"]["potion"]))
                    console.note(C["hurt_potion"])
                self.mentor_say(mentor.Fixed(C["hurt"]), beat="the troll's blow has landed on you and you are hurt; you tell the player to give you a healing draught, which costs them no turn")
            elif f.mentor_phase >= 2 and "orders" not in f.mentor_beats:         # she guarded them: now how to give a companion an order
                f.mentor_beats.append("orders")
                self.mentor_say(mentor.Fixed(C["orders"]), beat="you stood guard over the player for a round; you tell them how to give a companion an order, such as 'Maren, attack the troll', which costs no turn")
            elif "orders" in f.mentor_beats and not f.mentor_struck and f.mentor_stalls > 0 and f.mentor_ally.order != "focus":
                self.mentor_say(mentor.Fixed(C["orders_again"]), beat="the player has not yet ordered you to attack the troll")
            return
        if not f.mentor or f.over:
            return
        p = f.player
        seed = self.mentor_seed()
        if f.mentor_saved and "floor" not in f.mentor_beats:
            f.mentor_beats.append("floor")
            self.mentor_say(self.mentor_line("floor", seed), beat="the player was nearly killed; you caught them before they fell and give them a draught")
            if not any(i.good == M["hunt"]["potion"] for i in self.player.character.inventory):
                self.to_pack(inventory.make_good(M["hunt"]["potion"]))
                console.note(M["lessons"]["floor_potion"])
            return
        if "first_blood" not in f.mentor_beats and p.hp < p.max_hp and f.enemies():
            f.mentor_beats.append("first_blood")
            self.to_pack(inventory.make_good(M["hunt"]["potion"]))
            console.note("Maren tosses you a healing draught.")
            self.mentor_say(self.mentor_line("first_blood", seed), beat="the player has been hurt; you tossed them a healing draught and tell them to drink it")
        elif "steady" not in f.mentor_beats and "first_blood" in f.mentor_beats and f.round >= 3 and len(f.enemies()) >= 2:
            f.mentor_beats.append("steady")
            self.mentor_say(self.mentor_line("steady", seed), beat="the fight is going on; you steady them")

    def mentor_refuse(self, kind: str, who: str = "") -> None:
        """Running and taming are not on offer in the first hunt, and neither is talking to the wolves. who: the character who tried (the
        acting one when none is named). (f847) kind "fight": she was asked to fight the wolves for them."""
        if kind == "fight":
            self.mentor_say(mentor.Fixed([self.mentor_line("no_fight", self.mentor_seed(), who)]),     # (f847) approved: as written
                            beat="the player asked you to fight the wolves for them; you will not, the hunt is theirs", who=who)
            return
        if self.combat and self.combat.fight.mentor_troll:
            self.mentor_say(mentor.line_from(self.player_of(who or self.acting), M["troll_combat"]["no_talk" if kind in ("talk", "tame") else "no_run"], self.minutes),
                            beat="the player tried something that cannot be done against the troll", who=who)
            return
        self.mentor_say(self.mentor_line("no_talk" if kind in ("talk", "tame") else "no_run", self.mentor_seed(), who),
                        beat="the player tried to run from or talk to the wolves; you tell them it cannot be done on this hunt", who=who)

    # ---------- after the fight ----------

    def mentor_fight_over(self, outcome: str, fight) -> None:
        if not getattr(fight, "mentor", False):
            return
        if getattr(fight, "mentor_troll", False):
            if outcome == "victory":
                self.mentor_after_troll()
            return
        if outcome == "victory":
            self.mentor_wolves_down()
        else:
            self.player.mentor["found"] = False            # however it ended, another search starts the hunt again

    def mentor_wolves_down(self) -> None:
        """The last wolf drops and the fight is over. She tells them to skin the wolves; the troll comes when that is done."""
        beat = "the three wolves are dead; you tell the player to skin and butcher them, and that you will keep watch"
        fact, line, must = self.mentor_opening("wolves")
        if not self.mentor_speak([*M["skin"]["info"], *([fact] if fact else [])], beat, must=["skin the wolves", *must],
                                 ends="the last paragraph tells them to skin the wolves and that you will keep watch"):
            self.mentor_say(M["skin"]["speech"], *([line] if line else []), beat=beat)
        mentor.set_stage(self.player, "harvest")
        self.player.mentor["troll_done"] = False
        self.store.save_player(self.player)
        self.show_exits()

    def mentor_skinned(self) -> None:
        """The wolves are skinned, and the troll arrives just as the last hide comes away."""
        pm = self.player.mentor
        if mentor.stage(self.player) != "harvest" or pm.get("troll_done") or pm.get("troll") or self.combat or self.player.location != M["hunt"]["place"]:
            return
        self.mentor_troll()

    def mentor_troll(self) -> None:
        """A troll comes out of the trees: a real fight, with its level and health on the pane. Maren is in it from the start. Its blow lands on
        her and she asks for a draught; she guards the player for a round and says how a companion is given an order; then, the order given,
        she ends it with a blow that is rolled, recorded and shown like any other."""
        from scenes.combat_scene import CombatScene
        T = M["troll"]
        C = M["troll_combat"]
        S = M["troll_sheet"]
        console.narrate(T["narrate_arrive"].strip())
        self.mentor_say(T["speech_before"][0], beat="you are keeping watch while the player skins the wolves, and a troll, which should not be this far south, has come out of the trees; you are shocked and about to step in front of the player")
        foe = mentor.troll_fighter("engaged")
        creature = self.world.bestiary[S["creature"]]

        def prepare(fight):
            fight.mentor = True
            fight.mentor_troll = True
            fight.no_rewards = True
            m = mentor.maren_fighter()
            fight.mentor_ally = m
            combat.enters(fight, m)
            troll = next(iter(fight.enemies()), None)
            if troll is not None:
                from engine import battlefield as bf
                bf.engage(fight, m, troll)
            fight.mentor_in = True
            fight.mentor_hurt_line = C["hurt_narrate"]
            fight.mentor_guard_line = C["guard_narrate"]
            fight.mentor_strike_line = C["strike_narrate"].format(weapon=S["weapon_title"])
            for e in fight.enemies():
                e.always_miss = True

        self.player.mentor["troll"] = True
        scene = CombatScene.begin(self, creature, [foe], C["how"], prepare=prepare, told=T["narrate_arrive"].strip())
        self.combat = scene
        console.narrate(C["join_narrate"])
        self.store.save_combat(scene.to_json())

    def mentor_after_troll(self) -> None:
        """The troll is down. She says her piece and waits for the walk back to Parth."""
        T = M["troll"]
        console.narrate(T["aftermath"])
        beat = "you have just killed the troll; you speak of it and of the world growing more dangerous, and say you will walk back to Parth together. No advice or warnings"
        fact, line, must = self.mentor_opening("troll")
        if not self.mentor_speak([*M["harvest"]["info"], *([fact] if fact else [])], beat, must=["Parth", *must],
                                 ends="the last paragraph says you will walk back to Parth together to get them paid"):
            self.mentor_say(M["troll_combat"]["after_speech"], T["speech_after"], *([line] if line else []), M["harvest"]["speech"], beat=beat)
        self.player.mentor["troll"] = False
        self.player.mentor["troll_done"] = True
        mentor.set_stage(self.player, "harvest")
        self.store.save_player(self.player)
        self.show_exits()

    def mentor_return(self) -> None:
        """Back in Parth: she sends them to the clerk with the contract and goes about her business."""
        r = M["return"]
        console.narrate(r["narrate"].strip())
        beat = "you are back in Parth; you tell them to hand the contract in at the guild hall and say goodbye"
        fact, line, must = self.mentor_opening("return")
        if not self.mentor_speak([*r["info"], *([fact] if fact else [])], beat, must=["guild hall", *must]):
            self.mentor_say(*([line] if line else []), r["speech"], beat=beat)
        console.narrate(r["leave"])
        self.mentor_leave_party()
        self.mentor_settle(self.acting)
        mentor.set_stage(self.player, "done")
        self.store.save_player(self.player)
