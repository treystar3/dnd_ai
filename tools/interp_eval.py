"""Measure how the game reads what the player types: a corpus of lines, each with the scene it was typed in and what should happen, run
through the real intercepts and plan rewrites (scenes/world.py handle()) on a real scene with the model stubbed, or with the model live.

    python tools/interp_eval.py                       offline: the model's reading is the case's own `plan`; what is measured is everything
                                                      around the model - which intercept takes the line, what the rewrites make of the plan
    python tools/interp_eval.py --live                the real model reads every line (the game's own server, tools/runtime_cli.py;
                                                      --attach uses the open game's); its reading is measured too
    python tools/interp_eval.py --only road,bram      only the cases whose name contains one of these
    python tools/interp_eval.py --promote logs/turns.jsonl -1     a case stub from a logged turn (engine/turnlog.py rows; edit `expect`)
    python tools/interp_eval.py --corpus data/replay/interp_corpus.yaml --live    the corpus built from night runs (tools/interp_corpus.py)
    python tools/interp_eval.py --live --ways-out on    (f881) the reader shown each way out of here for the run (interpret.yaml ways_out_shown)
    python tools/interp_eval.py --live --exit-aside on  (f884) the exit shortcut aside for the run (interpret.yaml exit_shortcut_aside), and
                                                      ways_out_shown on with it, as the startup check asks
    python tools/interp_eval.py --live --forage-seek on (f886) the reader asked to put what a forage gathers in seek, for the run
                                                      (interpret.yaml forage_seek_told). A key on what the reader is told, as --ways-out:
                                                      offline it changes nothing (the reading is the case's own), so a case it concerns
                                                      carries one expect, judged the same in both arms, and live the off arm's misses are
                                                      what the measure compares (no `aside`/`shortcut`: those are for an intercept's key)
    python tools/interp_eval.py --live --put-away on   (f888) the reader told the put_away kind and shown WORN AND HELD, for the run
                                                      (interpret.yaml put_away_read); as --forage-seek, offline it changes nothing

Cases live in data/replay/interp_cases.yaml:
    name, text          the line as typed
    scene               place (id), minutes, rank, guild_done, mentor_stage, level, present [{id, name, role}], party [{name, role}],
                        hire_last (a hire who spoke last turn), errand (the first hire has asked something), clarify (a question is pending),
                        partner / last_spoken (an id from present), pack [good id | gear base id | raw:<material>], key_items [names],
                        worn [gear base ids] (f888: what is worn and held, each made as pack's gear is and put in its slot, in place
                        of the bench character's own; a case without it wears the bench character's own),
                        stash [good ids], ground [good ids], abilities [{id, name, effect, context}], wildlife (a creature id),
                        quests [{kind, title, creature, place}], board (true: the hall's board is laid out), prisoners [{id, name}],
                        dungeon (a wild place id: the player stands at the dungeon beneath it), delve (true: and is inside it),
                        deal (f879: {buyer: an id from present}: the whole pack offered to that person on a card that stands),
                        fight (f818: the line is said in a fight: {foes [{id, creature, name, zone, level}], allies [{id, name, role, zone}],
                        zones [{id, name, tags}], edges [[a, b, tag]], player_zone, status [a status the player stands under]}; the plan is then one fight intent (a mapping), read by the
                        fight's own reader, and expect has handled_by: fight, kinds, first (the intent), orders [{told, kind, target}]; an ally
                        is ally_<id>. (f819) --live sends these to the model as a line's: the fight's reader's request goes out, the zone offered
                        when the key is on (--zone-key on|off sets it for the run; unset, live has it as data has it), and the case is judged
                        on what the engine made of the answer; a case whose reading names a zone is its own group, fight:zone, and with the key off it is
                        reported as not offered and left out of the pass rate, since no model can name a zone it was not offered)
    plan                what the model is taken to have read, offline: a list of intents ({kind, target, item...})
    expect              handled_by (the intercept's name, or interpret), kinds (the kinds that ran, in order), first (fields of the first),
                        steps [{field: value} per step, in order], most (no more than this many steps ran), moves (destinations, in order),
                        not_by [intercepts and repairs that must not take the line or change its plan] (f648: the corpus's other half,
                        lines that must not fire a rule, so a rule that catches too much is caught)
    aside               (f884) the expect while interpret.yaml exit_shortcut_aside is on, where it differs from `expect`: a line the exit
                        shortcut, or the hire's late row (words said only by f841's forms), takes today, which the reader reads with the key on
    shortcut            (f884) what the exit shortcut does with the line while the key is off, in expect's terms, where that is not right:
                        `expect` is then right only with the key on. Offline with no --exit-aside such a case is read with the key on (as
                        a fight case that names a zone is, f819); with the key off (--exit-aside off, or live as data has it) it is judged
                        on `shortcut` and, while that holds, held out of the count and listed with what the shortcut did (summary
                        shortcut_took: name, handled_by, kinds, moves), so a measure counts it in both arms
    misread             (f818) what the MODEL returned for this line, and only that, the case's `plan` being the right reading: {seen: where,
                        record: turn_row (the logged reading, compared exactly) | account (a play or its findings say in words that the model
                        returned it; compared by subset: every part recorded is in a step of the model's raw reading), reading: the steps as a
                        plan is written (one intent for a fight)}. Never owed: a misread is the reader's. A line the game got wrong for a cause that
                        was the engine's, or is not known, is a plain case with a `note`. --live counts the marked cases on the model's RAW reading,
                        before the plan's repairs (still misread, now read right); --harmless feeds the reading through the engine
    harmless            (f818) with a misread: what must not happen when its reading is fed through the engine, in expect's terms (and `harmed:
                        [ids]`, those the law was told a hand was laid on; `known: {key: words}` names the keys of this
                        harmless that fail today and what happens; only a failure of a named key is a known harm, any other fails the run).
                        Only these cases are judged by --harmless, at the plan stage
    source              (f818) where a line was taken from (docs/play/...): the test finds it there, quoted whole
    owed                (f648) the game gets this case wrong today: {fix: the fix that owes it ("B2 4.1: ..."), now: what it does today, in
                        expect's terms, with `repairs` [the rules that change it]}. Counted as owed, not wrong, only while it goes wrong
                        that way; wrong another way is wrong; offline, right is wrong until the mark comes off
The suite runs the offline mode (tools/sim/interp_eval_test.py); the offline run is deterministic and needs no model. --live is the real
measure: the whole corpus takes the model a good while, and that is the point - one thorough run rather than many quick ones. It ends
with the count right and a table by kind."""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import yaml

CASES = ROOT / "data" / "replay" / "interp_cases.yaml"
SAVE = "interp_eval"


def load_cases(path=CASES) -> list[dict]:
    cases = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or []
    found = problems(cases)
    if found:                                                       # (f818) the misread mark and the fight's shape are checked where the corpus is read
        raise ValueError(f"{path}: " + "; ".join(found[:5]))
    return cases


RECORDS = ("turn_row", "account")               # (f818) how a misread is known: the logged reading, or a play's words that the model returned it
UNSPOKEN = ("summary", "speech")                # the model's own words are not part of what it read


def fight_case(case: dict) -> bool:
    return bool((case.get("scene") or {}).get("fight"))


def shaped(step: dict, fight: bool = False) -> dict:
    """(f818) One step as the contract holds it, less the words the model chose, so that two readings compare by what they ask for."""
    from llm.contracts import ActionIntent, CombatIntent
    try:
        out = (CombatIntent if fight else ActionIntent)(**dict(step)).model_dump(exclude_defaults=True)
    except Exception:
        out = {k: v for k, v in dict(step).items() if v not in ("", None, [], False)}
    return {k: v for k, v in out.items() if k not in UNSPOKEN}


def same_reading(a, b, fight: bool = False) -> bool:
    """(f818) Whether two readings (a list of steps, or one fight intent) ask for the same."""
    steps = lambda r: [r] if isinstance(r, dict) else list(r or [])
    return [shaped(s, fight) for s in steps(a)] == [shaped(s, fight) for s in steps(b)]


def problems(cases: list[dict]) -> list[str]:
    """(f818) What is wrong with the corpus's new fields, in words: a misread that does not differ from the plan, that sits on an owed case
    (a misread is the reader's, never repaired in the plan), that names no place and record, or whose steps are not steps; a `harmless`
    with no misread to feed; a fight with no foes, or a plan that is not one reading."""
    from llm.contracts import ActionIntent, CombatIntent
    found = []
    for c in cases:
        name, fight = c.get("name", "?"), fight_case(c)
        m = c.get("misread")
        if m is None and c.get("harmless") is not None:
            found.append(f"{name}: harmless is checked on a recorded misread, and this case has none")
        hk = (c.get("harmless") or {}).get("known")
        if hk is not None and (not isinstance(hk, dict) or not hk or any(k == "known" or k not in c["harmless"] or not str(w).strip() for k, w in hk.items())):
            found.append(f"{name}: harmless.known names keys of this harmless, each with its words")
        if fight:
            f = c["scene"]["fight"]
            if not (isinstance(f, dict) and f.get("foes")):
                found.append(f"{name}: a fight has foes")
            if not isinstance(c.get("plan"), dict):
                found.append(f"{name}: a fight's plan is one reading (a mapping), not a list of steps")
        for f in ("aside", "shortcut"):                               # (f884) an expect tied to the exit shortcut's key
            if c.get(f) is not None and (not isinstance(c[f], dict) or not c[f] or fight or c.get("owed")):
                found.append(f"{name}: {f} is an expect (a mapping) for a line said outside a fight, never on an owed case")
        if m is None:
            continue
        if c.get("owed"):
            found.append(f"{name}: a misread is the reader's and is never owed to a fix of the plan")
        if not isinstance(c.get("plan"), (list, dict)) or not c.get("plan"):
            found.append(f"{name}: a misread sits beside the right reading, the case's own plan")
        if not isinstance(m, dict) or not str(m.get("seen") or "").strip() or m.get("record") not in RECORDS:
            found.append(f"{name}: a misread says where it was seen and how the record shows it ({', '.join(RECORDS)})")
            continue
        steps = m.get("reading")
        if not steps or isinstance(steps, dict) != fight:
            found.append(f"{name}: a recorded misread holds the reading it was ({'one intent' if fight else 'a list of steps'})")
            continue
        try:
            for s in ([steps] if fight else steps):
                (CombatIntent if fight else ActionIntent)(**dict(s))
        except Exception as e:
            found.append(f"{name}: the recorded reading is no step the game has ({str(e).splitlines()[0][:80]})")
            continue
        if isinstance(c.get("plan"), (list, dict)) and same_reading(steps, c["plan"], fight):
            found.append(f"{name}: the misread is the plan's own reading; a misread differs from the right reading")
    return found


class Bench:
    """One scene, re-dressed for each case: who is here, who travels with the player, where they stand, what the mentor is up to."""

    def __init__(self, live: bool = False, save: str = SAVE, source=None):
        self.zone_key: bool | None = None                      # (f819) a fight's zone key for every case: None, as data has it live and as the case's reading needs it offline
        self.exit_aside: bool | None = None                    # (f884) the exit shortcut's key for every case: None, as data has it (offline, on for a `shortcut` case)
        self.save = save                                       # (f365) its own save folder, so two benches may run at once (the suite runs tests in parallel)
        import simlib
        from llm import backend
        self.stub = simlib.Stub("warrior", 5)
        self.unstub = simlib.install(self.stub)                # (f518) the stub as the model's source; its Held takes it away again
        self.unlive = None
        if live:                                               # --live: the interpreter's own calls reach the model; the rest of the scene stays stubbed
            stub_chat = self.stub.chat

            def chat(**k):
                if (k.get("format") or {}).get("title") in ("ActionPlan", "CombatIntent"):      # (f819) a fight's reading too, the zone variant under the same title
                    return backend.PASS                        # (f518) sent on to the real model by the stand-in: (f529) the server `source`
                return stub_chat(**k)
            self.unlive = simlib.stand_in(chat=chat, name="interp_eval live", below=source)
        import config
        from engine import actions
        from npc.traits import load_traits
        from scenes import quirk_actions
        from engine.session import CampaignSession
        from storage.campaign import PlayerState
        import ui.console as uc
        self.notes: list[str] = []
        uc.put("note", lambda m, *a, **k: self.notes.append(str(m)))
        from storage import saves
        folder = saves.scratch(save)                                        # (f743) only a tool's own save is cleared, and a failure says so
        self.session = CampaignSession.open(save)                           # (f457) the campaign's session, as main.py opens it
        self.store, self.world = self.session.store, self.session.world
        self.store.meta.seed = 3; self.store.meta.turn = 1; self.store.meta.minutes = 120; self.store.save_meta()
        char, _ = simlib.make_character("warrior", random.Random(1))
        self.store.save_player(PlayerState(character=char, location="trading_square"))
        self.ws = self.session.scene(load_traits(), self.store.load_player())
        self.ws.player.mentor["never"] = True
        config.TURN_LOG_PATH = str(folder / "turns.jsonl")                  # (f741) beside the save, wherever the saves folder is
        config.AUDIT_ENABLED = False
        self.live = live
        self.ran: list = []
        self.moves: list[str] = []
        self.talked: list[str] = []
        self.hire: list[tuple] = []
        ws = self.ws
        for k in actions.KINDS:
            setattr(ws, f"on_{k}", lambda intent, text, k=k: self.ran.append((k, intent)))
        ws.run_checks = lambda intent, text: False
        self.noticed: list[tuple[str, str]] = []                   # (f818) what the law was told, to see a hand laid on someone
        real_notice = ws.notice

        def notice(event, *people):
            self.noticed.append((type(event).__name__, getattr(event, "npc", "")))
            return real_notice(event, *people)
        ws.notice = notice
        ws.on_move = lambda intent, text: (self.moves.append(intent.destination), self.ran.append(("move", intent)))
        ws.leave_by = lambda gp, text, member=None: self.moves.append((member or gp["members"][0])["to"])       # a way out is recorded as where it leads, not travelled
        uc.put("ask", lambda *a, **k: "")                                                     # nothing in a case may stop to ask the player
        ws.mentor_talk = lambda t: self.talked.append(t)
        ws.hire_talk = lambda m, t: self.hire.append((m["name"], t))
        quirk_actions.quirks.errand_text = lambda *a, **k: "x"
        quirk_actions.rules.remember = lambda *a, **k: None
        self.plan: list = []
        self.base_actives = list(ws.player.character.actives)
        self.base_equipment = dict(ws.player.character.equipment)        # (f888) what a case without `worn` wears
        if not live:
            from llm.contracts import ActionPlan

            def read(text, hint=""):                      # offline: the case's plan, through the same contract the model's reading goes through
                plan = ActionPlan.model_validate({"actions": self.plan}, context={"player_line": text})
                ws.dropped_steps = plan.dropped_words
                ws.line_text = plan.kept_input
                return plan.actions
            ws.interpret = read

    def close(self) -> None:
        """The bench's save let go: the next bench on the same name clears it, which a database left open would stop."""
        self.session.close()

    def dress(self, sc: dict) -> None:
        from engine import mentor
        from npc.models import NPC
        ws = self.ws
        self.store.clear_question()          # (f534) a question the last case left open (the law's, after a bribe) is not this case's
        ws.player.location = sc.get("place", "trading_square")
        self.store.meta.minutes = int(sc.get("minutes", 120))
        ws.player.guild_rank = sc.get("rank", "")
        ws.player.guild_done = dict(sc.get("guild_done", {}))
        ws.player.character.level = int(sc.get("level", 10))
        mentor.set_stage(ws.player, sc.get("mentor_stage", ""))
        people = []
        for p in sc.get("present", []):
            role = p.get("role", "merchant")
            if role not in self.world.roles:                                        # (f365) a corpus row's role the world has no record of
                role = "merchant"
            n = NPC(id=p["id"], name=p.get("name", p["id"]), people="human", role=role, location=ws.player.location, traits=[])     # (f480) a stranger: no view yet
            self.store.save_npc(n)
            people.append(n)
        for pr in sc.get("prisoners", []):                                    # a captive, bound and present
            n = NPC(id=pr["id"], name=pr.get("name", pr["id"]), people="human", role="prisoner", location=ws.player.location, traits=[],
                    epithet="the captured outlaw", protected=True)
            from engine import regard                                           # (f480) the captive's view of the one who took them
            regard.set_trust(n, ws.acting, 30, cause="taken captive")
            self.store.save_npc(n)
            people.append(n)
        ws.player.prisoners = {pr["id"]: {"deal": False, "arc": "", "node": "", "tip": False, "asked": 0, "day": 0} for pr in sc.get("prisoners", [])}
        ws.residents = ws.present = people
        by_id = {n.id: n for n in people}
        ws.partner = by_id.get(sc.get("partner", ""))
        ws.last_spoken = sc.get("last_spoken") or (ws.partner.id if ws.partner else None)
        ws.convo = []
        ws.player.party = [{"id": f"h{i}", "name": m["name"], "role": m.get("role", "fighter"), "level": 8, "rank": "F", "blurb": "x", "permanent": True,
                            "base_level": 8, "hired_at": 10, "bond": 20, "quirks": {}, "motive": "coin"} for i, m in enumerate(sc.get("party", []))]
        ws._hire_last = (sc["hire_last"], self.store.meta.turn - 1) if sc.get("hire_last") else None
        ws._errand = (ws.player.party[0], {}) if sc.get("errand") and ws.player.party else None
        ws.pending_clarify = {"text": "x", "question": "y"} if sc.get("clarify") else None
        ws.combat = None
        self.dress_things(sc)
        self.dress_deal(sc)

    def dress_deal(self, sc: dict) -> None:
        """(f879) A deal card standing, when the case asks for one (deal: {buyer: an id from present}): the whole pack offered to that
        person here and now, priced as a card prices it (deal_sheet). A deal a case before left open is closed first."""
        from engine import obligations
        ws, minute = self.ws, self.store.meta.minutes
        for e in obligations.open_ones(self.store, "deal", who=ws.acting):
            obligations.close(self.store, e, "withdrawn", "gone", minute, remember=False)
        buyer = next((n for n in ws.present if n.id == (sc.get("deal") or {}).get("buyer")), None)
        if buyer is None:
            return
        sheet = ws.deal_sheet(ws.acting, [(i.uid, i.quantity) for i in ws.player.character.inventory], buyer)
        obligations.open_(self.store, "deal", buyer.id, ws.acting, ws.and_list([r["name"] for r in sheet["rows"]]), minute,
                          {"kind": "sale", **sheet, "words": "", "place": ws.player.location, "input": None, "opened": minute, "steps": []},
                          key=f"deal:{ws.acting}:{buyer.id}")

    def dress_things(self, sc: dict) -> None:
        """What the character carries, knows and faces: the catalogues the interpreter is shown come from these."""
        from core.models import Ability, KeyItem
        from engine import equipment, inventory as inv, items, quests
        ws = self.ws
        c = ws.player.character

        def thing(spec: str):
            if spec.startswith("raw:"):
                return items.make_raw(spec[4:])
            if spec in inv.GOODS:
                return inv.make_good(spec, 1)
            return items.make(spec, "common", 5)
        c.inventory = [thing(x) for x in sc.get("pack", [])]
        if "worn" in sc:                                                   # (f888) the case's own gear, each in its slot
            c.equipment = {}
            for spec in sc["worn"]:
                item = thing(spec)
                c.equipment[equipment._target_slot(c, item)] = item
        else:
            c.equipment = dict(self.base_equipment)                        # (f888) the last case's `worn` gone before this one
        c.key_items = [KeyItem(id=k.lower().replace(" ", "_"), name=k, description="x") for k in sc.get("key_items", [])]
        ws.player.stash = [thing(x) for x in sc.get("stash", [])]
        base_ids = {a.id for a in self.base_actives}
        c.actives = [a for a in c.actives if a.id in base_ids]
        c.prepared = [a for a in c.prepared if a in base_ids]
        for ab in sc.get("abilities", []):
            combat_kind = ab.get("context", "combat")
            a = Ability(id=ab["id"], name=ab["name"], description="x", effect=ab.get("effect", "damage"), tier=ab.get("tier", "moderate"),
                        reach=ab.get("reach", "self" if ab.get("effect") in ("healing", "buff") else "ranged"),
                        resource=ab.get("resource", "mana"), context=combat_kind, cost=0, cooldown=0,
                        buff="mend" if ab.get("effect") == "buff" else "")
            c.actives.append(a)
            c.prepared.append(a.id)
        ps = self.store.load_place(ws.player.location)
        ps.ground = []
        for g in sc.get("ground", []):
            inv.leave_on_ground(ps, thing(g), self.store.meta.minutes)
        ps.carcasses = [{"creature": k, "level": 5, "minute": self.store.meta.minutes} for k in sc.get("carcasses", [])]   # (f690) fresh kills here
        self.store.save_place(ps)
        ws.wildlife = None
        if sc.get("wildlife"):
            from engine import combat
            cr = self.world.bestiary[sc["wildlife"]]
            ws.wildlife = (cr, [combat.fighter_from_creature(cr, 3, "normal", "e1", cr.name, "near")])
        ws.player.quests = [quests._quest(q.get("kind", "hunt"), q.get("letter", "F"), q["title"], self.store.meta.minutes, place=q.get("place", "greywood"),
                                          creature=q.get("creature", "wolf"), count=q.get("count", 2)) for q in sc.get("quests", [])]
        ws.player.delve = None
        if sc.get("dungeon"):
            ws.ensure_dungeons()
            ds = self.store.load_dungeons()
            d = next((x for x in ds if x["place"] == sc["dungeon"]), None) or (ds[0] if ds else None)   # a place with no dungeon beneath it: any one will do
            if d:
                ws.player.location = d["entrance"]
                if sc.get("delve"):
                    ws.player.delve = {"dungeon": d["id"], "floor": 0, "chamber": 1, "rest": False}
        if sc.get("board") and ws.guild_place_id():
            ws.ensure_board()

    def run(self, case: dict, plan=None) -> dict:
        """The case's line read and run. (f818) `plan` stands in for the case's own: a recorded misread fed through the engine."""
        import config
        if (case.get("scene") or {}).get("place", "trading_square") not in self.world.places:      # (f365) nowhere to stage it
            return {"handled_by": "unknown place", "kinds": [], "first": {}, "steps": [], "moves": [], "talked": [], "hire": [], "repairs": [], "read": None}
        self.dress(case.get("scene", {}))
        if fight_case(case):
            return self.run_fight(case, plan if plan is not None else case.get("plan"))
        self.plan = [dict(p) for p in ((plan if plan is not None else case.get("plan")) or [{"kind": "look"}])]
        self.ran.clear(); self.moves.clear(); self.talked.clear(); self.hire.clear(); self.notes.clear(); self.noticed.clear()
        text = case["text"]
        import contextlib, io
        from engine import candidates
        own = self.exit_aside is None and not self.live and bool(case.get("shortcut"))     # (f884) right only with the key on: read with it on
        was = {k: (k in candidates.I, candidates.I.get(k)) for k in ("exit_shortcut_aside", "ways_out_shown")} if own else {}
        if own:
            candidates.I.update(exit_shortcut_aside=True, ways_out_shown=True)
        aside = bool(candidates.I.get("exit_shortcut_aside"))
        try:
            with contextlib.redirect_stdout(io.StringIO()):                 # the game's own printing stays off the report
                self.ws.handle(text)
        finally:
            for k, (had, v) in was.items():
                if had:
                    candidates.I[k] = v
                else:
                    candidates.I.pop(k, None)
        rows = [json.loads(l) for l in open(config.TURN_LOG_PATH, encoding="utf-8")] if Path(config.TURN_LOG_PATH).exists() else []
        last = rows[-1] if rows and rows[-1].get("text") == text else {}
        first = self.ran[0][1].model_dump(exclude_defaults=True) if self.ran else {}
        return {"handled_by": last.get("handled_by", "nothing"), "kinds": [k for k, _ in self.ran], "first": first,
                "steps": [i.model_dump(exclude_defaults=True) for _, i in self.ran],
                "moves": list(self.moves), "talked": list(self.talked), "hire": [n for n, _ in self.hire],
                "repairs": [r.get("rule", "?") for r in (last.get("repairs") or [])] if last else [],
                "harmed": [who for what, who in self.noticed if what == "PersonHarmed"],
                "raw": last.get("raw") if last else None,                       # (f818) the model's reading before any repair
                "read": (last.get("interpreter") or [{}])[0].get("plan") if last else None,
                "aside": aside}                                                 # (f884) the exit shortcut's key as the line was read

    def run_fight(self, case: dict, plan) -> dict:
        """(f818) A line said in a fight: the fight set up as the case says (foes, allies, ground), the line read by the fight's own reader
        (scenes/combat_scene.py turn) with the model stood in for by the plan, and what the line became recorded, not played: the intent
        the reader gave, and the orders given to companions from who the line addresses. An ally's id here is ally_<id> (services/party)."""
        import random
        from engine import battlefield as bf, combat, party
        from scenes import combat_scene as cs
        from services.fight import FightSpec
        spec = case["scene"]["fight"]
        zones = {z["id"]: bf.BattleZone(id=z["id"], name=z.get("name", z["id"]), tags=list(z.get("tags", []))) for z in spec.get("zones") or []}
        zones = zones or {"a": bf.BattleZone(id="a", name="the ground")}
        field = bf.Battlefield(zones=zones, edges=[bf.BattleEdge(a=e[0], b=e[1], tags=list(e[2:])) for e in spec.get("edges") or []],
                               start=spec.get("start") or next(iter(zones)))
        foes = []
        for e in spec["foes"]:
            cr = self.world.bestiary[e["creature"]]
            foes.append(combat.fighter_from_creature(cr, int(e.get("level", 3)), "normal", e["id"], e.get("name", cr.name), e.get("spot", "near")))
        allies = [party.fighter({"id": a["id"], "name": a["name"], "role": a.get("role", "fighter"), "level": int(a.get("level", 3))})
                  for a in spec.get("allies") or []]
        svc = cs.service_of(self.ws, random.Random(818))
        fight, _ = svc.begin(FightSpec(creature=self.world.bestiary[spec["foes"][0]["creature"]], enemies=foes, allies=allies,
                                       battlefield=field, place=case["scene"].get("place", "")))
        for x in fight.fighters:
            x.zone_id = next((z.get("zone") for z in list(spec["foes"]) + list(spec.get("allies") or []) if x.id in (z["id"], f"ally_{z['id']}")),
                             None) or spec.get("player_zone") or field.start
        for status in spec.get("status") or []:                                          # a status the player stands under (frostwelded: no move)
            from engine import effects as fx
            fx.put_status(fight.player, status, 3)
        sc = cs.CombatScene(self.ws, fight, foes[0].name)
        self.ws.combat = sc
        rec = {"orders": [], "acts": [], "free": [], "refused": []}
        self.notes.clear()
        sc.give_orders = lambda who, kind, target, by="": rec["orders"].append({"told": [a.id for a in who], "kind": kind, "target": target}) or True

        def act(intent, text, who=""):
            """The steps scene.act takes before the round (the power for outside a fight, a consumable, the refusal of a move, the foe the
            words name), by the scene's own methods; the round itself, with its dice, is not played."""
            away = sc.outside_ability(intent, text)
            if away:
                rec["refused"].append(away)
            elif intent.kind == "item":
                rec["free"].append(intent)
            elif sc.refusal(intent, text):
                rec["refused"].append(self.notes[-1] if self.notes else "refused")
            else:
                rec["acts"].append(sc.aim(intent, text, say=False))
        sc.act = act
        sc.free_item = lambda intent, text, who="": rec["free"].append(intent)
        sc.after_free = lambda text, who="": None
        read = []
        interpret = sc.interpret

        def interpreted(text):                                                           # (f819) what the fight's reader got, live from the model
            out = interpret(text)
            read.append(out.model_dump(exclude_defaults=True))
            return out
        sc.interpret = interpreted
        self.stub.a_CombatIntent = lambda u, k: dict(plan)                               # offline; live the stand-in passes the request on (Bench)
        keyed = (True if (plan or {}).get("zone") else None) if self.zone_key is None and not self.live else self.zone_key
        had, was = "move_names_zone" in combat.RULES, combat.RULES.get("move_names_zone")
        if keyed is not None:
            combat.RULES["move_names_zone"] = bool(keyed)                                # the zone is part of the reading only with the key on
        try:
            import contextlib, io
            with contextlib.redirect_stdout(io.StringIO()):
                sc.turn(case["text"])
        finally:
            if had:
                combat.RULES["move_names_zone"] = was
            else:
                combat.RULES.pop("move_names_zone", None)                                # as it was: the key absent stays absent
            self.ws.combat = None
            self.store.save_combat(None)                                                 # the fight was a stage, not a save's
        intents = rec["acts"] + rec["free"]
        return {"handled_by": "fight", "kinds": [i.kind for i in intents], "first": intents[0].model_dump(exclude_defaults=True) if intents else {},
                "steps": [i.model_dump(exclude_defaults=True) for i in intents], "moves": [], "talked": [], "hire": [], "repairs": [],
                "orders": rec["orders"], "refused": rec["refused"], "harmed": [], "raw": read[:1] or None, "read": read[0] if read and self.live else None}


def judge(got: dict, expect: dict) -> list[str]:
    """What is wrong with the outcome, in words; empty when it is right."""
    bad = []
    if "handled_by" in expect and got["handled_by"] != expect["handled_by"]:
        bad.append(f"handled by {got['handled_by']}, not {expect['handled_by']}")
    if "kinds" in expect and got["kinds"] != list(expect["kinds"]):
        bad.append(f"ran {got['kinds']}, not {list(expect['kinds'])}")
    for k, v in (expect.get("first") or {}).items():
        if str(got["first"].get(k, "")).lower() != str(v).lower():
            bad.append(f"first.{k} = {got['first'].get(k, '')!r}, not {v!r}")
    if "moves" in expect and got["moves"] != list(expect["moves"]):
        bad.append(f"moved to {got['moves']}, not {list(expect['moves'])}")
    for i, want in enumerate(expect.get("steps") or []):
        step = got["steps"][i] if i < len(got["steps"]) else {}
        for k, v in (want or {}).items():
            if k.endswith("!"):                                           # "speech!": what the field must NOT be
                if str(step.get(k[:-1], "")).lower() == str(v).lower():
                    bad.append(f"step {i + 1}.{k[:-1]} is still {v!r}")
            elif str(step.get(k, "")).lower() != str(v).lower():
                bad.append(f"step {i + 1}.{k} = {step.get(k, '')!r}, not {v!r}")
    if "orders" in expect and got.get("orders", []) != list(expect["orders"]):      # (f818) a fight's line: who it told what
        bad.append(f"gave orders {got.get('orders', [])}, not {list(expect['orders'])}")
    if "refused" in expect and bool(got.get("refused")) != bool(expect["refused"]):      # (f818) a move or power the fight refused before the round
        bad.append(f"refused {got.get('refused') or 'nothing'}, not {expect['refused']}")
    if "harmed" in expect and list(got.get("harmed") or []) != list(expect["harmed"]):      # (f818) the law was told a hand was laid on these
        bad.append(f"a hand laid on {got.get('harmed') or []}, not {list(expect['harmed'])}")
    if "most" in expect and len(got["kinds"]) > int(expect["most"]):
        bad.append(f"{len(got['kinds'])} steps ran; at most {expect['most']} should")
    for rule in expect.get("repairs") or []:                      # (f648) for what an owed case does today: the repairs that change it
        if rule not in (got.get("repairs") or []):
            bad.append(f"not changed by {rule}")
    for rule in expect.get("not_by") or []:                       # (f648) a rule that must not take this line, or change its plan
        if got["handled_by"] == rule:
            bad.append(f"taken by {rule}, which must not take it")
        elif rule in (got.get("repairs") or []):
            bad.append(f"changed by {rule}, which must not change it")
    return bad


def expected(case: dict, aside: bool | None = None) -> dict:
    """(f884) The expect in force as the line was read: `aside` with the exit shortcut aside, `shortcut` with it in place, else `expect`."""
    return (case.get("aside") if aside else case.get("shortcut")) or case.get("expect") or {}


def names_zone(case: dict) -> bool:
    """(f819) A fight case whose right reading names the zone a move goes to (its plan, or the expect's first)."""
    return fight_case(case) and bool((case.get("plan") or {}).get("zone") or ((case.get("expect") or {}).get("first") or {}).get("zone"))


def held_off(cases: list[dict], live: bool, zone_key: bool | None = None) -> tuple[list[dict], list[dict], bool | None]:
    """(f819) With the zone key off (combat.yaml move_names_zone, or the run's --zone-key), a fight case that names a zone cannot be read
    right by any reader: the zone is not offered. Those are held out of the count, and reported, live and offline alike (f834). Offline with no
    --zone-key the case's own reading turns the key on, so none is held. Returns (the cases to read, those held out, the key's state, None
    offline with no --zone-key)."""
    if not live and zone_key is None:
        return cases, [], None
    from engine import combat
    state = bool(combat.move_names_zone() if zone_key is None else zone_key)
    held = [c for c in cases if not state and names_zone(c)]
    return [c for c in cases if not any(c is h for h in held)], held, state


def evaluate(cases: list[dict], live: bool = False, quiet: bool = False, save: str = SAVE, source=None, zone_key: bool | None = None,
             ways_out: bool | None = None, exit_aside: bool | None = None, forage_seek: bool | None = None,
             put_away: bool | None = None) -> dict:
    from engine import candidates
    if exit_aside and ways_out is False:
        raise ValueError("exit_shortcut_aside on needs ways_out_shown on (engine/data_check.py): the reader must be shown the ways out")
    cases, held, state = held_off(cases, live, zone_key)
    was = {k: (k in candidates.I, candidates.I.get(k)) for k in ("ways_out_shown", "exit_shortcut_aside", "forage_seek_told", "put_away_read")}
    if ways_out is not None:                                         # (f881) the reader shown each way out, for this run: live, an arm of its measure
        candidates.I["ways_out_shown"] = bool(ways_out)
        if not quiet:
            print(f"ways out shown to the reader: {'on' if ways_out else 'off'}" + ("" if live else " (offline the reading is the case's own)"))
    if exit_aside is not None:                                       # (f884) the exit shortcut aside for this run, and the ways shown with it
        candidates.I["exit_shortcut_aside"] = bool(exit_aside)
        if exit_aside:
            candidates.I["ways_out_shown"] = True
        if not quiet:
            print(f"exit shortcut aside: {'on (ways_out_shown on with it: the key needs it)' if exit_aside else 'off'}")
    if forage_seek is not None:                                      # (f886) the reader asked for a forage's seek, for this run: an arm of its measure
        candidates.I["forage_seek_told"] = bool(forage_seek)
        if not quiet:
            print(f"forage seek told to the reader: {'on' if forage_seek else 'off'}" + ("" if live else " (offline the reading is the case's own)"))
    if put_away is not None:                                         # (f888) the reader told the put_away kind, for this run: an arm of its measure
        candidates.I["put_away_read"] = bool(put_away)
        if not quiet:
            print(f"put away told to the reader: {'on' if put_away else 'off'}" + ("" if live else " (offline the reading is the case's own)"))
    try:
        bench = Bench(live=live, save=save, source=source)
        bench.zone_key, bench.exit_aside = zone_key, exit_aside
        try:
            out = _scored(bench, cases, live, quiet)
        finally:
            bench.close()                                            # (f743) its save let go, so the next bench may clear it
        out["ways_out"] = candidates.I.get("ways_out_shown")
        out["forage_seek"] = candidates.I.get("forage_seek_told")       # (f886) the key as the run had it
        out["put_away"] = candidates.I.get("put_away_read")             # (f888) the key as the run had it
    finally:
        for k, (had, v) in was.items():
            if had:
                candidates.I[k] = v
            else:
                candidates.I.pop(k, None)                            # (f881) as it was: the key absent stays absent
    out["zone_key"], out["not_offered"] = state, [c["name"] for c in held]
    if held and not quiet:
        print(f"not offered with the key off: {len(held)} fight case(s) that name a zone, in no count: {', '.join(c['name'] for c in held)}")
    if out["shortcut_took"] and not quiet:
        print(f"taken by the exit shortcut with its key off: {len(out['shortcut_took'])} case(s) right only with the reader, in no count: "
              + "; ".join(f"{t['name']} ({t['handled_by']}, moved to {t['moves']})" for t in out["shortcut_took"]))
    return out


def group_of(case: dict, e: dict | None = None) -> str:

    """What a case is about, for the table by kind: the intercept it expects, else the first kind it expects. (f884) e: the expect in force."""
    e = (case.get("expect") or {}) if e is None else e
    if fight_case(case):
        return "fight:zone" if names_zone(case) else "fight"           # (f818) a line said in a fight, read by the fight's own reader; (f819) one that names a zone apart: it is readable only with the key on
    if e.get("handled_by") and e["handled_by"] != "interpret":
        return f"intercept:{e['handled_by']}"
    kinds = e.get("kinds") or []
    return kinds[0] if kinds else ("move" if e.get("moves") else "other")


def reading_has(raw, recorded, fight: bool = False) -> bool:
    """(f818) An account's recorded reading is the model's: the same steps in number and kind, and every field the account names in the
    step it names (a field the account does not name is free)."""
    held = [shaped(s, fight) for s in (raw or [])]
    rec = [shaped(r, fight) for r in ([recorded] if isinstance(recorded, dict) else recorded)]       # (f819) a fight's reading is one intent
    return len(held) == len(rec) and all(m.get("kind") == r.get("kind") and all(k in m and str(m[k]).lower() == str(v).lower() for k, v in r.items())
                                         for m, r in zip(held, rec))


def judge_raw(raw, expect: dict) -> list[str]:
    """(f818) What is wrong with the model's reading itself, by the case's expect, before any repair: the kinds, the first step, the steps
    and the moves it asks for. What only a repair or an intercept can show (repairs, not_by, handled_by) is not asked of it."""
    steps = [dict(s) for s in raw or []]
    got = {"handled_by": "interpret", "kinds": [s.get("kind", "") for s in steps], "first": steps[0] if steps else {}, "steps": steps,
           "moves": [s.get("destination", "") for s in steps if s.get("kind") == "move"], "repairs": []}
    return judge(got, {k: v for k, v in expect.items() if k in ("kinds", "first", "steps", "moves", "most")})


def known_misreads(cases: list[dict], outcomes: dict) -> dict:
    """(f818) The cases that carry a recorded misread, by what the MODEL returned, before the plan's repairs. Still misread: it returned the
    recorded misread again, or a reading the case's expect calls wrong (`how`: again, different), with `mended` when a repair then made
    the case pass; or it gave no reading (no reading), or an intercept took the line before the model was asked (taken). Now read right:
    its own reading passes the case's expect as it stands. `outcomes` is {case name: {"bad": what was wrong after the repairs,
    "raw": the model's reading, "failed": it gave none, "handled_by": who took the line}}."""
    still, right = [], []
    for c in cases:
        m, o = c.get("misread"), outcomes.get(c["name"])
        if not m or o is None:
            continue
        if o.get("failed"):
            still.append({"name": c["name"], "how": "no reading", "mended": False})
        elif o.get("raw") is None:
            still.append({"name": c["name"], "how": "taken", "by": o.get("handled_by", "?"), "mended": False})
        else:
            again = same_reading(o["raw"], m["reading"], fight_case(c)) if m["record"] == "turn_row" else reading_has(o["raw"], m["reading"], fight_case(c))
            if again or judge_raw(o["raw"], c.get("expect") or {}):
                still.append({"name": c["name"], "how": "again" if again else "different", "mended": not o["bad"]})
            else:
                right.append(c["name"])
    return {"still": still, "right": right}


HOW = {"again": "the model returned the recorded misread again", "different": "the model returned a different wrong reading",
       "no reading": "the model gave no usable reading"}


def show_known(known: dict) -> str:
    out = [f"known misreads: {len(known['still'])} still misread, {len(known['right'])} now read right"]
    out += [f"  still misread  {s['name']}: " + (f"taken before the model (handled_by {s['by']})" if s["how"] == "taken" else HOW[s["how"]])
            + (" (mended by a repair)" if s.get("mended") else "") for s in known["still"]]
    out += [f"  now read right {n}" for n in known["right"]]
    return chr(10).join(out)


def _scored(bench: Bench, cases: list[dict], live: bool, quiet: bool) -> dict:
    results, wrong, owed = [], [], []
    by_kind: dict[str, list[int]] = {}                               # right as the game is: owed is wrong, and an owed mark gone stale right
    taken_wrong = missed = 0
    outcomes: dict[str, dict] = {}
    took: list[dict] = []                                            # (f884) today's stage with the shortcut's key off: held out of the count
    used: dict[str, dict] = {}                                       # (f884) the expect each counted case was judged on
    from engine import candidates
    from llm.errors import LLMError
    for case in cases:
        try:
            got = bench.run(case)
        except LLMError as e:
            # (f533) live, the model gave no reading this case could use, every try (cut off, refused, the server down): the case is
            # wrong and the run goes on, so a setting that fails more is counted for it rather than ending the measure at its first
            got = {"handled_by": "model_failed", "kinds": [], "first": {}, "steps": [], "moves": [], "talked": [], "hire": [],
                   "repairs": [], "read": None, "error": str(e)[:200], "aside": bool(candidates.I.get("exit_shortcut_aside"))}
        exp = expected(case, got.get("aside"))
        bad = judge(got, exp)
        if case.get("shortcut") and not got.get("aside") and not bad:
            took.append({"name": case["name"], **{k: got[k] for k in ("handled_by", "kinds", "moves")}})   # (f884) what the shortcut did, for both arms
            if not quiet:
                print(f"held {case['name']:<36} {got['handled_by']:<16} {got['kinds']}  (today's stage, the exit shortcut's key off)")
            continue
        used[case["name"]] = exp
        want = exp.get("handled_by")
        if bad and want and got["handled_by"] != "model_failed":      # (f533) not an intercept's doing
            if want == "interpret" and got["handled_by"] != "interpret":
                taken_wrong += 1
            elif want != "interpret" and got["handled_by"] == "interpret":
                missed += 1
        row = by_kind.setdefault(group_of(case, exp), [0, 0])
        row[1] += 1
        row[0] += not bad
        owes = case.get("owed") or {}
        if owes and got["handled_by"] != "model_failed":              # (f648) wrong today in the way it is owed, to a named fix
            if bad and not judge(got, owes.get("now") or {}):
                owed.append(case["name"])
                bad = []
            elif bad:
                bad = bad + [f"and not as it is owed ({owes.get('now')})"]
            elif not live:                                            # live, the model's own reading may have gone round it
                bad = [f"right now, but marked owed to {owes.get('fix')}: take the mark off"]
        results.append((case["name"], got, bad))
        outcomes[case["name"]] = {"bad": bad, "raw": got.get("raw"), "failed": got["handled_by"] == "model_failed", "handled_by": got["handled_by"]}
        if bad:
            wrong.append(case["name"])
        if not quiet:
            print(("owed " if case["name"] in owed else "ok   " if not bad else "FAIL ") + f"{case['name']:<36} {got['handled_by']:<16} {got['kinds']}"
                  + ("" if not bad else "  <- " + "; ".join(bad)) + (f"  (owed to {owes.get('fix')})" if case["name"] in owed else "")
                  + (f"  (model read {got['read']})" if live and got.get("read") is not None else ""))
    n = len(cases) - len(took)
    fired: dict[str, int] = {}
    for _, got, _ in results:
        for r in got.get("repairs") or []:
            fired[r] = fired.get(r, 0) + 1
    failed = sum(1 for _, got, _ in results if got["handled_by"] == "model_failed")
    right = [got for name, got, bad in results if not bad and name not in owed]          # (f648) an owed case is not a rule seen acting rightly
    acted = {got["handled_by"] for got in right} | {r for got in right for r in got.get("repairs") or []}
    summary = {"cases": n, "right": n - len(wrong) - len(owed), "wrong": wrong, "owed": owed, "model_failed": failed,
               "intercept_took_wrongly": taken_wrong, "intercept_missed": missed,
               "known_misreads": known_misreads(cases, outcomes) if live else {"still": [], "right": []},      # (f818) offline the plan is the right reading
               "by_kind": {k: f"{r}/{t}" for k, (r, t) in sorted(by_kind.items())}, "repairs": dict(sorted(fired.items(), key=lambda x: -x[1])),
               "acted": sorted(acted - {"interpret", "nothing"}),                                  # (f648) every rule seen to act on a case it got right
               "held_off": sorted({r for name, e in used.items() if name not in owed and name not in wrong
                                   for r in e.get("not_by") or []}),                 # a rule seen held off, by a case it got right
               "shortcut_took": took}                                                # (f884) today's stage with the key off, in no count
    if not quiet:
        print(f"\n{summary['right']}/{n} right" + (f", {len(owed)} owed" if owed else "")
              + f"; intercepts took {taken_wrong} line(s) that were not theirs and missed {missed} that were"
              + (" (live: the model's reading counted)" if live else " (offline: the model's reading is the case's own)")
              + (f"; the model gave no usable reading {failed} time(s)" if failed else ""))
        print("by kind: " + ", ".join(f"{k} {v}" for k, v in summary["by_kind"].items()))
        print("repairs fired: " + (", ".join(f"{k} {v}" for k, v in summary["repairs"].items()) or "none"))
        if wrong:
            print("wrong: " + ", ".join(wrong))
        if live and any(c.get("misread") for c in cases):
            print(show_known(summary["known_misreads"]))
    return summary


def joined_problems(base: list[dict], more: list[dict]) -> list[str]:
    """(f818) A name or a line that is in both files is a problem of the pair, whatever each file is alone."""
    names, texts = {c["name"] for c in base}, {c["text"] for c in base}
    return ([f"{c['name']}: the name is already in the corpus" for c in more if c["name"] in names]
            + [f"{c['name']}: the line is already in the corpus" for c in more if c["text"] in texts])


def harmless(cases: list[dict], save: str = SAVE) -> dict:
    """(f818) Each recorded misread that holds its steps, fed through the engine as if the model had read it. Only a case with a
    `harmless` spec (the expect grammar, and `harmed` for who the law was told a hand was laid on) is judged, and only at the plan stage:
    the intercepts, the repairs, the audit and the law's check of a hand laid on someone. The bench stands in for the handlers (on_buy and
    the rest), so what a handler would then do is not seen: those cases are returned as not checked, with the handler each reached.
    A failure of a key the case's `harmless.known` names is a known harm (listed, not a failure); any other failure, of the same case too,
    is a failure. Returns checked (names), failed ({name: what is wrong}), known ({name: {key: {what, bad}}}), unchecked, faults."""
    bench = Bench(save=save)
    checked, failed, known, unchecked, faults = [], {}, {}, {}, {}
    try:
        for c in cases:
            m = c.get("misread") or {}
            if not m.get("reading"):
                continue
            try:
                got = bench.run(c, plan=m["reading"])
            except Exception as e:                                    # the engine failing on a reading is a fault, whatever the case says
                faults[c["name"]] = f"{type(e).__name__}: {e}"[:200]
                continue
            if c.get("harmless") is None:
                unchecked[c["name"]] = [f"on_{k}" for k in got["kinds"]]
                continue
            checked.append(c["name"])
            for key, want in c["harmless"].items():                  # each key judged alone: a known harm hides only the key it names
                if key == "known":
                    continue
                bad = judge(got, {key: want})
                if bad and key in (c["harmless"].get("known") or {}):
                    known.setdefault(c["name"], {})[key] = {"what": c["harmless"]["known"][key], "bad": bad}
                elif bad:
                    failed.setdefault(c["name"], []).extend(bad)
    finally:
        bench.close()
    return {"checked": checked, "failed": failed, "known": known, "unchecked": unchecked, "faults": faults}


def promote_case(row: dict) -> dict:
    """A case stub from a turn-log row: the scene as the interpreter saw it, the plan the model read; `expect` is for the reader to fill."""
    call = (row.get("interpreter") or [{}])[0]
    roles = call.get("roles") or {}
    present = [{"id": i, "name": lbl, "role": roles.get(i, "merchant")} for i, lbl in (row.get("present") or {}).items()]
    scene = {"place": row.get("place", "trading_square"), "present": present}
    return {"name": "promoted_line", "text": row["text"], "scene": scene, "plan": row.get("raw") or call.get("plan") or [{"kind": "look"}],
            "expect": {"handled_by": row.get("handled_by", "interpret"), "kinds": [s.get("kind") for s in (row.get("final") or [])]}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--also", default="", help="(f834) a file of staged cases read beside the corpus, offline, --live and --harmless: new lines wait there until the owner has read them")
    ap.add_argument("--zone-key", choices=("on", "off"), default="", help="(f819) a fight's zone key (combat.yaml move_names_zone) for this run's fight lines, "
                    "live too: on offers the zones a move may go to; unset, a live run has the key as data has it and an offline run "
                    "reads each case with the key its own reading needs")
    ap.add_argument("--ways-out", choices=("on", "off"), default="", help="(f881) interpret.yaml ways_out_shown for this run: on shows the reader "
                    "each way out of here by its road and direction; unset, as data has it. Offline it changes nothing (the reading is the case's own)")
    ap.add_argument("--exit-aside", choices=("on", "off"), default="", help="(f884) interpret.yaml exit_shortcut_aside for this run: on, the exit "
                    "shortcut and the hire's late row take no line and ways_out_shown is set on with it (the key needs it); off, a case right only "
                    "with the key on is judged on today's stage, held out of the count and listed with what the shortcut did; unset, as data has "
                    "it (offline such a case is read with it on)")
    ap.add_argument("--forage-seek", choices=("on", "off"), default="", help="(f886) interpret.yaml forage_seek_told for this run: on asks the "
                    "reader to put what a forage gathers in seek; unset, as data has it. Offline it changes nothing (the reading is the case's own)")
    ap.add_argument("--put-away", choices=("on", "off"), default="", help="(f888) interpret.yaml put_away_read for this run: on tells the "
                    "reader the put_away kind and shows it what is worn and held; unset, as data has it. Offline it changes nothing (the reading "
                    "is the case's own)")
    ap.add_argument("--harmless", action="store_true", help="(f818) feed each recorded misread through the engine offline and report what it does")
    ap.add_argument("--promote", nargs=2, metavar=("LOG", "INDEX"))
    ap.add_argument("--corpus", default="", help="(f365) another case file, e.g. data/replay/interp_corpus.yaml from tools/interp_corpus.py")
    from tools import runtime_cli
    runtime_cli.add_args(ap)
    a = ap.parse_args()
    if a.promote:
        lines = [l for l in Path(a.promote[0]).read_text(encoding="utf-8").splitlines() if l.strip()]
        print(yaml.safe_dump([promote_case(json.loads(lines[int(a.promote[1])]))], sort_keys=False, allow_unicode=True))
        sys.exit(0)
    cases = load_cases(Path(a.corpus)) if a.corpus else load_cases()
    if a.also:
        more = load_cases(Path(a.also))
        twice = joined_problems(cases, more)
        if twice:
            raise SystemExit(f"{a.also}: " + "; ".join(twice[:5]))
        cases = cases + more
    if a.only:
        frags = [f.strip() for f in a.only.split(",") if f.strip()]
        cases = [c for c in cases if any(f in c["name"] for f in frags)]
    if a.harmless:
        h = harmless(cases)
        nknown = sum(len(v) for v in h["known"].values())
        print(f"{len(h['checked'])} checked at the plan stage: {len(h['failed']) + nknown} failure(s), {nknown} of them known; "
              f"{len(h['faults'])} fault(s)")
        for n, e in h["failed"].items():
            print(f"  FAILS {n}: {'; '.join(e)}")
        for n, ks in h["known"].items():
            for key, e in ks.items():
                print(f"  known {n} [{key}]: {'; '.join(e['bad'])} ({e['what']})")
        for n, e in h["faults"].items():
            print(f"  FAULT {n}: {e}")
        print(f"{len(h['unchecked'])} not checked: the bench stands in for the handlers, so harm done by a handler cannot be seen here")
        for n, k in h["unchecked"].items():
            print(f"  not checked {n}: reached {', '.join(k) or 'no handler'}")
        sys.exit(1 if h["faults"] or h["failed"] else 0)
    if a.exit_aside == "on" and a.ways_out == "off":
        raise SystemExit("--exit-aside on with --ways-out off: interpret.yaml exit_shortcut_aside on needs ways_out_shown on")   # (f884) as data_check
    server = runtime_cli.load(a) if a.live else None            # (f529) the game's own server, as the game starts it
    try:
        out = evaluate(cases, live=a.live, source=server.source if server is not None else None,
                       zone_key={"on": True, "off": False}.get(a.zone_key), ways_out={"on": True, "off": False}.get(a.ways_out),
                       exit_aside={"on": True, "off": False}.get(a.exit_aside), forage_seek={"on": True, "off": False}.get(a.forage_seek),
                       put_away={"on": True, "off": False}.get(a.put_away))
    finally:
        if server is not None:
            server.close()
    sys.exit(1 if out["wrong"] else 0)
