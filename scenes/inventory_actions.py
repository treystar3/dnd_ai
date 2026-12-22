"""Things the player does with items: use, drop, pick up, give, store, retrieve, equip, forage, craft, sell.

Mixed into WorldScene, so every method can use the scene's state (player, place, store, narrate...).
"""

import random
import re
from dataclasses import dataclass
from itertools import chain

from core.models import Item, KeyItem
from engine import regard                                   # (f480)
from engine import clock, crafting, encounters, equipment, inventory as inv, items, ledger, money, needs, pools, property as property_rules
from engine import holding, objects, operation, purse
from npc.models import Memory
from ui import console
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written

R = inv.RULES


STEP_BREAK = re.compile(r"\s*(?:[,:;.!?]+\s*(?:(?:and\s+)?then\s+|(?:and|so|but)\s+)?|"
                        r"\b(?:and\s+then|then|and)\b|\b(?:so|but)\s+(?=(?:i|we)\b))\s*", re.I)
SENTENCE_BREAK = re.compile(r"[.!?;]")
CONDITION = re.compile(r"\b(?:if|unless)\b", re.I)
TRAILING_CONDITION = re.compile(r"\b(?:unless\b|if\s+(?!(?:for|to|because)\b)[\w'’]+\s+(?!to\b)[\w'’]+)", re.I)
# (f927) Being unable or unwilling is saying no too, but only to the verb that follows it; "can't wait to" is eager.
UNABLE = r"(?:can['’]t|cannot|can not)(?!\s+wait\b)|would rather not"
RATHER_NOT = r"(?:i|we)['’]d rather not"
WITHHELD = re.compile(r"(?:nor|neither|rather than|instead of|(?:(?:i|we)\s+)?"
                      r"(?:never|do not|will not|don['’]t|won['’]t|consider(?:ing)?))\b", re.I)
BIND_DENIAL = re.compile(r"(?:(?:please|i|we|[a-z]+ly)\s+)*(?:nor|neither|rather than|instead of|never|do not|will not|"
                         r"don['’]t|won['’]t|(?:choose|decide) not to|(?:refuse|decline) to|" + UNABLE + "|" + RATHER_NOT + "|"
                         r"(?:am|are|i['’]m|we['’]re) not)\b(?:\s+(?:please|[a-z]+ly)\b)*", re.I)
FORGONE = re.compile(r"\bwithout\s+(?=[a-z]+ing\b)", re.I)
# (f928) The same condition and holding-back words, found anywhere in a line whose step's own words cannot be told.
HELD_BACK = re.compile(r"(?<!\w)(?:" + "|".join(p.pattern for p in (CONDITION, WITHHELD, BIND_DENIAL)) + ")", re.I)
UNSPECIFIED_FOOD = re.compile(r"(?:please\s+)?(?:I(?:['’](?:d|ll)| would| will)?(?: (?:like|want) to)?\s+)?"
                              r"(?:eat|have|consume)(?:\s+(?:(?:some|any|my|the)\s+)?(?:food|something|it))?"
                              r"(?:\s+from\s+(?:my|the)\s+(?:pack|bag))?(?:,?\s+please)?[.!]?", re.I)


def _denied_verb(verb, deed):
    """(c307) Check the action table's verb after a denial, including 'giving', 'dropping' and 'picking up'."""
    if direct := verb.match(deed):
        return direct.end(), direct.lastgroup == "down_verb"
    ongoing = re.match(r"([a-z]+)ing\b", deed, re.I)
    if ongoing:
        root = ongoing[1].casefold()
        bases = [root, root + "e"]
        if len(root) > 1 and root[-1] == root[-2]:
            bases.append(root[:-1])
        if root.endswith("y"):
            bases.append(root[:-1] + "ie")
        for base in bases:
            if direct := verb.match(base + deed[ongoing.end():]):
                return ongoing.end() + direct.end() - len(base), direct.lastgroup == "down_verb"
    return None


def key_item_receipt(key):
    meant = f" (meant for {key.for_whom})" if key.for_whom else ""
    return f"{'Quest' if key.kind == 'quest' else 'Key'} item received: {key.name}{meant}. {key.description}"


@dataclass(frozen=True)
class Stowed:
    """(f417) What to_pack did with a thing: the part that went into the pack, and the part left on the ground for want of room."""
    kept: Item | None
    left: Item | None
    packed_ids: tuple[str, ...] = ()

    def __iter__(self):
        return iter((self.kept, self.left))

    @property
    def stock_ids(self) -> tuple[str, ...]:
        packed = self.packed_ids or ((self.kept.uid,) if self.kept else ())
        return packed + ((self.left.uid,) if self.left else ())

    @property
    def custody(self) -> str:
        if self.left is None:
            return "pack"
        return "split" if self.kept is not None else "ground"


def quality_name(item: Item) -> str:
    """'uncommon bronze chain shirt' - without doubling 'crude crude'."""
    name = items.origin_name(item)
    return name if name.lower().startswith(item.rarity) else f"{item.rarity} {name}"


def left_lying_fact(item: Item) -> str:
    # (c272) The ground find keeps this same fact when its final name is settled.
    return (f"{inv.label(item)} is LEFT LYING here: there was no room in the player's pack. "
            "Never show it taken, pocketed or carried.")


class InventoryActions:

    LOT_UNCLEAR = "It was unclear which item the player meant"
    HOLD_OFF = "You hold off for now."  # (f930) The owner's line for a step the player's own words hold back (pick 5).

    # ---------- helpers ----------

    @property
    def pack(self) -> list[Item]:
        return self.player.character.inventory

    def lot_clause(self, intent, text: str, *, with_recipient=False, stock=None) -> str:
        return self.step_words(intent, text, with_recipient=with_recipient, stock=stock).text

    def step_words(self, intent, text: str, *, with_recipient=False, stock=None) -> holding.Said:
        """(c307) Keep B3's clause text and distinguish missing words from a withheld deed."""
        from engine import actions, hygiene
        kind = getattr(intent, "kind", "")
        action = actions.BY_KIND.get(kind)
        verbs = {kind, *action.verbs, *action.words} if action else set()
        plan = list(getattr(self, "plan_now", ()) or ())
        index = next((i for i, p in enumerate(plan) if p is intent), None)
        raw = (getattr(self, "line_text", "") if index is not None else "") or text
        part = getattr(intent, "_compound", None)
        declared = (part.deed or part.source) if part else getattr(intent, "_source_clause", "")
        shortened = (index is not None and len(plan) == 1 and getattr(self, "line_read_steps", 0) > 1
                     and not part and (not declared or declared == raw))
        if part and declared not in raw:
            raw = declared  # (c307) A resumed compound still owns its original source.
        negated = []

        def said(clause, how, span=None, held_back=False):
            if part:
                clause = declared
                if part.guard or part.terms:
                    how = "withheld"
            if shortened:
                how = "none"
            if not with_recipient and clause:
                clause = self.lot_address(intent, clause)[0]
            denied = tuple(obj for start, end, obj in negated
                           if shortened or (how == "own" and span and start < span[1] and span[0] < end))
            split_object = None
            if how == "own" and span and verb:
                start, end = span
                matched = verb.search(mask[start:end])
                if matched and matched.lastgroup == "down_verb":
                    obj_start = start + matched.end()
                    split_object = holding.split_verb_object(clean[obj_start:end], mask[obj_start:end])
            line = ""  # (f928) An untold step may use the reader's item only through a line held back nowhere.
            if how == "none" and not negated and not HELD_BACK.search(mask):
                line = " ".join(phrase if with_recipient else self.lot_address(intent, phrase)[0] for phrase in object_words())
            return holding.Said(clause, how, denied, split_object, line, held_back and not part)

        def object_words():
            # (f928) Only the deed's object words can name the item: "I fish" names no fishing rope.
            if not verb or not any(verb.search(mask, a, b) for a, b in pieces):
                # A deed the table does not list ("let it fall"): every word a subject does, and every action word, is no object.
                spoken = re.sub(r"\b(?:i|we)(?:['’][a-z]+)?\s+(?:[a-z]+ly\s+)*[a-z'’]+", " ", clean.casefold())
                return [actions.ACTION_RE.sub(" ", spoken).strip()]
            parts = []
            for i, (a, b) in enumerate(pieces):
                if not (matched := verb.search(mask, a, b)):
                    continue
                start = matched.end()
                parts.append(holding.split_verb_object(clean[start:b], mask[start:b]) if matched.lastgroup == "down_verb"
                             else clean[start:b].strip())
                for c, d in pieces[i + 1:]:
                    follow = mask[c:d].lstrip()
                    if re.match(r"(?:i|we)\b", follow, re.I) or actions.ACTION_RE.match(follow.casefold()) or verb.search(follow):
                        break
                    parts.append(clean[c:d].strip())
            return parts

        player = self.player_of(self.acting)
        if stock is None:
            stock = [*player.character.inventory, *player.stash]
        titles = {label for it in stock for label in (it.title, it.source) if label}
        title_words = {title.casefold() for title in titles}
        def unquote(match):
            words = match[0][1:-1]
            prefix = raw[:match.start()].casefold().split()
            named = bool(prefix and prefix[-1] in {"called", "named", "from"})
            return match[0] if named or words.casefold() in title_words else " " * len(match[0])
        clean = hygiene.QUOTED.sub(unquote, raw)
        mask = hygiene.QUOTED.sub(lambda m: "x" * len(m[0]), clean)
        for title in titles | {it.name for it in stock if it.name}:
            mask = re.sub(r"(?:,\s*)?(?<!\w)" + re.escape(title) + r"(?!\w)", lambda m: "x" * len(m[0]), mask, flags=re.I)
        cuts = list(STEP_BREAK.finditer(mask))
        pieces = [(a, b) for a, b in zip([0, *(m.end() for m in cuts)], [*(m.start() for m in cuts), len(mask)])
                  if mask[a:b].strip()]
        declined = set()
        forgone = set()
        unable = set()
        verb = holding.deed_verb(kind)
        negative_group = same_deed = group_unable = False
        for i, (a, b) in enumerate(pieces):
            clause = mask[a:b].lstrip()
            prior = pieces[i - 1][0] if i else None
            # (c273) Coordinated verbs can share a negative subject; an explicit new subject starts its own deed.
            coordinated = (i and mask[pieces[i - 1][1]:a].strip().lower() in {"and", ":"}
                           and not re.match(r"(?:i|we)\b", clause, re.I))
            # (f927) "Without dropping the rope and the torch" forgoes both; "and drop the torch" after it is a deed.
            deedless = not actions.ACTION_RE.match(clause.casefold()) and not (verb and verb.match(clause))
            carried = coordinated and prior in forgone and deedless
            marker = BIND_DENIAL.match(clause)
            # (f927) A denial of the step's own verb, adverbs and all, declines it; one of another verb ("can't help but") does not.
            denies = bool(marker and verb and _denied_verb(verb, clause[marker.end():].lstrip()))
            # (f927) "Can't" and "rather not" reach a coordinated object, never a coordinated deed as "don't" does.
            inability = bool(marker and re.search(UNABLE + "|" + RATHER_NOT, marker[0], re.I))
            if WITHHELD.match(clause) or denies or (coordinated and prior in declined
                                                    and (prior not in forgone | unable or deedless)):
                declined.add(a)
                if not WITHHELD.match(clause) and (inability or not marker and prior in unable):
                    unable.add(a)
            if verb is None:
                continue
            if carried:
                forgone.add(a)
                negated.append((a, b, clean[a:b].strip()))
            for gerund in FORGONE.finditer(mask, a, b):
                if (operative := _denied_verb(verb, mask[gerund.end():b])) is not None:
                    operative_end, split_down = operative
                    start = gerund.end() + operative_end
                    obj = clean[start:b]
                    negated.append((a, b, holding.split_verb_object(obj, mask[start:b]) if split_down else obj.strip()))
                    if not verb.search(mask, a, b):
                        # (f927) A clause whose only deed of this kind is forgone withholds the step.
                        forgone.add(a)
                        declined.add(a)
            if marker or not coordinated:
                negative_group, group_unable = bool(marker), inability
                same_deed = False
            if negative_group:
                deed = clause[marker.end():].lstrip() if marker else clause
                operative = None if group_unable and not marker else _denied_verb(verb, deed)
                if operative is not None:
                    same_deed = True
                    operative_end, split_down = operative
                    start = b - len(deed) + operative_end
                    obj = clean[start:b]
                    negated.append((a, b, holding.split_verb_object(obj, mask[start:b]) if split_down else obj.strip()))
                elif same_deed and not actions.ACTION_RE.match(deed.casefold()):
                    negated.append((a, b, clean[a:b].strip()))
                else:
                    same_deed = False

        def withheld(a, b):
            clause = mask[a:b].strip()
            sentence_before = SENTENCE_BREAK.split(mask[:a])[-1].lstrip()
            if (a in declined or WITHHELD.match(clause) or CONDITION.match(sentence_before) or CONDITION.match(clause)
                    or TRAILING_CONDITION.match(mask[b:].lstrip(" ,"))):
                return True
            # (c273) An if attached to the deed or its object qualifies it; a purpose such as "to see if" does not.
            for marker in TRAILING_CONDITION.finditer(mask, a, b):
                before = clean[a:marker.start()].strip().casefold().removesuffix(" only").rstrip("\"'”’")
                endings = (label.casefold() for it in stock for label in inv.lot_names(it, self.world, plurals=True))
                tails = chain(verbs, ("it", "them", "one", "another"), endings)
                if any(before == word or before.endswith(" " + word) for word in tails):
                    return True
            return False

        def held_back(spans):
            # (f930) Only a denial holds a step back (pick 5, "for those lines only"); a condition keeps today's line.
            return bool(spans) and all(any(c <= a < d and c in declined for c, d in pieces) or WITHHELD.match(mask[a:b].strip())
                                       for a, b in spans)

        compound = index is not None and len(plan) > 1
        explicit = bool(declared and (part or declared != raw))
        # (c307) A positional split can put the only mention of this action in a different step.
        verb_spans = []
        if verb and compound and not explicit and sum(step.kind == kind for step in plan) == 1:
            verb_spans = [(a, b) for a, b in pieces if verb.search(mask[a:b])]
        repeated_verb = False
        if explicit:
            spans = [m.span() for m in re.finditer(re.escape(declared), raw) if clean[m.start():m.end()].strip()]
            if index is not None and len(pieces) == len(plan):
                a, b = pieces[index]
                spans = [(max(start, a), min(end, b)) for start, end in spans if max(start, a) < min(end, b)]
        elif compound:
            spans = pieces[index:index + 1] if len(pieces) == len(plan) else []
            if len(pieces) > len(plan) and index in (0, len(plan) - 1):
                # (c273) An inner conjunction in a different step ("go and find") leaves the line's named end intact.
                a, b = pieces[0 if index == 0 else -1]
                spans = [(a, b)] if verbs.intersection(mask[a:b].casefold().split()) else []
        elif len(pieces) == 1:
            spans = [(0, len(raw))]
        else:
            spans = [(a, b) for a, b in pieces if any(v in mask[a:b].casefold().split() for v in verbs)]
            if len(spans) > 1 and kind != "give":
                spoken, spans = spans, [span for span in spans if not withheld(*span)]
                if not spans:
                    return said("", "withheld", held_back=held_back(spoken))
                repeated_verb = len(spans) > 1
            elif not spans and intent.item:
                named = re.compile(r"(?<!\w)" + re.escape(intent.item) + r"(?!\w)", re.I)
                spans = [(a, b) for a, b in pieces if named.search(clean[a:b])]
        if intent.item and (compound or repeated_verb):
            read_stock = [it for it in stock if inv.select_lot([it], intent.item, world=self.world).item]
            named = re.compile(r"(?<!\w)" + re.escape(intent.item.replace("_", " ").strip()) + r"(?!\w)", re.I)
            def names_stock(words):
                # (c273) A reader's shorter name can be spoken literally, as in "a dagger" for a copper dagger.
                object_words = re.split(r"\b(?:for|to)\b", words, maxsplit=1, flags=re.I)[0] if kind == "sell" else words
                if named.search(object_words):
                    return True
                if not read_stock:
                    return False
                found = inv.select_lot(read_stock, "", clause=words, world=self.world)
                return bool(found.item or found.choices)
            if repeated_verb:
                # (c273) In "eat the meal, then eat another", only one clause independently names the read stock.
                spans = [(a, b) for a, b in spans if names_stock(clean[a:b])]
        if len(spans) != 1:
            if verb_spans and all(withheld(*span) for span in verb_spans):
                return said("", "withheld", held_back=held_back(verb_spans))
            # (f930) Steps the line does not tell apart are still held back when every piece naming their deed is.
            return said("", "none", held_back=bool(verb) and held_back([(a, b) for a, b in pieces if verb.search(mask[a:b])]))
        a, b = spans[0]
        held = withheld(a, b)
        if kind != "give" and held:
            return said("", "withheld", held_back=held_back([(a, b)]))
        if kind != "give" and clean[a:b] != raw[a:b]:
            if not any(v in mask[a:b].casefold().split() for v in verbs):
                return said("", "withheld")
        clause = clean[a:b].strip()
        if kind == "drop":
            words = clause.casefold().removeprefix("i ").split()
            if len(words) > 2 and words[0] in holding.DOWN_VERBS and words[1] != "down" and words[-1].rstrip(".!?") == "down":
                clause = clause.rsplit(None, 1)[0]
        misplaced = bool(verb_spans and (a, b) not in verb_spans)
        if compound and intent.item:
            preceding = [clean[start:end] for start, end in pieces if end <= a]
            following = [clean[start:end] for start, end in pieces if start >= b]

            def only_in_sibling(mentions):
                if preceding and mentions(preceding[-1]):
                    if any(re.search(r"(?<!\w)" + re.escape(v) + r"\s+(?:it|them)\b", clause, re.I) for v in verbs):
                        return False
                    if index and kind == plan[index - 1].kind == "sell":
                        from engine.mentor import WORD_NUM
                        # (c273) "Two more to her" repeats the immediately preceding offer.
                        head = re.split(r"\b(?:to|for)\b", clause.casefold(), maxsplit=1)[0].strip().removesuffix(" more")
                        if head.isdecimal() or head in WORD_NUM:
                            return False
                return any(mentions(words) for words in chain(preceding, following))

            named_here = names_stock(clause)
            legacy_veto = not named_here and bool(read_stock) and only_in_sibling(names_stock)
            if legacy_veto and not misplaced:
                return said("", "withheld")
            # (c307) A sibling can name a loose thing too; a shared modifier alone cannot speak its noun.
            noun = inv.asked_part(intent.item).partition(" of ")[0].split()
            read_head = holding.words(noun[-1]) if noun else set()

            def mentions(text):
                if names_stock(text):
                    return True
                spoken = holding.words(text)
                return bool(holding.shared_words(read_head, spoken) or holding.shared_words(spoken, read_head))

            if misplaced:
                legacy = "" if legacy_veto else clause
                if mentions(clause) and not any(mentions(clean[start:end]) for start, end in verb_spans):
                    return said(legacy, "withheld")
                every = all(withheld(*span) for span in verb_spans)
                return said(legacy, "withheld" if every else "none", held_back=every and held_back(verb_spans))
            if not named_here and not mentions(clause) and only_in_sibling(mentions):
                return said(clause, "withheld")
        if misplaced:
            return said(clause, "none")
        return said(clause, "withheld" if held else "own", (a, b), held_back=held and held_back([(a, b)]))

    def lot_address(self, intent, clause):
        """(c273) A recipient's name can also be the title of a different lot."""
        if getattr(intent, "kind", "") not in {"give", "use", "sell", "talk", "show"} or not clause:
            return clause, set()
        target = getattr(intent, "target", "")
        people = {n.id: self.name_forms(n) | {n.label(self.acting), n.name, *n.name.split()[:1]}
                  for n in self.present if not n.gone}
        for hire in self.player_of(self.acting).party:
            if hire.get("name"):
                people[f"hire:{hire['id']}"] = {hire["name"], hire["name"].split()[0]}
        if self.partner and self.partner.id in people:
            people[self.partner.id].add("you")
        if target.startswith("fallen:"):
            from engine import mercy
            ref = target.removeprefix("fallen:")
            if row := mercy.here(self, self.acting).get(ref):
                people[target] = {mercy.label(self, self.acting, ref, row)}
        labels = {}
        for who, forms in people.items():
            for form in forms:
                if form:
                    labels.setdefault(form.casefold(), set()).add(who)
        if not labels:
            return clause, set()
        name = "(?:" + "|".join(re.escape(n) for n in sorted(labels, key=len, reverse=True)) + r")(?!\w)"
        prep = r"\b(?:to|on|for)\s+(?:the\s+)?(?:unconscious\s+)?"
        direct = r"\b(?:give|hand|feed|sell)\s+(?:the\s+)?(?:unconscious\s+)?"
        pattern = prep + "(" + name + ")|" + direct + "(" + name + r")(?=\s+(?:the|a|an|my|some|one|\d+)\b)"
        addressed = set()
        def omit(match):
            addressed.update(labels[(match[1] or match[2]).casefold()])
            return " "
        return re.sub(pattern, omit, clause, flags=re.I), addressed

    def lot_for_action(self, bag, intent, text, *, unambiguous=False):
        return inv.select_lot(bag, intent.item, clause=self.lot_clause(intent, text),
                              world=self.world, unambiguous=unambiguous)

    def lot_recipient(self, intent, text, to):
        """(c273) A hire or a job paid at once must match the recipient the player actually addressed."""
        words = self.lot_clause(intent, text, with_recipient=True)
        other_words, addressed = self.lot_address(intent, words)
        if addressed:
            return addressed == {to}
        if not words or "to" in other_words.casefold().split():
            return False
        named = set(self.those_named(words))
        if named:
            return named == {to}
        return bool(self.partner and self.partner.id == to) or [n.id for n in self.present if not n.gone] == [to]

    def refuse_lot_choice(self, line, fallback="", *, needed_by_rest=None, eyes=None):
        self.refuse_for(self.acting, line or fallback, needed_by_rest,
                        narrator_reason=self.LOT_UNCLEAR if line else "", eyes=eyes)

    def held_off(self, intent, text: str, *, stock=None) -> bool:
        """(f930) A step the player's own words hold back is answered before any item is looked for: nothing moves, no time passes,
        the rest of the line goes on, and the page reads the line once a turn for this character."""
        if not self.step_words(intent, text, stock=stock).held_back:
            return False
        why = self.HOLD_OFF.rstrip(".")
        told = any(row["kind"] == "refused" and row.get("of") == self.acting and row.get("why") == why for row in ledger.this_turn())
        self.refuse_for(self.acting, self.HOLD_OFF, needed_by_rest=False, shown=not told)
        return True

    def to_pack(self, item: Item, why: str = "") -> Stowed:
        """Add to the pack; anything that does not fit is left on the ground here. (f417) It says which, and the turn's record keeps both,
        so no passage pockets what lies on the ground: a night's after-fight passage slid an amulet into a pocket a line after the game
        had left it on the ground, and the player reached for it later and was told it was not there."""
        # (c270) An award names the actual pack slots that received it.
        credited = {}
        leftover = inv.add(self.pack, item, self.pack_slots(), credited=credited)
        kept = None
        if credited:
            kept = item.model_copy(update={"uid": next(iter(credited)), "quantity": sum(credited.values())})
            row = ledger.add("gained", item=kept.uid, lots=list(credited), quantities=credited,
                             say=f"{inv.label(kept)} is in the player's pack now.")
            operation.transfer(self.acting, "in", inv.label(kept), row)
        if leftover:
            state = self.store.load_place(self.player.location)
            inv.leave_on_ground(state, leftover, self.minutes)
            self.store.save_place(state)
            console.note(f"No room in your pack, so you leave {inv.label(leftover)} on the ground here.")
            ledger.add("left", item=leftover.uid, say=left_lying_fact(leftover))
            operation.transfer(self.acting, "left", inv.label(leftover))
        return Stowed(kept, leftover, tuple(credited))

    def ground_here(self) -> list[Item]:
        """(f492) What lies here, read and never written: the understanding asks it outside any operation, with the write fence armed (a
        night's search crashed twelve turns in a row on the tidy-up that used to be saved here). What has lain too long is left out of
        the answer and dropped from the row the next time the place is written (inventory.leave_on_ground, pick_up)."""
        return inv.ground_items(self.store.load_place(self.player.location), self.minutes)

    def stash_cap(self) -> int:
        return R["stash_slots"] + property_rules.stash_bonus(self.player)

    def can_store(self) -> bool:
        return bool(getattr(self.place, "storage", False)) or \
            (self.place.type == "guild" and self.guild_perks()["storage"]) or self.box_open()

    def consume(self, item: Item, *, effects: dict | None = None) -> str:
        """Apply a consumable or food to the player outside combat. Returns a short description of the effect."""
        g = inv.GOODS[item.good]
        c = self.player_of(self.acting).character
        restores = g.restores or ({"stamina": 10} if g.kind == "food" else {})
        felt = []
        changes = {}
        medic = 1 + (self.has("field_medic") or 0) / 100 if g.kind != "food" else \
            1 + (self.has("raw_appetite") or 0) / 100
        for pool, pct in restores.items():
            pct = pct * medic
            top = pools.maximum(c, pool)
            before = pools.current(c, pool)
            setattr(c, pool, min(top, before + top * pct / 100))
            changes[pool] = {"before": before, "after": getattr(c, pool)}
            if changes[pool]["after"] != before:
                felt.append(pool)
        effect = "restoring " + ", ".join(felt) if felt else ""
        if g.feeds:
            before = c.hunger
            needs.eat(c, g.feeds)
            changes["hunger"] = {"before": before, "after": c.hunger}
            if c.hunger != before:
                effect = (effect + " and " if effect else "") + "satisfying hunger"
        from engine import world_perks
        if mechanics := world_perks.meal_gift(c, item):
            c.gift = {"family": item.origin, "mechanics": mechanics}
            if effects is not None:
                effects["gift"] = dict(c.gift)
            gift = ", ".join(k.replace("_", " ") for k in c.gift["mechanics"])
            console.note(f"The {item.origin.replace('_', ' ')}'s strength is in you until you sleep: {gift} (Symbiosis).")
            effect = (effect + " and " if effect else "") + f"gaining the {item.origin.replace('_', ' ')}'s gift of {gift} until sleep"
        if effects is not None:
            effects["pools"] = changes
        return effect or "to no real effect"

    def find_key(self, name: str) -> KeyItem | None:
        asked = name.strip().lower()
        bare = re.sub(r"^(?:the|my|a|an)\s+", "", asked)
        words = [w.rstrip("s") for w in name.lower().split() if w not in ("the", "my", "a", "an", "of")]
        best, score = None, (False, 0)
        for k in self.player_of(self.acting).character.key_items:
            label = k.name.lower()
            if label == asked:
                return k
            hit = (label == bare, sum(1 for w in words if w and w in label))
            if hit > score:
                best, score = k, hit
        return best

    def refuse_key(self, name: str, what: str) -> bool:
        """If the player names a key item for something key items can't do, say so. Returns True if refused."""
        if inv.find(self.pack, name):
            return False
        key = self.find_key(name)
        if key:
            self.refuse(f"{cap_first(key.name)} is a {'quest' if key.kind == 'quest' else 'key'} item. You can't {what} it.")
            return True
        return False

    NOT_STORY = ("stew", "soup", "bread", "meal", "food", "ale", "beer", "wine", "drink", "meat", "potion", "draught",
                 "tonic", "bandage", "salve", "coin", "gold", "silver", "copper", "money", "sword", "axe", "spear", "bow",
                 "dagger", "armor", "armour", "shield", "helm", "hammer", "mace", "staff")

    def story_object(self, name: str) -> bool:
        """Key items are tokens, documents and keys - never food, drink, gear, remedies or money. (f545) Nor a good of the world by name
        ("a jar of wine" is wine), though a thing may mention one ("a rope ladder", "a sealed letter"): no item is minted to ask."""
        words = name.lower()
        return not any(re.search(rf"\b{w}", words) for w in self.NOT_STORY) and not inv.is_good(name)

    def free_key_id(self, actor_id: str, base: str) -> str:
        """(c267) A held key or an open delivery can still use the ID, even after its parcel was discarded."""
        from engine import quests
        player = self.player_of(actor_id)
        occupied = {key.id for key in player.character.key_items}
        occupied.update(quests.parcel_id(q) for q in player.quests if q.get("kind") == "deliver")
        key_id = base
        suffix = 2
        while key_id in occupied:
            key_id = f"{base}-{suffix}"
            suffix += 1
        return key_id

    def named_key_id(self, actor_id: str, name: str) -> str:
        base = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "key"
        return self.free_key_id(actor_id, base)

    def offered_key_item(self, actor_id, gift, npc):
        c = self.player_of(actor_id).character
        if any(k.name.lower() == gift.name.strip().lower() for k in c.key_items):
            return None
        return KeyItem(id=self.named_key_id(actor_id, gift.name), name=gift.name.strip(),
                       description=gift.description.strip(), kind=gift.kind, source=npc.name,
                       day=clock.day(self.minutes), for_whom=gift.for_whom.strip() if gift.kind == "quest" else "")

    def receive_key_item(self, gift, npc) -> None:
        key = self.offered_key_item(self.acting, gift, npc)
        if key is None:
            return
        player = self.player_of(self.acting)
        player.character.key_items.append(key)
        npc.memories.append(Memory(importance=2, day=key.day, turn=self.store.meta.turn, text=f"I gave the stranger {key.name}."))
        self.store.save_npc(npc)
        self.store.save_player(player)
        console.note(key_item_receipt(key))

    @staticmethod
    def how_many(intent) -> int:
        """(f545's review) How many of a thing the player asks to hand over: the understanding's own count when it gives one, else a figure
        in the item's own words ("3 candles", "three candles"); 1 otherwise - never a figure the line says of something else ("the 2nd
        guard", "I paid twenty copper", "at ten bells")."""
        from engine import mentor
        n = int(getattr(intent, "count", 1) or 1)
        if n > 1:
            return min(int(R["most_at_once"]), n)
        for w in re.findall(r"\d+|[a-z]+", re.sub(r"\s+x\d+\s*$", "", (intent.item or "").lower())):   # "draught x3" is what is carried
            k = int(w) if w.isdigit() else mentor.WORD_NUM.get(w)
            if k:
                return max(1, min(int(R["most_at_once"]), k))
        return 1

    @staticmethod
    def counted(item, n: int) -> str:
        """A thing handed over, as a person would say it: "a candle"'s name alone for one, "three candles" for more."""
        from engine import items as _items, mentor
        from engine import quests
        name = _items.display_name(item)
        if n <= 1:
            return name
        good = inv.GOODS.get(item.good or "")
        if (good is not None and good.mass) or item.base == "raw_material":
            return f"some {name}"                                       # (f545's review) "some salt", "some raw iron"
        word = next((w for w, k in mentor.WORD_NUM.items() if k == n), str(n))
        head, of, rest = name.partition(" of ")                         # "three tomes of the second circle"
        return f"{word} {head if head.endswith('s') else quests.plural(head)}{of}{rest}"

    def delivery_for(self, key, actor_id: str):
        """(f545's review) The delivery a key item is carried for, when it is one of the character's jobs (f845: the character's, by id)."""
        from engine import quests
        if key.kind != "quest":
            return None
        return next((q for q in self.player_of(actor_id).quests if key.id == quests.parcel_id(q)), None)

    def meant_for(self, npc, key, actor_id: str) -> bool:
        """Is this the one a carried item is meant for: by who they are when the job names one person (to_id), else as is_recipient
        reads its words. (f545's review) The giving and the job's progress decide it alike. (f845) Words that give only a trade name
        the one person of that trade here, when exactly one is here; else no one, and the item is shown."""
        from engine import quests
        q = self.delivery_for(key, actor_id)
        if q is not None and q.get("to_id"):
            return npc.id == q["to_id"]
        if key.kind != "quest" or not self.is_recipient(npc, key.for_whom):
            return False
        return quests.names_person(npc, key.for_whom, by_trade=False) or \
            sum(1 for n in self.present if self.is_recipient(n, key.for_whom)) == 1

    def delivers(self, actor_id: str, npc, key) -> bool:
        """(f845) A key item given to this person is delivered: they are the one its own data names (meant_for: the character's delivery
        job, else the item's for_whom), with any word of giving, job or no job."""
        return self.meant_for(npc, key, actor_id)

    def is_recipient(self, npc, for_whom: str) -> bool:
        """Does this person match who a quest item was meant for - by name, first name or role?"""
        from engine import quests
        return quests.names_person(npc, for_whom)                        # (f545's reviews) whole names and trades, one reading

    def in_reach(self, stores: tuple[str, ...], name: str) -> bool:
        """(f1006) Whether anything in these stores of the acting character's reach goes by this name, by the one resolver."""
        return holding.resolve(holding.reach(self, self.acting, stores), name).ref is not None

    def carries(self, name: str) -> bool:
        """(f1011) Whether every word of this name is of one thing in the acting character's hand, pack or worn: one shared word
        would make "dry wood" a carried wooden shield."""
        asked = holding.words(name.replace("_", " "))
        return any(asked <= holding.words(f"{r.name} {r.extra}") for r in holding.reach(self, self.acting, ("hand", "pack", "worn")))

    def on_discard(self, intent, text: str) -> None:
        if self.held_off(intent, text):
            return
        key = self.find_key(intent.item or text)
        if not key:
            self.on_drop(intent, text, missing="You don't have that.")
            return
        kind = "quest" if key.kind == "quest" else "key"
        self.ask_next("discard", f"{cap_first(key.name)} is a {kind} item. Discard it for good? (y/n)", item=key.name, text=text)   # (f460) the next line answers

    def on_answer_discard(self, asked: dict, text: str):
        """(f460) The answer to 'discard it for good?': yes gets rid of it, no keeps it (the player's choice, not a refusal, f416), and
        a line about something else lets the question go."""
        from engine import questions
        yes = questions.yes_no(text)
        if yes is None:
            return None
        if not yes:
            console.note("Kept.")
            return True
        c = self.player.character
        key = next((k for k in c.key_items if k.name == asked["data"]["item"]), None)
        if key is None:
            console.note("You don't have it anymore.")
            return True
        c.key_items.remove(key)
        unfinished = f", which never reached {key.for_whom}" if key.for_whom else ""
        c.item_history.append(f"Got rid of {key.name}{unfinished} (day {clock.day(self.minutes)}).")
        self.store.save_player(self.player)
        console.ledger(f"Discarded: {key.name}.")
        self.narrate(f"The player gets rid of {key.name} for good.", asked["data"].get("text") or text)
        return True

    def on_show(self, intent, text: str) -> None:
        npc = next((n for n in self.present if n.id == intent.target), None) or self.partner
        words = intent.item or text
        key = self.find_key(words)
        item = None if key else inv.find(self.pack, words)
        # (f1020) a thing carried in hand is theirs to show: when no key or item is meant, or its whole name is said and the other's is not as fully
        held = holding.resolve([r for r in holding.reach(self, self.acting, ("hand",)) if holding.is_loose(r)], words).ref
        said, other = holding.words(words), holding.words(key.name if key else item.name if item else "")
        own = holding.words(held.name) if held is not None else set()
        if held is not None and (not other or own <= said and not (other <= said and len(other) >= len(own))):
            thing = f"{held.name} ({held.thing.data['what']})" if held.thing.data.get("what") else held.name
        else:
            thing = (f"{key.name} ({key.description})" if key else f"{items.display_name(item)} ({items.summary(item)})" if item else "")
        if not thing:
            self.refuse("You don't have that to show.")
            return
        if not npc or npc not in self.present:
            self.narrate(f"The player takes out {thing} and looks it over.", text)
            return
        intent.target = npc.id
        intent.speech = (intent.speech.strip() + " " if intent.speech.strip() else "") + f"[They show you {thing}.]"
        self.on_talk(intent, text)

    # ---------- actions ----------

    def on_use(self, intent, text: str, *, lot_uid: str | None = None, item_words=False) -> None:
        player = self.player_of(self.acting)
        pack = player.character.inventory
        source_words = text
        returned = getattr(intent, "_compound_returned_lots", None)
        if operation.current() is not None:
            self.store.require_current_pack(player)
        if lot_uid is not None:
            item = inv.by_uid(pack, lot_uid)
        elif returned is not None:
            item = next((it for uid in returned if (it := inv.by_uid(pack, uid)) is not None), None)
        else:
            if not item_words and self.held_off(intent, text):
                return
            text = text if item_words else self.lot_clause(intent, text, with_recipient=True)
            clause = text if item_words else self.lot_address(intent, text)[0]
            name, candidates = intent.item, pack
            bare_food = UNSPECIFIED_FOOD.fullmatch(clause)
            good = inv.GOODS.get(inv.is_good(name or ""))
            if bare_food or (name or "").strip().casefold() == "food" or (good and good.kind == "food"):
                candidates = [i for i in pack if i.good in inv.GOODS and inv.GOODS[i.good].kind == "food"]
                name = ""
            choice = (inv.choose_lot(candidates, unambiguous=True) if bare_food else
                      inv.select_lot(candidates, name, clause=clause, world=self.world))
            if choice.refusal:
                self.refuse_lot_choice(choice.refusal)
                return
            item = choice.item
        if getattr(intent, "target", "").startswith("fallen:"):
            self.tend_fallen(intent, item, text)
            return
        if item is not None and item.good and inv.GOODS[item.good].kind == "book":
            self.read_spell_book(item, text)
            return
        if item is not None and item.good and inv.GOODS[item.good].kind == "codex":
            self.read_codex(item, text)                            # (f397) a codex teaches its named spell
            return
        if not item or not item.good or inv.GOODS[item.good].kind in ("herb", "trade"):        # (f545) a trade good is carried, never used
            def unused(say):
                console.action_result(facts={"item": item.uid if item else None, "consumer": None, "consumed": False})
                self.refuse(say)
            if not item:
                self.no_record(intent, source_words, "You have nothing like that you can use.", tell=unused)   # (f1006) not in the pack
                return
            self.no_record(intent, source_words, f"{items.display_name(item)} can't be used like that.", tell=unused)   # (f1006) held, and no rule of its use
            return
        food = inv.GOODS[item.good].kind == "food"
        whom = None if lot_uid is not None and not text else self.used_on(intent, text)
        if not food and source_words != text and len(self.plan_now or ()) <= 1:
            from engine import hygiene
            # (f645) Outside the named deed the player can still contradict an intended recipient.
            context = self.used_on(intent, hygiene.QUOTED.sub(" ", source_words))
            if context and context[0] == "ask":
                whom = context
        if (food and whom is None and lot_uid is None and
                (getattr(intent, "target", "") not in ("", self.acting, "self") or
                 re.search(r"\b(?:feed|give)\b|\b(?:apply|use)\b.+\bon\s+(?!me\b|myself\b)", text, re.I))):
            self.refuse(f"Is the {inv.GOODS[item.good].name} for you or for someone else? Say you'll take it yourself, or give it to whoever it's for.")
            return
        if whom is not None:                                       # (f645) it is theirs or it is refused: never the player's in their place
            if food or lot_uid is not None or returned is not None:
                intent = intent.model_copy(update={"count": 1})
            self.use_on(whom, item, intent, text)
            return
        position = pack.index(item)
        used = inv.take_item(pack, item, 1, exact=True)
        if used is None:
            self.refuse("You have nothing like that you can use.")
            return
        facts = {"item": used.uid, "good": used.good, "consumer": self.acting}
        effect = self.consume(used, effects=facts)
        if used.uid != item.uid or lot_uid is not None or inv.GOODS[item.good].kind == "food":
            facts["source_item"] = item.uid
        frugal = self.frugal_save()
        if frugal:
            if item in pack:
                item.quantity += 1
            else:
                pack.insert(position, item)
            effect += ". With Frugal Hands there is still one left"
        self.store.save_player(player)
        console.action_result(facts={**facts, "consumed": not frugal})
        self.narrate(f"The player uses {items.display_name(used)} ({inv.GOODS[used.good].description}), {effect}.", text)

    def used_on(self, intent, text: str) -> tuple | None:
        """(f645) Whom a thing from the pack is used on when not its user: ("hire", row), ("person", npc), ("away", name), or
        ("ask", ...) when the line and the reading do not agree on someone; None for the user's own (docs/design/21, A3)."""
        from engine import actions
        names, target, rest = self.those_named(text), getattr(intent, "target", ""), self.rest_of_plan()
        own = actions.takes_oneself(text)
        if target in names:
            if own:
                return ("ask", names)                               # the line says both: theirs, and that the user takes it
            hire = self.hire_by_id(target)
            return ("hire", hire) if hire is not None else ("person", next(n for n in self.present if n.id == target))
        if own and not any(p.kind == "use" for p in rest):
            return None
        if names or self.hire_by_id(target) is not None or any(n.id == target for n in self.present):
            return ("ask", names or [target])                       # one says someone here, the other does not: it is not guessed
        away = None if any(p.kind == "move" for p in rest) else self.named_away(text, {p.target for p in rest if p.target})
        if away:
            return ("away", away[1]) if target == away[0] else ("ask", [away[0]])
        return None

    def named_away(self, text: str, but: set = frozenset()) -> tuple | None:
        """(f645) Someone of this town the acting character knows by name, named in the line and not in `but`: (id, first name)."""
        from engine import mapview, retrieval
        top = mapview.top_of(self.world, self.player_of(self.acting).location)
        if not top:
            return None
        low = text.lower()
        for r in retrieval.people_in_town(self.store, self.world, top):
            first = r.name.split()[0] if r.name else ""
            if first and r.id not in but and re.search(rf"\b{re.escape(first.lower())}\b", low) \
                    and regard.of(self.store.load_npc(r.id), self.acting).name_known:
                return r.id, first
        return None

    def use_on(self, whom: tuple, item: Item, intent, text: str) -> None:
        """(f645) A thing used on someone else: theirs by the one path with giving, or refused in a line and kept."""
        g, (kind, who) = inv.GOODS[item.good], whom
        if kind == "away":
            self.refuse(f"{who} is not here.")
        elif kind == "ask":
            self.refuse(f"Is the {g.name} for you or for someone else? Say you'll take it yourself, or give it to whoever it's for.")
        elif kind == "hire":
            first = who["name"].split()[0]
            if self.player_of(self.acting).party_mode != "with":
                self.refuse(f"{first} is not with you.")
            elif not g.restores.get("health"):
                self.refuse(f"{cap_first(g.name)} would do nothing for {first}.")
            elif who.get("hp_frac", 1.0) >= 1.0:
                self.refuse(f"{first} is not hurt.")
            else:
                intent.item = g.name
                self.give_to_hire(who, intent, text, held=item)
        else:
            intent.item = g.name
            self.on_give(intent, text, confirmed_use=True, selected=item)

    def frugal_save(self) -> bool:
        """Frugal Hands: a consumable that is not used up, some of the time (the mechanic's value is the percent)."""
        return self.owns("frugal_hands") and self.rng.random() * 100 < self.mech("frugal_hands")

    def take_object(self, words: str, text: str, *, bound_ref: str = "") -> bool:
        """(f592) A thing lying here (engine/objects.py) picked up: one that names a good becomes that good in the pack; any other is
        carried as itself, unless it is too heavy to carry off or the character's hands are full. False when no thing here is meant."""
        from engine import objects
        here = objects.here(self.store, self.player_of(self.acting).location, self.minutes)
        obj = next((e for e in here if e.ref == bound_ref), None) if bound_ref else objects.find(here, words)
        if obj is None:
            return False
        if "physical_item" in obj.data:
            from engine import physical_placement
            self.refuse_for(self.acting, physical_placement.refusal()["text"], private=True)
            return True
        good = inv.is_good(obj.name)
        if good and good in inv.GOODS:
            objects.change(self.store, obj, "gone", self.minutes, "taken into the pack")
            self.to_pack(inv.make_good(good))
            self.store.save_player(self.player)
            self.narrate(f"The player picks up {obj.name}.", text)
            return True
        why = objects.take(self.store, obj, self.acting, self.minutes)
        if why:
            self.not_lifted(obj.name, why, text)
        else:
            row = ledger.add("carried", {"what": obj.name}, ref=obj.ref, say=f"The player carries {obj.name} now, in hand.")
            operation.transfer(self.acting, "in", obj.name, row)
            self.narrate(f"The player picks up {obj.name} and carries it.", text)
        return True

    def not_lifted(self, name: str, why: str, text: str, eyes: dict | None = None) -> None:
        """A loose thing that did not come to the hand (objects.take): "heavy" or "full"."""
        from engine import objects
        self.failed(self.acting, why=why, eyes=eyes)       # (f839) not got: its mark on the turn's record
        if why == "heavy":
            self.narrate(f"The player tries to lift {name}, but it is far too heavy to carry off; it stays where it lies.", text)
        else:
            held = ", ".join(o.name for o in objects.carried(self.store, self.acting))
            self.narrate(f"The player's hands are already full ({held}); {name} stays where it lies.", text)

    def take_kept(self, intent, text: str, ground) -> bool:
        """(f1003) A thing or coin that a fact standing here holds, picked up by the names what lies here goes by: taken out of its keeping
        (engine/lasting.py), or why not told. False when nothing of the kind is meant, or what lies here is meant more."""
        from engine import lasting
        who = self.acting
        held = holding.reach(self, who, ("kept",))
        if not held and lasting.coin_here(self, who) is None:
            return False
        said = self.step_words(intent, text, stock=[*ground, *(r.thing for r in held if not holding.is_loose(r))])
        bound = holding.bind(self, who, "pick_up", intent.item, said, ("ground", "lying", "kept"))
        ref, eyes = bound.ref, lasting.eyes(self.store, bound.between if bound.ref is None else (bound.ref,))
        if bound.refusal:
            self.refuse_lot_choice(bound.refusal, eyes=eyes)
            return True
        if ref is None and said.how != "withheld" and self.coin_word(intent.item or text):
            fact = lasting.coin_here(self, who, said.text or text)
            if fact is None:
                return False
            coin = lasting.take_coin(self, who, fact, self.coin_amount(said.text or text))
            self.narrate(f"The player picks up {money.words(coin)}.", text)
            return True
        if ref is None or ref.store != "kept":
            return False
        got = lasting.take(self, who, lasting.standing(self.store, ref.place), ref)
        if got.delivered:
            self.narrate(f"The player picks up {got.rows[0]['facts']['what']}."
                         + (" There is no room in their pack for the rest, which stays where it is." if got.status == "part" else ""), text)
        elif holding.is_loose(ref):
            self.not_lifted(ref.name, got.why, text, eyes)
        else:
            self.refuse_for(who, lasting.L["refused"]["no_room"].format(what=inv.label(ref.thing)), eyes=eyes)
        return True

    def carried_named(self, words: str):
        """(f592) The thing carried in hand these words name in full ("the rope ladder", not "the rope"), or None."""
        from engine import objects
        obj = objects.find(objects.carried(self.store, self.acting), words)
        return obj if obj is not None and objects._words(words) <= objects._words(obj.name) else None

    def drop_object(self, words: str, text: str, *, bound_ref: str = "") -> bool:
        """(f592) A thing the character carries set down where they stand. False when they carry no such thing."""
        from engine import objects
        carried = objects.carried(self.store, self.acting)
        obj = (next((e for e in carried if e.ref == bound_ref), None) if bound_ref else
               self.carried_named(words) or objects.find(carried, words))
        if obj is None:
            return False
        objects.drop(self.store, obj, self.player.location, self.minutes)
        operation.transfer(self.acting, "out", obj.name)
        ledger.add("left", {"what": obj.name}, ref=obj.ref, say=f"{obj.name} lies here now, set down by the player.")
        self.narrate(f"The player sets down {obj.name} and leaves it here.", text)
        return True

    def named_loose_lot(self, loose, stock, name, clause, choice):
        """(c273) An explicitly named loose object can share a word with several inventory lots."""
        if choice.qualified or choice.unavailable:
            return None
        for obj in loose:
            if (objects.same_thing(obj.name, name) and objects._head(obj.name) in objects._words(clause)
                    and not any(objects.same_thing(obj.name, it.name) for it in stock)):
                return obj
        return None

    def on_drop(self, intent, text: str, *, missing="You aren't carrying that.") -> None:
        if ref := getattr(intent, "_material_object", None):
            self.drop_object(intent.item, text, bound_ref=ref)
            return
        if self.held_off(intent, text):
            return
        player = self.player_of(self.acting)
        clause = self.lot_clause(intent, text)
        pack = player.character.inventory
        if not clause:
            named = intent.item                            # (f1006) the step's words not found: no record only when its item is held nowhere
            if named and not self.in_reach(("pack", "hand", "key"), named):
                self.no_record(intent, text, missing)
                return
            self.refuse(missing)
            return
        words = intent.item or clause
        choice = inv.select_lot(pack, intent.item, clause=clause, world=self.world)
        loose = self.named_loose_lot(objects.carried(self.store, self.acting), pack, words, clause, choice)
        if loose:
            self.drop_object(words, text, bound_ref=loose.ref)
            return
        if choice.refusal:
            self.refuse_lot_choice(choice.refusal)
            return
        if choice.choices:
            self.refuse(missing)
            return
        if choice.unavailable:
            self.no_record(intent, text, missing)          # (f1006) the lot named is not in the pack
            return
        if not choice.qualified and self.carried_named(words) is not None:
            self.drop_object(words, text)
            return
        item = inv.take_item(pack, choice.item, max(1, intent.count)) if choice.item else None
        if not item and (self.refuse_key(words, "drop") or self.drop_object(words, text)):
            return
        if not item:
            self.no_record(intent, text, missing)          # (f1006) worn, left standing, or never had: not in the pack
            return
        state = self.store.load_place(player.location)
        inv.leave_on_ground(state, item, self.minutes)
        operation.transfer(self.acting, "out", inv.label(item))
        self.salvage(item)
        self.store.save_place(state)
        self.store.save_player(player)
        console.ledger(f"Left here: {inv.label(item, origin=True)}. Items left behind vanish after {R['ground_days']} days.")
        self.narrate(f"The player sets down {inv.label(item)} and leaves it here.", text)

    def on_pick_up(self, intent, text: str) -> None:
        if ref := getattr(intent, "_material_object", None):
            self.take_object(intent.item, text, bound_ref=ref)
            return
        player = self.player_of(self.acting)
        state = self.store.load_place(player.location)
        ground = inv.ground_items(state, self.minutes)
        LIES = ("ground", "lying", "kept")                 # (f1025) where a pick-up looks: what a fact standing here holds is here
        if self.held_off(intent, text, stock=ground):
            return
        if self.take_kept(intent, text, ground):
            return
        clause = self.lot_clause(intent, text, stock=ground)
        if not clause:
            unsure, named = "I'm not sure what you meant. Could you say it another way?", intent.item
            if named and not self.coin_word(named) and not self.in_reach(("ground", "lying", "kept"), named):
                self.no_record(intent, text, unsure, stock=ground, here=LIES)         # (f1006) its item lies nowhere here
                return
            self.refuse(unsure)
            return
        choice = inv.select_lot(ground, intent.item, clause=clause, world=self.world,
                                holder=inv.ground_names(self.world.places.get(state.id)))
        loose = self.named_loose_lot(objects.here(self.store, state.id, self.minutes), ground, intent.item or clause, clause, choice)
        if loose:
            self.take_object(intent.item, text, bound_ref=loose.ref)
            return
        if choice.refusal:
            self.refuse_lot_choice(choice.refusal)
            return
        if choice.choices:
            self.refuse("You cannot find it in that spot.")
            return
        if choice.unavailable:
            self.no_record(intent, text, "You cannot find it in that spot.", stock=ground, here=LIES)     # (f1006) the lot named does not lie here
            return
        item = choice.item
        if not item and self.coin_word(intent.item or text):        # (f384) loot coin goes straight to the purse
            self.refuse(f"There's no coin lying here. Any worth taking is already in your purse ({money.fmt(self.player.character.coins)}).")
            return
        if not item and self.take_object(intent.item or text, text):
            return                                           # (f592) a thing lying here, made real by a ruling
        good = inv.is_good(intent.item or "")
        if not item and good:                                # (f677) one of the game's own goods, and none lies here: the engine says so
            from engine import told                          # (f680) in the good's own name, never the line's words
            self.no_record(intent, text, told.say("none_here", self.store.meta.turn, thing=inv.good_name(good)), stock=ground, here=LIES)
            return
        if not item:                                         # not an item the game keeps: an ordinary bit of the scenery is narrated, and kept nowhere
            from scenes import world_prompts as wp
            self.no_record(intent, text, wp.SCENERY_PICKUP.format(thing=(intent.item or "it").strip()),
                           tell=lambda event: self.narrate(event, text), stock=ground)      # (f1006) told as taken, and kept nowhere
            return
        inv.take_from_ground(state, item.uid, item.quantity)
        self.store.save_place(state)
        self.to_pack(item)
        self.store.save_player(player, self.acting)
        self.narrate(f"The player picks up {inv.label(item)}.", text)

    # (f420) coin as a whole word: never 'silverleaf', 'golden', 'feet', and never 'a silver signet ring' - a metal named before a thing
    # is that thing; it is coin alone, with a number, or with 'coins', 'pieces' and the like
    COIN = re.compile(r"\b(?:coins?|money|payment|fee|purse)\b|\b\d+\s*(?:gold|silver|copper)\b|\b(?:gold|silver|copper)"
                      r"(?:\s+(?:coins?|pieces?|crowns?|bits?))?(?=\s*$|\s*[.,!?;:]|\s+(?:to|for|and|or|in|into|on|onto|from|as|with|at|"
                      r"over|instead|then|now|here|there)\b)", re.I)

    def coin_word(self, words: str) -> bool:
        """(f420) Do these words name coin? The one test every coin check uses."""
        return bool(self.COIN.search(words or ""))
    NUMBER_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
                    "eight": 8, "nine": 9, "ten": 10, "twenty": 20, "fifty": 50, "hundred": 100}

    def coin_amount(self, words: str) -> int | None:
        """'2 silver' -> 200, 'fifty copper' -> 50. None if no amount is named."""
        total = 0
        for num, coin in re.findall(r"(\d+|[a-z]+)\s+(gold|silver|copper)", words.lower()):
            n = int(num) if num.isdigit() else self.NUMBER_WORDS.get(num)
            if n:
                total += n * money.to_smallest(**{coin: 1})
        return total or None

    @staticmethod
    def count_paid(count: int, amount: int) -> int:
        """(f796) How many a coin paid for a ware buys: the reading's count, unless that count is the coin's own number (the
        reading of "fifteen copper" counts the copper, 15 of it), then one. Worked from the amount, never by reading the line again."""
        n = max(1, int(count or 1))
        own = {amount // money.to_smallest(**{coin: 1}) for coin in ("gold", "silver", "copper")
               if amount and amount % money.to_smallest(**{coin: 1}) == 0}
        return 1 if n > 1 and n in own else n

    def pay_with_coins(self, intent, text: str, npc, answer: str = "", amount: int | None = None, gives: bool = False) -> bool:
        """Handing over money: pays for what's being discussed, or is a gift of that amount. (f845) With nothing to book it against it is a
        gift only when the line's own words call it one; else the game asks what it is for. `answer` is the line typed at that question,
        read for the ware, the fee or the bribe in place of the line; `gives`, the answer gives it (on_answer_coin_for): then it is given
        as the step would have before; else nothing moves and False."""
        c = self.player.character
        amount = amount or self.coin_amount(intent.item or "") or self.coin_amount(text)
        wares = self.wares_of(npc)                            # (f545) their trade's and what they hold
        recent = " ".join(line for _, line in self.convo[-4:]).lower()
        said = (f"{intent.item or ''} {answer}" if answer else f"{intent.item or ''} {text}").lower()
        ware = self.ware_paid_for(npc, wares, amount, said, recent, intent)
        if ware:
            intent.target, intent.ware = npc.id, ware.id
            if amount:                                        # (f796) never the coin's own number as the count
                intent.count = self.count_paid(intent.count, amount)
            self._coin_ceiling = amount or None               # (f796) the purchase's total is held to the coin (buy_ware)
            try:
                self.on_buy(intent, text)
            finally:
                self._coin_ceiling = None
            return True
        fee = self.fee_asked(npc, amount, said, recent, intent)
        if fee:                                               # (f660) coin for a deed with a price pays for it, or is refused: never a gift
            kind, why = fee
            if kind:
                getattr(self, f"on_{kind}")(intent.model_copy(update={"kind": kind, "target": npc.id, "item": "", "ware": ""}), text)
            else:
                self.refuse(why)
            return True
        if not amount:
            self.refuse("How much? Say an amount, or what you're paying for.")
            return True
        if c.coins < amount:
            self.refuse(f"You only have {money.words(c.coins)}.")
            return True
        if (self.answer_bribe(answer) if answer else self.is_bribe(intent, text)):
            self.offer_bribe(intent, text, npc, amount)
            return True
        if not answer and not inv.gift_said(text):        # (f845) coin for nothing is asked what it is for
            return self.ask_coin_for(self.acting, npc, amount, intent, text)
        if answer and not gives:                          # (f845) an answer that does not give it, past the roads, moves nothing
            return False
        return self.give_coin_gift(self.acting, intent, text, npc, amount)

    def give_coin_gift(self, giver_id, intent, text, npc, amount):
        me = self.player_of(giver_id)
        c = me.character
        if c.coins < amount:
            self.refuse(f"You only have {money.words(c.coins)}.")
            return True
        sum_, who = money.words(amount), npc.label(giver_id)
        intent.target = npc.id
        seen = regard.of(npc, giver_id)
        trust = seen.trust if seen.met else seen.trust + self.opening_trust(npc)     # a stranger as the first meeting will find them
        if not purse.gift_taken(trust, npc.traits):           # (f797) decided before any coin moves
            self.pending_check = f"[THE GAME HAS DECIDED: they offer you {sum_} as a gift. You refuse it and do NOT take it. Act on this.]"
            intent.speech = (intent.speech.strip() + " " if intent.speech.strip() else "") + f"[They offer you {sum_}, asking nothing for it.]"
            self.on_talk(intent, text)
            return
        intent.speech = (intent.speech.strip() + " " if intent.speech.strip() else "") + f"[They hand you {sum_}, asking nothing for it.]"
        purse.move(c, -amount, "gift", to=npc.id,             # coin for nothing is a gift: taken, remembered, and the companions have a view
                   say=f"The player has given {who} {sum_} as a gift, and they took it; it is settled.")             # (f802) one purse
        from engine.domain_events import Gift
        self.notice(Gift(minute=self.minutes, place=me.location, witnesses=(npc.id,), npc=npc.id, name=who, coin=amount), npc)
        self.store.save_player(me)
        console.ledger(f"Gave {money.fmt(amount)} to {who}. Purse: {money.fmt(c.coins)}")
        self.pending_check = f"[THE GAME HAS DECIDED: they hand you {sum_} as a gift, and you take it. Act on this.]"
        self.on_talk(intent, text)
        return True

    def ask_coin_for(self, giver_id: str, npc, amount: int, intent, text: str) -> bool:
        """(f845) Coin handed to someone with nothing to book it against and no word of a gift: nothing moves, and the character who
        holds it out is asked what it is for (questions.yaml coin_lines), the person as they know them; the next line answers
        (on_answer_coin_for). True when asked (or refused for want of the coin)."""
        from engine import operation, questions
        me = self.player_of(giver_id)
        if me.character.coins < amount:
            self.refuse(f"You only have {money.words(me.character.coins)}.")
            return True
        operation.not_done("asked what the coin is for")
        self.ask_next("coin_for", questions.coin_line("what_for", self.store.meta.turn, name=npc.label(giver_id), amount=money.words(amount)),
                      actor=giver_id, npc=npc.id, amount=amount, step=intent.model_dump(exclude_defaults=True), text=text)
        return True

    def on_answer_coin_for(self, asked: dict, text: str):
        """(f845) The answer to "what is the coin for?". The coin is given when every clause is a giving form whole or a filler
        (inventory.yaml answer_gives, answer_fillers; one leading no allowed); a ware the person sells, a fee or a bribe takes it by its
        own road. Anything else lets the question go, nothing moved: any sentence that asks, any clause that is a no (questions.yaml no,
        read before any road), any negation, a line not read (a deed of the player's own is let go before it reaches here)."""
        from engine import convo, questions
        from llm.contracts import ActionIntent
        d = asked["data"]
        npc = next((n for n in self.present if n.id == d.get("npc")), None)
        if d.get("actor") != self.acting or npc is None:
            return None
        if R["bind_typed_trades"] and self.market_people_here():
            console.note("Kept.")
            return True
        if "?" in text or any(convo.is_question(s) for s in re.findall(r"[^.!?;]+", text)):
            return None
        gives = inv.answer_gives(text, questions.Q["no"])
        if not gives and (any(questions.yes_no(c) is False for c in inv.said_clauses(text)) or inv.negated(text)):
            return None
        intent = ActionIntent(**{**(d.get("step") or {}), "kind": "give", "target": npc.id})
        return True if self.pay_with_coins(intent, d.get("text") or text, npc, answer=text, amount=int(d.get("amount") or 0),
                                           gives=gives) else None

    def answer_bribe(self, answer: str) -> bool:
        """(f845) The answer to the coin question makes it a bribe: the bribe words without those a take-back says ("forget")."""
        low = answer.lower()
        return any(w in low for w in self.BRIBE_WORDS if w not in self.TAKE_BACK_WORDS)

    TAKE_BACK_WORDS = ("forget", "overlook")              # (f845) bribe words that are also how a player takes coin back

    BRIBE_WORDS = ("bribe", "look the other way", "blind eye", "let me through", "let me pass", "let me in", "keep quiet", "say nothing",
                   "forget", "overlook", "in exchange", "for your silence", "slip ", "grease", "so that you", "if you will", "to let")

    def ware_paid_for(self, npc, wares, amount: int, said: str, recent: str, intent):
        """(f545's review) The ware coin handed over pays for, or None (then it is a bribe or a gift). A ware named in the words that
        come with the coin, or in the talk just before, whose price the coin meets; else the one ware at exactly that price, unless the
        words say it is a bribe or a gift. A ware is named by its own words, whole ("fish" is not "fishing", "oil" not "soil")."""
        def named(w, text: str) -> bool:
            return bool(inv.ware_words(w) & set(inv._plain_words(text)))
        priced = lambda w: bool(amount) and amount in (w.price, self.quote_ware(npc, w).price)
        now = [w for w in wares if named(w, said)]
        if now:
            return next((w for w in now if priced(w)), now[0])
        if self.is_bribe(intent, said) or inv.no_price_said(said) or inv.gift_said(said):   # (f845) the words read before, and the gift's
            return None
        before = [w for w in wares if named(w, recent)]
        at_price = [w for w in wares if priced(w)]
        both = [w for w in at_price if w in before]
        if both:
            return both[0]
        if len(at_price) == 1:
            return at_price[0]
        return before[0] if len(before) == 1 and not amount else None

    def fee_asked(self, npc, amount, said: str, recent: str, intent) -> tuple[str, str] | None:
        """(f660) Coin handed to someone who takes coin for a deed with a price (each scene part's FEES: the clerk's joining fee): the
        deed's kind when the coin meets its price and is said to be for it, or is that price exactly; else ("", why) to refuse it, the
        coin kept. None when they take coin for nothing, or the words make it a gift or a bribe."""
        if self.is_bribe(intent, said) or inv.no_price_said(said) or inv.gift_said(said):
            return None
        fees = [(kind, got) for cls in type(self).__mro__ for kind, fn in cls.__dict__.get("FEES", ()) if (got := getattr(self, fn)(npc))]
        if not fees:
            return None
        for kind, (price, words, what) in fees:
            named = any(re.search(rf"\b{re.escape(w)}", f"{said} {recent}") for w in words)
            if price and amount and amount >= price and (named or amount == price):
                return kind, ""
        kind, (price, words, what) = fees[0]
        short = bool(price and amount and amount < price)
        return "", (f"{what[:1].upper() + what[1:]} costs {money.words(price)}, and that's more than you offered. You keep your coin." if short else
                    f"{npc.label(self.acting)} takes coin for {what}" + (f" ({money.words(price)})" if price else "") +
                    ", not as a gift. Say it's for that, or say it's a gift. Until then, you keep your coin.")

    def is_bribe(self, intent, text: str) -> bool:
        low = f"{text} {intent.summary}".lower()
        return "persuasion" in intent.checks or any(w in low for w in self.BRIBE_WORDS)

    def offer_bribe(self, intent, text: str, npc, amount: int) -> None:
        """Coin offered for a favor: a persuasion roll, helped by how big the offer is next to what the person has. Success takes the coins
        (the favor only happens in the story); otherwise the coins stay, and a failure costs trust. The person remembers it either way."""
        from engine import checks as ck
        B = ck.RULES["bribe"]
        c = self.player.character
        wealth = B["wealth"].get(npc.role, B["default_wealth"])
        pct = amount / wealth * 100
        bonus = max(B["floor"], min(B["cap"], B["per_percent"] * (pct - B["break_even"])))
        extra = [(f"offer is {pct:.0f}% of their wealth", bonus)]
        mods = sum(B["traits"].get(t, 0) for t in npc.traits) + B["duty_roles"].get(npc.role, 0)
        if mods:
            extra.append(("character and duty", mods))
        degree = self.resolve("persuasion", npc, talking=True, text=text, extra=extra)
        favor = (intent.summary or "").strip().rstrip(".") or "do them a favor"
        paid = degree in ("strong success", "success")
        regard.step(npc, self.acting, B["trust"][degree], cause="bribed", minute=self.minutes)   # (f480)
        sum_ = money.words(amount)
        if paid:
            from engine import purse                           # (f802) one purse
            purse.move(c, -amount, "bribe", to=npc.id,
                       say=f"The player has paid {npc.label(self.acting)} {sum_} to {favor}, and they took it; it is settled.")
            from engine import law
            npc.looks_away_until = self.minutes + law.N["look_away_minutes"]
            from engine import obligations                     # (f481) what they were paid for, kept once the time bought has passed
            obligations.open_(self.store, "bribe", npc.id, self.acting, favor, self.minutes,
                              terms={"until": npc.looks_away_until, "amount": amount})
            console.ledger(f"Gave {money.fmt(amount)} to {npc.label(self.acting)}. Purse: {money.fmt(c.coins)}")
            effect = f"You are persuaded and take the {sum_}. You will do what they ask in the story, quietly."
        elif degree == "partial":
            effect = f"You are tempted by the {sum_} but it is not enough; you do NOT take it yet, and you want more or something else."
        else:
            effect = f"You refuse the {sum_} and think less of them for offering. You do NOT take it."
        from engine.domain_events import Bribe
        from engine import law as _law
        self.notice(Bribe(minute=self.minutes, place=self.player.location, witnesses=(npc.id,), npc=npc.id, name=npc.label(self.acting), amount=amount,
                          worked=paid, degree=degree, favor=favor, confrontation=False, guard=npc.role in _law.H["guard_roles"]), npc)
        console.debug(f"bribe: {sum_} is {pct:.1f}% of {npc.role} wealth {wealth}; bonus {bonus:+.0f}, traits/duty {mods:+d}; {degree}")
        self.store.save_npc(npc)
        self.store.save_player(self.player)
        self.last_social = ("persuasion", degree, npc.id)
        self.pending_check = f"[THE GAME HAS DECIDED: they offer you {sum_} to {favor}. {effect} Act on this.]"
        intent.target = npc.id
        intent.speech = (intent.speech.strip() + " " if intent.speech.strip() else "") + f"[They offer you {sum_}.]"
        self.on_talk(intent, text)

    TITHE_WORDS = ("tithe", "offering", "alms", "donat", "collection", "box", "plate")

    def tithe_box(self, intent, text: str) -> bool:
        """Coins into a temple's box. True if that is what this was (and it has been dealt with)."""
        from engine import standing
        named = (intent.item or "").lower()
        if self.place.type != "temple" or not self.coin_word(named) or inv.find(self.pack, named):
            return False
        low = f"{text} {intent.summary}".lower()
        if intent.target and any(n.id == intent.target for n in self.present) and not any(w in low for w in self.TITHE_WORDS):
            return False
        c = self.player.character
        amount = self.coin_amount(intent.item or "") or self.coin_amount(text)
        if not amount:
            self.refuse("How much? Say an amount.")
            return True
        if c.coins < amount:
            self.refuse(f"You only have {money.words(c.coins)}.")
            return True
        purse.move(c, -amount, "gift",                               # (f804) one purse: the box's passage names no amount
                   say=f"The player has left {money.words(amount)} in the tithe box at {self.place.name}; it is settled.")
        from engine.domain_events import Tithe
        self.notice(Tithe(minute=self.minutes, place=self.player.location, name=self.place.name, amount=amount, weight=standing.tithe_weight(amount)))
        self.store.save_player(self.player)
        console.note(f"You leave {money.fmt(amount)} in the tithe box. Purse: {money.fmt(c.coins)}")
        self.narrate(f"The player drops coins into the tithe box at {self.place.name}. Quiet and unhurried; "
                     f"nobody makes a fuss.", text)                      # (f413) no length (f375)
        return True

    def give_to_hire(self, m: dict, intent, text: str, *, held=None) -> None:
        """(f420) Coin or a thing from the pack handed to a companion: it is theirs, they remember it, and what restores health, given
        to one who is hurt, is used at once."""
        from engine import party as rules
        player = self.player_of(self.acting)
        c, first, day = player.character, m["name"].split()[0], clock.day(self.minutes)
        coin = held is None and bool(self.coin_word(intent.item or "") and not inv.find(self.pack, intent.item or ""))
        if coin:
            amount = self.coin_amount(intent.item or "") or self.coin_amount(text)
            if not amount:
                self.refuse("How much? Say an amount.")
                return
            if c.coins < amount:
                self.refuse(f"You only have {money.words(c.coins)}.")
                return
            purse.move(c, -amount, "gift", to=m["id"], say=f"The player has handed {first} {money.words(amount)}; it is theirs now.")   # (f804) the amount told
            console.ledger(f"Gave {first} {money.fmt(amount)}. Purse: {money.fmt(c.coins)}")
            rules.remember(m, day, f"The player gave me {money.words(amount)}.", 2)
            what, used = "some coin", False
        else:
            if held is None:
                choice = self.lot_for_action(c.inventory, intent, text, unambiguous=True)
                held = choice.item
                if held is None:
                    self.refuse_lot_choice(choice.refusal, "You aren't carrying that.")
                    return
            if not getattr(intent, "_scoped_gift", None) and not self.lot_recipient(intent, text, f"hire:{m['id']}"):
                self.refuse("Kept.")
                return
            n = self.how_many(intent)
            moved = inv.move_lots(c.inventory, [], held.uid, n, len(c.inventory))
            if not moved:
                self.refuse_for(self.acting, "Kept.", needed_by_rest=False)
                return
            item = moved[0].model_copy(update={"quantity": n})
            g = inv.GOODS.get(item.good) if item.good else None
            used = bool(g and g.restores.get("health") and m.get("hp_frac", 1.0) < 1.0)
            if used:
                before = m.get("hp_frac", 1.0)
                m["hp_frac"] = min(1.0, before + item.quantity * g.restores["health"] / 100)
                console.action_result(facts={"item": item.uid, "good": item.good, "consumer": m["id"], "consumed": True,
                                             **({"source_item": held.uid} if held is not None and held.uid != item.uid else {}),
                                             "health_fraction": {"before": before, "after": m["hp_frac"]}})
            else:
                m.setdefault("given", []).append(inv.label(item))
                del m["given"][:-10]
            console.ledger(f"Gave {first} {inv.label(item)}.")
            rules.remember(m, day, f"The player gave me {inv.label(item)}" + (" when I was hurt, and I used it." if used else "."), 2)
            what = inv.label(item)
        m["bond"] = m.get("bond", 0) + 1
        self.store.save_player(player)
        if not coin:                                                     # (f804) coin's row is the move's, written where it moved
            operation.transfer(self.acting, "out", what)
            receipt = dict(of=self.acting, item=item.uid, count=item.quantity) if held is not None else {}
            ledger.add("given", to=m["id"], **receipt, say=f"The player has handed {first} {what}" + (", and they use it at once." if used else "; it is theirs now."))
        self.narrate(f"The player hands {first} {what}." + (f" {first} uses it at once." if used else ""), text)

    def market_people_here(self) -> bool:
        for npc in self.present:
            role = self.world.roles[npc.role]
            if role.buys or role.stock or role.relics or self.wares_of(npc):
                return True
        return False

    def market_transfer_blocked(self, intent, text: str) -> bool:
        """Check the actor's whole input before any merchant can receive goods or coin through a give or sell."""
        from engine import operation, typed_trade
        actor_id = self.acting
        if intent.kind == "give" and getattr(intent, "_compound", None):
            from scenes import custody_give
            if custody_give.live(self, intent) is None:
                self.refuse_lot_choice(getattr(intent, "_lot_refusal", ""), "Kept.", needed_by_rest=False)
                return True
            return False
        if not self.market_people_here():
            return False
        op = operation.current()
        if (intent.kind == "give" and op and op.actor == actor_id and op.text == text and op.kind == "action:give"
                and len(self.plan_now or ()) == 1 and not self.let_go):
            recipients = {n.id: (n.label(actor_id), "the " + n.role.replace("_", " ")) for n in self.present if not n.gone}
            if self.partner and self.partner.id in recipients:
                recipients[self.partner.id] += ("you",)
            pack = self.player_of(actor_id).character.inventory
            gift = typed_trade.read_gift(text, recipients, pack, world=self.world)
            if gift:
                if gift.refusal:
                    self.refuse_lot_choice(gift.refusal)
                    return True
                intent.target = gift.recipient
                intent._merchant_gift = gift
                return False
        self.refuse("Kept.")
        return True

    def prepare_give(self, intent, text: str) -> None:
        if getattr(intent, "_compound", None):
            from scenes import custody_give
            intent._scoped_gift = custody_give.prepare(self, intent)

    def on_give(self, intent, text: str, *, confirmed_use=False, selected=None) -> None:
        if getattr(intent, "_compound", None):
            intent._stock_gift = True
            from engine import presence
            from scenes import custody_give
            held = custody_give.live(self, intent)
            npc = next((n for n in self.present if n.id == intent.target and not n.gone), None)
            hire = self.hire_by_id(intent.target)
            if held is None or (npc is None and (not hire or hire not in presence.hires(self)
                                                  or self.player_of(self.acting).party_mode != "with")):
                self.refuse_lot_choice(getattr(intent, "_lot_refusal", ""), "Kept.", needed_by_rest=False)
                return
            if self.contract_wanting(held, intent.target) is not None:
                proof = intent._scoped_gift
                import config
                if config.deed_rules_enabled():
                    from scenes import quest_handover
                    quest_handover.propose_give(self, intent.target, held, intent.count, proof.contract)
                    return
                if (proof.contract and not (R["bind_typed_trades"] and self.market_people_here()) and
                        self.turn_in(intent.target, delivery=proof)):
                    self.on_talk(intent, text, answer_only=True)
                else:
                    self.refuse_for(self.acting, "Kept.", needed_by_rest=False)
                return
            if npc:
                self.give_goods(intent, text, npc, held=held)
            else:
                self.give_to_hire(hire, intent, text, held=held)
            return
        gift = getattr(intent, "_merchant_gift", None)
        if gift:
            npc = next(n for n in self.present if n.id == gift.recipient)
            if gift.coins:
                self.give_coin_gift(self.acting, intent, text, npc, gift.coins)
            else:
                intent._stock_gift = True
                held = next(i for i in self.player_of(self.acting).character.inventory if i.uid == gift.uid)
                intent.item = items.display_name(held)
                intent.count = gift.count
                if not self.contract_asks(intent, text, npc.id, npc.label(self.acting), selected=held):
                    self.give_goods(intent, text, npc, held=held)
            return
        if selected is None and self.held_off(intent, text):
            return
        if getattr(intent, "target", "").startswith("fallen:"):
            intent._stock_gift = True
            choice = self.lot_for_action(self.player_of(self.acting).character.inventory, intent, text)
            if choice.refusal:
                self.refuse_lot_choice(choice.refusal)
                return
            self.tend_fallen(intent, choice.item, text)
            return
        if self.tithe_box(intent, text):
            return
        from engine import mentor as _mt
        if not self.rank and self.clerk_here() and _mt.stage(self.player) == "sign" and not intent.target:
            from llm.contracts import ActionIntent                 # at the clerk's desk with Maren, coin held out is the joining fee (f283)
            self.on_join_guild(ActionIntent(kind="join_guild"), text)
            return
        hire = self.hire_by_id(intent.target) if str(intent.target).startswith("hire:") else None
        if hire is None and not any(n.id == intent.target for n in self.present):
            hire = self.hire_named(text)
        player = self.player_of(self.acting)
        if hire is not None and player.party_mode == "with":
            choice = self.lot_for_action(player.character.inventory, intent, text, unambiguous=True)
            intent._stock_gift = bool(choice.item or choice.choices) or not self.coin_word(intent.item or "")
            if choice.refusal:
                self.refuse_lot_choice(choice.refusal)
                return
            if not self.contract_asks(intent, text, f"hire:{hire['id']}", hire["name"], selected=choice.item):
                self.give_to_hire(hire, intent, text, held=choice.item)
            return
        npc = next((n for n in self.present if n.id == intent.target), None) or \
            (self.partner if self.partner in self.present else None)
        if not npc:
            key = self.find_key(intent.item or text)
            if key and key.for_whom:
                npc = next((n for n in self.present if self.meant_for(n, key, self.acting)), None)
        if not npc or npc not in self.present:
            intent._stock_gift = True
            self.refuse("There's no one here to give that to.")
            return
        named = (intent.item or "").lower()
        if selected is None:
            choice = self.lot_for_action(player.character.inventory, intent, text, unambiguous=True)
            if choice.choices or choice.unavailable:
                intent._stock_gift = True
                self.refuse_lot_choice(choice.refusal, "Kept.")
                return
            selected = choice.item
        if self.coin_word(named) and selected is None:
            self.pay_with_coins(intent, text, npc)
            return
        key = None if selected else self.find_key(intent.item or self.lot_clause(intent, text))
        if key and not self.delivers(self.acting, npc, key):   # (f845) a key item is shown to anyone it is not meant for, never lost on a word
            intent.kind, intent.target = "show", npc.id
            self.on_show(intent, text)
            return
        if key:
            c = self.player.character
            c.key_items.remove(key)
            operation.transfer(self.acting, "out", key.name)
            day = clock.day(self.minutes)
            regard.step(npc, self.acting, R["gift_trust"] + 1, cause="a gift", minute=self.minutes)   # (f480) (f845) only ever delivered
            c.item_history.append(f"Delivered {key.name} to {npc.name}, as {key.source} asked (day {day}).")
            console.ledger(f"Delivered: {key.name}.")
            from engine.domain_events import Delivered
            self.notice(Delivered(minute=self.minutes, place=self.player.location, witnesses=(npc.id,), npc=npc.id, name=npc.label(self.acting),
                                  item=key.name, asked_by=key.source, meant=True), npc)
            self.record_delivery(key, npc)
            self.store.save_player(self.player)
            intent.target = npc.id
            intent.speech = (intent.speech.strip() + " " if intent.speech.strip() else "") + \
                f"[They hand you {key.name} ({key.description}).]"
            self.on_talk(intent, text)
            return
        intent._stock_gift = True
        if selected is None:
            # (c273) Proof of completed work has no pack lot; it cannot surrender stock for a separate job.
            if player.quests and self.spoken_turn_in(npc.id, intent, text, work_only=True):
                return
            self.refuse("You aren't carrying that.")
            return
        if not self.contract_asks(intent, text, npc.id, npc.label(self.acting), selected=selected, using=confirmed_use):
            self.give_goods(intent, text, npc, held=selected, confirmed=confirmed_use)

    @staticmethod
    def names_aid_recipient(words, name):
        """(c273) An animal named as the meal's origin cannot thereby receive it."""
        named = r"(?<!\w)" + re.escape(name) + r"(?!\w)"
        return bool(re.search(r"\b(?:to|for|on)\s+(?:the\s+)?(?:unconscious\s+)?" + named, words, re.I)
                    or re.search(r"\b(?:feed|give)\s+(?:the\s+)?(?:unconscious\s+)?" + named +
                                 r"\s+(?:the|a|an|my|some|one)\b", words, re.I))

    def tend_fallen(self, intent, item, text):
        from engine import mercy
        good = inv.GOODS.get(item.good) if item and item.good else None
        if not good or not good.restores.get("health"):
            self.refuse("You need something that heals wounds.")
            return
        ref = intent.target.removeprefix("fallen:")
        row = mercy.here(self, self.acting).get(ref)
        if good.kind == "food" and row and not self.names_aid_recipient(text, mercy.label(self, self.acting, ref, row)):
            self.refuse("There is no unconscious creature here by that name.")
            return
        name = mercy.heal(self, self.acting, intent.target, good.restores["health"])
        if not name:
            self.refuse("There is no unconscious creature here by that name.")
            return
        state = self.player_of(self.acting)
        used = inv.take_item(state.character.inventory, item, 1, exact=True)
        console.action_result(facts={"source_item": item.uid, "item": used.uid, "good": used.good,
                                     "consumer": intent.target, "consumed": True})
        self.store.save_player(state, self.acting)
        result = f"{cap_first(name)} wakes as you tend the wound with {items.display_name(used)}."
        console.note(f"{cap_first(name)} wakes as you tend the wound with {items.display_name(used, origin=True)}.")
        self.narrate(result, text)

    def contract_asks(self, intent, text: str, to: str, name: str, *, selected, using=False) -> bool:
        """(f676) Goods a held contract asks for: given to the one who pays and enough of them, they hand it in; given to anyone else
        (a companion too), or too few, the game asks first. False when no contract asks for them: the giving goes on."""
        wanted = self.contract_wanting(selected, to)
        if wanted is None:
            return False
        if not self.lot_recipient(intent, text, to):
            self.refuse("Kept.")
            return True
        q, pays, ready, have = wanted
        n = 1 if using else self.how_many(intent)
        delivery_job = self.surrender_job(to, selected, n) if pays and ready and not using else None
        if delivery_job is not None:
            import config
            if config.deed_rules_enabled():
                from scenes import quest_handover
                quest_handover.propose_give(self, to, selected, n, str(delivery_job["id"]))
                return True
            from scenes.custody_give import Gift
            intent.target = to
            delivery = Gift(self.acting, self.player_of(self.acting).location, to, self.store.revision(),
                            selected.uid, intent.item, n, text, str(delivery_job["id"]))
            if self.turn_in(to, delivery=delivery):
                self.on_talk(intent, text, answer_only=True)
            else:
                self.refuse("Kept.")
            return True
        from engine import told
        goods = self.counted(selected, n)
        whose = f"{q['issuer_name']}'s" if not q["guild"] else "the guild's"
        wording = 1 if pays and ready else self.store.meta.turn
        self.ask_next("give_wanted", told.say("give_short" if pays and not ready else "give_wanted", wording, goods=goods, whose=whose,
                                              title=q["title"], name=name, held=have, count=q["count"]),
                      target=to, item=intent.item or text, count=n, text=text, source_item=selected.uid, source_actor=self.acting)
        return True

    def contract_wanting(self, item, to: str):
        """(f676) The held contract these goods are for (one this person pays for first, when two ask for them), whether they pay for
        it, whether it is ready to hand in, and how many the pack holds toward it; None when no contract asks for them."""
        from engine import quests
        if item is None:
            return None
        mine = self.player_of(self.acting).quests
        clerk = self.clerk_here()
        found = [(q, (clerk is not None and to == clerk.id) if q["guild"] else to == q.get("issuer")) for q in mine if quests.wants(q, item)]
        if not found:
            return None
        q, pays = next((f for f in found if f[1] and quests.done(f[0], self.pack, mine)), None) or \
            next((f for f in found if f[1]), found[0])
        return q, pays, quests.done(q, self.pack, mine), quests.held(q, self.pack, mine)

    def on_answer_give_wanted(self, asked: dict, text: str):
        """(f676) The answer to 'give a contract's goods to them anyway?': yes gives them, no keeps them."""
        from engine import questions
        yes = questions.yes_no(text)
        if yes is None:
            return None
        if not yes or (R["bind_typed_trades"] and self.market_people_here()):
            console.note("Kept.")
            return True
        d = asked["data"]
        from llm.contracts import ActionIntent
        intent = ActionIntent(kind="give", target=d.get("target") or "", item=d.get("item") or "", count=d.get("count") or 0)
        held = None
        if "source_item" in d:
            player = self.player_of(self.acting)
            self.store.require_current_pack(player)
            held = inv.by_uid(player.character.inventory, d["source_item"])
            if held is None or self.acting != d.get("source_actor"):
                console.note("Kept.")
                return True
        hire = self.hire_by_id(intent.target) if intent.target.startswith("hire:") else None
        if hire is not None and self.player_of(self.acting).party_mode == "with":
            self.give_to_hire(hire, intent, d.get("text") or text, held=held)
            return True
        npc = next((n for n in self.present if n.id == intent.target), None)
        if npc is None:
            self.refuse("There's no one here to give that to.")
            return True
        self.give_goods(intent, d.get("text") or text, npc, held=held, confirmed=True)
        return True

    def give_goods(self, intent, text: str, npc, *, held=None, confirmed=False) -> None:
        """An ordinary gift transfers custody before the recipient answers."""
        who = self.acting
        player = self.player_of(who)
        pack = player.character.inventory
        n = self.how_many(intent)
        if held is None:
            choice = self.lot_for_action(pack, intent, text, unambiguous=True)
            if choice.item is None:
                self.refuse_lot_choice(choice.refusal, "You aren't carrying that.")
                return
            held = choice.item
        if not (confirmed or getattr(intent, "_scoped_gift", None) or getattr(intent, "_merchant_gift", None)):
            from scenes import custody_give
            if not custody_give.authorized(self, self.last_text or text, npc, items.display_name(held), n):
                self.refuse("Kept.")
                return
        moved = inv.move_lots(pack, npc.possessions, held.uid, n, R["pack_slots"])
        if not moved:
            self.refuse("Kept.", needed_by_rest=False if getattr(intent, "_compound", None) else None)
            return
        # (c169) The recipient's memory and next action must refer to the same physical gift.
        npc.possession_givers.update({lot.uid: who for lot in moved})
        if who not in npc.known_givers:
            npc.known_givers.append(who)
        self.store.save_npc(npc)
        self.store.save_player(player)
        from engine.domain_events import Gift
        n = sum(lot.quantity for lot in moved)
        item = moved[0].model_copy(update={"quantity": n})
        if confirmed:
            console.action_result(facts={"source_item": held.uid, "item": item.uid, "good": item.good,
                                         "recipient": npc.id, "consumed": False})
        operation.transfer(who, "out", inv.label(item))
        self.notice(Gift(minute=self.minutes, place=player.location, witnesses=(npc.id,), npc=npc.id, name=npc.label(who),
                         item=self.counted(item, n), count=n), npc)
        if getattr(intent, "_compound", None):
            ledger.add("given", of=who, to=npc.id, item=item.uid, count=n, lots=[i.uid for i in moved],
                       say=f"The player gave {self.counted(item, n)} to {npc.label(who)}.", told=True)
        console.ledger(f"Gave {inv.label(item, origin=True)} to {npc.label(who)}.")
        intent.target = npc.id
        intent.speech = (intent.speech.strip() + " " if intent.speech.strip() else "") + f"[They hand you {self.counted(item, n)}, asking nothing for it.]"
        if confirmed or player.quests or getattr(intent, "_scoped_gift", None):
            self.on_talk(intent, text, answer_only=True)
        else:
            self.on_talk(intent, text)

    def on_store(self, intent, text: str) -> None:
        if self.held_off(intent, text):
            return
        player = self.player_of(self.acting)
        pack = player.character.inventory
        clause = self.lot_clause(intent, text)
        choice = inv.select_lot(pack, intent.item, clause=clause, world=self.world)
        if not choice.item and not choice.refusal and self.refuse_key(intent.item or clause, "store"):
            return
        if not self.can_store():
            if choice.refusal:
                self.refuse("There's no item box here.")
            else:
                self.no_record(intent, text, "There's no item box here.")    # (f1006) "I stow it under the bench"
            return
        if choice.refusal:
            self.refuse_lot_choice(choice.refusal)
            return
        item = inv.take_item(pack, choice.item, max(1, intent.count or 99)) if choice.item else None
        if not item:
            self.no_record(intent, text, "You aren't carrying that.")
            return
        leftover = inv.add(player.stash, item, self.stash_cap())
        if leftover:
            inv.add(pack, leftover, self.pack_slots() + 1)
            console.note(f"The item box is full, so you keep {inv.label(leftover, origin=True)} in your pack.")
        self.store.save_player(player)
        stored = item.quantity - (leftover.quantity if leftover else 0)
        if stored:
            stored_lot = item.model_copy(update={"quantity": stored})
            console.ledger(f"Stored: {inv.label(stored_lot, origin=True)}. Item box {len(player.stash)}/{self.stash_cap()}.")

    def on_retrieve(self, intent, text: str) -> None:
        if self.held_off(intent, text):
            return
        player = self.player_of(self.acting)
        clause = self.lot_clause(intent, text)
        choice = inv.select_lot(player.stash, intent.item, clause=clause, world=self.world, holder=inv.STASH_NAMES)
        held = inv.select_lot(player.character.inventory, intent.item, clause=clause, world=self.world).item if intent.item else None
        if held is not None and not choice.item and not choice.refusal:
            console.note(f"{cap_first(inv.label(held))} is already in your pack.")     # (f429) "I pocket the wand" just picked up: a yes
            return
        if not self.can_store():
            if choice.item or choice.refusal:                     # (f1006) in the box, and no box here: that is the reason
                self.refuse("There's no item box here.")
            else:
                self.no_record(intent, text, "There's no item box here.")
            return
        if choice.refusal:
            self.refuse_lot_choice(choice.refusal)
            return
        item = inv.take_item(player.stash, choice.item, max(1, intent.count or 99)) if choice.item else None
        if not item:
            self.refuse("That isn't in your item box.")
            return
        self.to_pack(item)
        self.store.save_player(player)
        console.ledger(f"Took from the item box: {inv.label(item, origin=True)}.")

    def on_equip(self, intent, text: str) -> None:
        self.equip_command(intent.item or text)

    def companion_alive(self) -> bool:
        """A bound companion travels with the player (companions recover between fights)."""
        c = self.player.character
        return any(m.active for m in c.companions) or bool(c.bound_summon and not c.bound_broken)   # a companion, or the Bound summon

    def plant_sought(self, seek: str):
        """(f381) The plant a line is looking for ('search for silverleaf'), or None."""
        low = (seek or "").lower()
        return next((g for g in inv.GOODS.values() if g.grows_in and re.search(rf"\b{re.escape(g.name.lower())}", low)), None) if low else None

    def forage_knows(self, seek: str) -> bool:
        """(f882) Whether foraging has a rule for what is sought: a growing good by its whole name, or a word of inventory.yaml
        forage_words (herbs, plants), singular or plural."""
        kinds = {inv._stem(w) for w in R.get("forage_words") or ()}
        return self.plant_sought(seek) is not None or any(inv._stem(w) in kinds for w in re.findall(r"[a-z]+", (seek or "").lower()))

    def forage_meeting(self) -> bool:
        """Foraging's own chance of a meeting in a dangerous place; True when one began. (f882) A ruled forage rolls it too (Q9)."""
        return bool(self.place.danger) and self.maybe_encounter(
            encounters.E["chance_per_hour"] * R["forage_minutes"] / 60 * 2, "While you forage,")

    def on_forage(self, intent, text: str) -> None:
        sought = getattr(intent, "seek", "")
        if not sought:                                  # (f1011) the reader names it in either field, unless `item` is their tool
            item = getattr(intent, "item", "")
            sought = "" if item and not self.forage_knows(item.replace("_", " ")) and self.carries(item) else item
        sought = sought.replace("_", " ")               # (f1011) an id form names the same plant
        if sought and not self.forage_knows(sought):
            if not self.forage_meeting():                  # (f882) Q9: rolled first, as gathering's is; a meeting stops the act
                self.rule_on_sought(intent, text)          # (f882) dry wood, mushrooms, moss: ruled on, never other plants
            return
        biome = self.place.biome
        herbs = [g for g in inv.GOODS.values() if biome in g.grows_in]
        want = self.plant_sought(sought)
        if want and biome not in want.grows_in:                                          # (f381) told plainly, not a hunt for tracks
            self.advance(R["forage_minutes"])
            self.narrate(f"The player looks for {want.name}, but it does not grow in this kind of country. Describe the search "
                         "coming up empty of it.", text)
            return
        if want:
            herbs = [want] + [g for g in herbs if g is not want]                         # the plant they came for is looked for first
        if not herbs and not (biome in ("hills", "mountains") and self.owns("prospector")):
            self.narrate("The player looks for useful plants, but nothing worth gathering grows here.", text)
            return
        self.advance(R["forage_minutes"])
        if self.forage_meeting():
            return
        found = {}
        boost = (self.has("forager") or 0)
        if clock.season(self.minutes) in ("spring", "summer"):
            boost += self.has("green_hands") or 0
        if self.companion_alive():
            boost += self.has("familiar_forager") or 0
        if clock.season(self.minutes) in ("autumn", "winter"):
            boost += self.has("root_and_rot") or 0
        tries = self.rng.randint(*R["forage_finds"])
        tries = int(tries * (1 + boost / 100) + (self.rng.random() < (tries * boost / 100) % 1))
        for _ in range(tries):
            for g in herbs:
                if self.rng.random() < g.grows_in[biome]:
                    found[g.id] = found.get(g.id, 0) + 1
                    break
        extras = []
        if self.place.danger and self.owns("hunters_larder") and self.rng.random() < 0.35:
            meat = self.rng.choice([g for g in inv.GOODS.values() if g.kind == "food" and g.drops_from] or [None])
            if meat:
                found[meat.id] = found.get(meat.id, 0) + 1
        if biome in ("hills", "mountains") and self.owns("prospector") and self.rng.random() < 0.35:
            ore = self.rng.choice(["bronze", "bog_iron", "iron"] if biome == "mountains" else ["bronze", "bog_iron"])
            extras.append(items.make_raw(ore))
        if not found and not extras:
            self.narrate("The player spends half an hour searching the ground for useful plants and finds nothing "
                         "worth taking this time.", text)
            return
        for extra in extras:
            self.to_pack(extra)
            found_note = items.MATERIALS[extra.material].name
            console.ledger(f"Among the stones: raw {found_note}.")
        lying = [st.left for st in (self.to_pack(inv.make_good(gid, n)) for gid, n in found.items()) if st.left is not None]
        self.store.save_player(self.player)
        got = ", ".join(f"{n} {inv.GOODS[g].name}" for g, n in found.items())
        console.ledger(f"Gathered: {got}.")
        self.narrate(f"The player spends half an hour foraging and gathers {got}."
                     + (f" Their pack is full: {', '.join(inv.label(i) for i in lying)} they leave where it grew." if lying else ""), text)

    def on_craft(self, intent, text: str) -> None:
        recipe = inv.find_recipe(intent.item or text)
        if not recipe and crafting.find_base(intent.item or text):
            self.craft_gear(intent, text)
            return
        if not recipe:
            names = ", ".join(inv.GOODS[next(iter(r.makes))].name for r in inv.RECIPES.values())
            unknown = f"You don't know how to make that. You can make: {names}."
            if holding.counted(intent.item):               # (f1006) a thing the game knows, and no way to make it: a rule's no
                self.refuse(unknown)
            else:
                self.no_record(intent, text, unknown)
            return
        missing = inv.can_craft(self.pack, recipe)
        if missing:
            self.refuse(f"You need {', '.join(missing)}.")
            return
        c = self.player.character
        origin = ""
        for ing in recipe.ingredients:
            saved = 1 if self.rng.random() < crafting.mechanic(c, "thrifty") / 100 else 0
            herb = ing.good in inv.GOODS and inv.GOODS[ing.good].kind == "herb"
            if not saved and herb and self.rng.random() < crafting.mechanic(c, "herb_wise") / 100:
                saved = 1
            taken = inv.remove_goods(self.pack, ing.good, ing.kind, max(0, ing.count - saved), ing.meat)
            if ing.meat:
                origin = next((t.origin for t in taken if t.origin), "")      # a meal keeps the beast it was made from
        extra = 1 if self.rng.random() < (self.has("brewer") or 0) / 100 else 0
        made_items = []
        for gid, n in recipe.makes.items():
            made = inv.make_good(gid, n + extra)
            made.origin = origin
            self.to_pack(made)
            made_items.append((n, made))
            if extra:
                console.ledger(f"A little extra: one more {items.display_name(made, origin=True)}.")
        self.campfire_cook(recipe.makes)
        crafting.raise_skill(c, crafting.skill_gain(c, False))
        self.craft_boost = 0
        self.advance(round(R["craft_minutes"] * (1 - crafting.mechanic(c, "quick_hands") / 100)))
        self.store.save_player(self.player)
        console.ledger("Made: " + ", ".join(f"{n} {items.display_name(it, origin=True)}" for n, it in made_items) + ".")
        names = ", ".join(f"{n} {items.display_name(it)}" for n, it in made_items)
        self.narrate(f"The player spends half an hour working and makes {names}.", text)

    def craft_gear(self, intent, text: str) -> None:
        c = self.player.character
        words = f"{intent.item} {text}"
        base = crafting.find_base(words)
        station = crafting.station_for(base)
        spot = self.place.stations.get(station)
        practiced = spot is None and self.owns("practiced_hands") and base.id in c.recipes_made
        field = spot is None and not practiced and self.owns("field_kit")
        if field or practiced:
            spot = {"owner": "", "fee": 0}
        if spot is None:
            where = [p.name for p in self.world.places.values() if station in p.stations]
            self.refuse(f"Making {base.name} needs a {station.replace('_', ' ')}"
                         + (f". There's one at {', '.join(where)}." if where else "."))
            return
        owner = next((n for n in self.present if n.role == spot.get("owner")), None) if spot.get("owner") else None
        if spot.get("owner") and not owner:
            self.refuse(f"The {station.replace('_', ' ')} belongs to the {spot['owner'].replace('_', ' ')}, who isn't here right now.")
            return
        need = crafting.units_for(base)
        material, have = crafting.pick_material(self.pack, base.family, words, need)
        if not material:
            got = ", ".join(f"{n} {items.MATERIALS[m].name}" for m, n in have.items()) or "none"
            self.refuse(f"{cap_first(base.name)} takes {need} {base.family} materials of one kind. You have: {got}.")
            return
        fee = spot.get("fee", 0)
        if fee and self.owns("workshop_regular") and self.town_rep() >= 10:
            fee = 0
        if fee and c.coins < fee:
            self.refuse(f"Using the {station.replace('_', ' ')} costs {money.words(fee)}, and you have {money.words(c.coins)}.")
            return
        if fee:                                                          # (f804) one purse: the making's passage names no fee
            purse.move(c, -fee, "fee", to=owner.id if owner else "",
                       say=f"The player has paid {money.words(fee)} to use the {station.replace('_', ' ')}; it is settled.")
        saved = sum(1 for _ in range(need) if self.rng.random() < crafting.mechanic(c, "thrifty") / 100)
        crafting.use_material(self.pack, material, need - min(saved, need - 1))
        boost = getattr(self, "craft_boost", 0)
        skill = crafting.effective_skill(c, self.conditions()) - (self.mech("field_kit") if field else 0)
        floor = "common" if self.owns("never_shoddy") else "crude"
        studied = c.studied.get(base.id) if self.owns("reverse_engineer") else None
        if studied and crafting.RARITY_ORDER.index(studied) > crafting.RARITY_ORDER.index(floor):
            floor = studied                               # Reverse Engineer: at least as fine as the piece you studied
        item = crafting.make_gear(base, material, skill, self.rng, boost, floor=floor)
        item.source = "your own work"
        if not (field or practiced) and base.id not in c.recipes_made:
            c.recipes_made.append(base.id)                # Practiced Hands remembers what was made at a proper workshop
        self.craft_boost = 0
        before, after = crafting.raise_skill(c, crafting.skill_gain(c, True, material))
        self.to_pack(item)
        self.advance(round(crafting.RULES["gear_minutes"] * (1 - crafting.mechanic(c, "quick_hands") / 100)))
        self.store.save_player(self.player)
        paid = f" Paid {money.fmt(fee)} to use the {station.replace('_', ' ')}." if fee else (" No workshop needed, since you've made this before (Practiced Hands)." if practiced else "")
        thrift = f" Saved {saved} material." if saved else ""
        console.ledger(f"Crafted: {quality_name(item)} (lv {item.item_level}).{paid}{thrift} "
                     f"Crafting skill: {before:.0f}, now {after:.0f}.")
        self.narrate(f"The player spends a couple of hours {'with their tools, no workshop needed,' if practiced else 'at the ' + station.replace('_', ' ')} and makes "
                     f"{item.name} from {items.MATERIALS[material].name} - {item.rarity} work.", text)

    def on_commission(self, intent, text: str) -> None:
        c = self.player.character
        words = f"{intent.item} {text}"
        crafters = [n for n in self.present if self.world.roles[n.role].commissions]
        base = crafting.find_base(words, [f for n in crafters for f in self.world.roles[n.role].commissions])
        crafter = next((n for n in crafters if base and base.family in self.world.roles[n.role].commissions), None)
        if not crafter or not base:
            offers = "; ".join(f"{n.label(self.acting)} makes {', '.join(self.world.roles[n.role].commissions)} gear" for n in crafters)
            self.refuse("No one here can make that." + (f" {offers}." if offers else ""))
            return
        need = crafting.units_for(base)
        own, have = crafting.pick_material(self.pack, base.family, words, need)
        said = words.lower()
        use_own = own and (any(w in said for w in ("my ", "these", "from the", "from my", "with my", "using", "mine"))
                           or items.MATERIALS[own].name in said)
        level_cap = self.place.trade_level
        material = own if use_own else items.choose_material(base.family, level_cap[1], plainest=True)
        role = self.world.roles[crafter.role]
        rng = self.rng
        item = crafting.make_gear(base, material, role.craft_skill, rng, cap=None if use_own else level_cap)
        common_value = items.price(items.make(base.id, "common", item.item_level, material=material))
        materials_cost = 0 if use_own else need * items.price(items.make_raw(material))
        haggle = 1 - (crafting.mechanic(c, "haggler") + crafting.mechanic(c, "commission_broker")) / 100
        price = round((common_value * crafting.RULES["commission_labor"] + materials_cost) * haggle)
        if c.coins < price:
            self.refuse(f"{crafter.label(self.acting)} would want {money.words(price)} for {base.name} in "
                         f"{items.MATERIALS[material].name}; you have {money.words(c.coins)}.")
            return
        purse.move(c, -price, "price", to=crafter.id,                  # (f804) one purse: the order's passage names no amount
                   say=f"The player has paid {crafter.label(self.acting)} {money.words(price)} to make {base.name}; it is settled.")
        if use_own:
            crafting.use_material(self.pack, material, need)
        ready = self.minutes + round(crafting.RULES["commission_days"] * 1440
                                     * (1 - crafting.mechanic(c, "commission_broker") / 100))
        self.player.commissions.append({"npc": crafter.id, "npc_name": crafter.label(self.acting), "item": item.model_dump(),
                                        "ready": ready})
        crafter.memories.append(Memory(day=clock.day(self.minutes), turn=self.store.meta.turn,
                                       text=f"The stranger paid {money.words(price)} for me to make {base.name}."))
        self.store.save_npc(crafter)
        self.store.save_player(self.player)
        console.ledger(f"Commissioned {items.MATERIALS[material].name} {base.label or base.name} from {crafter.label(self.acting)} "
                     f"for {money.fmt(price)}" + (" (your materials)" if use_own else "")
                     + ". It'll be ready in about a day. Come by for it during their working hours.")
        self.narrate(f"The player pays {crafter.label(self.acting)} to make {base.name} from "
                     f"{items.MATERIALS[material].name}. They agree it will be ready in a day or so.", text)

    def collect_commissions(self) -> None:
        """Hand over finished commissions when their maker is present."""
        here = {n.id for n in self.present}
        for order in list(self.player.commissions):
            if order["npc"] in here and order["ready"] <= self.minutes:
                item = Item.model_validate(order["item"])
                self.player.commissions.remove(order)
                self.to_pack(item)
                console.note(f"{cap_first(order['npc_name'])} hands over your commission: {quality_name(item)} "
                             f"(lv {item.item_level}).")
                self.store.save_player(self.player)

    def ensure_stock(self, npc) -> None:
        rule = self.world.roles[npc.role].stock
        if rule:
            self.store.refresh_merchant_stock(npc)
        if rule and crafting.restock_due(npc, rule, clock.day(self.minutes)):
            crafting.lay_out_stock(npc, rule, self.place.trade_level, clock.day(self.minutes), self.store.meta.seed)
            self.store.save_merchant_restock(npc)

    def stock_here(self, people=None, *, refresh=True) -> list[tuple]:
        """(npc, item, price) for every piece of gear on sale from merchants present (or from `people` among them, f845)."""
        out = []
        for n in (self.present if people is None else people):   # (f418) priced as everything else is (scenes/shop_actions.py price_of)
            if self.world.roles[n.role].stock:
                if refresh:
                    self.ensure_stock(n)
                else:
                    n = self.store.load_npc(n.id)    # (c182) Read the published shelf without generating a new one during consent.
                out += [(n, i, self.price_of(items.price(i) * self.stock_multiplier(n, i), n)) for i in crafting.stock_items(n)]
            if self.world.roles[n.role].relics:
                town = property_rules.town_of(self.world, self.player.location)
                out += [(n, i, self.price_of(p, n)) for i, p in property_rules.relics_in(self.world, self.store.meta.seed, town, self.player.relics_bought)]
        return out

    def wares_said(self, npc) -> list[str]:
        """(f418) What a seller says they sell, at the prices the game will charge (price_of), for their own words: they quoted the list's
        base price and the player was charged the town's."""
        role = self.world.roles[npc.role]
        return ([f"{w.name}: {money.words(self.quote_ware(npc, w).price)}" for w in self.wares_of(npc)]
                + [f"{i.name} ({i.rarity} work, level {i.item_level}): {money.words(p)}" for n, i, p in self.stock_here() if n.id == npc.id]
                + ([f"commissions: you make {', '.join(role.commissions)} gear to order"] if role.commissions else []))

    BUSINESS_PLACES = ("shop", "smithy", "workshop", "inn", "yard", "town", "village", "square")     # small settlements and market squares are where their sellers work

    def show_shop(self) -> None:
        """What is for sale, but only inside a place of business and only from people you have met. (f878) A deal card that stands is
        drawn anywhere, alone outside a place of business (nothing is bought or sold by the pane there)."""
        if self.place.type not in self.BUSINESS_PLACES:
            cards = self.deal_cards(self.acting)
            if not cards:
                console.note("Nothing is sold here. Wares are shown at a shop, smithy, workshop, inn, caravan yard, market square or village.")
                return
            data = {"purse": money.fmt(self.player_of(self.acting).character.coins), "sellers": [], "sell": [], "deal": cards}
        else:
            data = self.shop_data()
        if not data["sellers"] and not data["deal"]:
            if self.stable_stock():
                self.show_stable()
            else:
                who = self.trades_here()
                console.note(f"No one you have spoken to sells here yet. Trading here: {who}. Speak to them first." if who
                             else "No one is selling anything here right now.")
            return
        if console.panel("shop", data):                    # the window draws this one with Buy and Sell buttons
            self.show_stable()
            return
        for sl in data["sellers"]:
            console.note(f"{sl['name']}:")
            for w in sl["wares"]:
                more = "; ".join(x for x in (w["detail"], w["note"]) if x)
                console.note(f"  {w['name']}" + (f" ({more})" if more else "") + f": {w['price_text']}")
            if sl["buys"]:
                console.note(f"  buys: {', '.join(sl['buys'])}")
        if data["sell"]:
            console.note("Your pack would fetch:")
            for x in data["sell"]:
                console.note(f"  {x['name']}: {x['total_text']} (from {x['buyer_name']})")
        for card in data["deal"]:                          # (f878) the card in the proposal line's words
            console.note(f"{card['title']} {', '.join(r['name'] for r in card['rows'])}. {card['text']} {card['note']}")
        self.show_stable()
        console.note(f"Your purse: {data['purse']}")

    def buy_from_stock(self, intent, text: str, chosen=None) -> bool:
        """Buy a piece of gear from a merchant's stock. Returns False if the seller chosen (seller_of, f845) sells none from stock."""
        chosen = chosen or self.seller_of(self.acting, intent.ware, intent.target, intent.item, text, self.target_hint(intent))
        if chosen.stock is None:
            return False
        npc, item, price = chosen.stock
        if not self.one_only(intent):                                 # (f646)
            self.buy_stock_item(npc, item, price, text)
        return True

    def on_sell(self, intent, text: str) -> None:
        if self.taken_in(self.acting, intent):                         # (f878) asked first: the line's claims would steer its find
            return
        if self.held_off(intent, text):
            return
        clause = self.lot_clause(intent, text)
        choice = self.sale_selection(self.acting, intent.item, clause=clause)
        if choice.refusal:
            self.refuse_lot_choice(choice.refusal)
            return
        item = choice.item
        if not item:
            if self.refuse_key(intent.item or clause, "sell"):
                return
            worn = equipment.find(self.player_of(self.acting).character, intent.item or clause, "equipped")
            self.refuse(f"{cap_first(items.display_name(worn))} is equipped. Unequip it first." if worn else "You aren't carrying that.")
            return
        count, buyer = max(1, intent.count), intent.target or ""
        plain = self.reading_is_simple(intent, item, text)               # (f878) kept with "who buys?" when it asks
        bound = self.bind_sale(self.acting, item.uid, count, buyer, text,
                               ask_data={"simple": plain, "asked_in": self.input_count[0] if self.input_count else None})
        if bound is None:
            return
        if self.sale_is_simple(intent, bound, text):
            self.settle_sale(self.acting, item.uid, count, buyer, text)    # (f822) the one function
        else:
            self.propose_sale(self.acting, intent, bound, text)            # (f878) the exact deal shown before anything moves

    def on_answer_sale_buyer(self, asked: dict, text: str):
        """(f822) The answer to 'who do you sell it to?': a line that, once its lead and tail words are set aside, IS the name of one of those
        asked (sale_named), settles it through settle_sale; a no keeps the goods. A line that is more than a name ("not the hunter"), or names
        none or two, is not an answer; (f833) a deed of the player's own, and (f846) a bare command, is let go before it reaches here, by the
        turn's rule (questions.yaml deed). (f878) Settled at once only when the line asked about was simple (its signals kept with the
        question, bind_sale's ask_data); else the sale waits on a card (propose_sale), joining the deal its line wrote with that buyer."""
        from engine import questions, told
        d = asked["data"]
        if d.get("actor") != self.acting:
            return None
        if R["bind_typed_trades"] or questions.yes_no(text) is False:
            console.note(told.say("sale_declined", self.store.meta.turn))
            return True
        named = self.sale_named(asked, text)
        if len(named) != 1:
            return None
        said = d.get("text") or text
        if d.get("simple"):
            self.settle_sale(self.acting, d["uid"], d["count"], named.pop(), said)
            return True
        bound = self.bind_sale(self.acting, d["uid"], d["count"], named.pop(), said)
        if bound is not None:
            from llm.contracts import ActionIntent                          # (f878) the step asked about, as its rows name it
            step = ActionIntent(kind="sell", item=items.display_name(bound.item), count=bound.count, target=bound.buyer.id)
            step._source_clause = said
            self.propose_sale(self.acting, step, bound, said, asked_in=d.get("asked_in"))    # (f878) joins its line's deal
        return True

    def sale_named(self, asked: dict, text: str) -> set:
        """(f822) The ids of those asked whose name the line IS, once its lead and tail words are set aside (questions.yaml sale_lead,
        sale_tail): their trade, a first name the player knows, the label the question showed, or the full name once known; compared whole,
        never searched or near."""
        from engine import questions
        Q = questions.Q
        return self.names_said([n for n in self.present if n.id in asked["data"].get("buyers", ())],
                               self.answer_name(text, Q["sale_lead"], Q["sale_tail"]))

    @staticmethod
    def answer_name(text: str, leads, tails) -> str:
        """(f879) sale_named's reading of an answer, shared with the deal card's: the line lowered, its stops aside, one of `leads` set
        aside from its start and one of `tails` from its end; what is left is to be a name, whole."""
        words = lambda ws_: "|".join(re.escape(w) for w in sorted(ws_, key=len, reverse=True))
        said = re.sub(r"[.!,?\s]+$", "", text.strip().lower())
        said = re.sub(rf"^(?:{words(leads)})\s+", "", said)
        said = re.sub(rf"[\s,]+(?:{words(tails)})$", "", said)                            # "..., please"
        return re.sub(r"[.!,?\s]+$", "", said)

    def names_said(self, people, said: str) -> set:
        """(f879) The ids of those among `people` (None skipped) whose name `said` IS, as the acting character knows them: their trade,
        a first name known, the label, or the full name once known; compared whole, never searched or near (sale_named's comparison),
        with a trailing 's set aside ("the hunter's") and apostrophes ignored on both sides."""
        flat = lambda w: w.strip().lower().replace(chr(0x2019), "'")
        bare = lambda w: re.sub(r"^(?:the|a|an)\s+", "", flat(w)).replace("'", "")
        heard = {bare(said), bare(re.sub(r"'s$", "", flat(said)))}
        named = set()
        for n in [n for n in people if n is not None]:
            forms = {bare(f) for f in self.name_forms(n)} | {bare(n.label(self.acting))}
            if regard.of(n, self.acting).name_known and n.name:
                forms.add(flat(n.name).replace("'", ""))
            if heard & forms:
                named.add(n.id)
        return named

    def claims_sale_buyer(self, asked: dict, text: str) -> bool:
        """(f846) The sale's own claim before the turn's rule: a no, or a line that names one of those asked ("sell it to the hunter" opens
        on a command word, and is the answer)."""
        from engine import questions
        return questions.yes_no(text) is False or len(self.sale_named(asked, text)) == 1

    def on_answer_deal_which(self, asked: dict, text: str):
        """(f879) The answer to "which deal?" (scenes/shop_actions.py ask_which_deal): a line that IS the name of one of the buyers asked
        about (deal_which_named) settles that buyer's deal as the typed words do, narrated (deal_typed); a no drops the question with
        its let-go line (questions.yaml dropped_open), settling and closing nothing; a settle word alone asks again. One no longer
        standing is closed here, and no longer on offer. Anything else is no answer: let go, read as new; a bare command or a deed of
        the player's own is let go before it reaches here, by the turn's rule (questions.yaml deed)."""
        from engine import obligations, questions
        d = asked["data"]
        if d.get("actor") != self.acting:
            return None
        if questions.yes_no(text) is False:
            console.note(questions.dropped(self.rng, open_=True))         # (f879) every card stands: only the question goes
            return True
        kind, rest, _ = questions.card_words(text)
        if kind == "settle" and not rest:
            self.ask_next("deal_which", asked.get("question", ""), data=d)    # (f879) "deal" again: asked again, as it was
            return True
        named = self.deal_which_named(asked, text)
        if len(named) != 1:
            return None
        who = named.pop()
        deal = next((e for e in obligations.open_ones(self.store, "deal", who, self.acting) if e.ref in d.get("deals", ())), None)
        if deal is not None and (why := self.deal_lapsed(deal, self.acting)):
            self.lapse_deal(self.acting, deal, why)                     # (f879) closed where it is found; (f900) the narrator told
            deal = None
        if deal is None:
            self.stale_offer(self.acting)
            return True
        self.deal_typed(deal, d.get("text") or text)
        return True

    def deal_which_named(self, asked: dict, text: str) -> set:
        """(f879) The ids of the buyers asked about whose name the line IS, its punctuation aside, once a lead (questions.yaml sale_lead,
        deal lead, a yes word or a settle word: "settle with Chase", "yes, Chase", "deal, Chase") and sale_tail's words are set aside, as
        sale_named compares."""
        from engine import questions
        Q = questions.Q
        plain = " ".join(re.sub(r"[^a-z0-9' ]+", " ", (text or "").lower().replace("\u2019", "'")).split())
        leads = [*Q["sale_lead"], *Q["deal"]["lead"], *Q["yes"], *Q["deal"]["settle"]]
        return self.names_said([n for n in self.present if n.id in asked["data"].get("buyers", ())],
                               self.answer_name(plain, leads, Q["sale_tail"]))

    def claims_deal_which(self, asked: dict, text: str) -> bool:
        """(f879) The which question's own claim before the turn's rule: a no, or a line that names one of the buyers asked about ("sell
        to the herbalist" opens on a command word, and is the answer)."""
        from engine import questions
        return questions.yes_no(text) is False or len(self.deal_which_named(asked, text)) == 1
