"""The mentor in play (docs/design/87_maren_a_mentor.md): she comes over in Parth, goes along on the first contract, stands by the wolves,
fights the troll, and stays some days at the guild house after. She is one of the people here, spoken to as anyone is. What is hers alone
goes through one door, mentor_event: something has happened beside her, and she hands over what is due at it and has the first thing to say
of it that is true. What and when is in data/world/mentor.yaml and engine/mentor.py. Neither of the lesson's two fights is lost or left."""
from engine import along, battlefield, clock, combat, encounters, entities, figures, ground_words, inventory, memory, mentor, noticing, presence, public_identity, pulse, regard
from engine.facts import decided
from engine.names import cap_first
from npc import authored, unasked
from ui import console

M, ID = mentor.M, mentor.ID


class MentorActions:

    # ---------- where she is, and who with ----------

    def mentor_label(self, who: str) -> str:
        """What her lines are shown under to the character `who` (f842): her name once she has given it, and until then what you can see of
        her (f273)."""
        return mentor.NAME if self.knows_her_name(who) else M["unnamed"]

    def knows_her_name(self, who: str) -> bool:
        """(f859) Has the character `who` been given her name? Her record's regard for them says so (the remark sets it)."""
        her = self.mentor_record()
        return her is not None and regard.of(her, who).name_known

    def mentor_record(self):
        """(f1056) Her record: the scene's own while she is here, so that what is written on it is what the scene saves next; None when the
        campaign has none."""
        here = next((n for n in (*self.present, *self.residents) if n.id == ID), None)
        return here or (self.store.load_npc(ID) if self.store.npc_exists(ID) else None)

    def mentor_beside(self, who: str) -> bool:
        """(f862) Is she there with the character `who`, as anyone is (engine/presence.py): about and awake, or going along with them?"""
        return any(n.id == ID for n in presence.people_for(self, who))

    def mentor_along(self) -> str:
        """(f1056) The character she goes along with, or waits for, by id; "" for none."""
        row = self.store.load_entity(along.ref_of(ID))
        return "" if row is None or entities.final(row) else row.owner

    def mentor_free(self) -> bool:
        """(f1056) Could she go along with a character: is she still in the story, and with none already?"""
        her = self.mentor_record()
        return her is not None and not her.gone and not self.mentor_along()

    def mentor_board(self, hall: str) -> bool:
        """(f1056) Does the board of this guild hall hold only her posting for the acting character (mentor.board_hers)?"""
        return mentor.board_hers(self.player_of(self.acting), self.mentor_free(), hall == mentor.hall_of(self.world))

    def mentor_together(self, who: str) -> list[str]:
        """(f1056) The character `who`, then every other of the scene's who stands with them at the same step: they take the lesson
        together (doc 48)."""
        def at(cid):
            return self.player_of(cid).location, mentor.stage(self.player_of(cid))
        return [who, *(c.id for c in self.characters() if c.id != who and at(c.id) == at(who))]

    def mentor_wood(self, who: str) -> bool:
        """(f1056) Is the character `who` with her in the wood of the hunt, between the taking and leaving it with the troll dead? Nothing is
        met there by chance then, and a search finds the lesson's own next thing."""
        me = self.player_of(who)
        return (mentor.stage(me) in mentor.WALKS and me.location == M["hunt"]["place"] and not me.mentor.get("out")
                and self.mentor_beside(who))

    def catches(self, who: str) -> str:
        """(f1056) Who holds the floor of a fight that begins here for the character `who`, by id: hers in any fight in that wood."""
        return ID if self.mentor_wood(who) else ""

    def mentor_doing(self) -> dict[str, str]:
        """(f1056) What she is at while she goes along with the acting character, by her id (engine/doings.py assign). Home again in the guild
        house with the troll dead, she does what she does of a day."""
        me = self.player_of(self.acting)
        home = me.mentor.get("troll_done") and me.location == mentor.hall_of(self.world)
        if home or self.mentor_along() != self.acting or not self.mentor_beside(self.acting):
            return {}
        return {ID: mentor.doing(me, self.combat.fight if self.combat else None, self.company_of(self.acting).get("with") == ID)}

    # ---------- the one door ----------

    def mentor_event(self, event: str, who: str, also=(), **brought) -> bool:
        """(f1056) Something has happened to the character `who`, and to those `also` with them, that she may have a word for: `event` is one
        of engine/mentor.py EVENTS, `brought` its words. Beside them, she hands each what is due at it, and the first thing she has to say of
        it is noted (remark_due). Elsewhere nothing happens, and what was due waits for the next event it fits. True when she speaks."""
        if not self.mentor_beside(who):
            return False
        handed = [self.mentor_gives(event, cid, **brought) for cid in (who, *also)]
        moment = self.mentor_moment(event, (who, *also), **brought, handed=handed[0])
        if moment is not None:
            self.remark_due(ID, moment, of=who, also=also)
        return moment is not None

    def mentor_moment(self, event: str, ids, **brought):
        """(f1054) What she says unasked at `event` to the characters `ids`, who stand together, or None (engine/mentor.py moment_of)."""
        her, them = self.mentor_record(), [self.player_of(cid) for cid in ids]
        seen = regard.of(her, public_identity.face_of(self, ids[0]))
        return mentor.moment_of(mentor.true_of(event, seen, her, self.world, self.minutes, *them, **brought), her.label(ids[0]), seen, them[0])

    def mentor_gives(self, event: str, who: str, **brought) -> str:
        """(f1056) The first thing due to the character `who` at this event that they have not had (mentor.yaml gives), theirs from here on and
        told on their own page. Its id, "" for none."""
        her, me = self.mentor_record(), self.player_of(who)
        seen, given = regard.of(her, public_identity.face_of(self, who)), me.mentor.get("given", [])
        true = mentor.true_of(event, seen, her, self.world, self.minutes, me, **brought)
        row = unasked.pick(M["gives"], true, given)
        if row is None:
            return ""
        me.mentor["given"] = [*given, row["id"]]
        slots = mentor.slots_of(true, her.label(who), seen, me)
        if who == self.acting:
            console.note(unasked.fill(row["note"], slots))
        if row["item"] == "keepsake":
            self.to_keys(mentor.keepsake(me, self.minutes), who)
            me.mentor["keepsake"] = slots["animal"]
            self.mentor_keeps(who, "paid", animal=slots["animal"])
        else:
            self.to_pack(inventory.make_good(row["item"]), who=who)
        self.mentor_save(who)
        return row["id"]

    def mentor_keeps(self, who: str, what: str, **slots) -> None:
        """(f1056) She keeps a thing the character `who` did, on her own record as it happens (mentor.yaml remembers)."""
        her = self.mentor_record()
        memory.keep(her, unasked.fill(M["remembers"][what], {"them": "{them}", **slots}), day=clock.day(self.minutes), minute=self.minutes,
                    turn=self.store.meta.turn, subject=public_identity.face_of(self, who), importance=2)
        self.store.save_npc(her)

    def mentor_stays(self, why: str) -> None:
        """(f1056) The day her stay in the town ends: so many from now by `why` (mentor.yaml stays), a later one left standing."""
        her = self.mentor_record()
        pulse.stay_for(her, M["stays"][why], self.minutes)
        self.store.save_npc(her)

    def mentor_stays_open(self) -> None:
        """(f1056) No day ends her stay while she is out with somebody."""
        her = self.mentor_record()
        her.stays_until = 0
        self.store.save_npc(her)

    # ---------- after every action ----------

    def mentor_tick(self, approach: bool = True) -> None:
        """After every action: has the next step come due? (f859) First where she is, the campaign's (mentor_place); then, on a typed
        line's tail (`approach`), her approach to every character here she may come over to (mentor_comes_over); then each character's own
        step."""
        ids = [c.id for c in self.characters()]
        self.mentor_place(ids)
        self.mentor_known(ids)
        came = self.mentor_comes_over(ids) if approach else []
        for cid in ids:
            if cid not in came:                            # (f859) approached this tail: her words of it are due
                self.mentor_step(cid)

    def mentor_step(self, who: str) -> None:
        """The next step of the character `who`, from `met` on: (f862) a badge gained other than by signing here (mentor_signing) moves them on
        without words; (f1056) so does their contract's last wolf killed without her; and each place they come to is an event, once for
        all who come to it together."""
        me = self.player_of(who)
        st = mentor.stage(me)
        if not st:
            return
        if st == "met" and me.guild_rank and self.mentor_in_town(who):
            self.mentor_signed(who)
            self.mentor_save(who)
        elif st == "hunt" and mentor.has_contract(me) and not mentor.owed(me):
            mentor.set_stage(me, "harvest")
            self.mentor_save(who)
        came = [cid for cid in self.mentor_together(who) if self.player_of(cid).mentor.get("at") != me.location]
        if who not in came:
            return
        for cid in came:
            self.player_of(cid).mentor["at"] = me.location
            self.mentor_save(cid)
        if not self.combat:                                # come upon in a fight, there is no coming in to speak of
            self.mentor_event("hall" if me.location == mentor.hall_of(self.world) else "arrived", who, came[1:])

    def mentor_characters(self, ids) -> list:
        """(f859) Every character of the campaign, by record: the scene's own as the scene holds them (their stage is saved at the tail's
        end), then the rest from the save."""
        got = {cid: self.player_of(cid) for cid in ids}
        for p in self.store.characters():
            got.setdefault(p.character.id, p)
        return list(got.values())

    def mentor_place(self, ids) -> None:
        """(f859) Where her record stands, the campaign's, each tail: (f1056) wherever going along has her (engine/along.py); beside a character
        while they stay; else back at the hall. Gone, she has no part in anyone's lesson."""
        her = self.mentor_record()
        if her is None:
            return
        if her.gone:
            for cid in ids:
                if mentor.stage(self.player_of(cid)) in ("met", "board", *mentor.WALKS):
                    self.mentor_over(cid)
            return
        hall = mentor.hall_of(self.world)
        if hall and her.location != hall and not self.mentor_along() and not any(p.location == her.location for p in self.mentor_characters(ids)):
            self.mentor_put(her, hall)

    def mentor_over(self, who: str) -> None:
        """(f1056) The lesson of the character `who` is over without her: her posting is off the board, and a contract of hers they hold is one
        like any other."""
        me = self.player_of(who)
        me.mentor.pop("posting", None)
        mentor.set_stage(me, "done")
        self.mentor_save(who)

    def mentor_known(self, ids) -> None:
        """(f859) A character at stage "" she has already met (a talk begun without her approach: her record's regard has `met`) is not
        approached as a stranger: at `met`, or at `board` with a badge by the signing's own step, with no passage, row or remark."""
        her = self.mentor_record()
        if her is None or her.gone:
            return
        for cid in ids:
            me = self.player_of(cid)
            if not regard.of(her, cid).met:
                continue
            if not (mentor.stage(me) or me.mentor.get("never") or me.mentor.get("skipped")):
                self.mentor_met(cid)
            elif not her.stays_until and mentor.stage(me) not in mentor.WALKS and not self.mentor_along():
                self.mentor_stays("met")

    def mentor_met(self, who: str) -> None:
        """(f859) The character `who` has met her: at `met`, or with a badge at `board`, her hunt posted as at the signing. (f1056) Her stay in the
        town is dated from it."""
        if self.player_of(who).guild_rank:
            self.mentor_signed(who)
        else:
            mentor.set_stage(self.player_of(who), "met")
        self.mentor_save(who)
        self.mentor_stays("met")

    def mentor_save(self, cid: str) -> None:
        """(f859) A character's record saved under its own id (f836)."""
        me = self.player_of(cid)
        if cid == self.acting:
            self.store.save_player(me)
        else:
            self.store.save_player(me, cid)

    def mentor_put(self, npc, place_id: str) -> None:
        """(f859) Her record moved to a place, and the scene's people made right in the same operation: gone from here, the talk with her ends
        without a word (nobody was with her); come here, she is among them."""
        was, here = npc.location, self.player_of(self.acting).location
        pulse.move_npc(self.store, npc, place_id)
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

    # ---------- she comes over, and they sign ----------

    def mentor_in_town(self, who: str) -> bool:
        """Is the character `who` in Parth or a part of it, out of a fight and a delve (f840)?"""
        me = self.player_of(who)
        p = self.world.places.get(me.location)
        return not self.combat and not me.delve and p is not None and not p.danger and M["gate"]["place"] in (p.id, p.parent)

    def mentor_may_approach(self, who: str) -> bool:
        """(f859) May she come over to the character `who` now: one she has not met (mentor_known) and may approach (mentor.may_appear), in
        Parth or a part of it, out of a fight and a delve."""
        return not regard.of(self.mentor_record(), who).met and self.mentor_in_town(who) and mentor.may_appear(self.player_of(who))

    def mentor_comes_over(self, ids) -> list:
        """(f859) Her one approach (doc 48 beat 1), at the end of a typed line, while she is about and free and the one here is not in
        the middle of a talk: she comes over once to every character standing together whom she may approach (bring_over), with what she
        then says (f1054) and her name. The ids approached."""
        if self.combat or self.partner is not None or not self.mentor_free() or not mentor.about_and_free(self.mentor_record(), self.minutes, self.world):
            return []
        may = [cid for cid in ids if self.mentor_may_approach(cid)]
        them = [cid for cid in may if self.player_of(cid).location == self.player_of(may[0]).location]
        moment = self.mentor_moment("approach", them) if them else None
        if moment is None:
            return []
        self.bring_over(ID, them[0], brief=M["approach"]["look_event"], moment=moment, gives_name=True, say=M["meeting"]["arrived"], also=them[1:])
        for cid in them:
            self.mentor_met(cid)
        return them

    def mentor_signed(self, who: str) -> None:
        """(f859) What the signing does for the engine, without her words: the hunt posted for the character `who`, stage `board`."""
        me = self.player_of(who)
        me.mentor["posting"] = mentor.make_contract(self.minutes)
        mentor.set_stage(me, "board")

    def mentor_signing(self, who: str) -> None:
        """(f862) The character `who` has signed the register (doc 48 beat 2): at `met`, the engine's half (mentor_signed), and she has her say
        if she is there. Signed outside her town, the stage stays `met` and the tick moves it, without words, once they are back in it."""
        if mentor.stage(self.player_of(who)) == "met" and self.mentor_in_town(who):
            self.mentor_signed(who)
            self.mentor_save(who)
            self.mentor_event("signed", who)

    # ---------- the hunt is taken, and she goes along ----------

    def mentor_taking(self, who: str, contract: dict) -> None:
        """(f1056) The character `who` has taken this contract off a guild's board with the lesson still ahead of them. Hers, and she free to
        go: she is with them from here on (engine/along.py), come over from wherever in the town she was, and those who stand with them at
        the same step take the lesson with them. Any other work, or hers with her out with somebody: they have started without her."""
        me = self.player_of(who)
        if mentor.stage(me) not in ("met", "board"):
            return
        if not (contract.get("mentor") and self.mentor_free()):
            self.mentor_over(who)
            return
        them = self.mentor_together(who)
        for cid in them:
            self.player_of(cid).mentor.pop("posting", None)
            mentor.set_stage(self.player_of(cid), "hunt")
            self.mentor_save(cid)
        if not self.mentor_beside(who):
            her = self.mentor_record()
            console.note(M["meeting"]["arrived"].format(label=cap_first(her.label(who))))
            if her.location != me.location:
                self.mentor_put(her, me.location)
        self.begin_going_along(who, ID, [M["gate"]["place"], M["hunt"]["place"]], mentor.hall_of(self.world))
        self.mentor_stays_open()
        self.mentor_event("taken", who, them[1:])

    def mentor_left(self, who: str, place_id: str) -> None:
        """(f1056) The character `who` goes from where they stand to this place, the troll dead: the wood they leave is a wood like any other
        again, and the guild house they leave without her."""
        me = self.player_of(who)
        if place_id == me.location or mentor.stage(me) != "harvest" or not me.mentor.get("troll_done"):
            return
        if me.location == M["hunt"]["place"]:
            me.mentor["out"] = True
        elif me.location == mentor.hall_of(self.world) and self.mentor_along() == who:
            self.end_going_along(who, ID)

    def mentor_paid(self, who: str) -> None:
        """(f1056) The character `who` has handed her hunt in and been paid, with everyone who stands beside them at the same step: the lesson is
        over. She goes along with them no longer, and stays in the town some days yet. (With her gone she saw nobody through, and the
        lesson ends as it does without her: mentor_over.)"""
        if mentor.stage(self.player_of(who)) not in mentor.WALKS or self.mentor_record().gone:
            return
        them = self.mentor_together(who)
        for cid in them:
            self.player_of(cid).mentor["paid"] = self.minutes
            mentor.set_stage(self.player_of(cid), "done")
            self.mentor_save(cid)
        if (owner := self.mentor_along()) in them:
            self.end_going_along(owner, ID)
        self.mentor_stays("done")
        self.mentor_event("paid", who, them[1:])

    def mentor_letter(self, text: str) -> None:
        """(f1058) Once she has left the town, her letter to the acting character is found last in the input that has them in its guild house,
        as a remark is said last: an operation of its own, its call asked outside it. That it lies there is read from the records, so one whose
        finding does not stand is found at the next."""
        who = self.acting
        if self.mentor_letter_waits(who):
            self.asked_operation("letter", text, lambda op: self.mentor_letter_found(who), world=True)

    def mentor_letter_waits(self, who: str) -> bool:
        """(f1058) Has she left the character `who`, whom she saw through, a letter that is still to be found, and do they stand where it lies?"""
        me = self.player_of(who)
        return (mentor.seen_through(me) and "letter" not in me.mentor.get("given", []) and not self.combat
                and me.location == mentor.hall_of(self.world) and bool(self.mentor_record().gone) and pulse.left_alive(self.store, ID))

    def mentor_letter_found(self, who: str) -> None:
        """(f1058) The character `who` reads it where it lies, and it is theirs, with the draught that stands on it. One who never had her name
        has it from what she signed."""
        her, me = self.mentor_record(), self.player_of(who)
        letter = mentor.letter_to(me, regard.of(her, public_identity.face_of(self, who)), her, self.world)
        words = console.as_shown("narrate", self.letter_of(her, who, letter))
        page = f"{M['letter']['found']}\n\n{words}"
        console.narrate(page)
        self.remember_receipt({"type": "narration", "text": page})
        self.to_keys(mentor.letter_item(words, self.minutes), who)
        self.to_pack(inventory.make_good(M["hunt"]["potion"]), who=who)
        me.mentor["given"] = [*me.mentor.get("given", []), "letter"]
        self.mentor_save(who)
        regard.own(her, who).name_known = True
        self.store.save_npc(her)

    # ---------- the pack, and the troll ----------

    def mentor_search(self) -> bool:
        """A search in her wood finds the lesson's own next thing (f1056): the pack, as many wolves as the contract still asks for, or, with
        none left to find, the troll. True when it did."""
        if self.combat or not self.mentor_wood(self.acting):
            return False
        wolves = max(mentor.owed(self.player_of(cid)) for cid in self.mentor_together(self.acting))
        if not wolves:
            return self.mentor_troll_comes("searching")
        self.advance(encounters.E["search_minutes"])
        self.mentor_pack(wolves)
        return True

    def mentor_pack(self, wolves: int) -> None:
        """So many wolves of the character's own level, who fight to the end: the contract is for them dead. She stands by, and the pane says so."""
        from scenes.combat_scene import CombatScene
        A, creature = M["arrive"], M["hunt"]["creature"]
        level, kind = max(1, self.player_of(self.acting).character.level), self.world.bestiary[creature]
        foes = [combat.fighter_from_creature(kind, level, "normal", f"e{i}", name=f"{creature} {i + 1}" if wolves > 1 else creature) for i in range(wolves)]
        for f in foes:
            f.yields_at, f.behaviors = 0, {**f.behaviors, "fearless": 1}

        def prepare(fight):
            fight.mentor = True                            # (f847) no way out of it, from its first showing
        slots = {"wolves": figures.things([creature] * wolves)}
        found = unasked.fill(A["found_narrate"], slots)
        console.narrate(found)
        console.note(ground_words.say("stands_by", mentor=self.mentor_label(self.acting)))
        self.combat = CombatScene.begin(self, kind, foes, unasked.fill(A["fight_how"], slots), told=found, prepare=prepare)
        self.mentor_begun()

    def mentor_troll_comes(self, how: str) -> bool:
        """(f1057) The wolves dead and the troll not met: it comes out of the trees at whatever the character is doing (`how`, mentor.yaml
        troll.openings), before they are a step further. She is in the fight from the start: its blow lands on her, she holds it, and she
        ends it with a blow that is rolled, recorded and shown like any other. True when it came."""
        me = self.player_of(self.acting)
        if self.combat or mentor.stage(me) != "harvest" or me.mentor.get("troll_done") or not self.mentor_wood(self.acting):
            return False
        from scenes.combat_scene import CombatScene
        T, C = M["troll"], M["troll_combat"]

        def prepare(fight):
            fight.mentor = fight.mentor_troll = fight.no_rewards = True
            fight.mentor_hurt_line, fight.mentor_guard_line = C["hurt_narrate"], C["held_narrate"]
            fight.mentor_strike_line, fight.mentor_shove_line = C["strike_narrate"], C["shove_narrate"]
            fight.mentor_ally = her = mentor.maren_fighter()
            combat.enters(fight, her)
            for troll in fight.enemies():
                troll.always_miss = True
                battlefield.engage(fight, her, troll)
        comes = unasked.fill(T["narrate_arrive"], {"opening": T["openings"][how]})
        console.narrate(comes)
        self.combat = CombatScene.begin(self, self.world.bestiary[M["troll_sheet"]["creature"]], [mentor.troll_fighter("engaged")], C["how"],
                                        told=comes, prepare=prepare)
        self.mentor_begun()
        return True

    # ---------- what she has to say of a fight ----------

    def mentor_cast(self, scene) -> dict:
        """(f1056) The characters in this fight, by id, each with their fighter."""
        return {c.id: me for c, me in scene.service.cast(scene.fight)}

    def mentor_begun(self) -> None:
        """(f1056) One of the lesson's two fights has begun: a word to all of them in it."""
        cast = self.mentor_cast(self.combat)
        who, *also = cast
        self.mentor_event("fight", who, also, **mentor.fight_facts(self.combat.fight, cast[who]))

    def mentor_round(self, scene) -> None:
        """(f1056) A round has been fought with her there: a word of it to each character it happened to, and of the troll's, which is one thing
        for all of them, to them together. The rounds she spoke at are kept with the fight (mentor_beats): what can wait is not said in the
        round after one."""
        f, cast = scene.fight, self.mentor_cast(scene)
        if f.waits_on_word:                                    # (f1107) what she waits on is said first to one who is in the way
            way = combat.in_the_way(f)
            cast = dict(sorted(cast.items(), key=lambda x: x[1] not in way))
        who, *others = cast
        if f.over or not self.mentor_beside(who):
            return
        spoke = [self.mentor_event("round", cid, also, **mentor.round_facts(f, cast[cid], self.player_of(cid)))
                 for cid, also in ([(who, others)] if f.mentor_troll else [(cid, []) for cid in cast])]
        if any(spoke):
            f.mentor_beats.append(str(decided(f)))

    def fight_notes(self, npc, who: str) -> None:
        """(f1093) What the game itself says to the character `who` of a fight that this person stands by, once they have had a word there: only
        what is true as it is read, and each of it once to a character (f1110)."""
        notes = authored.notes_of(npc.id)
        beside = notes and self.combat and self.combat.fighter_in(who)
        if not beside:
            return
        me = self.player_of(who)
        due = notes(me, regard.of(npc, public_identity.face_of(self, who)), npc, self.world, self.minutes, beside)
        had = me.mentor.get("noted", [])
        for i, text in due.items():
            if i not in had:
                console.note(text)
        if due.keys() - {*had}:
            me.mentor["noted"] = [*had, *(i for i in due if i not in had)]
            self.mentor_save(who)

    def mentor_refused(self, who: str, how: str) -> None:
        """(f1056) The character `who` tried what cannot be done in this fight (`how`), and the pane has said so: she may have a word of her own."""
        f = self.combat.fight
        if self.mentor_event("refused", who, how=how, **mentor.fight_facts(f, self.mentor_cast(self.combat)[who])):
            f.mentor_beats.append(str(decided(f)))
            self.store.save_combat(self.combat.to_json())

    def mentor_won(self, scene) -> None:
        """(f1056) One of the lesson's two fights is won, with her there."""
        f, cast = scene.fight, self.mentor_cast(scene)
        if f.mentor and self.mentor_beside(next(iter(cast))):
            (self.mentor_troll_dead if f.mentor_troll else self.mentor_pack_dead)(f, cast)
            self.reread_here()                             # (f1091) what she is at goes by what that settled

    def mentor_pack_dead(self, f, cast: dict) -> None:
        """What she saw of each character is folded into their own record (engine/noticing.py), and she keeps it. With none left to find there
        are the hides; one spared is to be made up by another."""
        short = max(mentor.owed(self.player_of(who)) for who in cast)
        for who, me in cast.items():
            player, won = self.player_of(who), mentor.won_facts(f, me, short)
            saw = player.mentor["saw"] = noticing.together(player.mentor.get("saw", noticing.UNSEEN), noticing.review(f, me))
            if not short:
                mentor.set_stage(player, "harvest")
            self.mentor_save(who)
            self.mentor_keeps(who, "spared" if short else "caught" if saw["downs"] else "wolves",
                              spared_things=won["spared_things"], times=figures.times(saw["downs"]))
            self.mentor_event("won", who, **won)

    def mentor_troll_dead(self, f, cast: dict) -> None:
        """One remark for the group, addressed to the helper first, otherwise to the drinker (c1146)."""
        won = {who: mentor.won_facts(f, me, 0) for who, me in cast.items()}
        for who, facts in won.items():
            did = {k: facts[k] for k in ("gave_draught", "drank_draught", "had_draught")}
            self.player_of(who).mentor.update(troll_done=True, troll_at=self.minutes, **did)      # (f1094) and when, for as long as it is fresh
            self.mentor_save(who)
            for k, kept in (("gave_draught", "draught"), ("drank_draught", "drank")):
                if did[k]:
                    self.mentor_keeps(who, kept)
        who = max(won, key=lambda cid: (won[cid]["gave_draught"], won[cid]["drank_draught"]))
        self.mentor_event("won", who, [cid for cid in won if cid != who], **won[who])
