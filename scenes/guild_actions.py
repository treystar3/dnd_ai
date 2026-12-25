"""The adventurers' guild and quests in play: joining, the board, contracts, turn-ins, ranks and perks,
and personal requests from the people of the world."""

import random
import re
import config

from core.models import Item, KeyItem
from engine import public_identity, regard
from engine import clock, combat, inventory as inv, leveling, money, purse, quests
from ui import console
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written

G = quests.G
NO_CLERK_LINE = "You take contracts from the board, and the clerk has to be here to record them."          # (f924) one line for the pane's click and the typed accept
GONE_REQUEST_LINE = "That request is no longer open."          # (f954) one line for the pane's click and the answer to "which request?"


class GuildActions:

    # ---------- state ----------

    @property
    def rank(self) -> str:
        return self.player.guild_rank

    def guild_perks(self) -> dict:
        return quests.perks(self.rank)

    @property
    def GUILD_ROLES(self) -> tuple[str, ...]:
        """(f856) The roles that know the guild's rules: those whose knowledge groups in data/world/roles.yaml hold the guild."""
        return tuple(r for r, x in self.world.roles.items() if "guild" in x.knowledge_groups)

    def guild_knowledge(self, npc) -> list[str]:
        """What a guild person knows for certain about how the guild works, from its real rules, and (for the clerk and master, who keep the
        register) where this stranger stands. Without it the model has the clerk shrug at a question every clerk could answer."""
        role = self.world.roles.get(npc.role)
        if role is None or "guild" not in role.knowledge_groups:
            return []
        out = [f"THE GUILD'S RULES (you know them well; answer questions about them plainly and exactly, with these numbers): joining costs "
               f"{money.words(G['joining_fee'])} at the clerk's desk and starts you at rank F. Ranks run F, E, D, C, B, A, S. "
               f"A member holds {G['base_active']} contracts at once. Only the guild's own contracts count toward promotion; "
               "personal requests from townsfolk pay less and do not count."]
        for letter in quests.LETTERS[1:]:
            need = G["ranks"][letter]["requires"]
            below = quests.LETTERS[quests.LETTERS.index(letter) - 1]
            out.append(f"Rank {letter}: you must be level {need['level']} and have finished {need['completed']} guild contracts at rank {below} or higher, "
                       "then win a trial: a duel at the guild hall against an examiner of that rank, where neither of you can die (the blow that would end either of you decides it) "
                       f"and no potions are allowed; if you lose you wait {G['trial']['retry_days']} days to try again. "
                       f"It brings: {quests.describe_perks(letter)}.")
        if npc.role in ("guild_clerk", "guild_master"):
            if not self.rank:
                out.append("The stranger has not joined the guild.")
            else:
                nxt = quests.next_rank(self.rank)
                if nxt:
                    need = G["ranks"][nxt]["requires"]
                    counted = sum(n for l, n in self.player.guild_done.items() if quests.LETTERS.index(l) >= quests.LETTERS.index(self.rank))
                    lvl = self.player.character.level
                    lvl_need, done_need = need["level"], need["completed"]
                    lvl_text = "met" if lvl >= lvl_need else f"{lvl_need - lvl} levels to go"
                    done_text = "met" if counted >= done_need else f"{done_need - counted} more to go"
                    out.append(f"The stranger is a rank {self.rank} member, level {lvl}, with {counted} qualifying contracts finished. "
                               f"For rank {nxt} they need level {lvl_need} ({lvl_text}) and {done_need} contracts ({done_text}). "
                               "Your register shows this; tell them.")
                else:
                    out.append(f"The stranger holds the highest rank, {self.rank}.")
        return out

    def clerk_here(self):
        return next((n for n in self.present if n.role == "guild_clerk"), None)

    FEES = (("join_guild", "joining_fee_of"),)             # (f660) a deed this part takes coin for (inventory_actions.fee_asked)

    def joining_fee_of(self, npc):
        """(f660) The clerk takes coin for the joining fee, while the player is no member: (price, words that name it, what it is)."""
        if npc.role != "guild_clerk" or self.rank:
            return None
        return G["joining_fee"], ("join", "fee", "guild", "regist", "member", "sign", "enrol"), "the guild's joining fee"

    def guild_place_id(self) -> str | None:
        """The hall you're standing in, or else the first one (the home hall)."""
        if self.place.type == "guild":
            return self.place.id
        return next((p.id for p in self.world.places.values() if p.type == "guild"), None)

    def hall_here(self) -> str | None:
        """The guild hall whose board is in reach: the one you stand in, or the one in this town. None on the road or in a town without one."""
        return quests.hall_in(self.world, self.player.location)      # (f854) by place, so a note reads it for any character

    def ensure_board(self) -> list[dict]:
        gid = self.hall_here()
        if not gid:
            return []
        from engine import mentor
        if mentor.board_hers(self.player):                                # (f859) from the approach on
            return mentor.tutorial_board(self.player, self.minutes)       # during the lesson the board holds one posting: her hunt
        state = self.store.load_place(gid)
        day = clock.day(self.minutes)
        if state.board_day < 0 or day >= state.board_day + G["board_refresh_days"]:
            from engine import operation as _op
            if _op.current() is None and self.store._armed:          # (f470) read during the understanding, outside any operation: the
                with self.operation("board", getattr(self, "last_text", ""), world=True):   # refresh is a `board` operation of its own
                    self.refresh_board(gid, state, day)
                state = self.store.load_place(gid)
            else:                                                     # (f673) inside an operation, posted without its stakes: their model
                self.refresh_board(gid, state, day, stakes=_op.current() is None)   # call, made inside a hand-over that changes what it
        return state.board                                            # reads, drifted and undid the hand-over

    def refresh_board(self, gid: str, state, day: int, stakes: bool = True) -> None:
        """The board posted anew: what was kept of the last one, the new postings, their stakes (who asked, and why), saved."""
        tier = quests.hall_tier(self.world, gid)
        size = G["board_size"] + self.guild_perks()["board"] + tier["size"]
        rng = random.Random(f"{self.store.meta.seed}:board:{gid}:{day}")
        world_state = self.store.load_world_state() or {}
        live = {th["id"] for th in world_state.get("threads", []) if th["status"] == "active"}
        kept = []
        if state.board_day >= 0:
            passes = min(3, max(1, (day - state.board_day) // max(1, G["board_refresh_days"])))
            dungeons = {d["id"] for d in self.store.load_dungeons()}
            for q in state.board:
                if q.get("dungeon") and q["dungeon"] not in dungeons:
                    continue
                if q["thread"] in live if q.get("thread") else rng.random() < G["board_keep"] ** passes:
                    kept.append(q)
        ordinary = [q["id"] for q in kept if not q.get("thread")]
        cut = set(ordinary[max(0, size - (len(kept) - len(ordinary))):])   # (f977) never a live situation's posting
        kept = [q for q in kept if q["id"] not in cut]
        state.board = quests.post_board(self.world, self.store, self.minutes, size, rng, self.rank or "F", gid,
                                        existing=kept)
        kept_ids = {q["id"] for q in kept}
        from engine import stakes as _stakes
        _stakes.plan(self, gid, [q for q in state.board if q["id"] not in kept_ids], ask=stakes)   # (f322) who asked, and why
        state.board_day = day
        self.store.save_place(state)

    # ---------- display ----------

    def board_data(self) -> dict:
        """Everything the board pane shows, as plain data: each posting with whether it can be taken now and why not,
        the contracts held, and any personal request someone here has for the player."""
        c = self.player.character
        board = self.ensure_board()
        bonus = self.guild_perks()["reward_bonus"]
        rank = self.rank or "F"
        clerk = self.clerk_here()
        limit = G["base_active"] + self.guild_perks()["active"]
        held_guild = sum(1 for x in self.player.quests if x["guild"])
        looking = any(x["kind"] == "missing" for x in self.player.quests)
        postings = []
        for n, q in enumerate(board, 1):
            coins, xp = quests.reward(q["letter"], True, bonus)
            mult = q.get("multiplier", 1)
            why = ""
            if not self.rank:
                why = "Join the guild first."
            elif not clerk:
                why = "The clerk must be here to record it."
            elif not quests.at_or_below(q["letter"], rank):
                why = f"Needs rank {q['letter']}. You're rank {self.rank}."
            elif held_guild >= limit:
                why = f"You hold {limit} guild contracts already."
            elif q["kind"] == "missing" and looking:
                why = "You are already looking for someone."
            trip = ""
            if q["kind"] == "bounty" and q.get("place") in self.world.places:
                route = self.outing_route(self.player_of(self.acting).location, q["place"])
                if route:
                    trip = " · ".join(("elite", clock.walk_words(route[1])))
            postings.append({"id": q["id"], "n": n, "letter": q["letter"], "title": q["title"], "trip": trip,
                             "for": (f"Posted for {q['issuer_name']}, {q.get('issuer_role', '')}".rstrip(", ") + (f": {q['reason']}" if q.get("reason") else ""))
                             if q.get("issuer") not in (None, "guild") else "",
                             "reward": money.fmt(round(coins * mult)), "xp": round(xp * mult),
                             "ok": not why, "why": why})
        held = [{"id": q["id"], "n": n, "letter": q["letter"], "title": q["title"], "guild": bool(q["guild"]),
                 "line": quests.progress_line(q, self.pack, self.minutes, self.player_of(self.acting).quests)}
                for n, q in enumerate(self.player.quests, 1)]
        from engine import obligations                                     # (f481) requests standing, from the registry
        asked = {n.id: (n, obligations.addressed(self, "request", n)) for n in self.present}
        requests = []
        for npc, offer in asked.values():
            if offer is not None:
                terms = offer.data["terms"]
                coins, xp = quests.reward(terms["letter"], False)
                multiplier = terms.get("multiplier", 1)
                requests.append({"n": len(board) + len(requests) + 1, "npc": npc.id, "name": npc.label(self.acting),
                                 "letter": terms["letter"], "title": terms["title"], "reward": money.fmt(round(coins * multiplier)),
                                 "xp": round(xp * multiplier)})
        hall = self.hall_here()
        return {"hall": self.world.places[hall].name if hall else "", "member": bool(self.rank), "rank": self.rank, "fee": money.fmt(G["joining_fee"]),
                "fee_ok": c.coins >= G["joining_fee"], "clerk": bool(clerk), "postings": postings, "held": held,
                "requests": requests, "purse": money.fmt(c.coins), "hires": self.board_hires() if hall else [],
                "lesson": bool(__import__("engine.mentor", fromlist=["tutorial_on"]).tutorial_on(self.player))}

    def board_hires(self) -> list[dict]:
        """Adventurers looking for work at this hall, for the board pane (f281): the week's roster with a Hire button each; none while
        her lesson runs (f283)."""
        from engine import mentor, party as rules
        from engine.party import P
        c = self.player.character
        full = len(self.player.party) >= P["max_party"]
        inside = self.place.type == "guild"                  # (f298) hiring is done in the hall, as typing it is; the pane shows the town's hall from anywhere
        away = "" if inside else "Hire them in person, at the guild hall."
        out = []
        if not self.rank or mentor.tutorial_on(self.player):
            return out                                        # her lesson: no one (f283); (f862) her own row is gone, her record stands at the hall
        for m in self.party_roster():
            why = "Your party is full." if full else ("Join the guild first." if not self.rank else "") or away or (f"Wants {money.fmt(m['fee'])}. You have {money.fmt(c.coins)}." if c.coins < m["fee"] else "")
            out.append({"id": m["id"], "name": m["name"], "who": f"{(m.get('people') or 'human').replace('_', '-')} {m['role']}", "rank": m["rank"], "level": m["level"],
                        "blurb": m["blurb"], "temper": self.temper_text(m), "fee": money.fmt(m["fee"]), "ok": not why, "why": why,
                        "kit": __import__("engine.techniques", fromlist=["describe"]).describe(m["role"], m["level"])})      # (f396) what they can do
        return out

    def show_board(self) -> None:
        self.first_outing(self.acting)
        data = self.board_data()
        if config.PREPARED_OFFER_TRIAL:
            from scenes import offer_controls
            offer_controls.add_to_panel(self, data)
        if console.panel("board", data):                   # the window draws this one with Accept buttons
            return
        if config.PREPARED_OFFER_TRIAL:
            offer_controls.terminal_hint(data)
        if not data["hall"]:
            console.note("There is no guild hall here. Each hall keeps its own contract board.")
            return
        board = data["postings"]
        rank = self.rank or "F"
        console.note(f"THE CONTRACT BOARD at {data['hall']}. Your rank: {self.rank or 'not a member (joining fee ' + money.words(G['joining_fee']) + ')'}")
        for q in board:
            lock = "" if quests.at_or_below(q["letter"], rank) else "  (above your rank)"
            trip = q["trip"]
            console.note(f"  {q['n']}. [{q['letter']}] {q['title']} - {q['reward']}, {q['xp']} XP{lock}" + (f" ({trip})" if trip else ""))
        if not board:
            console.note("  (nothing posted)")
        if data["requests"]:
            console.note("REQUESTS FROM PEOPLE HERE")
            for r in data["requests"]:
                console.note(f"  {r['n']}. [{r['letter']}] {r['title']} ({r['name']}) - {r['reward']}, {r['xp']} XP")
        hires = data.get("hires") or []
        if hires:
            console.note("ADVENTURERS LOOKING FOR WORK (say 'hire <name>'):")
            for h in hires:
                console.note(f"  {h['name']} - {h['who']}, rank {h['rank']}, level {h['level']}: {h['blurb']}; {h['temper']}. {h['fee']}" + (f"  ({h['why']})" if h["why"] else ""))

    def outing_route(self, hall, destination):
        return self.route_round(hall, destination) if self.shut_roads() else self.world.path(hall, destination)

    def first_outing(self, who: str) -> None:
        from engine import mentor, obligations, situation_parts, stakes, streams
        me = self.player_of(who)
        hall = self.hall_here()
        if (not hall or mentor.has_contract(me)
                or (not me.mentor.get("skipped") and mentor.stage(me) != "done")
                or me.guild_rank not in ("", "F") or sum(me.guild_done.values()) > 1):
            return
        ref = f"obl:first_outing:{who}"
        if self.store.load_entity(ref) is not None:
            return
        rng = streams.fixed(self.store.meta.seed, "first_outing", who, hall)
        board = self.ensure_board()
        def within(place):
            route = self.outing_route(hall, place)
            return route is not None and route[1] <= G["hall_reach_minutes"]
        if not any(q["kind"] == "bounty" and q["letter"] == "F" and within(q["place"]) for q in [*board, *me.quests]):
            expedition = quests.nearby_bounty(self.world, self.store, hall, "F", self.minutes, rng, within)
            if expedition:
                stakes.plan(self, hall, [expedition], ask=False)
                state = self.store.load_place(hall)
                state.board.append(expedition)
                self.store.save_place(state)
        asker = self.clerk_here() if me.location == hall else None
        if not asker:
            return
        # (c106) A townsperson's outstanding request has first claim on the character's help.
        for npc in self.present:
            situation_parts.ask(self, npc)
            if self.request_of(npc):
                return
        q = quests.local_delivery(self.world, self.store, hall, asker, self.minutes, rng)
        if q:
            obligations.open_(self.store, "request", asker.id, who, q["title"], self.minutes, terms=q, ref=ref)

    def board_click(self, text: str) -> None:
        """The pane's hidden commands:  #boardaccept <posting id>   #boardabandon <contract id>   #boardrequest <npc id>   #boardjoin
        #boardhire <roster id> (f281)."""
        from llm.contracts import ActionIntent
        parts = text.split()
        cmd = parts[0].lower()
        if cmd == "#boardhire" and len(parts) >= 2 and self.place.type != "guild":
            console.action_result("Hire them in person, at the guild hall.")
        elif cmd == "#boardhire" and len(parts) >= 2:
            offered = self.party_roster()
            m = next((x for x in offered if x["id"] == parts[1]), None)
            if m is None:
                console.action_result("That adventurer has moved on. The roster has changed.")
            else:
                self.party_hire(m["name"], f"hire {m['name']}", offered, exact=m)
        if cmd == "#boardaccept" and len(parts) >= 2:
            board = self.ensure_board()
            n = next((i for i, q in enumerate(board, 1) if q["id"] == parts[1]), 0)
            if n and not self.clerk_here():                          # (f924) no clerk, no board: the ordinal would index the requests
                self.refuse(NO_CLERK_LINE)
            elif n:
                self.on_accept_quest(ActionIntent(kind="accept_quest", item=str(n)), "")
            else:
                console.action_result("That contract is no longer on the board.")
        elif cmd in ("#boardabandon", "#questabandon") and len(parts) >= 2:
            n = next((i for i, q in enumerate(self.player.quests, 1) if q["id"] == parts[1]), 0)
            if n:
                self.on_abandon_quest(ActionIntent(kind="abandon_quest", item=str(n)), "")
            else:
                console.action_result("You no longer hold that.", facts={"quest": parts[1], "abandoned": False})
        elif cmd == "#boardrequest" and len(parts) >= 2:
            npc = next((x for x in self.present if x.id == parts[1] and self.request_of(x)), None)
            if npc:
                self.take_personal(npc)
            else:
                console.action_result(GONE_REQUEST_LINE)
        elif cmd == "#boardjoin":
            self.on_join_guild(ActionIntent(kind="join_guild"), "")
        self.halted = False
        if cmd == "#questabandon":                               # (f327) the Quests pane's own button: that pane is drawn again
            with console.scope("#quests"):
                self.show_quests()
            return
        with console.scope("#board"):
            self.show_board()

    def quest_rows(self) -> list[dict]:
        """(f327) The contracts in hand as rows for the window: what, for whom and why, how far along. (f491) Nothing runs out, so no
        row says how long is left."""
        rows = []
        for q in self.player.quests:
            arc = self.arc_lines(q)
            ready = quests.done(q, self.pack, self.player_of(self.acting).quests)        # (f669) earlier contracts first
            if arc:
                status = arc.split(" - ", 1)[1]                         # (f491) the arc's line no longer ends in a time limit
            elif ready:
                status = "ready to turn in"
            elif q["kind"] == "deliver":
                status = "to deliver"
            elif q["kind"] in ("delve", "dungeon_boss", "missing"):
                status = "not yet"
            else:
                status = f"{quests.held(q, self.pack, self.player_of(self.acting).quests)}/{q['count']}"
            who = self.payer_words(q) + (f": {q['reason']}" if q.get("reason") else "")
            rows.append({"id": q["id"], "letter": q["letter"], "title": q["title"], "for": who.strip(), "guild": bool(q["guild"]),
                         "status": status, "ready": ready})
        return rows

    @staticmethod
    def payer_words(q: dict) -> str:
        """(f678) Who pays a contract, as the pane says it: the guild (and who asked for it, when someone did), or the one who asked."""
        name = q.get("issuer_name") or ""
        if q["guild"]:
            return "for the guild" + (f", asked by {name}" if name and q.get("issuer") != "guild" else "")
        return f"for {name}" if name else ""

    def rank_data(self) -> dict | None:
        """(f327) What the next guild rank asks for, as the pane's three bars."""
        if not self.rank:
            return None
        nxt = quests.next_rank(self.rank)
        if not nxt:
            return {"rank": self.rank, "next": "", "needs": []}
        need = G["ranks"][nxt]["requires"]
        counted = sum(n for l, n in self.player.guild_done.items() if quests.LETTERS.index(l) >= quests.LETTERS.index(self.rank))
        return {"rank": self.rank, "next": nxt, "trial": self.trial_due(),
                "needs": [{"label": f"level {need['level']}", "now": self.player.character.level, "top": need["level"]},
                          {"label": f"{need['completed']} contracts at {self.rank}+", "now": counted, "top": need["completed"]}]}

    def show_quests(self) -> None:
        import config
        data = {"rows": self.quest_rows(), "rank": self.rank_data()}
        if config.PREPARED_OFFER_TRIAL:
            from scenes import offer_controls
            offer_controls.add_to_panel(self, data)
        if config.LODGING_AGREEMENTS:
            from scenes import lodging_agreement
            data["agreements"] = lodging_agreement.journal(self, self.acting)
        if console.panel("quests", data):
            return
        if config.PREPARED_OFFER_TRIAL:
            offer_controls.terminal_hint(data)
        if not self.player.quests and not data.get("agreements"):
            console.note("You have no contracts or requests in hand.")
        for line in data.get("agreements", []):
            console.note(line)
        for q in self.player.quests:
            console.note(self.arc_lines(q) or quests.progress_line(q, self.pack, self.minutes, self.player_of(self.acting).quests)
                         + (f"  ({': '.join(x for x in (self.payer_words(q), q['reason']) if x)})" if q.get("reason") else ""))
        if self.rank:
            nxt = quests.next_rank(self.rank)
            if nxt:
                need = G["ranks"][nxt]["requires"]
                counted = sum(n for l, n in self.player.guild_done.items()
                              if quests.LETTERS.index(l) >= quests.LETTERS.index(self.rank))
                console.note(f"Guild rank {self.rank}. To reach {nxt}: level {need['level']} (you are "
                             f"{self.player.character.level}), {need['completed']} contracts at {self.rank} or higher "
                             f"(you have {counted}), and a trial against an examiner of that rank"
                             + (". You qualify: ask for the trial at a guild hall." if self.trial_due() else "."))

    # ---------- joining and contracts ----------

    def on_join_guild(self, intent, text: str) -> None:
        clerk = self.clerk_here()
        c = self.player.character
        if not clerk:
            self.refuse("You'd need to find the guild clerk to sign the register.")
            return
        if self.rank:
            console.action_result(f"You're already a member, rank {self.rank}.")
            return
        if c.coins < G["joining_fee"]:
            self.refuse(f"The joining fee is {money.words(G['joining_fee'])}. You have {money.words(c.coins)}.")
            return
        purse.move(c, -G["joining_fee"], "fee", to=clerk.id,           # (f804) one purse: the signing's passage names no amount
                   say=f"The player has paid {clerk.label(self.acting)} the guild's joining fee, {money.words(G['joining_fee'])}; it is settled.")
        self.player.guild_rank = "F"
        self.give_badge("F")
        from engine.domain_events import JoinedGuild
        self.notice(JoinedGuild(minute=self.minutes, place=self.player.location, witnesses=(clerk.id,), npc=clerk.id, name=clerk.label(self.acting)), clerk)
        self.mentor_signing(self.acting)                    # (f862) her beat 2 hangs on the signing itself, typed or pane
        self.store.save_player(self.player)
        console.action_result(f"You join the adventurers' guild at rank F. Paid {money.fmt(G['joining_fee'])}. "
                     + ("The Board tab shows the contracts; Quests, the ones you hold." if console.windowed()       # (f672) the page's own names
                        else "Type #board to see the contracts, #quests for yours."))
        self.narrate(f"The player pays {clerk.label(self.acting)} the joining fee and signs the guild register. They are given a "
                     "rank-F guild badge.", text)

    def give_badge(self, letter: str) -> None:
        c = self.player_of(self.acting).character
        guild = "the adventurers' guild"
        previous = next((k for k in c.key_items if k.source == guild and k.name.startswith("guild badge (rank ")
                         and (k.id == "guild_badge" or k.id.startswith("guild_badge-"))), None)
        if previous:
            c.key_items.remove(previous)
        badge_id = self.free_key_id(self.acting, previous.id if previous else "guild_badge")
        c.key_items.append(KeyItem(id=badge_id, name=f"guild badge (rank {letter})",
                                   description=f"A stamped tin badge marking a rank-{letter} member of the adventurers' guild.",
                                   source=guild, day=clock.day(self.minutes)))

    def new_parcel_id(self, q: dict) -> str:
        usual = f"quest_{q['id']}"
        physical = self.free_key_id(self.acting, usual)
        if physical != usual:
            q["parcel_id"] = physical
        return physical

    def pick_posting(self, board: list[dict], words: str) -> dict | None:
        """The posting the words mean: by its title's words first ("the ogres one", "hunt 4 ogres in the badlands"), and by a bare number
        only when the words name nothing: "Hunt 4 ogres" is the ogres, not the fourth posting (f368)."""
        matched, _, named = self.match_posting(board, words)
        if matched is not None:
            return matched
        if named:                                    # (f682) words that name a posting not on the board: none, never a number in its title
            return None
        m = re.search(r"\b(\d+)\b", words)
        if m and 1 <= int(m.group(1)) <= len(board):
            return board[int(m.group(1)) - 1]
        return None

    @staticmethod
    def match_posting(board: list[dict], words: str, skip_kind: bool = False) -> tuple[dict | None, int, set]:
        """(f924) The posting these words name by its title's words, how many of its words they hit, and the words that count: one
        scorer for pick_posting and for telling a contract named but not offered here from one named and standing. skip_kind leaves out
        each title's first word, its kind's verb, so "bring them" does not name "Bring 3 boar hide"."""
        best, score = None, 0
        named = {inv._stem(w) for w in re.findall(r"[a-z]+", words.lower()) if len(w) > 3 and w not in G.get("taking_words", ())}

        def hits(q) -> int:                          # (f682) by the word as one of its kind: "wolf" names "Hunt 3 wolves"
            title = [inv._stem(t) for t in re.findall(r"[a-z]+", q["title"].lower())]
            title = set(title[1:] if skip_kind else title)
            return sum(1 for w in named if any(t[:5] == w[:5] for t in title))
        for q in board:
            hit = hits(q)
            if hit > score:
                best, score = q, hit
        if score >= 2 or (best is not None and len(named) - score <= 1):
            return best, score, named
        return None, score, named

    def stored_board(self) -> list[dict]:
        """(f924) The hall's board as it is kept, never refreshed: a refusal path writes nothing."""
        gid = self.hall_here()
        if not gid:
            return []
        from engine import mentor
        me = self.player_of(self.acting)                # (f924) by the acting id
        if mentor.board_hers(me):
            post = me.mentor.get("posting")              # read as stored: tutorial_board would make one
            return [] if mentor.has_contract(me) or not post else [post]
        return self.store.load_place(gid).board

    def named_contract(self, item, requests) -> tuple[str, object]:
        """(f924) With no clerk here: what the item names by its title's words. ("standing", the asker) when a request that stands matches
        it as well as the hall's stored board does; ("offered", None) when a posting on that board matches strictly better, a contract
        that cannot be taken here; ("", None) when it names neither, and the step goes as it always went."""
        if not str(item or "").strip() or not self.hall_here():
            return "", None
        known, known_score, _ = self.match_posting(self.stored_board(), str(item), skip_kind=True)
        have, have_score, _ = self.match_posting([q for _, q in requests], str(item), skip_kind=True)
        if have is not None and (known is None or have_score >= known_score):
            return "standing", next(n for n, q in requests if q is have)
        return ("offered", None) if known is not None else ("", None)

    def on_accept_quest(self, intent, text: str) -> None:
        requests = [(n, q) for n in self.present if (q := self.request_of(n))]
        clerk = self.clerk_here()
        words = f"{intent.item} {text}"
        board = self.ensure_board() if clerk and (self.rank or requests) else []
        chosen = self.pick_posting(board + [q for _, q in requests], words)
        asker = next((n for n, q in requests if q is chosen), None)
        named, who = self.named_contract(intent.item, requests) if not clerk else ("", None)
        if named == "standing":
            asker = who                                 # (f924) the request the item names, not the first one
        elif named == "offered":
            asker = None                                # (f924) the board's contract was named: no request is taken in its place
        elif not clerk and not asker:
            asker = next((n for n, _ in requests if n.id == intent.target), None)
            if asker is None and len(requests) > 1:
                self.ask_which_offer(requests, text)    # (f954) a plain yes with several offers asks which one
                return
            asker = asker or (requests[0][0] if requests else None)
        if asker:
            self.take_personal(asker)
            return
        if not self.rank:
            self.refuse(f"Only guild members can take contracts. Joining costs {money.words(G['joining_fee'])}. "
                         "Ask the clerk.")
            return
        if not clerk:
            self.refuse(NO_CLERK_LINE)
            return
        q = chosen
        if not q:
            self.show_board()
            self.halted = True
            return
        if not quests.at_or_below(q["letter"], self.rank):
            self.refuse(f"That's a rank-{q['letter']} contract, and you're rank {self.rank}.")
            return
        if q["kind"] == "delve":
            dd = next((x for x in self.store.load_dungeons() if x["id"] == q.get("dungeon")), None)
            if dd is None or q.get("floor", 0) >= len(dd["floors"]):
                board[:] = [x for x in board if x is not q]
                self.refuse("That posting is out of date: the place has been remade. The clerk strikes it from the board.")
                return
        limit = G["base_active"] + self.guild_perks()["active"]
        if sum(1 for x in self.player.quests if x["guild"]) >= limit:
            self.refuse(f"You can only hold {limit} guild contracts at once. Finish or abandon one first.")
            return
        if q["kind"] == "missing" and any(x["kind"] == "missing" for x in self.player.quests):
            self.refuse("You are already looking for someone. Finish or drop that contract first.")
            return
        gid = self.hall_here()
        q["hall"] = gid                                 # (f432) the hall it was taken at, where it is reported (the missing kind always kept it)
        if not q.get("mentor"):
            board.remove(q)
            state = self.store.load_place(gid)
            state.board = board
            self.store.save_place(state)
        if q["kind"] == "deliver":
            self.player_of(self.acting).character.key_items.append(KeyItem(
                id=self.new_parcel_id(q), name=q["item"], description=q["item_description"], kind="quest",
                source="the adventurers' guild", day=clock.day(self.minutes), for_whom=q["to_role"].replace("_", " ")))
        self.player.quests.append(q)
        from engine import obligations                                      # (f481) the contract held, until handed in, walked away from or let go
        obligations.open_(self.store, "contract", q.get("issuer", "") or "", self.acting, q["title"], self.minutes, terms={"quest": q["id"]},
                          key=str(q["id"]))
        self.store.save_player(self.player)
        from engine import ledger                                           # (f416) and the turn's record: a contract taken by a line the
        ledger.add("took", quest=str(q["id"]), passage_only=True,           # clerk never answered was told 'Nothing comes of that here'
                   say=f"The player has taken the contract '{q['title']}' at the board; the clerk records it. It is theirs now.")
        from engine import stakes                                           # (f326) no ledger line: the board pane and the clerk's own words carry it
        stakes.taken(self, q)                                               # (f322) the issuer hears who took it
        from engine.domain_events import ContractTaken
        self.notice(ContractTaken(minute=self.minutes, place=self.player.location, quest=str(q["id"]), title=q["title"]))
        if q["kind"] == "missing":
            q["hall"] = gid
            self.start_arc(q)
            self.store.save_player(self.player)

    def on_abandon_quest(self, intent, text: str) -> None:
        q = self.pick_posting(self.player.quests, f"{intent.item} {text}")
        if not q:
            self.refuse("You have no contract like that.")
            return
        if q.get("mentor"):
            from engine import mentor
            self.mentor_say(mentor.line_from(self.player_of(self.acting), mentor.M["board_step"]["no_abandon"], self.minutes))
            console.action_result(facts={"quest": q["id"], "abandoned": False})
            self.halted = True
            return
        self.player.quests.remove(q)
        from engine import obligations                                      # (f481) broken, with how
        obligations.close(self.store, obligations.find(self.store, str(q["id"])), "broken", "abandoned", self.minutes)
        if q.get("part"):                                                   # (f545's review) a situation's job given up: free for
            from engine import situation_parts                             # another, never asked of this one again
            situation_parts.decline(self.store, q["part"], self.acting)
        character = self.player_of(self.acting).character
        character.key_items = quests.keys_after_release(character.key_items, q)
        self.store.save_player(self.player)
        console.ledger(f"Abandoned: {q['title']}.")
        console.action_result(facts={"quest": q["id"], "abandoned": True})
        self.contract_dropped(q, "abandoned")
        self.arc_quest_gone(q, "you walked away from it")

    def on_board(self, intent, text: str) -> None:
        self.show_board()

    def contract_dropped(self, q: dict, how: str) -> None:
        """A contract let go: the one who posted it hears, and is free of the stranger's promise (engine/stakes.py); a guild job dropped
        is a mark against them with the guild."""
        from engine import stakes
        from engine.domain_events import ContractDropped
        issuer = q.get("issuer") if q.get("issuer") and self.store.npc_exists(q["issuer"]) else ""
        n = self.npc_by_id(issuer) if issuer else None
        self.notice(ContractDropped(minute=self.minutes, place=self.player.location, witnesses=(issuer,) if n else (), npc=issuer if n else "",
                                    name=n.label(self.acting) if n else "", quest=str(q["id"]), title=q["title"], how=how, guild=bool(q.get("guild"))), n)
        if issuer:
            stakes._release(self.store, issuer, q["id"], "let_go")          # (f483) dropped, not done

    # ---------- progress ----------

    def record_kills(self, dead) -> None:
        from engine import events
        from engine.domain_events import CreatureKilled
        for e in dead:
            if getattr(e, "spawn", ""):
                for s in events.on_kills(self.store, [e], self.minutes, self.world, live=self.live_rows()):
                    console.note(f"{cap_first(s['name'])} is dead." if s["boss"] else f"That's the end of the {s['name']} that were troubling this place.")
            self.notice(CreatureKilled(minute=self.minutes, place=self.player.location, creature=e.creature, level=e.level, rank=e.rank,
                                       spawn=getattr(e, "spawn", "")))
        self.tally_foes(dead)

    def tally_foes(self, beaten) -> None:
        """(f669) Foes beaten, killed or taken alive, counted for the hunts and bounties they are about, wherever the contract's place is
        here: this place, the land it is part of, or the land above the dungeon the player is in."""
        changed = False
        me = self.player_of(self.acting)
        for q in me.quests:
            if q["kind"] in ("hunt", "bounty") and self.contract_here(q):
                n = sum(1 for e in beaten if e.creature == q["creature"])
                if n and q["progress"] < q["count"]:
                    q["progress"] = min(q["count"], q["progress"] + n)
                    changed = True
                    console.note(f"{q['title']}: {q['progress']}/{q['count']}")
        if changed:
            self.store.save_player(me)

    def contract_here(self, q) -> bool:
        """(f669) Is this contract's place where the player is: the place itself, the land or town it is part of, or the land above a
        dungeon (a boar in the Greywood's own warren counts for the Greywood's hunt)?"""
        from engine import mapview
        want = q.get("place")
        if not want:
            return True
        here = self.player_of(self.acting).location
        place = self.world.places.get(here)
        above = next(iter(place.connects), "") if place is not None and place.type == "dungeon" and place.connects else ""
        return want in {here, mapview.top_of(self.world, here)} | ({above, mapview.top_of(self.world, above)} if above else set())

    def record_delivery(self, key, npc) -> None:
        """A key item handed over counts for a delivery contract. (The deed itself is published by the giving, scenes/inventory_actions.py.)"""
        q = self.delivery_for(key, self.acting)                          # (f545's review) the job this very item is carried for, and
        if q is not None and self.meant_for(npc, key, self.acting):      # the one it is meant for read as the giving reads it
            q["progress"] = 1
            console.note(f"{q['title']}: delivered" + (". Collect your pay from the guild clerk." if q["guild"] else "."))
            self.store.save_player(self.player)

    def bounty_encounter(self, seek: str = "") -> bool:
        """While searching where a bounty's target lives, the target may come to you."""
        from engine import encounters
        me = self.player_of(self.acting)
        scope = encounters.hunt_scope(self.world, seek)
        for q in me.quests:
            if q["kind"] == "bounty" and q["progress"] < 1 and q.get("place") == me.location \
                    and self.rng.random() < G["bounty_draw_chance"]:
                creature = self.world.bestiary[q["creature"]]
                sought = encounters.quarry_kinds(self.world, [creature.id], seek, scope)
                if scope and not sought:
                    continue
                level = q.get("scale") or min(self.place.danger[1], creature.levels[1])
                foe = combat.fighter_from_creature(creature, level, "elite", "e1", f"{creature.name.lower()} (bounty)", "near")
                from scenes.combat_scene import CombatScene
                if sought:
                    self.sight_quarry(self.acting, creature, [foe], "Your search draws out your quarry:")
                else:
                    self.combat = CombatScene.begin(self, creature, [foe], "Your search draws out your quarry:")
                return True
        return False

    def recognizes_contract(self, npc, quest: dict) -> bool:
        if quest["guild"]:
            return True
        face = public_identity.face_of(self, self.acting)
        return face == quest.get("face", self.acting) or (npc is not None and public_identity.linked(npc, self.acting))

    def payer_for_handin(self, intent, text: str) -> str:
        """(f691) The one here who pays for finished work, when a talk hands work in to no one or to someone here who pays for none of
        it; '' otherwise, and when the line names its listener or more than one here would pay."""
        if not re.search(G["handin_words"], f"{intent.speech} {intent.summary}", re.I):
            return ""
        if intent.target not in ("", "none", "null") and not any(n.id == intent.target for n in self.present):
            return ""                                                   # one of this town elsewhere: the walk to them is theirs
        me = self.player_of(self.acting)
        clerk, here = self.clerk_here(), {n.id: n for n in self.present}
        payers = {(clerk.id if clerk else "") if q["guild"] else (q["issuer"] if q["issuer"] in here else "")
                  for q in me.quests if self.recognizes_contract(here.get(q.get("issuer")), q) and quests.done(q, self.pack, me.quests)} - {""}
        if len(payers) != 1 or intent.target in payers:
            return ""
        them = next((n for n in self.present if n.id == intent.target), None)
        if them and self.named_here(text) == intent.target or (them and them.name and re.search(rf"\b{re.escape(them.name.split()[0])}\b", text, re.I)):
            return ""
        return next(iter(payers))

    def handin_untaken(self, intent, listener: str) -> list[tuple[str, str, bool]]:
        """(f694) (title, who pays, whether they are here) for each piece of finished work a talk hands in that this listener does
        not take: the guild clerk pays for guild work, the asker for a request. Empty when the words hand nothing in."""
        if not re.search(G["handin_words"], f"{intent.speech} {intent.summary}", re.I):
            return []
        me = self.player_of(self.acting)
        clerk, here = self.clerk_here(), {n.id for n in self.present}
        observer = next((npc for npc in self.present if npc.id == listener), None)
        out = []
        for q in me.quests:
            payer = (clerk.id if clerk else "") if q["guild"] else q.get("issuer", "")
            if payer == listener or not self.recognizes_contract(observer, q) or not quests.done(q, self.pack, me.quests):
                continue
            if q["guild"]:
                who = clerk.label(self.acting) if clerk else G["payer_words"]["guild"]
            else:
                asker = self.store.load_npc(payer) if payer and self.store.npc_exists(payer) else None
                who = asker.label(self.acting) if asker else q.get("issuer_name") or G["payer_words"]["asker"]
            out.append((q["title"], who, payer in here))
        return out

    def surrender_job(self, to, item, count):
        player = self.player_of(self.acting)
        clerk = self.clerk_here()
        clerk_id = clerk.id if clerk else ""
        matches = [q for q in player.quests if q["count"] == count and quests.wants(q, item)
                   and to == (clerk_id if q["guild"] else q.get("issuer"))
                   and quests.done(q, player.character.inventory, player.quests)]
        return matches[0] if len(matches) == 1 else None

    def handin_stock(self, pack, jobs, clause):
        """(c273) An out-of-stock contract good can still be named instead of another job's goods."""
        stock = list(pack)
        for job in jobs:
            if job["kind"] == "gather" and not any(quests.wants(job, it) for it in stock):
                good = job["good"]
                stock.append(Item(uid="", base="goods", good=good, name=inv.good_name(good)))
            elif job["kind"] == "materials" and not any(quests.wants(job, it) for it in stock):
                material = job["material"]
                stock.append(Item(uid="", base="raw_material", material=material, name=inv.good_name("material:" + material)))
        return inv.select_lot(stock, "", clause=clause, world=self.world)

    def spoken_turn_in(self, payer, intent, text, *, work_only=False):
        """(c273) Ground the payer and stock in the same step before settling a spoken hand-in."""
        words = self.lot_clause(intent, text, with_recipient=True)
        clause, addressed = self.lot_address(intent, words)
        if addressed and addressed != {payer}:
            return []
        if not addressed:
            offered, sep, _ = words.casefold().rpartition(" to ")
            if sep:
                player = self.player_of(self.acting)
                named = self.handin_stock(player.character.inventory, player.quests, offered)
                if named.item or named.choices or named.unavailable:
                    return []
        if work_only:
            return self.turn_in(payer, clause=clause, work_only=True)
        return self.turn_in(payer, clause=clause)

    def turn_in(self, to: str | None = None, *, delivery=None, selection=None, clause=None, work_only=False) -> list[str]:
        """Pay out finished contracts to the clerk (a guild contract) or the one who asked (a personal request). (f378) `to` is the person
        the player is speaking to or handing the work to, and only what they pay for is handed in: walking into the hall no longer does
        it. None pays everything whose payer is present (tests and tools). Returns what was handed in, for the payer's reply."""
        from scenes import quest_handover
        if config.deed_rules_enabled() or selection is not None:
            if not config.deed_rules_enabled() or not isinstance(selection, quest_handover.Selection) or not selection.authorizes(self, to):
                return []
            delivery = selection.choice
        clerk = self.clerk_here()
        present = {n.id: n for n in self.present}
        player = self.player_of(self.acting)
        c = player.character
        jobs = [q for q in player.quests if not work_only or q["kind"] not in ("gather", "materials")]
        if selection is not None:
            jobs = [q for q in jobs if str(q["id"]) == delivery.contract]
            if len(jobs) != 1:
                return []
        elif delivery is not None:
            held = next((i for i in c.inventory if i.uid == delivery.uid), None)
            job = self.surrender_job(to, held, delivery.count) if held else None
            if (job is None or str(job["id"]) != delivery.contract or
                    (delivery.actor, delivery.place, delivery.recipient) != (self.acting, player.location, to)):
                return []
            jobs = [job]
        # (c273) Speaking to the payer must surrender the named stock just as an explicit gift does.
        named_item = None
        if clause and delivery is None and any(q["kind"] in ("gather", "materials") for q in jobs):
            named = self.handin_stock(c.inventory, jobs, clause)
            named_item = named.item
            if named.unavailable or named.choices or (named_item is not None and not named_item.uid):
                self.refuse_lot_choice(named.refusal, "You aren't carrying that.", needed_by_rest=False)
                return []
            if named_item is not None:
                matches = [q for q in jobs if quests.wants(q, named_item)
                           and (to is None or to == (clerk.id if q["guild"] and clerk else q.get("issuer")))]
                count = inv.lot_quantity(named_item, clause, self.world)
                if count is not None or len(matches) > 1:
                    matches = [q for q in matches if q["count"] == (count or 1)]
                if len(matches) != 1:
                    return []
                jobs = matches
        shown = set()
        handed = []
        for q in jobs:
            payer = clerk if q["guild"] else present.get(q["issuer"])
            if not payer or not self.recognizes_contract(payer, q) or not quests.done(q, self.pack, self.player_of(self.acting).quests) or (to is not None and payer.id != to):
                continue
            moved = []
            if q["kind"] in ("gather", "materials"):
                if delivery is not None:
                    uid = delivery.uid
                elif named_item is not None:
                    uid = named_item.uid
                else:
                    stock = [it for it in c.inventory if quests.wants(q, it)]
                    name = inv.good_name(q["good"] if q["kind"] == "gather" else "material:" + q["material"])
                    choice = inv.select_lot(stock, name, clause=clause, world=self.world)
                    if choice.item is None:
                        if choice.refusal and choice.refusal not in shown:
                            self.refuse_lot_choice(choice.refusal, needed_by_rest=False)
                            shown.add(choice.refusal)
                        continue
                    uid = choice.item.uid
                moved = inv.move_lots(c.inventory, [], uid, q["count"], len(c.inventory))
                if not moved:
                    continue
            coins, xp = self.handin_reward(q)
            contract = {"contract": str(q["id"]), "offer_op": selection.offer_op} if selection is not None else {}
            purse.move(c, coins, "reward", say="", by=payer.id, **contract)
            if moved:
                from engine import ledger, operation
                what = self.counted(moved[0], q["count"])
                fact = f"The player handed {what} to {payer.label(self.acting)} to complete '{q['title']}'."
                if coins > 0:
                    fact += f" {payer.label(self.acting)} paid the player {money.words(coins)}."
                ledger.add("given", of=self.acting, to=payer.id, item=moved[0].uid, count=q["count"],
                           lots=[i.uid for i in moved], contract=str(q["id"]), say=fact, told=True)
                if op := operation.current():
                    op.compound_effect = "handin"
            levels = leveling.gain_xp(c, xp)
            self.player.quests.remove(q)
            from engine import obligations                                  # (f481) kept: fulfilled at the hand-in
            obligations.close(self.store, obligations.find(self.store, str(q["id"])), "fulfilled", "handed_in", self.minutes)
            if q.get("thread") and self.owns("rally_the_town"):
                self.reputation_change("contract_done", q.get("place") or self.player.location)
            if q["guild"]:
                self.player.guild_done[q["letter"]] = self.player.guild_done.get(q["letter"], 0) + q.get("rank_credit", 1)
            else:
                regard.step(payer, public_identity.face_of(self, self.acting), 3, cause="paid", minute=self.minutes)
            from engine.domain_events import ContractDone
            self.notice(ContractDone(minute=self.minutes, place=q.get("place") if q.get("thread") and q.get("place") else self.player.location,
                                     witnesses=(payer.id,), npc=payer.id, name=payer.label(self.acting), quest=str(q["id"]), title=q["title"],
                                     thread=q.get("thread") or "", guild=bool(q["guild"]), coins=coins, letter=q["letter"]), payer)
            if q.get("part"):                                              # (f545) a situation's request done: that part of it is done
                from engine import situation_parts
                situation_parts.part_done(self, q)
            console.ledger(f"Completed: [{q['letter']}] {q['title']}. {cap_first(payer.label(self.acting))} pays "
                         f"{money.fmt(coins)}. +{xp} XP.")
            if q["guild"]:
                import random as _r
                from engine import spells
                codex = spells.contract_codex(q["letter"], c.level, _r.Random(f"{self.store.meta.seed}:codex:{q['id']}"))
                if codex is not None:                                       # (f397) the guild's highest contracts sometimes pay a codex
                    self.name_codex(codex, f"the contract '{q['title']}'")
                    self.to_pack(codex)
                    console.ledger(f"The guild adds a {codex.name} to the payment.")
            handed.append(f"the finished {'contract' if q['guild'] else 'request'} '{q['title']}', paid {money.words(coins)}")
            from engine import operation as _op
            _op.did(f"handed in the {'contract' if q['guild'] else 'request'} '{q['title']}'" + (f" and were paid {money.words(coins)}" if coins > 0 else ""))   # (f644, f715) a clause after "you"
            from engine import stakes
            stakes.done(self, q)                                            # (f322) the result lands; the issuer and the town remember
            if levels:
                console.note(f"LEVEL UP! You are now level {c.level}, with {c.unspent_points} points to spend. Type #allocate.")
            self.promote_if_due()
        self.store.save_player(self.player)
        return handed

    def handin_reward(self, q: dict) -> tuple[int, int]:
        coins, xp = quests.reward(q["letter"], q["guild"], self.guild_perks()["reward_bonus"] if q["guild"] else 0)
        coins, xp = round(coins * q.get("multiplier", 1)), round(xp * q.get("multiplier", 1))
        if q["kind"] in ("hunt", "bounty", "dungeon_boss") and self.has("blood_price"):
            coins = round(coins * (1 + self.has("blood_price") / 100))
        return round(coins * self.contract_multiplier(q)), xp

    def promote_if_due(self) -> None:
        if not self.rank:
            return
        nxt = quests.promotion_due(self.rank, self.player.character.level, self.player.guild_done,
                                   1 if self.owns("born_to_rank") else 0)
        if nxt:
            self.trial_notice()

    # ---------- personal requests ----------

    def request_of(self, npc, who: str = "") -> dict | None:
        """(f481) The request this person has made of the acting character and is waiting on a yes for: its posting, or None."""
        from engine import obligations
        e = obligations.addressed(self, "request", npc, who)
        return dict(e.data["terms"]) if e is not None else None

    def record_quest_offer(self, offer, npc) -> None:
        q = self.map_request(offer, npc)
        if not q:
            console.debug(f"ignored request '{offer.what}' - not something the game can track")
            return
        from engine import obligations                                     # (f481) an offer in the registry, waiting on a yes
        obligations.open_(self.store, "request", npc.id, self.acting, q["title"], self.minutes, terms=q,
                          face=public_identity.face_of(self, self.acting))
        self.store.save_npc(npc)
        console.note(f"Request offered: [{q['letter']}] {q['title']}, for {money.words(q['coins'])} and {q['xp']} XP. "
                     "Say yes to take it on.")

    def map_request(self, offer, npc) -> dict | None:
        return quests.map_offer(self.world, self.store, offer, npc.id, npc.name, self.minutes, guild=False)

    def take_personal(self, npc) -> None:
        from engine import obligations                                     # (f481) the yes: the offer taken, the contract held
        e = obligations.addressed(self, "request", npc)
        if e is None:
            return
        q = dict(e.data["terms"])
        if e.data.get("face"):
            q["face"] = e.data["face"]
        obligations.close(self.store, e, "taken", "agreed", self.minutes, npc=npc)
        obligations.open_(self.store, "contract", npc.id, self.acting, q["title"], self.minutes,
                          terms={"quest": q["id"], **({"part": q["part"]} if q.get("part") else {})}, key=str(q["id"]), face=q.get("face", ""))
        if q.get("part"):                                                   # (f545's review) one load, one carrier
            from engine import situation_parts
            situation_parts.taken(self.store, q["part"], self.acting, self.minutes)
        self.store.save_npc(npc)
        if q["kind"] == "deliver":
            for_whom = q.get("to_role") or q.get("to_name", "")
            bare = lambda t: re.sub(r"^(?:a|an|the) ", "", str(t or "").lower().strip())
            to_npc = self.store.load_npc(q["to_id"]) if q.get("to_id") and self.store.npc_exists(q["to_id"]) else None
            mine = lambda k: not k.for_whom or (quests.names_person(to_npc, k.for_whom) if to_npc is not None
                                               else bare(k.for_whom) in (bare(q.get("to_name")), bare(q.get("to_role"))))
            character = self.player_of(self.acting).character
            held = next((k for k in character.key_items if k.kind == "quest" and k.source == npc.name
                         and bare(k.name) == bare(q["item"]) and not self.delivery_for(k, self.acting) and mine(k)), None)   # (f545's
                                                                                         # review) never a letter meant for another
            parcel_id = self.new_parcel_id(q)
            if held is not None:                                            # (f545's review) the very thing they already handed over
                held.id, held.description, held.for_whom = parcel_id, q["item_description"], for_whom   # is the one carried
            else:
                character.key_items.append(KeyItem(
                    id=parcel_id, name=q["item"], description=q["item_description"], kind="quest",
                    source=npc.name, day=clock.day(self.minutes), for_whom=for_whom))
        self.player.quests.append(q)
        self.store.save_player(self.player)
        from engine import ledger
        ledger.add("took", quest=str(q["id"]), say=f"The player has taken on {npc.label(self.acting)}'s request, '{q['title']}'. It is theirs now.")  # (f416)
        console.ledger(f"Request taken: [{q['letter']}] {q['title']} (for {npc.name}).")

    def ask_which_offer(self, requests, text: str) -> None:
        """(f954) A plain yes with several requests standing for the acting character takes none: they are asked which (told.yaml
        offer_which), each offer shown as the asker as they know them with its title; on_answer_offer_which takes the next line."""
        from engine import operation, told
        operation.not_done("asked which request")
        shown = [f"{n.label(self.acting)} ({q['title']})" for n, q in requests]
        self.ask_next("offer_which", told.say("offer_which", self.store.meta.turn, offers=self.or_list(shown)),
                      actor=self.acting, offers=[n.id for n, _ in requests], quests=[q["id"] for _, q in requests],
                      titles=[q["title"] for _, q in requests], text=text)

    def which_offer_chain(self, text: str, yes_only: bool = False) -> list:
        """(f954) The states of an answer to "which request?" as its words are set aside one lead at a time: lowered, its stops aside
        (first), then the yes words and questions.yaml offer_which lead from its start, sale_tail's from its end ("yes, I'll take Tam's,
        please" ends at "tam's"); the last is "" for a line that is only those. `yes_only`: the yes words alone are set aside."""
        from engine import questions
        Q = questions.Q
        leads = [*Q["yes"]] if yes_only else [*Q["yes"], *Q["offer_which"]["lead"]]
        whole = {str(w).lower() for w in leads}
        said = " ".join(re.sub(r"[^a-z0-9' ]+", " ", (text or "").lower().replace("\u2019", "'")).split())
        chain = [said]
        while said not in whole:
            nxt = self.answer_name(said, leads, Q["sale_tail"])
            if nxt == said:
                return chain
            said = nxt
            chain.append(said)
        return [*chain, ""]

    def which_offer_words(self, text: str, yes_only: bool = False) -> str:
        """(f954) What is left of an answer to "which request?" once its leads are aside (which_offer_chain's last)."""
        return self.which_offer_chain(text, yes_only)[-1]

    def asker_of(self, who: str):
        """(f954) An asker of the question by id: the one here, else as stored (one who walked off), else None."""
        here = next((n for n in self.present if n.id == who), None)
        return here or (self.store.load_npc(who) if self.store.npc_exists(who) else None)

    def offer_named(self, asked: dict, text: str) -> set:
        """(f954) The ids of the askers this answer names (which_offer_words' reading): one whose name it IS (f822's names_said, "Tam's one"
        too); else the offer at the place it says in the list asked (questions.yaml offer_which place, number); else, in a line that asks
        nothing, those whose title alone its words are, every counted word a hit (match_posting) and no other word but filler."""
        from engine import questions
        W, d = questions.Q["offer_which"], asked["data"]
        offers, said = list(d.get("offers", ())), self.which_offer_words(text)
        words = said.split()
        people = [self.asker_of(who) for who in offers]
        named = self.names_said(people, said) or (self.names_said(people, " ".join(words[:-1]))
                                                   if len(words) > 1 and words[-1] in W["after"] else set())
        if named:
            return named
        n = None
        if len(words) == 1 or (len(words) == 2 and words[0] in W["number_lead"]):
            n = int(words[-1]) if words[-1].isdigit() else W["number"].get(words[-1])
            if len(words) == 1 and words[0] in W["number_needs_lead"]:
                n = None                                # (f954) "one" alone or after "take" names none: only "number one" is a place
        if n is None:
            rest = words[1:] if words and words[0] in W["place_lead"] else words
            rest = rest[:-1] if len(rest) > 1 and rest[-1] in W["after"] else rest
            n = W["place"].get(rest[0]) if len(rest) == 1 else None
        if n is not None:
            n = len(offers) if n == -1 else n
            return {offers[n - 1]} if 1 <= n <= len(offers) else set()
        if not words or questions._any_asks(text):
            return set()                                # (f954) a question that names a request asks about it, never takes it
        stem = lambda w: inv._stem(w)[:5]
        hit = set()
        for who, title in zip(offers, d.get("titles", ())):
            best, score, counted = self.match_posting([{"title": title}], said)
            own = {stem(t) for t in re.findall(r"[a-z0-9']+", title.lower())}
            if best is not None and counted and score == len(counted) and all(w in W["filler"] or stem(w) in own for w in words):
                hit.add(who)
        return hit

    def on_answer_offer_which(self, asked: dict, text: str):
        """(f954) The answer to "which request?": a line naming one asker, one place in the list or one asked title (offer_named) takes
        that request (take_personal), if it still stands as asked and its asker is here; a no lets the question go with every request
        standing; a yes in any words that names none asks again. Anything else is no answer (let go, read as new); a bare command or a
        deed of the player's own is let go before here (questions.yaml deed)."""
        from engine import questions, told
        d = asked["data"]
        if d.get("actor") != self.acting:
            return None
        if questions.yes_no(text) is False:
            console.note(questions.dropped(self.rng, open_=True))
            return True
        named = self.offer_named(asked, text)
        if not named and self.yes_to_none(text):
            self.ask_next("offer_which", asked.get("question", ""), data=d)      # (f954) a yes that names none: asked again, as it was
            return True
        if len(named) != 1:
            return None
        who = named.pop()
        npc = self.asker_of(who)
        q = self.request_of(npc) if npc is not None else None
        if q is None or q.get("id") != d["quests"][list(d["offers"]).index(who)]:
            say = GONE_REQUEST_LINE                     # (f954) gone or replaced since it was asked: never another taken
        elif not any(n.id == who for n in self.present):
            say = told.say("offer_asker_away", self.store.meta.turn, name=npc.label(self.acting))     # (f954) walked off: theirs stands, untaken
        else:
            self.take_personal(npc)
            return True
        self.refuse_for(self.acting, say, needed_by_rest=False, shown=False, private=True)     # (f954) as the deal's stale_offer
        console.action_result(say)
        return True

    def yes_to_none(self, text: str, only: bool = False) -> bool:
        """(f954) A line that asks nothing and says yes in any words: the yes words' reading, or, its lead aside, nothing but questions.yaml
        offer_which agree ("I'll help", "count me in"); `only`: the second alone, a yes with nothing else said ("yes, I walk out" is a
        deed). Whether it names an offer is offer_named's to say."""
        from engine import questions
        agree = set(questions.Q["offer_which"]["agree"])
        yes_word = self.which_offer_words(text, yes_only=True) == "" and questions.yes_no(text) is True
        bare = yes_word or bool(agree.intersection(self.which_offer_chain(text)))     # (f954) a lead alone ("help!") is neither
        if bare and not questions.marked(text):
            return True                                 # (f954) "do it" is a yes word whole though "do " opens a question
        return not only and not questions._any_asks(text) and questions.yes_no(text) is True

    def claims_offer_which(self, asked: dict, text: str) -> bool:
        """(f954) The question's own claim before the turn's rule: a no, a line naming one of the offers ("hunt the wolf"), or a yes that
        is nothing else ("I'll help" reads as a deed of the player's own, and is asked again)."""
        from engine import questions
        named = self.offer_named(asked, text)
        return questions.yes_no(text) is False or len(named) == 1 or (not named and self.yes_to_none(text, only=True))
