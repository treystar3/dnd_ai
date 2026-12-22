"""The audit gate as the world scene uses it: the facts it checks against, the three model calls, the player-facing fallback and the turn log."""
import re
import time

import config
from engine import intent_audit as ia, lasting
from llm.contracts import AuditMeaning, AuditVerdict, Clarify
from llm.gateway import generate
from ui import console

MEANING_SYSTEM = """You read one line a player typed in a role-playing game and say, in one short plain sentence, what they want to do.
Use only their words and the scene facts. Do not add actions they did not ask for, and do not invent items or people."""

CLARIFY_SYSTEM = """A line the player typed in a role-playing game could not be acted on. Ask them, in one short line and in character, what they
meant - as the person they are speaking to would ask it, or, when nobody is being spoken to, as a plain beat from the narrator in which
nobody speaks. Offer the one or two readings that fit the scene ("Pay the fee, or something else?"). Never explain the game, never say
'I'm not sure', never list options with numbers. speaker: the id of the one being spoken to when there is one, else 'narrator'."""

COMPARE_SYSTEM = """You check whether a PLAN does what a PLAYER MEANT in a role-playing game.
matches = true if the plan carries out what they meant, even loosely or in different words.
matches = false only if the plan does something else, adds an action they did not ask for, or leaves out something they asked for.
Money paid for a service (a fee, a registration, a bribe, a tip) is not the same as buying goods from a shop.
Give a short reason."""

UNSURE_WHY = "the line looked like it might mean something else, and it could not be checked"   # (f843) one home: audit_unsure's and a lost deed's


class AuditActions:

    def situation(self) -> ia.Situation:
        from engine import obligations
        sit = ia.Situation(
            present=__import__("engine.truth", fromlist=["scene_of"]).scene_of(self).present_ids(),   # (f313) the one list everyone reads
            abilities={k: a.name for a in self.player.character.actives for k in (a.id.lower(), a.name.lower())},
            place=self.place.name, wildlife=bool(self.wildlife),
            partner=self.partner.label(self.acting) if self.partner else "",
            workers={n.id for n in self.present if obligations.addressed(self, "work", n)}, people_at=self.people_at,
            hunts=self.hunted_here, resolve=self.taken_thing,
            purchase_listing=self.audit_purchase_listing if config.LODGING_AGREEMENTS else None,
            option_line=self.audit_road_option_line)
        for perk in self.quarry_perks():
            sit.abilities[perk.mechanic] = perk.name
        sit.lines = [f"Place: {sit.place}.", "People here: " + (", ".join(sit.present.values()) or "no one") + ".",
                     "Talking with: " + (sit.partner or "no one") + ".",
                     "Pack: " + (", ".join(self.pack_names()) or "empty") + "."]
        return sit

    def audit_road_option_line(self, step, cut):
        """(c210) The scene option a step selects, as the option's own module words it for this actor; "" for any other step."""
        from scenes import road_reading
        return road_reading.plan_line(self, self.acting, step, cut)

    def audit_purchase_listing(self, step):
        if not step.ware:
            return ""
        matches = [(npc, ware) for npc in self.present if not step.target or npc.id == step.target
                   if (ware := self.ware_asked(self.wares_of(npc), step.ware.lower().strip()))]
        if len(matches) != 1:
            return ""
        seller, ware = matches[0]
        kind = {"room": "lodging service", "meal": "served meal", "drink": "served drink",
                "item": "physical goods", "material": "physical goods"}.get(ware.kind, ware.kind)
        price = self.quote_ware(seller, ware).price
        return (f"Current local listing from {seller.label(self.acting)}: {ware.name}, {kind}, "
                f"{price} copper per unit. Planned quantity: {self.count_asked(step)}")

    def taken_thing(self, step):
        """(f845) What a step that takes takes, as the engine resolves it, for the audit's compare (intent_audit.taking): a purchase's
        ware or stock piece by seller_of, a theft's loot by find_loot, else the head word of what the step names. A fault here is the
        game's (RepairFault), never the model's."""
        from core.interrupts import Interrupt
        from engine import inventory as inv
        text = getattr(self, "last_text", "") or ""
        try:
            if step.kind in ("buy", "haggle"):
                chosen = self.seller_of(self.acting, step.ware, step.target, step.item, text)
                if chosen.ware is not None:
                    return ("ware", chosen.ware.id)
                if chosen.stock is not None:
                    return ("stock", chosen.stock[1].uid)
            if step.kind == "steal":
                owner = next((n for n in self.present if n.id == step.target), None)
                loot = self.find_loot(owner, (step.item or step.ware or "").strip(), text)
                if loot["mode"] == "stock":
                    return ("stock", loot["item"].uid)
                if loot["mode"] == "ware":
                    return ("ware", loot["ware"].id)
                return ("thing", inv.asked_head(loot["label"]))
            return ("thing", inv.asked_head(step.ware or step.item or ""))
        except Interrupt:
            raise
        except Exception as e:
            raise ia.RepairFault(f"the audit could not resolve what a step takes: {type(e).__name__}: {e}") from e

    def hunted_here(self, target: str) -> bool:
        """(f698) Does a target name a creature the acting character's place holds (its roster, read and never written)?"""
        from engine import encounters
        roster = encounters.roster_of(self.store, self.world, self.player_of(self.acting).location)
        return bool(roster and self.creature_named(roster, target))

    def people_at(self, place: str) -> set[str]:
        """(f384) Who is found at a place, by id, name, label and work, lower case: what a talk after a walk may be aimed at."""
        low = (place or "").strip().lower()
        pid = place if place in self.world.places else next((p for p, pl in self.world.places.items() if pl.name.lower() in (low, f"the {low}")), "")
        if not pid:
            return set()
        out = set()
        for rid in self.store.load_place(pid).residents:
            try:
                n = self.store.load_npc(rid)
            except Exception:
                continue
            if n.gone:
                continue
            role = n.role.replace("_", " ")
            out |= {n.id.lower(), n.name.lower(), n.label(self.acting).lower(), role, role.split()[-1]}
        return out

    def pack_names(self) -> list[str]:
        try:
            from engine import inventory as inv
            return [inv.label(i) for i in self.pack]
        except Exception:
            return []

    # --- the three model calls the gate is handed ---
    def audit_asker(self, inputs=None):
        scene, kept = self, {"n": 1, "read": None}                 # (f845) this asker's readings: how many, and the last as given

        class Ask:
            def meaning(self, text, sit):
                return generate("audit_meaning", MEANING_SYSTEM, "\n".join(sit.lines) + f'\nPLAYER TYPED: "{text}"',
                                AuditMeaning, temperature=0.1, retries=1, max_tokens=120).meaning

            def compare(self, text, meaning, described, risk):
                v = generate("audit_compare", COMPARE_SYSTEM,
                             f'PLAYER TYPED: "{text}"\nPLAYER MEANT: {meaning}\nPLAN:\n{described}\nTHINGS TO WATCH: {", ".join(risk)}',
                             AuditVerdict, temperature=0.1, retries=1, max_tokens=160)
                return v.matches, v.reason

            @property
            def read(self):
                return kept["read"]

            def propose(self, text, hint):
                """(f845) The second reading read as the first was: through the world's repairs, its rows kept beside the first
                reading's and told apart by `reading`; what the reader gave is kept in `read`. A repair that throws is the game's fault."""
                from core.interrupts import Interrupt
                plan = scene.interpret(text, hint, inputs=inputs) if inputs else scene.interpret(text, hint)
                kept["read"], kept["n"] = [a.model_dump(exclude_defaults=True) for a in plan], kept["n"] + 1
                first = list(getattr(scene, "repairs", None) or [])
                try:
                    return scene.repair(getattr(scene, "line_text", "") or text, plan)
                except Interrupt:
                    raise
                except Exception as e:
                    raise ia.RepairFault(f"a repair of the audit's second reading failed: {type(e).__name__}: {e}") from e
                finally:                                                # repair() began the rows again: these are this reading's
                    scene.repairs = first + [{**r, "reading": kept["n"]} for r in (getattr(scene, "repairs", None) or [])]
        return Ask()

    def audit_plan(self, text: str, plan: list, raw_plan: list | None = None, *, inputs=None) -> list | None:
        """The plan after the audit, or None when it could not be made sense of (the player is asked to reword; nothing happens)."""
        start = time.perf_counter()
        sit = self.situation()
        row = self.absent_known(plan, sit)
        if row is not None:                                                        # (f342) the clerk at night, the smith at the inn: the engine knows where they are
            console.debug(f"audit: {row.label(self.acting)} is not here; the engine says where they are")
            self.log_turn(text, sit, raw_plan, ia.Result("answered", plan, reason=f"'{row.id}' is not here: the engine said where they are"), time.perf_counter() - start)
            from engine import operation as _op
            if _op.current() is None and self.store._armed:                        # (f470) during the understanding: the walk is an operation of its own
                with self.operation("action:go", text):
                    self.go_to_person(row, text)
            else:
                self.go_to_person(row, text)
            return None
        first_overflow = getattr(self, "dropped_steps", [])
        first_input = getattr(self, "line_text", "")
        sit.withheld = tuple(first_overflow)
        if getattr(config, "AUDIT_ENABLED", True):
            asker = self.audit_asker(inputs) if inputs else self.audit_asker()
            from engine import inventory
            # (c176) Each repeated order must reach the market's check for separate buyer authorizations.
            scoped = ("buy", "haggle") if inventory.RULES["bind_typed_trades"] and not self.let_go else ()
            res = ia.audit(text, plan, sit, asker, scoped_repeats=scoped)
        else:
            res = ia.Result("skipped", ia.fix(plan))              # the model calls are off; the plain repairs (repeats, an 'other' restating a step) still run
        if res.status != "changed":
            self.dropped_steps = first_overflow      # (c159) Only an adopted rereading can replace the first plan's overflow.
            self.line_text = first_input
        if res.status in ("skipped", "unchanged", "repeated") and len(res.plan) != len(plan):   # the audit's own repair (intent_audit.fix) is recorded like the others
            from scenes import plan_repairs
            self.__dict__.setdefault("repairs", []).append({"rule": "audit_fix", "before": plan_repairs.brief(plan), "after": plan_repairs.brief(res.plan)})
        told = UNSURE_WHY if res.status == "failed" and res.reason.startswith(ia.NO_STANDS) else ""     # (f845) never the verdict, never a kind
        if res.status not in ("failed", "unsure") and ia.fell_to_look(raw_plan or [], plan, res.plan, res.read):     # (f843) a repair that lost the deed is a failed reading
            kinds = ", ".join(s.get("kind", "?") if isinstance(s, dict) else s.kind for s in (raw_plan or plan))
            res.status, res.reason = "failed", f"{ia.LONE_LOOK}: the line was first read as {kinds}, and the second reading kept none of it"
            told = "; ".join(ia.problems(ia.fix(plan), sit)) or UNSURE_WHY       # (f843) the step that could not happen; never the verdict on the first plan
        handed = lasting.enabled() and res.status == "failed" and not first_overflow and ia.for_the_ruling(raw_plan or plan, plan)
        acts = lasting.enabled() and res.status == "unsure" and ia.only_acts(res.plan)      # (f1005) each act's ruling is its check
        if handed:                                                                      # (f1005) an ordinary act is ruled on, never asked back
            res.plan = ia.as_act(self.line_text or text, [*(raw_plan or []), *plan])
        if handed or acts:
            res.reason = f"{ia.HANDED}: {res.reason}"
        self.log_turn(text, sit, raw_plan, res, time.perf_counter() - start)
        if res.dropped:
            console.debug(f"audit dropped its own unasked additions: {'; '.join(res.dropped)}")    # (f707)
        if res.status == "changed":
            console.debug(f"audit changed the plan: {res.verdict or res.reason}")
        if res.status == "repeated":
            console.debug(f"audit said no and the second reading repeated the plan: {res.verdict}")
        if handed or acts:
            console.debug(f"audit {res.status}, {res.reason}")
            return res.plan
        if res.status == "failed":
            console.debug(f"audit could not make sense of the plan: {res.reason}")
            self.ask_back("audit_failed", text, res.reason, res.meaning, told=told)     # (f321) the world asks; no system note
            return None
        if res.status == "unsure":                                                      # (f332) flagged, and the check itself could not be made: fail closed
            console.debug(f"audit could not be made on a flagged plan: {res.reason}")
            self.ask_back("audit_unsure", text, UNSURE_WHY, res.meaning)
            return None
        return res.plan

    def absent_known(self, plan: list, sit):
        """(f342) A one-step talk aimed at someone of this town who is not here (the clerk after hours, the smith at the inn of an evening):
        the engine knows where they are, so it says so or walks there (go_to_person) instead of spending two audit calls and asking the
        player what they meant, which one run did twice for "I ask the clerk what contracts are open". The row, or None."""
        if len(plan) != 1 or getattr(plan[0], "kind", "") != "talk":
            return None
        probs = ia.problems(plan, sit)
        m = re.search(r"aimed at '([^']+)', who is not here", probs[0]) if len(probs) == 1 else None
        if not m or not self.store.npc_exists(m.group(1)):
            return None
        from engine import mapview, retrieval
        top = mapview.top_of(self.world, self.player.location)
        if not top or self.world.places[top].danger:
            return None
        return next((r for r in retrieval.people_in_town(self.store, self.world, top) if r.id == m.group(1)), None)

    def report_content(self, note: str) -> str:
        """(f364) The player flags what they just read: the last passages and lines shown, the player's note, and the model calls of the last
        few turns are saved together under REPORTS_PATH, and nothing is sent anywhere. The file is theirs to send, and the record a store
        asks for. Returns the path."""
        import json
        from datetime import datetime
        from pathlib import Path
        from core import paths
        from engine import refusals
        folder = paths.written(config.REPORTS_PATH)                                  # (f779) in the one logs folder
        folder.mkdir(parents=True, exist_ok=True)
        turn = self.store.meta.turn
        calls = []
        try:
            lines = paths.written(config.LOG_PATH).read_text(encoding="utf-8").splitlines()[-400:]
            for line in lines:
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row.get("turn"), int) and row["turn"] >= turn - 3:
                    calls.append({k: row.get(k) for k in ("turn", "task", "attempt", "error", "raw")})
        except OSError:
            pass
        report = {"time": datetime.now().isoformat(timespec="seconds"), "save": getattr(self.store, "name", ""), "turn": turn,
                  "place": self.player.location, "note": note,
                  "shown": list(getattr(self, "recent_narration", [])[-6:]),
                  "said": list(getattr(self.partner, "said", [])[-3:]) if getattr(self, "partner", None) else [],
                  "calls": calls[-24:]}
        path = folder / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_turn{turn}.json"
        path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
        refusals.note("reported", note or "(no note)", "the player flagged what was shown", self.player.location, turn)
        shown = path.relative_to(paths.APP) if path.is_relative_to(paths.APP) else path     # (f779) the words shown as before: logs/reports/...
        console.note(f"Reported. What you just read and your note are saved in {shown}, with the game's records behind them. Nothing is sent anywhere.")
        return str(path)

    def ask_inspection(self, text, *, conditional=False):
        reason = ("The inspection depends on a condition that has not been established. Ask if the character wants to inspect "
                  "it now or leave it for later." if conditional else "Ask the player to restate the complete action, naming "
                  "what they wish to inspect and what they wish to learn about it.")
        self.ask_back("inspection_subject", text, reason)

    def ask_back(self, kind: str, text: str, why: str, meaning: str = "", place: str = "", told: str = "", *, lodging=False,
                 witness_words=None, inspection_choice=None, compound_restate=False) -> None:
        """(f321) A line that could not be read is answered with one question in character - from the one being spoken to, or a beat from
        the narrator - and the player's next line is read together with this one. Every one is logged as a refusal."""
        from engine import operation, refusals
        operation.not_done("asked back")                                  # (f824) a step answered with a question did not happen
        previous = getattr(self, "pending_clarify", None)
        same_choice = bool(inspection_choice and previous and previous.get("inspection_choice_actor") == self.acting
                           and set(inspection_choice.refs) <= set(previous["inspection_objects"]))
        if previous and not same_choice and not getattr(self, "_question_let_go", False):   # asked once already and still unread (f713: not a new line)
            def give_up():
                refusals.note("clarify_failed", text, why, self.player.location, self.store.meta.turn)
                self.pending_clarify = None
                console.note("Still not sure what you mean. Try it in different words.")
            self.clarify_commit(text, give_up)
            return
        people = ", ".join(f"{n.id}: {n.label(self.acting)}" for n in self.present) or "nobody"
        partner = self.partner.id if self.partner else ""
        asked, who = "", None
        try:                                                              # (f470) prepared: the call first, outside any transaction
            req = (f'PLAYER TYPED: "{text}"\n' + (f"A READING OF IT: {meaning}\n" if meaning else "") + f"WHY IT COULD NOT BE ACTED ON: {told or why}\n"
                   f"PEOPLE HERE (id: name): {people}\nSPEAKING WITH: {partner or 'nobody'}\nPLACE: {self.place.name}")
            if witness_words is not None or kind == "material_scope":
                labels = ", ".join(n.label(self.acting) for n in self.present if not n.gone)
                if compound_restate:
                    labels = ", ".join(filter(None, [labels, *(name for _, name, _, _ in self.hire_people())]))
                req = f"WHY A QUESTION IS NEEDED: {why}\nVISIBLE PEOPLE: {labels}\nThe narrator asks. No one has spoken yet."
            if inspection_choice:
                req = "Ask which of these visible objects the player means. Give their names. " + ", ".join(inspection_choice.names)
            r = generate("clarify", CLARIFY_SYSTEM, req, Clarify, temperature=0.4, retries=1, max_tokens=120,
                         outside=kind in {"inspection_subject", "material_scope", "inspection_objects"})
            asked = " ".join(r.line.split())
            if witness_words is not None or kind == "material_scope":
                from scenes import markup
                asked = markup.hide_names(asked, self.present, self.acting)
            elif asked and not inspection_choice:
                who = next((n for n in self.present if n.id == r.speaker), None) or (self.partner if r.speaker == partner else None)
        except Exception as e:
            console.debug(f"clarify: no question ({e})")

        if inspection_choice and any(name.casefold() not in asked.casefold() for name in inspection_choice.names):
            # (c162) A resumed choice must show the actual alternatives even if its writer omitted their names.
            asked = "\n".join(filter(None, (asked, ", ".join(inspection_choice.names))))

        def commit():                                                     # ...then the question kept, in one small operation (turn())
            if asked and who is not None:
                console.npc_says(who.label(self.acting), asked, "")
            elif asked:
                console.narrate(asked)
            else:
                console.note("I'm not sure what you meant. Could you say it another way?")
            refusals.note(kind, text, why, self.player.location, self.store.meta.turn, asked)
            own = previous["text"] if same_choice else getattr(self, "last_text", "") or text
            self.pending_clarify = {"text": "" if kind == "material_scope" else own, "question": asked, **({"place": place} if place else {}),
                                    **({"inspection_actor": self.acting} if kind == "inspection_subject" else {}),
                                    **({"inspection_objects": list(inspection_choice.refs), "inspection_choice_actor": self.acting}
                                       if inspection_choice else {}),
                                    **({"inspection_method": inspection_choice.method, "inspection_detail": inspection_choice.detail}
                                       if inspection_choice and inspection_choice.method else {}),
                                    **({"material_actor": self.acting} if kind == "material_scope" else {}),
                                    **({"compound_restate": self.acting} if compound_restate else {}),
                                    **({"witness_actor": self.acting, "witness_words": witness_words} if witness_words is not None else {}),
                                    **({"lodging": True} if lodging else {})}
        self.clarify_commit(text, commit)

    def clarify_commit(self, text: str, fn) -> None:
        """(f470) The question's writes (the pending question kept, the refusal noted, its words shown) as a `clarify` operation of their
        own when the understanding runs outside any operation (turn()); inline when one is open (handle(), a pane's command)."""
        from engine import operation as _op
        if _op.current() is None and self.store._armed:
            with self.operation("clarify", text):
                fn()
        else:
            fn()

    def log_turn(self, text, sit, raw_plan, res, seconds):
        """The interpreted line's row in the turn log (engine/turnlog.py): the scene the gate checked against, the plan as read and as
        it ran, the audit's verdict, and every interpreter call made for the line in full."""
        self.handled(text, "interpret",
                     place_name=sit.place, scene=sit.lines, present=sit.present, abilities=sorted(set(sit.abilities)), wildlife=sit.wildlife,
                     partner=self.partner.id if self.partner else "", last_spoken=self.last_spoken or "",
                     raw=raw_plan, final=[s.model_dump(exclude_defaults=True) for s in res.plan],
                     risk=res.risk, audit=res.status, meaning=res.meaning, described=res.described,
                     verdict=res.verdict, reason=res.reason, calls=res.calls, seconds=round(seconds, 2), dropped=list(res.dropped),
                     repairs=list(getattr(self, "repairs", [])), interpreter=list(getattr(self, "interpret_calls", [])))
