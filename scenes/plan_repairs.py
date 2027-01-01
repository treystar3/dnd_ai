"""Plan repairs (f333): what the engine straightens in the interpreter's reading before any step runs, declared in one ordered table.

Why: the live evaluator (tools/interp_eval.py --live) showed the model making the same few slips over and over, each one a habit rather
than a misunderstanding - the catalogue's own label copied into `ware`, the seller's id put in `destination`, a parting narrated as
speech, a hand of cards read as talk, "I use Mending Light" read as an item. Each habit is one small rule the game applies itself; the
model is never asked twice. The rules grew into a second pipeline whose order decided meaning, the way the intercepts once were
(scenes/intercepts.py), so they are declared the same way: each mixin lists the repairs it owns (its REPAIRS tuple), the scene gathers
them in order, repair() runs them one after another, and every change is recorded by the rule's name - in the turn log
(engine/turnlog.py `repairs`), in --debug, and in the evaluator's count of which rules fire. data_check refuses to start a game whose
table is inconsistent.

A repair is a scene method `fn(text, plan) -> list | None`: it may change the steps in place (None) or return the steps to keep. It only
ever moves a field, changes a kind or drops a step; none adds a step the model did not read, and (f887) none reorders the steps read.
Every rule here is pinned offline by a case
in data/replay/interp_cases.yaml that carries the model's own reading, so a rule that stops working is caught without a model."""
from __future__ import annotations

import re
from dataclasses import dataclass

from engine import actions, addressing
from ui import console


@dataclass(frozen=True)
class Repair:
    name: str                  # what the turn log and the evaluator call it
    order: int                 # lower runs first
    method: str                # the scene method: fn(text, plan) -> list | None
    note: str = ""             # what it straightens, for anyone reading the table


def gather(scene_class) -> tuple[Repair, ...]:
    """Every repair the scene's classes declare, in order of `order`."""
    found: list[Repair] = []
    for cls in scene_class.__mro__:
        found.extend(cls.__dict__.get("REPAIRS", ()))
    return tuple(sorted(found, key=lambda r: r.order))


def problems(scene_class) -> list[str]:
    """What does not agree: a method the scene lacks, a name or an order declared twice."""
    out = []
    table = gather(scene_class)
    names = [r.name for r in table]
    orders = [r.order for r in table]
    for n in sorted({n for n in names if names.count(n) > 1}):
        out.append(f"plan repair '{n}' is declared twice")
    for o in sorted({o for o in orders if orders.count(o) > 1}):
        out.append(f"plan repair order {o} is used twice: {', '.join(r.name for r in table if r.order == o)}")
    for r in table:
        if not callable(getattr(scene_class, r.method, None)):
            out.append(f"plan repair '{r.name}' names a method the scene lacks: {r.method}")
    return out


def describe(scene_class) -> list[str]:
    return [f"{r.order:>4}  {r.name:<16} {r.method}  {r.note}" for r in gather(scene_class)]


def brief(plan: list) -> str:
    """A plan in a few words, for the record of what a rule changed: 'talk:i1 buy:i1/meal'."""
    out = []
    for a in plan:
        d = a if isinstance(a, dict) else a.model_dump(exclude_defaults=True)
        what = d.get("target") or d.get("destination") or ""
        thing = d.get("ware") or d.get("item") or d.get("ability") or d.get("seek") or ""
        out.append(d.get("kind", "?") + (f":{what}" if what else "") + (f"/{thing[:18]}" if thing else ""))
    return " ".join(out) or "-"


GOING = re.compile(r"\b(go|goes|going|walk|head|travel|ride|set out|set off|make for|off to|over to|leave for|to the|towards?|visit|return)\b")
# (f420) "our rooms", "my quarters": a room in the inn, never a journey
WITHIN = re.compile(r"\b(upstairs|downstairs|my room|the room|a room|our rooms?|my quarters|our quarters|rooms?|quarters|the bar|the counter|a table|the table|the corner|the hearth|the fire|"
                    r"the window|the back room|the kitchen|the cellar|the loft|the stairs|a seat|a bench|the benches)\b")
CLIMB = re.compile(r"\b(climb|clamber|scale|scramble|haul (myself|me) up|pull (myself|me) up|get up onto)\b")
HIGH = re.compile(r"\b(roof|rooftop|wall|tree|ledge|rafters|chimney|eaves|balcony|cliff|rocks?|boulder)\b")
FISHING = re.compile(r"\b(fish|fishing|angling|angle for|cast (a|my) line|rod and line)\b")
OUT_OF_DUNGEON = re.compile(r"\b(out of|(get|climb|head|go|walk|back|way|make it|find our|find my) out|surface|climb up|back up|leave|exit|daylight|"
                            r"open air|turn back)\b")          # (f652) a way out, never "point out", "check out", "look out"
ONWARD = re.compile(r"\b(delve|descend|next (chamber|room|hall|passage|level|floor)|to the next|deeper|further in|farther in|press(ing)? on|"
                    r"onward|on ahead|(go|going|head|heading|climb|take the stairs) down|down the stairs|lower level|below)\b")   # (f652) the delve's own words
WALKING = re.compile(r"\b(go|goes|going|went|walk|walking|head|heading|travel|ride|make (my|our) way|making (my|our) way|climb|climbing|get|"
                     r"turn|leave|leaving|exit|continue|press|descend|step|move|moving|run|take)\b")
GAMBLE = re.compile(r"\b(deal me in|hands? of cards|game of (dice|cards|chance)|roll (the |some )?dice|throw (the |some )?dice|"
                    r"play (some |a few |a hand of |at )?(cards|dice)|a wager|place a bet|double or nothing|for small stakes)\b")
HAGGLE = re.compile(r"\b(do better than that|come down (a bit|a little|on)|knock (something|a bit|a little) off|too (much|dear|steep|rich)|"
                    r"that's steep|cheaper|a better price|lower (the |your )?price|half that|take less|bring (the|that|your) price down|"
                    r"beat you down|meet me halfway|best price|for less)\b")
TRAIN = re.compile(r"\b(teach|taught|train|training|lessons?|drills?|tutor|tutoring|instruct)\b")
ASKING = re.compile(r"\b(me|my|i want|i'd like|i would like|can you|could you|will you|would you|i wish|i need)\b")
JOB = re.compile(r"\b((take|do|accept|start|finish|have) (the|that|this|your|my) (job|work|task)|put me to work|hire me|i'll work|"
                 r"ready to work|work for you)\b")
PRAYING = re.compile(r"\b(pray|prayer|prayers|light a candle|lights? a candle|candle for|altar|shrine|idol|offering|give thanks|gives thanks|"
                     r"vow|blessing|the gods|the god|goddess)\b")          # (f653) kneeling alone is no prayer: "I kneel and jam the plates"
TELLS = re.compile(r"\b(last night|yesterday|the other day|earlier today|used to|ago|lost|won(?!')|played|threw|rolled)\b")   # (f653) a deed told of
CLAUSE = re.compile(r"[.;!?,]|\s+(?:but|then|and then)\s+")
# (f1036) "deal me in" asks to play, whatever stands around it; a question that proposes a game asks to play; other questions only ask
INVITES = re.compile(r"\bdeal me in\b|(?:^|, )(?:(?:shall|can|could|may|should) (?:we|i) (?:play|roll|throw|have|join|place)|an?|another|one more)\b|"
                     r"\b(?:how|what) about\b|\b(?:fancy|care for|up for|with me|wants? (?:to|an?)|care to|would you like|say to|"
                     r"will you (?:play|roll|throw)|can't we|why (?:not|don't we))\b")
ASKED_ABOUT = re.compile(r"\b(?:(?:how|what)(?! (?:about|do you say)\b)|where|who(?! wants)|which|whether|why(?! (?:not|don't we)\b)|"
                         r"when|before|until|if|unless|never|(?<!why )not|cannot|don't(?! we\b)|won't(?! you\b)|can't(?! we\b)|"
                         r"(?:(?<!will )(?<!would )(?<!won't )you|they|people|folk) (?:play|roll|throw))\b"
                         r"(?!.*(?:\bdeal me in\b|\b(?:and|so) (?:i'll|i will|let's)\b))")
TAKES_UP = re.compile(r"\b(?:i'll|i will|let's|i'm in|count me in|i'd like (?:to|an?))\b")      # (f1036) "Let's play cards, shall we?"
# (f1055) how somebody feels, which is no act ("I'm scared", "she is frightened"), unless the player does something first in the same sentence
NO_ACT = r"(?:am|are|was|were|feel|felt|think|know|guess|hope|wonder|(?:get|got|look|seem) (?:so |too |very |a bit |a little )?\w+ed)\b"
STATE = re.compile(rf"(?P<before>(?:^|[.!?;])(?:(?!\b(?:i|we) (?!{NO_ACT})\w)[^.!?;])*?)"
                   r"(?:\b(?:am|is|are|was|were|be|been|feels?|felt|gets?|got|looks?|seems?)|['’](?:m|re|s)) (?:\w+ ){0,3}\w+ed\b")
PARTING = ("turn", "walk", "step", "nod", "wave", "leave", "move", "stop", "fall", "say", "go", "back")


# (f429) a thing handed over for coin, or held out to be looked at; and the words that make it a gift after all
SELLING = re.compile(r"\b(how much|what (?:will|would|could|can) (?:you|he|she|they) (?:give|pay|offer)|for (?:some |a little |a few )?coins?\b|"
                     r"in exchange for (?:some |a little |a few )?(?:coin|money|silver|gold|copper)|(?:want|need|get|ask) (?:some )?coin|"
                     r"pay me|sell (?:it|this|them|him|her)|(?:buy|take) (?:it|this|them) off me|what (?:is|'s) it worth|for a price)", re.I)
SHOWING = re.compile(r"\b(to see what (?:he|she|they) (?:thinks?|makes?)|what (?:do|does) (?:you|he|she|they) (?:think|make) of|take a look|have a look|"
                     r"look (?:it )?over|to look at|appraise|for (?:his|her|their) (?:opinion|eye))", re.I)
GIFTING = re.compile(r"\b(keep it|keep them|it'?s yours|they'?re yours|a gift|as a gift|for free|no charge|as thanks|in thanks)\b", re.I)


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (text or "").lower())).strip()


class PlanRepairs:
    REPAIRS = (
        Repair("tidy_fields", 60, "tidy_fields", "'room from i1' is the catalogue's label: the ware is the room, the seller the target; a person's id in destination is the target"),
        Repair("one_goodbye", 70, "one_goodbye", "a talk and a leave_conversation to the one they were speaking with is one parting"),
        Repair("quiet_parting", 80, "quiet_parting", "a parting narrated as speech ('I turn away') is not words said"),
        Repair("talk_to_deed", 90, "talk_to_deed", "a talk that is a hand of cards, a price beaten down, a lesson asked for or a job taken is that deed"),
        Repair("give_for_coin", 95, "give_for_coin", "a thing handed over for coin is a sale, and one held out to be looked at is shown: never a gift (f429)"),
        Repair("use_to_ability", 100, "use_to_ability", "an ability named as if it were an item in the pack is the ability"),
        Repair("move_elsewhere", 110, "move_elsewhere", "out of a delve is leave_dungeon; a roof is a climb (other); upstairs or the bar is look"),
        Repair("fishing", 120, "fishing", "fishing is one attempt where they stand, not a hunt for fish or a journey to the water"),
        Repair("buy_what_was_named", 135, "buy_what_was_named", "a piece of stock the line never named, bought beside the asking for something else, goes: the asking stands (f342)"),
        Repair("name_the_target", 140, "name_the_target", "a step aimed at someone, with nobody named in it, is for the one person the line names"),
        Repair("social_check", 155, "social_check", "'I try to persuade him: ...' said of the player's own act: the talk rolls that check (f683)"),
    )

    # ---------- the runner

    def repair(self, text: str, plan: list) -> list:
        """Every repair in its declared order; each change recorded under the rule's name (self.repairs, for the turn log)."""
        self.repairs = []
        for a in plan:
            if getattr(a, "_named", "") is None:
                a._named = a.target or ""           # (f824) what the reader named, kept apart from every target the game fills in after it
            if getattr(a, "_read_item", "") is None:
                a._read_item = a.item               # (f878) the item the reader said, before a repair rewrites it
        for r in self.REPAIR_TABLE:
            before = [a.model_dump(exclude_defaults=True) for a in plan]
            out = getattr(self, r.method)(text, plan)
            if out is not None:
                plan = out
            after = [a.model_dump(exclude_defaults=True) for a in plan]
            if after != before:
                was, now = brief(before), brief(after)
                self.repairs.append({"rule": r.name, "before": was, "after": now})
                console.debug(f"repair {r.name}: {was} -> {now}")
        self.lot_for_whom(text, plan)
        return plan

    def here_map(self) -> dict:
        return {n.id: n for n in self.present}

    # ---------- fields

    def tidy_fields(self, text: str, plan: list) -> None:
        """"room from i1" is the catalogue's own label, copied: the ware is the room, the seller is i1. A person's id in `destination`
        is the target. The place they already stand in, named as a destination on a step that is not a move, is nothing."""
        here = self.here_map()
        here_names = {norm(self.place.name), norm(self.place.name).removeprefix("the "), self.player.location}
        for a in plan:
            for f in ("ware", "item"):
                m = re.match(r"^(.*?)\s+from\s+(\S+)$", getattr(a, f).strip(), re.I)
                if m and (m.group(2) in here or self.hire_by_id(m.group(2))):
                    setattr(a, f, m.group(1).strip())
                    if a.kind in actions.TARGETED and not a.target:
                        a.target = m.group(2)
            d = a.destination.strip()
            if a.kind != "move" and d:
                if d in here or self.hire_by_id(d):
                    if a.kind in actions.TARGETED and not a.target:
                        a.target = d
                    a.destination = ""
                elif norm(d) in here_names:
                    a.destination = ""

    # ---------- conversation

    def social_check(self, text: str, plan: list) -> None:
        """(f683) "I try to persuade Fipen: ..." read as a plain talk rolled nothing, and the clue stayed shut for good: a social act
        named in the player's own words, outside what they say aloud, is that check on the first talk the reading left without one."""
        from engine import checks
        own = re.sub(r"\"[^\"]*\"|“[^”]*”", " ", (text or "").lower())
        own = STATE.sub(r"\g<before> ", own)
        said = next((c for c, stems in (checks.RULES.get("said_of_acts") or {}).items()
                     if any(re.search(rf"\b{re.escape(s)}", own) for s in stems)), None)
        if said is None:
            return None
        for a in plan:
            if a.kind == "talk" and not set(a.checks) & set(checks.SOCIAL):
                a.checks = list(a.checks) + [said]
                return None
        return None

    def one_goodbye(self, text: str, plan: list) -> list | None:
        """"Thanks, that's all. Goodbye." read as a talk and then a leave_conversation is one parting, said to the one they were talking
        with: the words go on the leaving step, which says them in parting (on_leave_conversation)."""
        from engine import partings
        partner = self.partner.id if self.partner else ""
        names = (self.partner.name, self.partner.label(self.acting)) if self.partner else ()
        for k in range(len(plan) - 1):
            a, b = plan[k], plan[k + 1]
            if a.kind == "talk" and b.kind == "leave_conversation" and partner and a.target in ("", partner) and b.target in ("", partner):
                said, parting = a.speech.strip(), b.speech.strip()
                if said and parting and said != parting and not partings.is_goodbye(f"{said} goodbye", names):
                    continue                    # (f941) the talk says more than thanks before a goodbye, and the leaving has its own words: both stand
                b.speech = b.speech.strip() or a.speech
                b.target = partner
                return plan[:k] + plan[k + 1:]
        return None

    def quiet_parting(self, text: str, plan: list) -> None:
        """"I turn away from Osric and say nothing more" put in a leave_conversation's speech is narration, not words said in parting; (f1055)
        "Leave me alone" is said."""
        for a in plan:
            if a.kind == "leave_conversation" and a.speech.strip():
                told = re.match(r"\W*(?:i|we)\s+(?:try to )?([a-z]+)", a.speech.lower())
                if told and told[1] in PARTING:
                    a.speech = ""

    # ---------- a talk that is a deed

    def talk_to_deed(self, text: str, plan: list) -> None:
        """A talk whose words are a pastime or a request the game has a kind for: a hand of cards is gamble, beating a price down is
        haggle (when a ware of the seller's is named), asking the instructor to teach is train, taking the job offered is work."""
        here = self.here_map()
        line = text.lower()
        question = line.strip().endswith("?")
        alone = len(plan) == 1
        for a in plan:
            if a.kind != "talk" or (a.target and a.target not in here):
                continue
            part = self.line_part(text, f"{a.speech} {a.summary}") if alone or not (a.speech or a.summary) else ""
            low = " . ".join([a.speech.lower(), a.summary.lower(), part]).strip(" .")
            asks = lambda pat: any(pat.search(c) and not TELLS.search(c) for c in CLAUSE.split(low))   # (f653) asked, not told of, clause by clause
            who = here.get(a.target)
            own = f"{a.speech} . {text if part else ''}".lower().replace(addressing.APOS, "'")
            asking = "?" in own and not TAKES_UP.search(own)            # (f1036) then the summary tells of a question
            taken_up = lambda pat: asks(pat) and self.undertaken(pat, own if asking or pat.search(own) else a.summary)
            if taken_up(GAMBLE):
                a.kind = "gamble"
            elif asks(HAGGLE) and not question:
                sellers = [n for n in here.values() if self.wares_of(n)]
                seller = who if who in sellers else (next((n for n in sellers if self.ware_named(low, n)), sellers[0] if sellers else None)
                                                    if who is None else None)      # (f545's review) the one who sells what is named
                ware = self.ware_named(low, seller) if seller is not None else ""
                if ware:
                    a.kind, a.ware, a.target = "haggle", ware, seller.id
            elif asks(TRAIN) and ASKING.search(low) and (not question or self.asks_what(low)):
                teacher = who if who is not None and who.role == "guild_instructor" else (self.instructor_here() if who is None else None)
                if teacher is not None:
                    a.kind, a.target, a.item = "train", teacher.id, a.item or a.speech
            elif (asks(JOB) and who is not None and not question and not re.search(r"\b(don'?t|do not|won'?t|not|never)\b", low)
                  and (self.work_taken(who, text) or taken_up(JOB))):              # (f1036) the work step's own check first
                a.kind = "work"
        for a in plan:                                                # an 'other' that is a small rite is a prayer, anywhere
            own = f"{a.summary} . {self.line_part(text, a.summary) if alone or not a.summary else ''}".lower()   # (f653) the deed's own words
            if a.kind == "other" and PRAYING.search(own) and not question:
                a.kind = "pray"

    @staticmethod
    def undertaken(pat, words: str) -> bool:
        """(f1036) Whether the words take the deed up now, since it costs time or coin: a question about it, or a deed that waits on
        something ("before I take the job", "if they come back, ..."), stays talk. Asking to be dealt in is asking to play."""
        for sentence in addressing.clauses(words.lower()):
            if re.match(r"(?:if|unless)\b(?!.*\bdeal me in\b)", sentence):
                continue
            asks = "?" in sentence and not INVITES.search(sentence)
            for clause in CLAUSE.split(sentence):
                if TELLS.search(clause) or (asks and not TAKES_UP.search(clause)):
                    continue
                if any(not ASKED_ABOUT.search(clause[:deed.end()]) for deed in pat.finditer(clause)):
                    return True
        return False

    @staticmethod
    def line_part(text: str, words: str) -> str:
        """(f653) The part of the typed line that says a deed: the clauses sharing a word (four letters or more) with the deed's own
        words, else the whole line. "I whisper a prayer and pry open the chest", read as prying it open, is the prying."""
        mine = {w for w in re.findall(r"[a-z]+", (words or "").lower()) if len(w) >= 4}
        parts = [p for p in re.split(r"[.;!?,]|\s+(?:and then|then|and|but|while)\s+", (text or "").lower()) if p.strip()]
        said = [p for p in parts if mine & set(re.findall(r"[a-z]+", p))]
        return " . ".join(said or parts)

    def give_for_coin(self, text: str, plan: list) -> None:
        """(f429) The f425 night gave four things away that the player meant to sell or show: "I hand over my ash longbow and ask the
        clerk how much he'll give me for it", "offer him my wool hood in exchange for some coin", "offer him my boar hide cap to see what
        he thinks of it". A give of a thing (never coin) whose line asks for coin is a sale; one held out to be looked at is a show.
        Words that make it a gift ("keep it", "it's yours") leave it a gift."""
        low = text.lower()
        if GIFTING.search(low):
            return
        for a in plan:
            if a.kind != "give" or not a.item or self.coin_word(a.item):
                continue
            if SELLING.search(low):
                a.kind = "sell"
            elif SHOWING.search(low):
                a.kind = "show"

    def ware_named(self, low: str, seller) -> str:
        """The id of the seller's ware the line names ("the room"), '' when none or several."""
        hits = []
        from engine import inventory as inv
        for w in self.wares_of(seller):                      # (f545's review) by its own words, never the sack it is sold in
            names = {w.id.replace("_", " ")} | {t for t in inv.ware_words(w) if len(t) > 3}
            if any(re.search(rf"\b{re.escape(n)}s?\b", low) for n in names):
                hits.append(w.id)
        return hits[0] if len(hits) == 1 else ""

    # ---------- things and abilities

    def use_to_ability(self, text: str, plan: list) -> None:
        """"I use Mending Light on myself": an ability named as if it were an item in the pack is the ability. (f697) "Twin Flare at the
        wisps", read as words to a companion: a talk whose words are the line's own, unquoted, and open with a prepared ability is it."""
        from engine import inventory as inv, loadout, world_improv
        character = self.player_of(self.acting).character
        prepared = loadout.prepared(character)
        verbs = "|".join(map(re.escape, world_improv.W["ability_opening"]))
        aims = "|".join(map(re.escape, world_improv.W["ability_aiming"]))

        def opens_with(words: str, ab) -> bool:                     # the words themselves open with it: no quote, name or colon before
            name = re.escape(ab.name)
            aimed = "" if " " in ab.name.strip() else rf"(?=\s+(?:{aims})\b)"
            return bool(re.match(rf"\s*(?:I\s+(?:{verbs})\s+)?{name}\b{aimed}", words or "", re.I))

        line_hit = next((ab for ab in prepared if opens_with(text, ab)), None)
        if self.wildlife and any(getattr(s, "approach", "") == "draw_closer" for s in plan):
            from engine import field
            eligible = [ab for ab in prepared if field.can_lure(ab, self.wildlife[0])]
            for s in list(plan):
                ability = next((ab for ab in eligible if s.kind == "ability" and ab.id == s.ability), None)
                if ability and not getattr(s, "approach", "") and not self.named_ability([ability], text):
                    plan.remove(s)  # (c108) An unasked power beside the lure would charge twice for one call.
        for a in plan:
            if getattr(a, "approach", "") == "draw_closer":
                named = line_hit or next((ab for ab in loadout.book(character) if opens_with(text, ab)), None)
                if not named and a.ability:
                    named = self.named_ability((ab for ab in loadout.book(character) if a.ability == ab.id), text)
                a.kind, a.ability = ("ability", named.id) if named else ("other", "")  # (c108) Only a named cast may spend the hunter's power.
                continue
            if a.kind == "talk":
                if line_hit is not None and opens_with((a.speech or "").strip(), line_hit):
                    a.kind, a.ability, a.speech = "ability", line_hit.id, ""
                continue
            if a.kind != "use" or not a.item.strip():
                continue
            named = a.item.strip().lower()
            hit = next((ab for ab in prepared if named in (ab.name.lower(), ab.id.lower())), None)
            if hit is not None and inv.find(self.pack, a.item) is None:
                a.kind, a.ability, a.item = "ability", hit.id, ""

    # ---------- going nowhere

    def move_elsewhere(self, text: str, plan: list) -> None:
        """A move that is not a journey: in a delve, out means leave_dungeon and on to the next chamber is the delve; a roof or a wall is
        a climb (other); upstairs, the bar, a table, their room is within the place (look). (f652) Each read from the move's own words,
        its destination and its summary, never a word elsewhere in the line ("I point out the wires, and we go on" is no way out)."""
        for a in plan:
            if a.kind != "move":
                continue
            dest = a.destination.strip()
            own = self.walk_words(text, a)
            if self.dungeon_here():                                     # (f392) in one, or (f652) standing at its mouth
                if ONWARD.search(own):
                    a.kind, a.destination = "delve", ""
                    continue
                if self.player_of(self.acting).delve and OUT_OF_DUNGEON.search(own):
                    a.kind, a.destination = "leave_dungeon", ""
                    continue
            if dest in self.world.places or any(dest.lower() == pl.name.lower() or dest.lower() == pl.name.lower().removeprefix("the ")
                                                 for pl in self.world.places.values()):
                continue
            if self.way_chosen(dest, text):
                continue                                                # (f992) "I get up from the table and set off down the 'King's Road'"
            if HIGH.search(dest.lower()) and (CLIMB.search(own) or not GOING.search(own)):
                a.kind, a.destination, a.summary = "other", "", a.summary or text
            elif WITHIN.search(own) and not self.local_person(dest):
                a.kind, a.destination = "look", ""

    @staticmethod
    def walk_words(text: str, a) -> str:
        """(f652) A walk's own words: its destination, its summary, and the part of the typed line that says the walk (a clause with a
        verb of going or the destination's own words); the whole line only when no part of it does. "I point out the wires" is not."""
        dest = (a.destination or "").lower()
        named = {w for w in re.findall(r"[a-z]+", dest) if len(w) >= 4}
        parts = [p for p in re.split(r"[.;!?,]|\s+(?:and then|then|and|but|while)\s+", (text or "").lower()) if p.strip()]
        said = ([p for p in parts if named & set(re.findall(r"[a-z]+", p))]                  # the part naming where, else one that goes
                or [p for p in parts if WALKING.search(p)] or parts)
        return " ".join([dest, (a.summary or "").lower(), *said])

    def fishing(self, text: str, plan: list) -> list | None:
        """"I fish in the river for my supper" is one attempt where they stand: not a hunt for fish (search) and not a journey to the
        water, unless they said they go."""
        low = text.lower()
        if not FISHING.search(low):
            return None
        kept = []
        for a in plan:
            if a.kind in ("search", "forage", "look") and FISHING.search(f"{a.seek} {a.summary} {a.item}".lower()):
                a.kind, a.seek, a.summary = "other", "", a.summary or text
            elif a.kind == "move" and not GOING.search(low):
                continue
            kept.append(a)
        return kept or plan

    # ---------- who it is for

    def buy_what_was_named(self, text: str, plan: list) -> list | None:
        """"I ask to buy arrows" read as a talk and a buy of a crude shortbow: the model, finding no arrows, reached for the nearest thing
        on the shelf. A buy of stock (gear, not a good off a role's list) whose name shares no word with the line, in a plan that also
        asks the same seller, is dropped; the asking stands, and the seller answers in their own words. A good (food, a draught, a
        room) is left alone: "something to eat" names no ware and still means the loaf."""
        from engine import inventory
        said = {w for w in re.findall(r"[a-z]+", text.lower()) if len(w) >= 3}

        def plain(name: str) -> str:                              # "Trail Rations" and trail_ration are one good
            return re.sub(r"[^a-z]+", "_", (name or "").lower()).strip("_").rstrip("s")
        goods = {plain(g.id) for g in inventory.GOODS.values()} | {plain(g.name) for g in inventory.GOODS.values()}
        for role in self.world.roles.values():                    # and so is anything on a trade's own list: a room, a draught, a meal
            goods |= {plain(w.id) for w in role.sells} | {plain(w.name) for w in role.sells}
        out = []
        for a in plan:
            if a.kind == "buy" and a.ware and plain(a.ware) not in goods \
                    and any(b.kind == "talk" and b is not a and (not a.target or not b.target or b.target == a.target) for b in plan):
                ware_words = {w for w in re.findall(r"[a-z]+", a.ware.lower()) if len(w) >= 3}
                if not any(w == v or (len(v) >= 3 and (w.endswith(v) or v.endswith(w))) for w in said for v in ware_words):
                    continue
            out.append(a)
        return out if len(out) != len(plan) else None

    def name_the_target(self, text: str, plan: list) -> None:
        """A step aimed at someone, with nobody named in it, is for the one person the line names ("I hand the guard a silver")."""
        for a in plan:
            if a.kind in actions.TARGETED and a.kind != "attack" and not a.target:
                who = self.named_here(text)
                if who:
                    a.target = who
