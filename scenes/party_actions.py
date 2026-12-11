"""The party: hire adventurers at the guild for a fortified camp, direct them, and lose them.

The engine decides who is free, what they cost, how they fight and who falls. The model only reads the player's words and
describes the scene. The changes themselves (joining, leaving, promotion, going down) are made by services/party.py, which publishes
a typed event for each (engine/domain_events.py); this file reads the words and tells what happened.
"""

import random
import re
import config

from engine import entities
from engine import arcs, party as rules, quests
from engine.party import P
from llm.contracts import ActionIntent, CompanionReply, PartyIntent
from llm.gateway import LLMError, generate
from scenes import party_prompts as ppr
from engine import actions, actor, candidates, clock, ledger, money, pulse, questions, telling
from ui import console

G = quests.G

PARTY_WORDS = ("hire", "recruit", "dismiss", "disband", "promote")     # read by party_turn, not action kinds: a line with one is still not talk

# Cheap pre-filter: the model is only asked when the words could be about a party at all.
HINTS = ("recruit", "hire", "party", "adventurer", "hireling", "mercenar", "sellsword", "join me", "come with", "come along",
         "accompany", "back me up", "escort", "dismiss", "disband", "hold back", "stay back", "hang back", "wait outside",
         "stay behind", "bring them", "send them", "sword for hire", "swords for hire", "fighters", "companions from", "promote", "promotion", "rank up")

KEYWORDS = [
    ("promote", ("promote", "promotion", "rank up", "put their name forward")),
    ("dismiss", ("dismiss", "disband", "send them away", "send them home", "let them go", "part ways", "release the party")),
    ("hold", ("wait outside", "hold back", "stay back", "hang back", "stay behind", "keep them back", "hold the party", "wait here")),
    ("with", ("bring them in", "come with me", "come along", "stay close", "all together", "march together", "with me")),
    ("hire", ("hire", "recruit", "sign up", "bring along", "take with", "engage")),
    ("list", ("who is available", "who's available", "what adventurers", "roster", "see the adventurers", "list", "who is for hire", "who can i hire")),
    ("status", ("my party", "who is with me", "who's with me")),
]


def keyword_party(text: str) -> str | None:
    low = text.lower()
    for kind, words in KEYWORDS:
        if any(w in low for w in words):
            return kind
    return None


class PartyActions:
    from scenes.intercepts import Intercept as _I
    INTERCEPTS = (_I("party", 40, "party_turn", "hiring and directing the party, and a friend asked along"),
                  _I("hire", 80, "hire_turn", "a line said to a hire by name, or going on with the one who spoke last", kw=(("forms", False),)),
                  _I("hire_late", 108, "hire_turn", "a line said to a hire only by f841's forms", kw=(("forms", True),)))

    # ---------- when the guild will send help ----------

    def party_wanted(self):
        """The (data, arc, node) of a story that has led to a fortified camp, else None."""
        data, arc = self.my_arc()
        n = arcs.current(arc) if arc else None
        if not n or n["kind"] not in ("lair", "boss"):
            return None
        return data, arc, n

    def at_guild_hall(self) -> bool:
        return self.place.type == "guild" and bool(self.rank)

    def party_notice(self) -> None:
        if not self.at_guild_hall() or len(self.player.party) >= P["max_party"]:
            return
        if not self.party_wanted():
            return
        console.note("The clerk knows where your trail leads: a fortified camp. The guild has adventurers who'll go with you "
                     "for a fee. Say 'recruit help' to see who's free.")

    def party_roster(self) -> list[dict]:
        from engine import mentor
        if mentor.tutorial_on(self.player):
            return []                                         # during her lesson the only adventurer for hire is Maren (f283), as the board holds only her hunt
        c = self.player.character
        coins = G["ranks"][self.rank or "F"]["reward"]["coins"]
        return rules.roster(self.store.meta.seed, self.place.id, self.minutes // 1440, c.level, coins, self.player.party_used)

    # ---------- reading the player ----------

    def party_read(self, text: str, offered: list[dict]) -> PartyIntent:
        try:
            return generate("party_intent", ppr.SYSTEM,
                            ppr.user(text, [f"{i}. {m['name']} ({m['role']})" for i, m in enumerate(offered, 1)],
                                     [f"{m['name']} ({m['role']})" for m in self.player.party]),
                            PartyIntent, temperature=0.2, max_tokens=100)
        except LLMError:
            return PartyIntent(kind=keyword_party(text) or "none")

    AT_HALL = {"promote": "A promotion", "hire": "Hiring"}     # (f666) the party's acts done at a guild hall, before its clerk

    def party_turn(self, text: str) -> bool:
        """Handle hiring and directing a party. False means it is not about the party."""
        if self.combat or text.lstrip().startswith(("#", "/")):
            return False
        if self.party_post(text):
            return True
        if self.companion_join(text):                       # (f309) hiring is the Board pane's alone; asking a friend along is still talk
            return True
        low = re.sub(r"\badventurers?'?s?'?\s+guild", " ", text.lower())      # (f386) the guild's own name is not about a party
        if not any(h in low for h in HINTS):
            return False
        here = self.at_guild_hall()
        me = self.player_of(self.acting)
        posts = me.field.get("posts")
        if not here and not me.party and not posts:
            return False
        offered = self.party_roster() if here else []
        intent = self.party_read(text, offered)
        kind = intent.kind
        if kind == "none":
            return False
        if kind in ("list", "hire"):
            return False                                    # (f309) talk about hiring is just talk; the hiring itself is done in the Board pane
        if kind == "with" and me.party_mode == "with" and not self.held_alone() and not posts:
            return False                                    # (f386) they are already with you: the line is about something else ("head back to
                                                            # the guild house" was answered seven times with "your party moves beside you")
        if kind in self.AT_HALL and not (self.at_guild_hall() and self.clerk_here()):
            from engine import told
            console.note(told.say("at_hall", self.store.meta.turn, act=self.AT_HALL[kind]))     # (f666) as hiring is
            return True
        getattr(self, f"party_{kind}")(intent.target, text, offered)
        self.store.save_player(self.player)
        if kind in ("with", "hold") and self.party_proposal(text):
            return False                                    # (f386) ...and where it says to go, they go
        return True

    # ---------- people who join you because they want to ----------

    def companion_join(self, text: str) -> bool:
        """'Maren, come with me': a person of the world who likes you enough joins the party, unpaid, and stays until dismissed."""
        return False                                        # (f857) closed: "come with me" reaches her as any line; the code is her return's (row M18)
        import re
        from engine import mentor
        low = text.lower()
        if self.combat or not self.store.npc_exists("maren") or not mentor.named(text):
            return False
        if not re.search(r"\b(join (me|us|my party)|come with (me|us)|come along|travel with (me|us)|walk with (me|us)|be in my party|recruit|hire)\b", low):
            return False
        if any(m.get("npc") == "maren" for m in self.player.party):
            return False
        n = self.store.load_npc("maren")
        if n.gone or not any(p.id == n.id for p in self.present):
            return False
        if len(self.player.party) >= P["max_party"]:
            console.action_result(f"Your party is full ({P['max_party']}).")
            return True
        from engine import regard
        if regard.of(n, self.acting).trust < 50:              # (f480)
            self.mentor_say("Not yet. Ask me again when I know you better.", beat="the player asks you to join them again but you do not trust them enough yet")
            return True
        old = self.store.load_place(n.location)
        old.residents = [r for r in old.residents if r != n.id]
        self.store.save_place(old)
        self.party_service.join({"id": "npc_maren", "name": n.name, "role": "fighter", "level": mentor.M["troll_sheet"]["level_mentor"], "rank": "A",
                                 "blurb": "Maren Holt, an A-rank adventurer", "npc": n.id, "sheet": "maren", "stay": True})
        self.store.save_player(self.player)
        console.note(f"{n.name} joins your party. She's coming for her own reasons, not for pay. If she's hurt badly enough, she may not get up again.")
        self.mentor_say("Fine. Someone has to keep you out of trouble. Lead on.", beat="the player has asked you to travel with them and you agree, dryly")
        return True

    def companion_home(self, npc_id: str) -> None:
        """A companion who leaves the party stays where they were let go, if that is a settlement; else they go back where they came from."""
        n = self.store.load_npc(npc_id)
        spot = next((pid for pid in (self.player.location, self.here_top())                   # (f755) f735's one rule of a settlement (review Q15)
                     if pid and pulse.settled(self.world, pid) and self.store.load_place(pid).populated), "")
        st = self.store.load_place(spot) if spot else None
        if st:
            if n.id not in st.residents:
                st.residents.append(n.id)
                self.store.save_place(st)
            n.location = spot
            self.store.save_npc(n)
        else:
            home = self.store.load_place(n.location)
            if n.id not in home.residents:
                home.residents.append(n.id)
                self.store.save_place(home)

    # ---------- the actions ----------

    def temper_text(self, m: dict) -> str:
        return "; ".join(P["temperaments"][t]["say"] for t in m.get("temper", []) if t in P["temperaments"]) or "keeps to themselves"   # (f422) each its own clause

    def hire_facts(self, m: dict) -> dict:
        """What the game knows about a permanent hire: the plain facts a voice would be given."""
        return {"temper": self.temper_text(m), "line": m.get("line", ""),                # never the motive: the player learns it from them
                "bond": rules.bond_tier(m), "health": round(rules.health_now(m, self.minutes) * 100)}

    def party_lines(self) -> list[str]:
        out = []
        for m in self.player.party:
            line = f"{m['name']} - {m['role']}, rank {m.get('rank') or rules.rank_of(m['level'])}, level {m['level']}"
            if m.get("permanent"):
                line += f", {rules.bond_tier(m)}"
                if rules.health_now(m, self.minutes) < 0.95:
                    line += f", {round(rules.health_now(m, self.minutes) * 100)}% health"
                if m.get("capped") and rules.next_rank(m.get("rank") or ""):
                    line += f", ready for promotion ({money.fmt(rules.promotion_fee(m))})"
            out.append(line)
        return out

    ROLE_NOTE = {"striker": "hits hard", "guardian": "sturdy, hits softly", "rogue": "quick, bleeds what it hits",
                 "healer": "mends you and your allies", "support": "bolsters your allies' strikes"}
    NAME_OK = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 '.,!-]{0,23}$")

    def companion_row(self, comp) -> dict:
        from engine import combat
        from scenes.combat_scene import CombatScene, _Shape
        c = self.player.character
        shape = self.world.bestiary.get(comp.creature) or _Shape(comp)
        f = combat.companion_fighter(shape, c.level, f"ally_{comp.id}", comp.name, gift=comp.source == "gift")
        if comp.dead:
            state = "Dead. Only a revival will bring it back"
        elif comp.fallen:
            wait = max(0, comp.recover_at - self.minutes)
            state = "Fallen, back on its feet in " + clock.describe_duration(wait) if wait else "Fallen, but ready to get up"
        else:
            state = "Ready"
        if comp.station:
            state += " · " + self.station_name(comp.station)
        role = getattr(comp.role, "value", comp.role) or "striker"
        return {"id": comp.id, "name": comp.name, "role": role, "note": self.ROLE_NOTE.get(role, ""), "kind": comp.kind or "beast",
                "level": c.level, "state": state, "ok": comp.active, "hp": round(f.max_hp), "damage": round(f.weapon_damage),
                "armor": round(f.armor), "ward": round(f.ward), "description": comp.description}

    def adventurer_row(self, m: dict) -> dict:
        from engine import techniques
        row = {"name": m["name"], "role": m["role"], "level": m["level"], "rank": m.get("rank") or rules.rank_of(m["level"]),
               "kit": techniques.describe(m.get("role", ""), m.get("level", 1))}                   # (f396) what they can do in a fight
        if m.get("permanent"):
            row.update(self.hire_facts(m))
            row["promote"] = money.fmt(rules.promotion_fee(m)) if m.get("capped") and rules.next_rank(row["rank"]) else ""
        from engine import statsheet
        row["tip"] = statsheet.lines(self.member_sheet(m), notes=False)
        if m.get("held_at"):                                                 # (f651) the pane says where one held alone is (the owner, Q19)
            row["doing"] = "holding back here, ready to come if there is trouble"
        if m.get("station"):
            row["doing"] = self.station_name(m["station"])
        return row

    def station_name(self, station):
        where, spot = station
        part = self.store.load_entity(spot) if spot else None
        return part.name if part is not None else self.world.places[where].name

    def party_data(self) -> dict:
        me = self.player_of(self.acting)
        for note in rules.sync_levels(me.party, me.character.level):
            console.note(note)
        data = {"companions": [self.companion_row(m) for m in me.character.companions],
                "adventurers": [self.adventurer_row(m) for m in me.party],
                "mode": ("moving beside you" if me.party_mode == "with" else "holding back, ready to come if there is trouble")
                        if me.party else ""}
        if me.field.get("posts"):
            names = self.postable_members(me)
            posts = []
            for fid, ref in me.field["posts"].items():
                part = self.store.load_entity(ref)
                if fid in names and part is not None and part.place == me.location:
                    posts.append(self.POST_LINE.format(name=names[fid], place=part.name))
            if posts:
                data.update(mode="", posts=posts)
        return data

    def show_party(self) -> None:
        data = self.party_data()
        if console.panel("party", data):
            return
        if not data["companions"] and not data["adventurers"]:
            console.note("You have no party.")
            return
        for m in data["companions"]:
            console.note(f"  {m['name']} - {m['role']} ({m['kind']}), level {m['level']}: {m['hp']} health, {m['damage']} damage, "
                         f"{m['armor']} armor, {m['ward']} ward. {m['state']}.")
        if data["adventurers"]:
            mode = f" They are {data['mode']}." if data["mode"] else ""
            console.note("Your party: " + "; ".join(self.party_lines()) + "." + mode)
            for a in data["adventurers"]:
                if a.get("kit"):
                    console.note(f"  {a['name'].split()[0]} can use: {a['kit']}.")
        for line in data.get("posts", ()):
            console.note(line)
        if data["companions"]:
            console.note("  #name <companion> = <new name>   to rename one")

    def party_status(self, target: str, text: str, offered: list[dict]) -> None:
        self.show_party()

    def rename_companion(self, text: str) -> None:
        """#compname <id> <new name> from the pane, or #name <companion> = <new name> from the keyboard."""
        c = self.player.character
        raw = text.split(maxsplit=1)[1] if " " in text.strip() else ""
        if "=" in raw:
            who, new = (x.strip() for x in raw.split("=", 1))
            comp = next((m for m in c.companions if m.name.lower() == who.lower() or m.id == who), None) or \
                next((m for m in c.companions if who and who.lower() in m.name.lower()), None)
        else:
            parts = raw.split(maxsplit=1)
            comp = next((m for m in c.companions if parts and m.id == parts[0]), None)
            new = parts[1].strip() if len(parts) > 1 else ""
        if not comp:
            console.action_result("You have no such companion. (#name <companion> = <new name>)")
        elif not self.NAME_OK.match(new):
            console.action_result("A name is 1 to 24 letters, numbers, spaces and simple punctuation.")
        elif any(o is not comp and o.name.lower() == new.lower() for o in c.companions) or \
                any(m["name"].lower() == new.lower() for m in self.player.party):
            console.action_result(f"Someone in your party is already called {new}.")
        else:
            old, comp.name = comp.name, new
            self.store.save_player(self.player)
            console.action_result(f"{old} is now called {new}.")
        with console.scope("#party"):
            self.show_party()

    def party_list(self, target: str, text: str, offered: list[dict]) -> None:
        if len(self.player.party) >= P["max_party"]:
            console.note(f"Your party is full ({P['max_party']}).")
            return
        console.note("Adventurers free to sign on (paid once, they stay with you until you part ways, and they grow as you do):")
        for i, m in enumerate(offered, 1):
            who = (m.get("people") or "human").replace("_", "-")
            console.note(f"  {i}. {m['name']} - {who} {m['role']}, rank {m['rank']}, level {m['level']}: {m['blurb']}, {self.temper_text(m)}. "
                         f"{money.fmt(m['fee'])}")
        if not offered:
            from engine import mentor
            console.note("  (only Maren, for now: say 'hire Maren')" if mentor.tutorial_on(self.player) and not self.mentor_in_party() else "  (nobody is free this week)")

    def party_pick(self, target: str, text: str, offered: list[dict]) -> list[dict]:
        pool = offered
        if not pool:
            return []
        hay = f"{target} {text}".lower()
        if re.search(r"\b(all|everyone|them all|as many)\b", hay):
            return list(pool)
        got = [m for m in pool if m["name"].lower() in hay or m["name"].split()[0].lower() in hay]
        for m in pool:
            if m["role"] in hay and m not in got:
                got.append(m)
        for num in re.findall(r"\b(\d+)\b", target or ""):
            if 1 <= int(num) <= len(pool) and pool[int(num) - 1] not in got:
                got.append(pool[int(num) - 1])
        return got

    def party_hire(self, target: str, text: str, offered: list[dict], exact: dict | None = None) -> None:
        """exact: the one roster entry a pane button names (f329) - never matched by name, so two people sharing a first name are not both hired."""
        if len(self.player.party) >= P["max_party"]:
            console.note(f"Your party is full ({P['max_party']}).")
            return
        picks = [exact] if exact else self.party_pick(target, text, offered)
        if not picks:
            self.party_list(target, text, offered)
            console.note("Say who: a name, a number, or a role.")
            return
        from services.party import CannotAfford, PartyFull
        svc = self.party_service
        hired = []
        for m in picks:
            try:
                svc.hire(m, self.player.character.level)
            except PartyFull:
                break
            except CannotAfford:
                console.action_result(f"{m['name']} wants {money.fmt(m['fee'])} and you cannot cover it.")
                continue
            hired.append(m)
            console.action_result(f"{m['name']} takes the coin ({money.fmt(m['fee'])}) and signs on with you.",
                                  facts={"hired": [member["id"] for member in hired]})
        if hired:
            self.relations_seed()
            self.narrate("[THE GAME HAS DECIDED: the player hires " + ", ".join(f"{m['name']} ({m['blurb']})" for m in hired) +
                         " at the guild hall; they will travel with the player from now on. Their manner: " +
                         "; ".join(f"{m['name']} {self.temper_text(m)}" for m in hired) +
                         ".] Describe the meeting: they join the player here. Nobody leaves or goes anywhere: the player "
                         "has not set out, and stays where they are.", text)

    # a line with an action word in it is not said to a hire or to Maren, whatever name it carries: the one list is the action table's
    TALK_ACTIONS = actions.action_re(PARTY_WORDS)
    ASSENT = actions.ASSENT                              # (f846) one pattern, the question rule's too

    def action_line(self, text: str) -> bool:
        """A line that does something rather than answering someone: an action word outside the set phrases of assent, a deed of the
        player's own anywhere in it (own_part_deed), or a proposal to do it together (party_proposal)."""
        low = self.ASSENT.sub(" ", (text or "").strip().lower())
        return bool(self.TALK_ACTIONS.search(low)) or self.own_part_deed(text, self.acting) or bool(self.party_proposal(text))

    def own_part_deed(self, text: str, who: str = "") -> bool:
        """(f914) A deed of the character `who` in a line that names no one: each sentence outside its quotes (the words in quotes are said),
        and the part of it addressing's split gives as theirs ("Okay, I pocket it", "then I draw"), as a named line's own part is read. A
        part whose verbs are only speech tags, or what they think or are ("I agree", "I'm fine"), is an answer (said_only)."""
        from engine import addressing
        for part, quoted in addressing.parts(text):
            low = " ".join(part.lower().split())
            if not quoted and any(c and self.own_deed(c, who) and not self.said_only(c, answers=True) for c in (low, addressing.split_mine(low)[1])):
                return True
        return False

    # (f386) "Let's keep moving toward the Ironcrown Peaks", "we need to head toward Parth", "can we go to the inn?", "may I search the
    # tidepools for the crabs now?": the player proposing what they all do next. A night's bot said such things 582 times; more than
    # half left it where it stood, answered by a companion's chatter, and one asked leave to search 22 times and was told "go ahead".
    PROPOSAL = re.compile(r"^\W*(?:(?:ok(?:ay)?|right|alright|all right|come on|well|now|so|then)\W+)*"
                          r"(?:let'?s|let us|we(?:'ll| will|'re| are)? ?(?:need to|have to|must|should|ought to|can|could|better|got to|gotta)?|"
                          r"time to|i'?m ready to|i am ready to|ready to|can we|could we|shall we|should we|may i|can i|could i|may we|"
                          r"keep|move|push|press)\b(?P<rest>.*)$", re.I)
    GO_WORDS = actions.GO_WORDS                          # (f846) one pattern, the question rule's deed of going too
    SEEK_WORDS = re.compile(r"\b(search|searching|look for|looking for|hunt|hunting|track|tracking|find|seek)\b", re.I)
    REST_WORDS = re.compile(r"\b(rest|resting|make camp|camp|sleep|bed down|turn in for the night)\b", re.I)

    def party_proposal(self, text: str) -> tuple[str, str] | None:
        """(f386) ('move' | 'search' | 'wait', the words after the opening) when the line proposes doing it, else None. A question that
        asks them to choose ('should we go north or east?') is a question, and stays theirs to answer."""
        m = self.PROPOSAL.match((text or "").strip().replace("\u2019", "'"))
        if not m:
            return None
        rest = m.group("rest") or ""
        if re.search(r"\bor\b", rest, re.I) and "?" in text:
            return None
        for kind, rx in (("search", self.SEEK_WORDS), ("move", self.GO_WORDS), ("wait", self.REST_WORDS)):
            if rx.search(rest):
                return kind, rest
        return None

    def place_in_words(self, words: str) -> str:
        """(f386) The place the words name: the most of its name's own words, the nearest first; '' when none is named."""
        from engine import candidates, mapview
        said = candidates.words(words)
        if not said:
            return ""
        far = mapview.travel_times(mapview.graph(self.world), mapview.top_of(self.world, self.player.location))
        best = sorted(((len(said & candidates.words(p.name)), -len(candidates.words(p.name) - said), -len(p.name.split()),
                        -far.get(mapview.top_of(self.world, pid), 10 ** 9), pid)
                       for pid, p in self.world.places.items() if p.type != "road" and pid != self.player.location
                       and said & candidates.words(p.name)), reverse=True)
        return best[0][-1] if best else ""

    def seek_in_words(self, words: str) -> str:
        """(f386) What a proposed search is for: the words after 'for', or after the verb ('for the Giant Crabs now', 'find those wolves')."""
        tail = r"\s+(?:the\s+|some\s+|a\s+|an\s+|those\s+|these\s+|that\s+|this\s+)?(.+?)(?:\s+(?:now|then|again|here|first|today|tonight|before\b.*|while\b.*))?\s*[?.!]*$"
        m = re.search(r"\bfor" + tail, words or "", re.I) or re.search(r"\b(?:find|hunt|track|seek|search out)" + tail, words or "", re.I)
        return m.group(1).strip() if m else ""

    def party_word(self, text: str, plan: list) -> list:
        """(f386) The plan repair for words to the party. The same words to each of them are one talk, heard by all; and a proposal to go
        somewhere or look for something, read as talk to them, is the player doing it - the move to the place it names, or the search."""
        ids = {f"hire:{m['id']}" for m in self.player.party} | {"maren"} | {f"companion:{c.id}" for c in self.player.character.companions}
        talks = [a for a in plan if a.kind == "talk" and a.target in ids]
        if not talks:
            return plan
        plan = [a for a in plan if not (a.kind == "talk" and a.target in ids and a is not talks[0])]
        prop = self.party_proposal(text)
        if not prop or any(a.kind in ("move", "explore", "search", "wait", "delve", "leave_dungeon") for a in plan):
            return plan
        kind, rest = prop
        step = None
        if kind == "move":
            dest = self.place_in_words(rest)
            step = ActionIntent(kind="move", destination=dest, summary=f"heading for {self.world.places[dest].name}") if dest else None
        elif kind == "search":
            step = ActionIntent(kind="search", seek=self.seek_in_words(rest), summary="searching")
        elif kind == "wait":
            step = ActionIntent(kind="wait", summary="resting")
        return [step if a is talks[0] else a for a in plan] if step else plan

    def hire_people(self) -> list[tuple[str, str, str, str]]:
        """Hires in this scene, including an individual waiting here. A party holding back leaves the acting character out front."""
        state = self.player_of(self.acting)
        if self.combat or state.party_mode != "with":
            return []
        from engine import presence
        out = []
        for m in presence.hires(self, self.acting):
            if not m.get("permanent") or m.get("story"):
                continue
            rank = m.get("rank") or rules.rank_of(m["level"])
            p = rules.pronoun_pair(rules.pronoun_of(m, self.store.meta.seed, state.party_used))         # (f385) the same she or he every time
            folk = entities.people_word(self.world, m.get("people", ""))                                      # (f392) and their people
            doing = ("travelling with the player, close at hand" if presence.hire_here(state, m, assisting=True)
                     else "holding back here, ready to come if there is trouble")
            out.append((f"hire:{m['id']}", m["name"], f"(a hired {m['role']}, rank {rank}; {p}{', ' + folk if folk else ''}) {m.get('blurb', '')} Manner: {self.temper_text(m)}.", doing))
        return out

    def hire_by_id(self, hid: str) -> dict | None:
        key = (hid or "").split(":", 1)[-1] if str(hid).startswith("hire:") else ""
        state = self.player_of(self.acting)
        return next((m for m in state.party if key and str(m.get("id")) == key and m.get("permanent") and rules.stationed_here(state, m.get("station"))), None)

    def hire_named(self, text: str) -> dict | None:
        """The permanent hire the player is speaking to by name, if any."""
        low = text.lower()
        state = self.player_of(self.acting)
        for m in state.party:
            if m.get("permanent") and rules.stationed_here(state, m.get("station")) and re.search(rf"\b{re.escape(m['name'].split()[0].lower())}\b", low):
                return m
        return None

    def hire_said_marks(self) -> dict:
        """What each hire has said so far, to see afterwards who spoke up on their own this turn."""
        return {m.get("name"): len(m.get("said", [])) + (hash(m["said"][-1]) if m.get("said") else 0) for m in self.player.party if m.get("permanent")}

    def note_hire_spoke(self, before: dict) -> None:
        """(f291) A hire who spoke up on their own after the player's line (banter, a remark, an errand) is who an answer goes to next."""
        for m in self.player.party:
            if m.get("permanent") and before.get(m.get("name")) != len(m.get("said", [])) + (hash(m["said"][-1]) if m.get("said") else 0):
                self._hire_last = (m.get("name"), self.store.meta.turn - 1)

    def hire_followup(self, text: str) -> dict | None:
        """(f290) A line that goes on with the hire the player spoke to last turn: no one named, not an action, said straight after. 'No,
        where are you from?' is still for Orrin, not for a stranger by the pillar."""
        last = getattr(self, "_hire_last", None)
        if not last or last[1] != self.store.meta.turn - 1:
            return None
        if self.action_line(text) or any(self.npc_addressed(text, n) for n in self.present) or self.not_to_them(text, last[0]):
            return None
        return next((m for m in self.player.party if m.get("permanent") and m.get("name") == last[0]), None)

    COMMAND = questions.COMMAND                          # (f846) the one list of command words, questions.yaml's, the question rule's too
    TO_SOMEONE = re.compile(r"^\s*(?:\*\s*)?(?:ask|tell|talk to|speak to|say to|call to)\s+(?:the\s+)?([a-z']+)")

    def not_to_them(self, text: str, name: str) -> bool:
        """(f384) A line that is plainly not for the hire who spoke last: an action in the game's own markup (*execute the one who
        yielded*), a command opening on its verb ('follow the sea hag', 'turn in all quests'), or a word for someone else ('ask the
        hermit who he is'). A playthrough sent nine such lines to the last hire as speech, and none of them happened."""
        low = (text or "").strip().lower()
        first = (name or "").split()[0].lower() if name else ""
        if "*" in text and (not first or first not in low):
            return True
        if self.party_proposal(text):                       # (f386) "let's keep moving toward Parth" is the player's next step
            return True
        if "?" not in text and self.goes_to_place(low):     # (f708) "Start the trek to Ironvein.": a step, in any wording
            return True
        said = questions.command(low) if "?" not in text and not low.startswith(("go on", "go ahead", "look,")) else None
        if said is not None and (said[0] not in questions.HERE_WORDS or questions.bare_command(text, self.line_here)):
            return True                                     # (f846) one opening test; the words f846 added only where anchored here
        m = self.TO_SOMEONE.match(low)
        return bool(m) and m.group(1) not in (first, "me", "us", "him", "her", "them", "you")

    TOWARD = re.compile(r"\b(?P<via>to|toward|towards|for|into|through)\s+(?:the\s+)?(?P<rest>.*)")

    @staticmethod
    def _plain(s: str) -> str:
        return " ".join(re.sub(r"[^a-z ]", " ", re.sub(r"'s\b", "", s.lower().replace("’", "'"))).split())

    def goes_to_place(self, low: str, who: str = "") -> bool:
        """(f708) Does the line name a place walked to, other than here, right after to / toward / for / into? The place's whole name
        opens the words that follow ("to Parth's gate", "toward the Greyhollow foothills"), so 'for the great help' is never the Great
        River reaches. Only whole places, and the parts of this town: another town's chapel is not walked to by its name alone."""
        from engine import mapview
        here = self.player_of(who or self.acting).location             # (f840) the character the line is of
        here_top = mapview.top_of(self.world, here)
        names = set()
        for pid, p in self.world.places.items():
            top = mapview.top_of(self.world, pid)
            if p.type != "road" and pid not in (here, here_top) and top in (pid, here_top):
                names.add(self._plain(re.sub(r"^the\s+", "", p.name, flags=re.I)))
        for m in self.TOWARD.finditer(low):
            rest = self._plain(m.group("rest"))
            if m.group("via") == "through":
                from engine import crossings
                if rest == "chalk door" and crossings.doors(self, who or self.acting):
                    return True
                continue
            if any(n and (rest == n or rest.startswith(n + " ")) for n in names):
                return True
        return False

    def npc_addressed(self, text: str, npc) -> bool:
        from engine import mentor
        return mentor.addresses(text, npc)

    def hire_turn(self, text: str, forms: bool = True) -> bool:
        """A line said to one of the hires: named with no action in it, or going on with the one who spoke last turn."""
        m = self.hire_wants_talk(text, forms)
        if not m:
            return False
        self.advance(clock.TALK_MINUTES)
        page = self.tend_asked_page(m, text)          # (f396) "Aldo, see to my wounds": done, then answered in their own voice; (f911) from what happened
        self.said_aloud(None, text)                        # (f825) what was said, decided once, for what they keep of it
        self.hire_talk(m, text, **({"page_review": page} if page else {}))
        return True

    def hire_wants_talk(self, text: str, forms: bool = True) -> dict | None:
        if self.combat or text.lstrip().startswith(("#", "/")):
            return None
        m = self.hire_named(text)
        if not m:
            return self.hire_followup(text)
        from engine import addressing
        first = m["name"].split()[0].lower()
        low = text.strip().lower()
        reading = addressing.addressed(text, {m["id"]: [m["name"].lower(), first]})
        found = [a for a in reading if m["id"] in a.who]
        bare = re.fullmatch(rf"\W*{re.escape(first)}\W*", low)
        if reading.by_forms and not forms and not bare:
            return None                                  # (f841) said to them only by f841's forms: taken after every rule that took lines before
        if not found and not bare:
            return None                                  # (f654) named, not spoken to: "Raerei is still white as a sheet. We sit..."
        ask = self.HEAL_ASK.search(text) if reading.by_forms else None
        if ask and not any(self.HEAL_ASK.match(addressing.opened(a.said)) for a in found):
            return None                                  # (f841) read by f841's forms, a tending asked only where its words open what is said
        return m if self.words_only(text, found) else None

    def words_only(self, text: str, found: list, who: str = "") -> bool:
        """Are the clauses said to someone (found, engine/addressing.py) all the line of the character `who` (the acting one when none is
        named) does? Asked of a line to a hire, and (f840) of a line to Maren, before either takes it ahead of the reader."""
        from engine import addressing
        who = who or self.acting
        if any(self.pack_thing_in(a.said or a.clause, who) for a in found) or any(a.mine and not self.said_only(a.mine) for a in found):
            return False                                 # (f654) something handed over, or the player's own deed: the interpreter reads it
        if "?" not in text and self.goes_to_place(text.strip().lower(), who):
            return False                                 # (f708) "Morm, start the trek to Greyhollow.": a step, read with Morm as the one spoken to
        spoken = {a.clause for a in found}
        return not any(self.own_deed(c, who) for c in addressing.clauses(text) if c not in spoken)   # (f674) '"Pae, hold it off!" I cast ...'

    SAYING = frozenset(("ask", "say", "said", "tell", "told", "whisper", "call", "shout", "yell", "reply", "answer", "add", "mutter", "murmur",
                        "laugh", "sigh", "grin", "smile", "nod"))      # (f674) the verbs that tag speech: the one list
    TAG_WHO = frozenset(candidates.I["tag_who"])            # (f914) interpret.yaml's small words, read once
    SPEECH_OPENS = frozenset(candidates.I["speech_opens"])
    TAG_JOINS = tuple(candidates.I["tag_joins"])
    SUBJECT = re.compile(r"(?:i|we)(?:'(?:m|ll|d|ve|re))?|let's")

    def said_only(self, clause: str, answers: bool = False) -> bool:
        """(f914) Is every part of this clause of the player's words, read part by part to its end (parts end at a comma, colon or join,
        TAG_JOINS)? A part is words when it is a speech tag (SAYING) with nothing after it but who it is said to and how (TAG_WHO, a word
        in -ly, a greeting of before_a_called_name, questions.yaml's preps and what follows one) or what is asked or told (addressing.
        ASKED_OF and what follows); after a comma, the words said (SPEECH_OPENS, a greeting, ", I think"), how it is said (a word in -ing
        and its who and how) or a last word alone ("friend"); with answers, a verb of thinking or being (first_person_action reads no
        deed in it) and what it thinks. Any other part is a deed, so when in doubt the line goes to the reader."""
        from engine import addressing
        w = re.findall(r"[a-z']+|[,:;]", (clause or "").lower().replace("\u2019", "'"))
        asked, preps, stops = set(re.findall(r"[a-z]+", addressing.ASKED_OF)), set(questions.Q.get("preps") or []), (",", ":", ";")
        how = lambda x: x in self.TAG_WHO or (x.endswith("ly") and len(x) > 4)
        greets = [b.split() for b in addressing.BEFORE_WORDS]

        def greeting(part: list, j: int) -> int:
            return max((len(b) for b in greets if part[j:j + len(b)] == b), default=0)

        def tail(part: list) -> bool:
            j = 0
            while j < len(part):
                if part[j] in asked or part[j] in preps:
                    return True
                g = greeting(part, j)
                if not g and not how(part[j]):
                    return False
                j += g or 1
            return True

        def words(part: list, opening: bool, crossed: bool, last: bool) -> bool:
            while part and part[0] in ("and", "then", "so", "now", "but"):
                part = part[1:]
            if not part or all(how(x) for x in part):
                return True
            subj = bool(self.SUBJECT.fullmatch(part[0]))
            if crossed:
                if subj and not re.match(addressing.FIRST, " ".join(part)):
                    return True
                if not subj and (part[0] in self.SPEECH_OPENS or part[0] in asked or greeting(part, 0) or (last and len(part) == 1)
                                 or (part[0].endswith("ing") and len(part[0]) > 4 and tail(part[1:]))):
                    return True
            v = 1 if part[0] == "i" else 0
            while v < len(part) and how(part[v]):
                v += 1
            if v < len(part) and part[v] in self.SAYING and (part[0] == "i" or not opening):
                return tail(part[v + 1:])
            if not opening and part[0] in asked:
                return True
            return answers and not actions.first_person_action(" ".join(part if subj or opening else ["i", *part]))

        n, k = len(w), 0
        while k < n and w[k] in ("and", "then", "so", "now", "but"):
            k += 1
        if k >= n or not (w[k] == "i" or answers):
            return False
        opening, crossed = True, False
        while k < n:
            end = next((j for j in range(k, n) if w[j] in stops or w[j] in self.TAG_JOINS), n)
            if not words(w[k:end], opening, crossed, end == n):
                return False
            opening, crossed, k = False, False, end
            while k < n and (w[k] in stops or w[k] in self.TAG_JOINS):
                crossed, k = crossed or w[k] in stops, k + 1
        return True

    def own_deed(self, clause: str, who: str = "") -> bool:
        """(f674) A sentence of the player's own deed, said to no one: one that starts with what the player does ("I cast", "we go"), or
        names one of the acting character's abilities; (f914) never one whose verbs only tag speech ("I ask", "I smile and nod")."""
        low = " ".join((clause or "").lower().split()).strip(" .!?,;:\"'")
        if not low or self.said_only(low):
            return False
        names = [a.name.lower() for a in getattr(self.player_of(who or self.acting).character, "actives", []) or [] if a.name]
        return bool(re.match(r"(?:and\s+|then\s+)?(?:i|we|let's|let us)\b", low)) or any(re.search(rf"\b{re.escape(n)}\b", low) for n in names)

    HANDING = re.compile(r"\b(give|hand|take|here|toss|throw|pass|offer|feed|share|lend|drink|use|pour|apply|tip|eat|wear)\b")

    def pack_thing_in(self, words: str, who: str = "") -> bool:
        """(f654) Is a thing from the pack handed over or used ("take this healing draught", "I make Odly drink it")? Then it is a deed. The thing is
        named as a given thing is named everywhere (listening.said)."""
        from engine import inventory as inv
        from scenes.listening import said
        low = (words or "").lower()
        return bool(self.HANDING.search(low)) and any(said(inv.label(i), low) for i in self.player_of(who or self.acting).character.inventory)

    @staticmethod
    def hurt_words(h: float) -> str:
        return "badly hurt, and it shows in how you move" if h < 0.35 else ("hurt, and it shows" if h < 0.6 else "a little stiff from old hurts")

    def hire_now(self, m: dict, query: str | None = None) -> list[str]:
        """What presses on them at this moment, from the game's state. With a query, the background things (a promotion waiting, a mild
        ache) are only there when the moment is about them; a bad wound always is."""
        from engine import clock, relevance
        out = []
        h = rules.health_now(m, self.minutes)
        if h < 0.6 or (h < 0.95 and (query is None or relevance.pick(query, ["your wound, your health, how you are holding up"], 1))):
            out.append("you are " + self.hurt_words(h))
        mood = rules.mood_now(m, self.minutes)
        if mood:
            out.append(f"you are {mood}")
        last = self.player.party_last_fight or {}
        if last and self.minutes - last.get("minute", -10**9) <= 1440:
            how = "lost" if not last.get("won") else ("won, and it was a hard one" if last.get("hard") else "won easily")
            out.append(f"the last fight, {clock.describe_duration(self.minutes - last['minute'])} ago, was {how}")
        if m.get("warned"):
            out.append("you have told the player plainly that this might not be worth it")
        return out                                           # (f315) where they are, who is here and the board come with their truth view (hire_view)

    def hire_view(self, m: dict, text: str = "", brief_of: bool = False):
        """Their view of the moment from the truth layer (engine/truth.py): the same scene the narrator and the townsfolk read, as a hired
        adventurer may know it - the party by name, the townsfolk as the player knows them, the board wherever the guild's people are.
        (f488) brief_of: for one reply, the town's list and the board only when the line is about them (engine/brief.py asked, by the
        townsfolk's words); view.town_lines keeps the list for the checks, given or not."""
        from engine import brief, truth
        view = truth.scene_of(self).view(truth.viewer_for_hire(f"hire:{m['id']}"), "hire").asking(text)     # (f375) the streets when asked
        view.town_lines = view.lines("town")
        if brief_of:
            view.drop |= {f for f in ("town", "board") if not brief.asked(f, text)}
        console.debug(f"truth view for {m['name']}: " + ", ".join(f"{h.split(' (')[0].lower()} {len(l)}" for h, l in view.sections()))
        return view

    def hire_open(self, m: dict, held: list[str]) -> list[str]:
        """(f488) What is open between a hire and the one who hired them: the promises and debts the hire still holds (canon's, ended only
        for a reason), and an errand they have asked and still wait to hear about."""
        from engine import obligations
        out = list(held)
        e = obligations.current(self.store, "errand", f"hire:{m.get('id', '')}", self.acting)
        if e is not None and e.data.get("title"):
            out.append(f"you asked them a favour and wait for their answer: {e.data['title']}")
        return out

    def hire_feeling(self, m: dict, text: str) -> str:
        """The situation that gives this moment real feeling for them, or ''."""
        from engine import relevance
        h = rules.health_now(m, self.minutes)
        from engine import quirks
        low = (text or "").lower()
        telling = "?" not in low and len(low.split()) >= 6 and not re.search(r"\bhow (are|'re) you\b|holding up|how do you feel|you all right|you alright", low)
        if telling and relevance.pick(text, [quirks.Q["answer_told"]["about"]], 1, floor=0.7):    # told, not asked: 'how are you holding up?' is not a loss confided (189 'sad' frames in one run)
            return "painful_told"
        if h < 0.6:
            return "hurt_self"
        if m.get("warned"):
            return "warned_self"
        return ""

    def hire_move(self, m: dict, text: str, feeling: str | None = None) -> str:
        """(f728) What a companion does with what was said to them, settled before they are asked to speak (engine/reply.py): on a die
        of its own; '' with decide then speak off. Told of a loss in the character's own life, they answer it."""
        from engine import quirks, reply as reply_rules, streams
        if not reply_rules.on():
            return ""
        feeling = self.hire_feeling(m, text) if feeling is None else feeling
        return reply_rules.companion_move(m, streams.keyed("move", str(m.get("id", "")), "hire", len(m.get("said") or [])),
                                          forced=feeling in quirks.Q["answer_told"]["when"])

    def hire_subtext(self, m: dict, text: str) -> str:
        """What they feel and will not say, when there is real feeling in the moment."""
        from engine import quirks
        kind = self.hire_feeling(m, text)
        if not kind:
            return ""
        st = quirks.subtext(m, kind)
        return f"{quirks.Q['subtext_rule']}: {st}" if st else ""

    def hire_relation(self, m: dict) -> str:
        tier = rules.bond_tier(m)
        words = P["bond"]["regard"].get(tier, tier)
        return words + (f". {m['impression']}" if m.get("impression") else "")

    def hire_frame_reasons(self, m: dict, text: str, in_fight: bool) -> list[str]:
        """(f347) Why a hire's line earns the narrator's frame: the first words with them in this town, a beat in a fight, a feeling the
        engine knows they have right now. Empty for an ordinary line, which is printed as the words and their gesture."""
        from engine import voice_profile, voice_rules
        W = voice_rules.V["frame_when"]
        framed = self.__dict__.setdefault("_framed_hires", set())               # reset when the town changes (scenes/world.py enter)
        out = []
        if m["name"] not in framed:
            out.append(W["first"])
            framed.add(m["name"])
            telling.noted(self)                                                 # (f761) kept in the save's telling row
        if in_fight:
            out.append(W["fight"])
        feeling = voice_profile.emotion_for(self.hire_feeling(m, text)) if text and not text.startswith("(") else ""
        if feeling:
            out.append(W["feeling"].format(feeling=feeling))
        return out

    def note_party_said(self, n: int) -> None:
        """(f386) Companion lines shown in this turn, counted: unprompted party talk waits when there have been enough (banter_tick)."""
        turn, said = getattr(self, "_party_said", (None, 0))
        self._party_said = (self.store.meta.turn, (said if turn == self.store.meta.turn else 0) + n)

    def party_said_now(self) -> int:
        turn, said = getattr(self, "_party_said", (None, 0))
        return said if turn == self.store.meta.turn else 0

    def companion_show(self, m: dict, shown: str, reply_to: str = "", why: list[str] | None = None) -> None:
        """(f325) A companion's words on the page the way Maren's and the townsfolk's are: the narrator frames them with what they do as
        they speak - a beat before and after, a single beat in a fight - under their name, when the moment earns a frame (f347,
        hire_frame_reasons, or `why` from the caller); otherwise, and without the narrator, the words with their gesture. `shown` is
        quirks.shown's form: an optional (gesture) paragraph, then the speech."""
        import config
        speech, gesture = shown.strip(), ""
        from engine import quirks as _quirks
        said, done, _named = _quirks.said_with(shown)
        if done:                                                    # (f848) the pieces as they were made, never read back out of the block
            speech, gesture = said.strip(), _quirks.framed(f"{_quirks.called(m['name'], named=True)} {done}")[1:-1]
        elif speech.startswith("(") and "\n" in speech:
            g, speech = speech.split("\n", 1)
            gesture, speech = g.strip().strip("()").strip(), speech.strip()
        elif speech.startswith("(") and speech.endswith(")") and speech.count("(") == 1:
            gesture, speech = speech.strip("()").strip(), ""
        name = m["name"]
        in_fight = bool(self.combat)
        self.note_party_said(1)                                        # (f386)
        if speech and why is None:
            why = self.hire_frame_reasons(m, reply_to, in_fight)
        if speech and why and actor.prefs().dialogue and getattr(config, "VOICED_MENTOR", True):
            from llm.contracts import DialogueFrame
            from scenes import world_prompts as wp
            from scenes.voice import fresh
            others = [f"{self.seen_as(n)}: {n.activity}" for n in self.present][:4] + [f"{o['name']}: travelling with the player" for o in self.player.party
                                                                                 if o is not m and o.get("permanent") and not o.get("story")][:3]
            who = entities.identity(self, f"hire:{m['id']}") if m.get("id") else None                # (f392) she, elf: never guessed at
            looks = f"({who.tag() if who else (m.get('people') or 'human').replace('_', '-')}; {m.get('role', '')}, rank {m.get('rank', 'F')}) {m.get('blurb', '')}".strip()
            doing = "in the fight beside the player" if in_fight else "travelling with the player, close at hand"
            from engine import quirks as _q, reach              # (f344) what they carry and what the place offers; tense in a fight
            within = reach.within("", self.place.type, carries=[x.strip() for x in _q.CARRY.get(m.get("role", ""), "").split(",") if x.strip()])
            try:
                frame = fresh("dialogue_frame", wp.DIALOGUE_SYSTEM,
                              wp.dialogue_request(self.time_label(), self.place, others, name, looks, doing, self.temper_text(m), False,
                                                  reply_to or "(listening)", speech, gesture, False, self.recent_narration,
                                                  self.frame_for(m, P["frame"]["fight" if in_fight else "talk"]), reach=within, moment=reach.moment(fight=in_fight),
                                                  in_view=self.in_view(),                                  # (f700)
                                                  why=why, already=self.shown_lines(), worn=self.worn_words("prose"), who_is=entities.who_is_who(self),
                                                  exemplars=self.exemplars("fight" if in_fight else "narration")),
                              DialogueFrame, self.recent_narration, fields=("before", "after"), max_tokens=config.PROSE_MAX_TOKENS,
                              context={"speaker": [name], "others": self.other_names(name)}, worn=self.worn_words("prose"))
                after = "" if in_fight else frame.after
                console.dialogue(frame.before, name, speech, after)
                self.note_shown(f"{frame.before} {after}")
                self.remember_narration(" ".join(t for t in (frame.before, after) if t.strip()),
                                        {"type": "dialogue", "before": frame.before, "speaker": name, "speech": speech, "after": after})
                return
            except LLMError:
                pass
        console.say(said, name, gesture=done, named=True)              # (f848) a hire is shown under their given name

    def fellow_names(self, m: dict) -> list[str]:
        """(f385) Everyone else in the party a hire might mix the player up with: the other hires, Maren when she is along."""
        from engine import mentor
        out = [x["name"] for x in self.player.party if x is not m and x.get("name") and x.get("name") != m.get("name")]
        if self.mentor_with_you() and mentor.NAME not in out and m.get("name") != mentor.NAME:
            out.append(mentor.NAME)
        return out

    def hire_talk(self, m: dict, text: str, *, audience=None, recipients=(), page_review=None) -> None:
        """What the player says to a hire: the model answers as them from who they are, how they are with the player, what presses now
        and what they remember. Anything worth keeping from the exchange is kept, on the same call."""
        from engine import banter
        self._hire_last = (m.get("name"), self.store.meta.turn)       # the next line may go on with them (hire_followup)
        from engine import mentor as _mentor
        _mentor.talked_elsewhere(self.player_of(self.acting))         # (f840) the player's last talk is to the hire, not to Maren
        console.debug(f"talk -> {m['name']} (hire, {m.get('role')}, rank {m.get('rank')}): mood={rules.mood_now(m, self.minutes)!r} "
                      f"relation={self.hire_relation(m)[:120]!r}")
        console.debug(f"  memories used: {rules.pick_memories(m, text, day=self.minutes // 1440)}")
        recent = m.setdefault("talk", [])
        player = self.player.character.name
        reply, gesture = "", ""
        from engine import quirks
        self.quirked(m)
        called = quirks.nickname(m) or player
        from engine import canon, context, convo
        before = convo.find(m, text)
        from engine import owed
        now = self.hire_now(m, text)
        between = owed.lines(self, self.acting, m)             # (f910) what this turn did not do with them: beside what presses, not in its place
        if page_review:
            now.append(page_review.brief)
        day = self.minutes // 1440
        fix = ""
        from engine import voice_profile
        feeling = self.hire_feeling(m, text)
        from engine import reply as reply_rules
        move = self.hire_move(m, text, feeling)                   # (f728) settled before they speak
        if move:
            console.debug(f"{m['name']} decided: move {move}")
        how, core, recalled, held = self.companion_brief(m, text, emotion=voice_profile.emotion_for(feeling),            # (f488) in its parts
                                                         relation=voice_profile.relation_kind(bond_tier=rules.bond_tier(m)), toward="the player")
        answer_to = None
        if feeling in quirks.Q["answer_told"]["when"]:          # they told them something that matters: it is answered first, whatever is felt
            answer_to = {"said": text, "scene": list(now) + between}
            now = [quirks.Q["answer_told"]["rule"]] + now
        view = self.hire_view(m, text, brief_of=True)
        from engine import brief
        for attempt in range(2):
            heard = [t for who, t in recent[-6:] if who not in ("Player", m["name"].split()[0])]           # (f382) what the others just said
            ctx = {"recent": convo.others_lately(m.get("said", []), before), "member": m, "player": player, "heard": heard,
                   "others": self.fellow_names(m), "said": text,                                                   # (f385)
                   "gesture_state": dict(quirks.gesture_state(m, self.gesturers(m)), **({"gesture_now": True} if move and reply_rules.wordless(move) else {})),   # (f728) a look may be the reply
                   "answer_to": answer_to, "known": view.scene.known_words(),
                   "given_also": view.town_lines,                                          # (f488) the town's list, for the checks, given or not
                   "worn": self.worn_words("speech"),                                      # (f582) the words worn in speech, for the check as well
                   "uncontracted_ok": [] if voice_profile.contracts(m) else [""]}   # (f714)
            try:
                r = generate("hire_chat", ppr.TALK_SYSTEM,
                             ppr.talk_prompt(how, core, self.hire_relation(m), now, rules.pick_memories(m, text, day=self.minutes // 1440), list(recent), called, text,
                                             owed=between,
                                             unsaid=banter.unsaid_rule(m.get("said", []), text) if not before else "",
                                             notes=quirks.voice_notes(m, solo=True), props=quirks.scene_props(m, self.place, where_given="here" in view.facets() and bool(view.lines("here"))),
                                             leaned=quirks.leaned_on(m), subtext=self.hire_subtext(m, text), offers=self.material_for(m),
                                             again=convo.again_fact(before) if before else "",
                                             again_how=convo.again_rule(quirks.repeat_manner(m)) if before else "", fix=fix, truth_text=view.text(),
                                             worn=self.worn_words("speech"), others=self.fellow_names(m), recalled=recalled,
                                             open_=self.hire_open(m, held), pronoun=brief.pronoun(self, self.acting),
                                             exemplars=self.exemplars("speech", "small_talk"), move=reply_rules.says(move) if move else ""),
                             CompanionReply, temperature=0.8, max_tokens=config.PROSE_MAX_TOKENS, retries=1, validation_context=ctx,
                             relaxed_context=dict(ctx, recent=[] if before else m.get("said", [])[-1:], answer_to=None, kit=False, worn=[]))
            except LLMError:
                if page_review and page_review.treatment:       # (f911) the heal stands with its note; nothing is spoken
                    from scenes import custody_return
                    custody_return.unvoiced(self, self.step, page_review)
                    return
                if page_review:
                    raise
                reply = P["temperaments"][(m.get("temper") or ["dry"])[0]].get("quip", "")
                break
            if page_review and not page_review.accepts(r.speech, gesture=r.gesture,
                                                       writing=dict(remember=r.remember, impression=r.impression,
                                                                    they_promised=r.they_promised)):
                if attempt:
                    from scenes import custody_return
                    custody_return.unvoiced(self, self.step, page_review)
                    return
                fix = page_review.fact
                continue
            fix = canon.settle(canon.read(m, m["name"], r.speech, text, day), attempt)
            if fix:                                             # it contradicted what is true of them: once more, told what is true; nothing kept
                continue
            reply, gesture = r.speech, r.gesture
            console.debug(f"{m['name']} (hire): remember={r.remember!r} impression={r.impression!r}")
            from engine import operation
            spoke = not operation.wordless()                # (f825) a line that said nothing gives them no fact or promise of the player's
            if r.remember and spoke:
                rules.remember(m, day, r.remember, 2, kind="fact")
            if r.they_promised.strip() and spoke:               # (f488, G4) the promise made to them: their word, theirs to hold
                rules.remember(m, day, f"The one who hired me promised: {r.they_promised.strip()}", 2, kind="fact")
            if r.impression:
                m["impression"] = r.impression
            break
        if reply:
            context.note_spoken(m, reply, self.minutes, self.companion_concerns(m))
            convo.record(m, text, reply, self.minutes)
        if gesture and not reply:
            console.narrate(f"{m['name']} {gesture.rstrip('.')}.")
        elif reply:
            # (c170) An addressed reply is shown without a shared frame that could attribute private words to a bystander.
            self.companion_show(m, quirks.shown(reply, gesture, m["name"], rules.pronoun_of(m), named=True), text,
                                why=[] if audience is not None else None)
            rules.said(m, reply)
        quirks.note_line(m, gesture)
        if move and (reply or gesture):                      # (f728) kept for the next roll, no longer than the rule looks back
            m["moves"] = (list(m.get("moves") or []) + [move])[-int(reply_rules.R["moves"]["running"]):]
        said = [["Player", text[:250]]] + ([[m["name"].split()[0], reply[:300]]] if reply else ([[m["name"].split()[0], f"({gesture})"]] if gesture else []))
        recent += said
        brief.page(recent)                                  # (f488) cut only when full: a page turned, never slid each reply
        from engine import presence                         # (f290) the others here heard it: 'what about you?' has something to follow on from;
        for o in presence.hires(self):                      # (f485) those here and awake (engine/presence.py), never one downed, fallen or away
            if (o is m or not o.get("permanent") or o.get("story")
                    or (audience is not None and f"hire:{o['id']}" not in audience)):
                continue
            log = o.setdefault("talk", [])
            sender = "Player" if f"hire:{o['id']}" in recipients else f"Player (to {m['name'].split()[0]})"
            log += [[sender, text[:250]]] + said[1:]
            brief.page(log)
        if reply and m.get("permanent"):                    # the others travelling along heard it: whether any joins in is theirs to have reason for
            if audience is None:
                self.chime_in(m, text, reply)
            elif any(f"hire:{o['id']}" in audience for o in presence.hires(self) if o is not m):
                self.chime_in(m, text, reply, audience=audience, page_review=page_review)
        day = self.minutes // 1440
        if m.get("talked_day") != day:
            m["talked_day"] = day
            m["bond"] = m.get("bond", 0) + 1
        self.store.save_player(self.player)

    def party_promote(self, target: str, text: str, offered: list[dict]) -> None:
        hay = f"{target} {text}".lower()
        mine = [m for m in self.player.party if m.get("permanent")]
        pick = [m for m in mine if m["name"].lower() in hay or m["name"].split()[0].lower() in hay or m["role"] in hay] or \
               ([mine[0]] if len(mine) == 1 else [])
        if not pick:
            console.note("Say who: a name, or a role." if mine else "You have no hired adventurers to promote.")
            return
        m = pick[0]
        why = rules.promotion_block(m)
        if why:
            console.note(why)
            return
        from services.party import CannotAfford
        try:
            old, _, fee = self.party_service.promote(m, self.player.character.level)
        except CannotAfford as e:
            console.note(f"Putting {m['name']} forward costs {money.fmt(e.fee)} and you cannot cover it.")
            return
        console.note(f"{m['name']} is promoted from {old}-rank to {m['rank']}-rank ({money.fmt(fee)}). Level {m['level']}.")
        self.narrate(f"[THE GAME HAS DECIDED: the player pays for {m['name']} to be raised from {old}-rank to {m['rank']}-rank at the guild. "
                     f"Their manner: {self.temper_text(m)}.] Describe the moment.", text)

    def party_dismiss(self, target: str, text: str, offered: list[dict]) -> None:
        if not self.player.party:
            console.note("You have no party.")
            return
        meant = self.members_meant(target, text)                           # (f651) those named go, the rest stay
        if meant is None and re.search(r"\b(all|everyone|everybody|whole party|the party|disband|all of you)\b", f"{target} {text}".lower()):
            gone = list(self.player.party)
        elif meant is None:
            console.note("There's no one in your party by that name. Say who to send away, or send the whole party.")
            return
        else:
            gone = meant
        if any(m.get("tutorial") for m in gone):
            console.note("Maren shakes her head. \"Not until the job is done.\"")
            gone = [m for m in gone if not m.get("tutorial")]
            if not gone:
                return
        gone = self.party_service.dismiss(gone)
        for m in gone:
            if m.get("npc") and m.get("stay"):
                self.companion_home(m["npc"])
        console.note(f"{', '.join(m['name'] for m in gone)} part ways with you. No refund.")
        self.narrate(f"[THE GAME HAS DECIDED: the player sends {', '.join(m['name'] for m in gone)} away; they leave.] Describe it.", text)

    def members_meant(self, target: str, text: str) -> list[dict] | None:
        """(f651) The members a party order is for: those the line speaks to by name, clause by clause (engine/addressing.py; "Kennard,
        hold back. Everyone else, with me" is Kennard's), else those the reading's target names, by name or by role; None when the
        line speaks to everyone, or no one is named: the order is the party's."""
        from engine import addressing
        party = [m for m in self.player_of(self.acting).party if m.get("name") and m.get("active", True) and not m.get("tutorial")]
        people = {m["id"]: [m["name"].lower(), m["name"].split()[0].lower()] for m in party}
        found = addressing.addressed(text or "", people)
        said = {w for a in found for w in a.who if w != addressing.PARTY      # (f841) read by f841's forms: only where a party order opens the words
                and (not found.by_forms or any(addressing.opened(a.said).startswith(k) for _, ks in KEYWORDS for k in ks))}
        if said:
            return [m for m in party if m["id"] in said]
        if any(a.who == (addressing.PARTY,) and not re.search(r"\b(else|rest|others)\b", a.clause.lower()) for a in found):
            return None
        hay = (target or "").lower()
        named = [m for m in party if hay and any(re.search(rf"\b{re.escape(w)}\b", hay) for w in (m["name"].lower(), m["name"].split()[0].lower(), m["role"]))]
        return named or None

    POST_LINE = "{name} will hold {place}."

    def postable_members(self, me) -> dict[str, str]:
        from engine import presence
        from scenes.combat_scene import service_of
        members = {f"ally_{m['id']}": m["name"] for m in presence.hires(self) if not m.get("tutorial") and not m.get("held_at")
                   and me.party_mode == "with"}
        members.update({c.id: c.name for c in service_of(self).companion_line(me.character)})
        return members

    def party_post(self, text: str) -> bool:
        """A fighting companion directed by name to hold a known part of the place."""
        from engine import addressing, features, objects
        me = self.player_of(self.acting)
        members = self.postable_members(me)
        if not members:
            return False
        # (c105) An instruction given about a companion has the same addressee as one spoken to them.
        put = re.fullmatch(r"(?:I\s+)?(?:post|station|position)\s+(.+?)\s+(?:at|on|by|in)\s+([^.!?]+)[.!]?", text.strip(), re.I)
        directed = f"{put[1]}, hold {put[2]}" if put else text
        reading = addressing.addressed(directed, {k: [v, v.split()[0]] for k, v in members.items() if v})
        if len(reading) != 1 or len(reading[0].who) != 1 or reading[0].mine or len(addressing.parts(text)) != 1:
            return False
        who = reading[0].who[0]
        if who not in members or "?" in text:
            return False
        order = re.fullmatch(r"(?:please )?(?:hold|guard|cover|watch|wait|stand(?: guard)?|stay|take (?:up )?position)"
                             r"\s+(?:(?:at|in|on|by)\s+)?(.+)", addressing.opened(reading[0].said).strip(" .!"))
        if not order:
            return False
        name = order[1].removeprefix("the ")
        places = [p for p in features.offered(self, me.location) if (p.ref == me.spot if name == "here" else objects.same_thing(p.name, name))]
        if len(places) != 1:
            return False
        part = places[0]
        ok, why = features.open_now(part, self.minutes)
        if not ok and me.spot != part.ref:
            console.note(why)
            return True
        # (c105) Replacing the active roster's posts bounds the record even as companions leave.
        posts = {fid: ref for fid, ref in me.field.get("posts", {}).items() if fid in members}
        posts[who] = part.ref
        me.field["posts"] = posts
        self.store.save_player(me)
        console.note(self.POST_LINE.format(name=members[who], place=part.name))
        return True

    def party_hold(self, target: str, text: str, offered: list[dict]) -> None:
        me = self.player_of(self.acting)
        if not me.party:
            console.note("You have no party.")
            return
        meant = self.members_meant(target, text)
        if me.field.get("posts"):
            held = {f"ally_{m['id']}" for m in meant or me.party}
            rest = {fid: ref for fid, ref in me.field["posts"].items() if fid not in held}
            if rest:
                me.field["posts"] = rest
            else:
                me.field.pop("posts")
        self.hold_members(me, meant)

    def hold_members(self, me, meant) -> None:
        if meant is not None and len(meant) < len(me.party):              # (f651) one held back, the others stay
            for m in meant:
                m["held_at"] = me.location
            console.note(f"{' and '.join(m['name'].split()[0] for m in meant)} will hold back here and come running if the alarm goes up.")
            return
        self.party_service.set_mode("hold")
        me.party_hold_at = me.location                                      # (f392) held back here: they fall in again when the player leaves
        console.note("Your party will hold back and come running if the alarm goes up. On your own, you make less noise.")

    def party_with(self, target: str, text: str, offered: list[dict]) -> None:
        me = self.player_of(self.acting)
        posts = me.field.pop("posts", None)
        if not me.party and not posts:
            console.note("You have no party.")
            return
        for m in me.party:                                                  # (f651) those held back alone come too
            m.pop("held_at", None)
        self.party_service.set_mode("with")
        console.note("Your party moves up beside you. As a group, you're a lot louder.")

    def party_scoped_order(self, command, recipients, audience, words) -> bool:
        from engine import brief, presence
        me = self.player_of(self.acting)
        here = {f"hire:{m['id']}": m for m in presence.hires(self) if m.get("permanent") and not m.get("story")
                and not m.get("tutorial") and m.get("held_at") in (None, "", me.location)}
        if (command not in ("hold", "follow") or not recipients or len(set(recipients)) != len(recipients)
                or not set(recipients) <= here.keys() or not set(recipients) <= set(audience)):
            return False
        meant = [here[who] for who in recipients]
        if command == "hold":
            self.hold_members(me, meant)
        elif len(meant) == len(me.party):
            self.party_with("", "", [])
        else:
            if me.party_mode == "hold":
                # (c170) Only named followers rejoin; the remaining members keep their current position.
                for member in me.party:
                    if member not in meant:
                        member.setdefault("held_at", me.party_hold_at)
                self.party_service.set_mode("with")
            for member in meant:
                member.pop("held_at", None)
            self.show_fall_in(meant)
        for who in audience:
            if who in here and words:
                talk = here[who].setdefault("talk", [])
                talk.append(["Player", words[:250]])
                brief.page(talk)
        self.store.save_player(me)
        return True

    @staticmethod
    def show_fall_in(members):
        console.note(f"{' and '.join(m['name'].split()[0] for m in members)} {'falls' if len(members) == 1 else 'fall'} in beside you again.")

    def held_alone(self) -> list[dict]:
        """(f651) The companions held back on their own while the rest go with the player."""
        return [m for m in self.player_of(self.acting).party if m.get("held_at")]

    def party_falls_in(self, place_id: str) -> None:
        """(f392) Leaving the place the party was held: they fall in beside the player again; (f651) and so does one held alone."""
        me = self.player_of(self.acting)
        if any(not ref.startswith(f"feature:{place_id}:") for ref in me.field.get("posts", {}).values()):
            me.field.pop("posts")
        if me.party_mode == "hold" and place_id != me.party_hold_at:
            self.party_service.set_mode("with")
            if me.party:
                console.note("Your party falls in beside you again.")
        back = [m for m in self.held_alone() if m["held_at"] != place_id]
        for m in back:
            m.pop("held_at", None)
        able = [m for m in back if m.get("active", True) and not m.get("fallen") and not m.get("down")]
        if able:
            self.show_fall_in(able)

    # ---------- what happens to them ----------

    def frame_for(self, m: dict, frame: str) -> str:
        """(f406) What a companion's frame shows, with their own pronoun: the frame text says 'how they listen' of anyone, and a hire who is
        he was framed as 'they' ('a slight nod follows as they speak')."""
        p = rules.pronoun_of(m) if m.get("id") else ""
        if p in ("he", "she"):
            return f"{frame}. {m['name'].split()[0]} is {p}: write {p}, {'him' if p == 'he' else 'her'} and {'his' if p == 'he' else 'her'}, never they"
        return frame

    def mourn(self, dead: dict, by: str = "") -> None:
        """(f412) A companion has died: everyone who travelled with them keeps who it was, where, and by whose hand, so they can speak of
        them days later (a night's run had three companions die and never be named again). Kept on each survivor ('mourns')."""
        here = self.place.name if self.place else ""
        how = (f" by {by}" if by and by != "you" else "") + (f" at {here}" if here else "")
        rules.mourn(self.player.party, dead, self.minutes, self.player.location, how)     # (f503) the rule in engine/party.py

    def party_after_fight(self, fallen: list, fighters=(), won: bool = False, hard: bool = False, fight=None) -> "Aftermath":
        """Who went down, who limps on, whose trust moved. (f508) The party's record is written by services/fight.py end alone (each
        hire's fate, their wounds and mana, the fights counted, the companions who fell, the bound summon); its notes are told here, and
        the scene keeps what is its own: the habits due, the banter, what each pair saw of the other. Returns what end returned."""
        import types
        from scenes.combat_scene import service_of
        if fight is None:                                   # called without a fight (a test, an old caller): what the service reads of one
            fight = types.SimpleNamespace(fighters=list(fighters), place=self.place.name if self.place else "", bound_fell=False)
        after = service_of(self).end(fight, fallen, won, hard)
        for note in after.notes:
            console.note(note)
        seen = after.seen
        if seen:
            self.habits("fight_end")
        if seen or after.any_down:
            self._banter_due = "fight"
            if hard and won:
                for m, _ in seen:
                    self.relations_shift(m, 1)
            crew = [m for m, _ in seen if not m.get("story")]
            for i, a in enumerate(crew):
                for b in crew[i + 1:]:
                    carried = [x["name"].split()[0] for x, f in seen if x in (a, b) and f <= 0.05]
                    if carried:
                        self.pair_event(a, b, f"{carried[0]} was carried out of a fight and the other saw it happen.", "heavy")
                    elif hard and won:
                        self.pair_event(a, b, "came through a hard fight side by side.")
                    elif not won:
                        self.pair_event(a, b, "came off worse in a fight together.", "personal")
            self.store.save_player(self.player)             # what the pairs saw and the trust that moved: the scene's own writes
        return after

    def tend_after_fight(self) -> bool:
        """(f396) After a fight: a hire who can heal and came through it on their feet sees to the player's wounds and the hurt hires'."""
        from engine import pools, techniques
        if self.player.party_mode != "with":
            return False
        healer = techniques.tender(self.player.party)
        c = self.player.character
        if healer is None or (pools.current(c, "health") >= pools.maximum(c, "health") and
                              all(rules.health_now(m, self.minutes) >= 0.95 for m in self.player.party if m.get("permanent"))):
            return False
        gained, tended = techniques.tend(c, self.player.party, techniques.tend_pct(healer, "after_fight"), self.minutes, healer)
        if not gained and not tended:
            return False
        first = healer["name"].split()[0]
        console.note(f"{first} sees to the wounds after the fight" + (f": +{gained} health" if gained else "")
                     + (f", and tends {', '.join(n.split()[0] for n in tended)}" if tended else "") + ".")
        ledger.add("tended", name=healer["name"], say=f"After the fight, {healer['name']} tended the player's wounds"
                   + (f" and {', '.join(tended)}'s" if tended else "") + ".")
        self.store.save_player(self.player)
        return True

    WOUND = r"wounds?|cuts?|injur(?:y|ies)|arms?|legs?|sides?|burns?|bites?|bleeding"   # (f911) "look at my map" is not a wound
    HEAL_ASK = re.compile(rf"\b(?:(?:heal|mend|tend|patch|bandage|treat)\b[^.?!]*\b(?:me|us|{WOUND})|(?:look at|see to|fix)\b[^.?!]*\b(?:{WOUND}))\b", re.I)

    def tend_when_asked(self, m: dict, text: str) -> bool:
        """(f396) A hire who can heal, asked to see to the player's wounds outside a fight: they do, once in a while, and it takes a little
        time. Their answer in their own voice follows (hire_talk). True if the line was such an ask."""
        if not self.HEAL_ASK.search(text or ""):
            return False
        return bool(self.tend_member(m))

    def tend_asked_page(self, m: dict, text: str):
        """(f911) A heal asked of a hire: done once, and the outcome returned as the page their answer is made from and checked by; None if not a heal ask."""
        return self.tend_for_reply(m, text) if self.HEAL_ASK.search(text or "") else None

    def tend_for_reply(self, m: dict, words: str):
        from scenes.custody_return import CustodyPage
        fact = self.tend_member(m, scoped=True) or "You could not provide this treatment. No treatment took place."
        return CustodyPage(words, fact, treatment=True).for_speaker(self, f"hire:{m['id']}")

    def tend_member(self, m: dict, *, scoped=False) -> str:
        from engine import pools, techniques
        if not techniques.healing(m.get("role", "")):
            return ""
        T = techniques.P["tending"]
        player = self.player_of(self.acting)
        c = player.character
        first = m["name"].split()[0]
        if pools.current(c, "health") >= pools.maximum(c, "health") * 0.98:
            console.note(f"{first} looks you over. Nothing needs tending.")
            return "The player needed no treatment. You looked them over. No health was restored."
        if self.minutes - m.get("tended_at", -10 ** 9) < T["asked_every"]:
            console.note(f"{first} can't do more for now. What's left will take rest and time.")
            return "It was too soon for further treatment. No health was restored. What remains needs rest and time."
        self.advance(T["minutes"])
        gained, tended = techniques.tend(c, player.party, techniques.tend_pct(m, "asked"), self.minutes, m)
        m["tended_at"] = self.minutes
        console.note(f"{first} sees to your wounds: +{gained} health" + (f", and tends {', '.join(n.split()[0] for n in tended)}" if tended else "") + ".")
        receipt = dict(healer=f"hire:{m['id']}", of=self.acting) if scoped else {}
        ledger.add("tended", name=m["name"], **receipt,
                   say=f"{m['name']} has just tended the player's wounds; they feel better for it.")
        self.store.save_player(player)
        return (f"You spent {T['minutes']} minutes tending the player and restored {gained} health."
                + (f" You also tended {', '.join(tended)}." if tended else ""))

    def party_disband(self, arc_id: str | None, why: str) -> None:
        gone = self.party_service.disband(arc_id, why)
        if gone:
            console.note(f"{', '.join(m['name'] for m in gone)} {'takes' if len(gone) == 1 else 'take'} their leave ({why}).")
            self.store.save_player(self.player)
