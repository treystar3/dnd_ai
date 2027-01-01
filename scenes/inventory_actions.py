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
from engine import act, act_outcome, features, holding, objects, operation, purse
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
# (f955) "I'm not only/merely/simply/solely dropping it" says the deed and more, so those four are no adverb of "not" there.
BIND_DENIAL = re.compile(r"(?:(?:please|i|we|[a-z]+ly)\s+)*(?:(?:nor|neither|rather than|instead of|never|do not|will not|"
                         r"don['’]t|won['’]t|(?:choose|decide) not to|(?:refuse|decline) to|" + UNABLE + "|" + RATHER_NOT + r")\b"
                         r"(?:\s+(?:please|even|[a-z]+ly)\b)*|(?:am|are|i['’]m|we['’]re)(?:\s+[a-z]+ly)*\s+not\b"
                         r"(?:\s+(?:please|even|(?!(?:only|merely|simply|solely)\b)[a-z]+ly)\b)*)", re.I)
# (f955) A closed list: each word is followed by "to" (or "on", or "be" by an -ing) and the step's verb, and denying it denies the deed.
AUXILIARIES = re.compile(r"(?:(?:(?:going|about|willing|ready|prepared|able|allowed|supposed|care|plan(?:ning)?|mean(?:ing)?|"
                         r"want(?:ing)?|wish(?:ing)?|intend(?:ing)?|ha(?:ve|ving)|need(?:ing)?|try|trying|look(?:ing)?|hope|"
                         r"hoping|aim(?:ing)?)\s+to|plan(?:ning)?\s+on|gonna|wanna|be(?=\s+(?:[a-z]+ing|able|allowed|willing|ready|"
                         r"prepared|supposed)\b))\s+)*", re.I)
GERUND = re.compile(r"([a-z]+)ing\b", re.I)
FORGONE = re.compile(r"\bwithout\s+(?=[a-z]+ing\b)", re.I)
# (f928) The same condition and holding-back words, found anywhere in a line whose step's own words cannot be told.
HELD_BACK = re.compile(r"(?<!\w)(?:" + "|".join(p.pattern for p in (CONDITION, WITHHELD, BIND_DENIAL)) + ")", re.I)
UNSPECIFIED_FOOD = re.compile(r"(?:please\s+)?(?:I(?:['’](?:d|ll)| would| will)?(?: (?:like|want) to)?\s+)?"
                              r"(?:eat|have|consume)(?:\s+(?:(?:some|any|my|the)\s+)?(?:food|something|it))?"
                              r"(?:\s+from\s+(?:my|the)\s+(?:pack|bag))?(?:,?\s+please)?[.!]?", re.I)


def _denied_verb(verb, deed, through=True):
    """(c307) Check the action table's verb after a denial, including 'giving', 'dropping' and 'picking up'."""
    # (f955) "Without wanting to drop" is reluctance, not a forgone drop: only a denial reaches through the auxiliaries.
    skip = AUXILIARIES.match(deed).end() if through else 0
    if direct := verb.match(deed, skip):
        return direct.end(), direct.lastgroup == "down_verb"
    if ongoing := GERUND.match(deed, skip):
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


def quality_name(item: Item) -> str:
    """'uncommon bronze chain shirt' - without doubling 'crude crude'."""
    name = items.origin_name(item)
    return name if name.lower().startswith(item.rarity) else f"{item.rarity} {name}"


def left_lying_fact(item: Item, where: str) -> str:
    # (c272) The ground find keeps this same fact when its final name is settled.
    return f"{inv.label(item)} was LEFT LYING at {where}: there was no room in the player's pack."


class InventoryActions:

    LOT_UNCLEAR = "It was unclear which item the player meant"
    HOLD_OFF = "You hold off for now."  # (f930) The owner's line for a step the player's own words hold back (pick 5).

    # ---------- helpers ----------

    @property
    def pack(self) -> list[Item]:
        return self.player.character.inventory

    def lot_clause(self, intent, text: str, *, with_recipient=False, stock=None) -> str:
        return self.step_words(intent, text, with_recipient=with_recipient, stock=stock).text

    def lot_words(self, intent, text: str, *, with_recipient=False, stock=None) -> str:
        """(f1045) The words that tell one lot from another: the step's own clause, or, where the line tells none apart as its own, the
        deed's object words when the thing the reader named is among them (as holding.bind reads them)."""
        said = self.step_words(intent, text, with_recipient=with_recipient, stock=stock)
        named = said.how == "none" and holding.shared_words(holding.words(intent.item), holding.words(said.line))
        return said.text or (said.line if named else "")

    def step_words(self, intent, text: str, *, with_recipient=False, stock=None) -> holding.Said:
        """(c307) Keep B3's clause text and distinguish missing words from a withheld deed."""
        from engine import actions, hygiene
        kind = getattr(intent, "kind", "")
        action = actions.BY_KIND.get(kind)
        verbs = {kind, *action.verbs, *action.words} if action else set()
        plan = list(getattr(self, "plan_now", ()) or ())
        index = next((i for i, p in enumerate(plan) if p is intent), None)
        raw = (getattr(self, "line_text", "") if index is not None else "") or text
        declared = getattr(intent, "_source_clause", "")
        shortened = (index is not None and len(plan) == 1 and getattr(self, "line_read_steps", 0) > 1
                     and (not declared or declared == raw))
        negated = []

        def said(clause, how, span=None, held_back=False):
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
            return holding.Said(clause, how, denied, split_object, line, held_back, raw)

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
                if (operative := _denied_verb(verb, mask[gerund.end():b], through=False)) is not None:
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
        explicit = bool(declared and declared != raw)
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
            setting_down = kind in ("drop", "discard")
            if setting_down and holding.IT.search(clause):
                worn = holding.reach(self, self.acting, ("worn",))
                drawn = [holding.resolve(worn, step.item).ref for step in plan[:index] if step.kind == "equip"]
                asked = holding.words(intent.item)
                if any(ref and holding.shared_words(asked, holding.words(ref.name)) == asked for ref in drawn):
                    return said("", "withheld")                     # (f1176) "draw the sword and drop it": never the sword put away for it
            preceding = [clean[start:end] for start, end in pieces if end <= a]
            following = [clean[start:end] for start, end in pieces if start >= b]

            def only_in_sibling(mentions):
                # (f1176) "take out the lamp, look at it and leave it here": a step that says only "it" hides nothing named before it
                spoken_of = preceding if not setting_down else [p for p in preceding if mentions(p) or not holding.IT.search(p)]
                if spoken_of and mentions(spoken_of[-1]):
                    # (f1176) "pick up the lantern and set it down", "take out the rope and leave it here": a drop has no verb list to lean on
                    said_verbs = r"\w+" if setting_down else "|".join(map(re.escape, verbs)) or r"(?!)"
                    if re.search(r"(?<!\w)(?:" + said_verbs + r")\s+(?:it|them)\b", clause, re.I):
                        return False
                    if index and kind == plan[index - 1].kind == "sell":
                        from engine.figures import WORD_NUM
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
        return self.picked_lot(intent, bag) or inv.select_lot(bag, intent.item, clause=self.lot_words(intent, text),
                              world=self.world, unambiguous=unambiguous)

    def lot_recipient(self, intent, text, to):
        """(c273) A hire or a job paid at once must match the recipient the player actually addressed."""
        words = getattr(intent, "_both_said", "") or self.lot_clause(intent, text, with_recipient=True)
        other_words, addressed = self.lot_address(intent, words)
        if addressed:
            return addressed == {to}
        if not words or "to" in other_words.casefold().split():
            return False
        named = set(self.those_named(words))
        if named:
            return named == {to}
        return bool(self.partner and self.partner.id == to) or [n.id for n in self.present if not n.gone] == [to]

    def refuse_lot_choice(self, line, fallback="", *, needed_by_rest=None):
        self.refuse_for(self.acting, line or fallback, needed_by_rest,
                        narrator_reason=self.LOT_UNCLEAR if line else "")

    def ask_lot(self, choice, intent, text, fallback=""):
        """(f1235) Which of the lots the words name equally: refused as it was, and kept as a question the next line answers."""
        if not choice.question:
            self.refuse_lot_choice("", fallback)
            return
        self.refuse_lot_choice(choice.question, needed_by_rest=True)
        d = (getattr(intent, "_ask_again", None) or {}).get("data") or {}
        step = intent.model_dump(exclude_defaults=True, exclude={"checks", "mark", "which"})
        if d:                                                # asked again: as this line has it, but for the thing's name and the line first asked about
            step, text = {**step, "item": d["step"].get("item", "")}, getattr(intent, "_both_said", "") or text
        self.ask_next("lot_which", choice.question, show=False, actor=self.acting, lots=list(choice.lots), labels=list(choice.choices),
                      step=step, text=text, first=d.get("first") or d.get("text") or text,
                      **(self.sale_kept(intent, choice, text) if intent.kind == "sell" else {}))

    def sale_kept(self, intent, choice, text: str) -> dict:
        """(f1235) What a sale's line says of it beyond its own step: whether it was plain, and the input its deal belongs to (f878)."""
        item = inv.by_uid(self.player_of(self.acting).character.inventory, choice.lots[0])
        return {"simple": self.reading_is_simple(intent, item, text), "asked_in": self.input_count[0] if self.input_count else None}

    def lot_answered(self, asked: dict, text: str) -> str:
        """(f1235) The uid this answer picks: its place in the list, or one offered label, whole. A line that opens on a no is the reader's."""
        from engine import questions
        if questions.yes_no(text) is False:
            return ""
        d = asked["data"]
        said = self.which_offer_chain(text)
        at = questions.place_in_list(next((x for x in reversed(said) if x), ""), len(d["lots"]), bare_one=len(text.split()) == 1)
        if at is not None:
            return d["lots"][at] if at >= 0 else ""
        hits = {uid for uid, label in zip(d["lots"], d["labels"]) for s in said if s and s.removeprefix("the ") == questions._norm(label)}
        return hits.pop() if len(hits) == 1 else ""

    def claims_lot_which(self, asked: dict, text: str) -> bool:
        """(f1235) The question's own claim before the turn's rule: an answer, or a no with nothing else in it."""
        from engine import questions
        return bool(self.lot_answered(asked, text)) or questions.plain_no(text)

    def lot_standing(self) -> dict | None:
        """(f1235) The acting character's "Which one" question, while it stands."""
        asked = self.store.load_question(self.acting)
        return asked if asked and asked.get("kind") == "lot_which" and asked["data"].get("actor") == self.acting and not self.combat else None

    def take_up_lot(self, steps, text: str, doubt: bool = False) -> None:
        """(f1235) Each step the reader says is done with one of those asked about (scenes/lot_reading.py which) gets that very piece, unless
        the step names another thing held. A number past the list, or two readings that differ (`doubt`), asks the question again."""
        from engine import questions
        from scenes import lot_reading
        asked = self.lot_standing()
        d = asked["data"] if asked else None
        doubt = doubt or bool(d and questions.past_the_list(text, len(d["lots"])))
        for step in steps if d else ():
            at = lot_reading.picked(step, asked)
            if at is None:
                continue
            me = self.player_of(self.acting)
            bag = self.ground_here() if step.kind == "pick_up" else [*me.character.inventory, *me.stash]
            named = holding.resolve((holding.item_ref(self.acting, "", "", it, world=self.world) for it in bag), step.item)
            held = {ref.id for ref in (named.ref, *named.also) if ref}
            if held and not held & set(d["lots"]):
                continue
            if doubt or at < 0:
                step._ask_again = asked
                continue
            step._lot, step.item = d["lots"][at], d["labels"][at]
            step._read_item = step.item

    def lot_for_whom(self, text: str, plan: list) -> None:
        """(f1235) After the repairs: the gift first asked about, in a line read as for nobody, is for whom it was first for. A gift's own
        check reads the line first asked about too, as "give him the second one" says alone of nobody; a sale for nobody asks who buys."""
        asked = self.lot_standing()
        d = asked["data"] if asked else None
        for step in plan if d else ():
            first = d["step"].get("target")
            if not (getattr(step, "_lot", "") or getattr(step, "_ask_again", None)) or step.kind != "give" or d["step"]["kind"] != "give" or not first:
                continue
            if self.those_named(text) or self.named_away(text):
                continue                                         # the line names them itself
            if not step._named:
                step.target = first
            step._both_said = d["text"] if step._named == first else f"{d.get('first') or d['text']} {text}"

    def let_lot_go(self, plan, text: str) -> None:
        """(f1235) The line read, and none of its steps done with a piece asked about: the question goes and nothing is said of it (owner,
        2027-01-01: "it can silently just do what the player wants"). A sale of one takes the first line's deal cards into this line."""
        asked = self.lot_standing()
        if plan is False or not asked:
            return
        if picked := [step for step in plan or () if getattr(step, "_lot", "") or getattr(step, "_ask_again", None)]:
            d, now = asked["data"], self.input_count[0] if self.input_count else None
            if d.get("asked_in") and now and any(step.kind == "sell" for step in picked):
                from engine import obligations
                with self.operation("line", text):                   # the first line's cards go on in this one (f878)
                    for e in obligations.open_ones(self.store, "deal", None, self.acting):
                        if e.data["terms"].get("input") == d["asked_in"]:
                            e.data["terms"]["input"] = now
                            self.store.save_entity(e)
            return
        with self.operation("line", text):
            self.store.clear_question(self.acting)

    def on_answer_lot_which(self, asked: dict, text: str):
        """(f1235) The answer, a place in the list or one offered label: the deed first asked, done to that very piece in this operation. A
        bare no drops the question with a line; any other line is None and goes to the reader (take_line)."""
        from engine import questions
        from llm.contracts import ActionIntent
        d = asked["data"]
        if d.get("actor") != self.acting or self.combat:
            return None
        uid = self.lot_answered(asked, text)
        if not uid and questions.plain_no(text):
            console.note(questions.dropped(self.rng, open_=True))
            return True
        if not uid:
            return None
        step = ActionIntent(**d["step"])
        step._lot, step._simple, step._asked_in, step._source_clause = uid, d.get("simple"), d.get("asked_in"), d["text"]
        self.step, self.plan_now, self.halted = step, [], False      # in no plan of its input, as a "who buys?" answer's step
        self.line_text = self.last_text = d["text"]                  # the line asked about, not "2": what the step's readers read
        getattr(self, f"on_{step.kind}")(step, d["text"])
        return True

    def clear_lot(self) -> None:
        """(f1235) Answered: gone with the deed's own operation, so a deed taken back leaves it standing."""
        asked = self.store.load_question(self.acting)
        if asked and asked.get("kind") == "lot_which":
            self.store.clear_question(self.acting)

    def picked_lot(self, intent, bag):
        """(f1235) The piece the player picked when asked, found by its uid in this bag; None when nothing was asked."""
        uid = getattr(intent, "_lot", "")
        if again := getattr(intent, "_ask_again", None):
            self.clear_lot()
            left = [(u, label) for u, label in zip(again["data"]["lots"], again["data"]["labels"]) if inv.by_uid(bag, u)]
            return inv.LotSelection(choices=tuple(label for _, label in left), lots=tuple(u for u, _ in left), unavailable=len(left) < 2)
        if not uid:
            return None
        self.clear_lot()
        it = inv.by_uid(bag, uid)
        return inv.LotSelection(it, unavailable=it is None, qualified=True)

    def held_off(self, intent, text: str, *, stock=None) -> bool:
        """(f930) A step the player's own words hold back is answered before any item is looked for: nothing moves, no time passes,
        the rest of the line goes on, and the page reads the line once a turn for this character."""
        if not self.step_words(intent, text, stock=stock).held_back:
            return False
        return self.hold_off()

    def hold_off(self) -> bool:
        why = self.HOLD_OFF.rstrip(".")
        told = any(row["kind"] == "refused" and row.get("of") == self.acting and row.get("why") == why for row in ledger.this_turn())
        self.refuse_for(self.acting, self.HOLD_OFF, needed_by_rest=False, shown=not told)
        return True

    def to_pack(self, item: Item, who: str = "") -> Stowed:
        """Add to the pack of the character `who` (f1056, by id; the acting one when none is named); anything that does not fit is left on
        the ground there. (f417) It says which, and the turn's record keeps both, so no passage pockets what lies on the ground: a night's
        after-fight passage slid an amulet into a pocket a line after the game had left it on the ground, and the player reached for it
        later and was told it was not there."""
        # (c270) An award names the actual pack slots that received it.
        who, credited = who or self.acting, {}
        me = self.player_of(who)
        leftover = inv.add(me.character.inventory, item, self.pack_slots() if who == self.acting else R["pack_slots"], credited=credited)
        kept = None
        if credited:
            kept = item.model_copy(update={"uid": next(iter(credited)), "quantity": sum(credited.values())})
            row = ledger.add("gained", item=kept.uid, lots=list(credited), quantities=credited, of=who,
                             say=inv.gained_say(inv.label(kept)))
            operation.transfer(who, "in", inv.label(kept), row)
        if leftover:
            state = self.store.load_place(me.location)
            at = features.spot_of(self, me)
            leftover = inv.leave_on_ground(state, leftover, self.minutes, at.ref if at else "")
            self.store.save_place(state)
            if who == self.acting:
                console.note(f"No room in your pack, so you leave {inv.label(leftover)} on the ground here.")
            where = self.world.places[me.location].name      # (f891) the place named: "here" is stale elsewhere
            ledger.add("left", item=leftover.uid, of=who, say=left_lying_fact(leftover, where))
            operation.transfer(who, "left", inv.label(leftover))
        return Stowed(kept, leftover, tuple(credited))

    def to_keys(self, key: KeyItem, who: str = "") -> None:
        """(f1056) A key item is the character `who`'s from here on (by id; the acting one's when none is named), and the turn's record has it
        come in, as it has what goes in the pack."""
        who = who or self.acting
        self.player_of(who).character.key_items.append(key)
        operation.transfer(who, "in", key.name)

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
        """Apply a consumable or food to the acting character outside combat. Returns what it changed, for the narrator."""
        g = inv.GOODS[item.good]
        c = self.player_of(self.acting).character              # (f889) the acting character's, checklist 8
        restores = pools.restores_of(g)                        # (f890) every food declares it (data_check), so no default
        given = ""
        changes = {}
        medic = 1 + (self.has("field_medic") or 0) / 100 if g.kind != "food" else \
            1 + (self.has("raw_appetite") or 0) / 100
        for pool, pct in restores.items():
            pct = pct * medic
            top = pools.maximum(c, pool)
            before = pools.current(c, pool)
            setattr(c, pool, min(top, before + top * pct / 100))
            changes[pool] = {"before": before, "after": getattr(c, pool)}
        if g.feeds:
            before = c.hunger
            needs.eat(c, g.feeds)
            changes["hunger"] = {"before": before, "after": c.hunger}
        if gift := self.gift_new(c, item):
            c.gift = gift
            if effects is not None:
                effects["gift"] = dict(c.gift)
            gave = ", ".join(k.replace("_", " ") for k in gift["mechanics"])
            console.note(f"The {item.origin.replace('_', ' ')}'s strength is in you until you sleep: {gave} (Symbiosis).")
            given = f"the {item.origin.replace('_', ' ')}'s gift of {gave} until sleep"
        if effects is not None:
            effects["pools"] = changes
        return pools.told_restored(c, changes, given)          # (f889) the measured change, never a claim of one

    def gift_new(self, c, item: Item) -> dict:
        """(f890) The gift a meal gives (world_perks.meal_gift), when it is another than the one held: only that is a change."""
        from engine import world_perks
        mechanics = world_perks.meal_gift(c, item)
        gift = {"family": item.origin, "mechanics": mechanics} if mechanics else {}
        return gift if gift != c.gift else {}

    def named_key(self, name: str) -> KeyItem | None:
        """(f1058) The kept thing of exactly this name, an article aside. Asked before the pack, whose search takes a badge of rank F for meat of rank F."""
        bare = lambda said: re.sub(r"^(?:the|my|a|an)\s+", "", (said or "").strip().lower())
        return next((k for k in self.player_of(self.acting).character.key_items if bare(k.name) == bare(name)), None)

    def find_key(self, item: str, line: str = "") -> KeyItem | None:
        """The acting character's key item the reader's item phrase names, its own name first (f1058), then ranked as doc 72 B1 ranks
        (engine/holding.py); with no item, the typed line read as before. None when none is."""
        from engine import holding
        if key := self.named_key(item):
            return key
        keys = holding.reach(self, self.acting, ("key",))
        if not item:
            # (f919) a whole line keeps any shared word until doc 72's B4 builds the owner's D9
            words = [w.rstrip("s") for w in line.lower().split() if w not in ("the", "my", "a", "an", "of")]
            best, score = None, 0
            for k in (r.thing for r in keys):
                hit = sum(1 for w in words if w and w in k.name.lower())
                if hit > score:
                    best, score = k, hit
            return best
        named = holding.keys_named(keys, item)
        found = holding.resolve(named, item)
        return found.ref.thing if found.ref else None

    def refuse_key(self, item: str, what: str, line: str = "", named=False) -> bool:
        """If the player names a key item for something key items can't do, say so. Returns True if refused. named: only by its own name."""
        key = self.named_key(item) if named else None if inv.find(self.pack, item or line) else self.find_key(item, line)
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
    def how_many(intent, held=None) -> int:
        """(f545's review) How many of a thing the player asks to hand over: the understanding's own count when it gives one, else a figure
        in the item's own words ("3 candles", "three candles"); 1 otherwise - never a figure the line says of something else ("the 2nd
        guard", "I paid twenty copper", "at ten bells"), nor one in the name of the thing `held` (f980: the Blade of Seven Stars)."""
        from engine import figures
        n = int(getattr(intent, "count", 1) or 1)
        if n > 1:
            return min(int(R["most_at_once"]), n)
        own = set(re.findall(r"[a-z]+", items.display_name(held).lower())) if held is not None else ()
        for w in re.findall(r"\d+|[a-z]+", re.sub(r"\s+x\d+\s*$", "", (intent.item or "").lower())):   # "draught x3" is what is carried
            k = int(w) if w.isdigit() else figures.WORD_NUM.get(w)
            if k and w not in own:
                return max(1, min(int(R["most_at_once"]), k))
        return 1

    @staticmethod
    def counted(item, n: int) -> str:
        """A thing handed over, as a person would say it: "a candle"'s name alone for one, "three candles" for more."""
        from engine import figures, items as _items
        from engine import quests
        name = _items.display_name(item)
        if n <= 1:
            return name
        good = inv.GOODS.get(item.good or "")
        if (good is not None and good.mass) or item.base == "raw_material":
            return f"some {name}"                                       # (f545's review) "some salt", "some raw iron"
        head, of, rest = name.partition(" of ")                         # "three tomes of the second circle"
        return f"{figures.in_words(n)} {head if head.endswith('s') else quests.plural(head)}{of}{rest}"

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

    def on_discard(self, intent, text: str) -> None:
        if self.held_off(intent, text):
            return
        named = holding.bind(self, self.acting, "discard", intent.item, self.step_words(intent, text), ("key",))     # (f1176) doc 72's D9
        if named.how == "denied":
            self.hold_off()
            return
        key = self.find_key(intent.item) if (intent.item or "").strip() else named.ref and named.ref.thing
        if not key:
            if thing := self.thing_meant(intent, text, "discard", ("hand", "pack"), "You don't have that."):
                self.on_drop(intent, text, chosen=thing)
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
        key = self.find_key(intent.item, text)
        thing = (f"{key.name} ({key.description})" if key else
                 (lambda i: f"{items.display_name(i)} ({items.summary(i)})" if i else "")(inv.find(self.pack, intent.item or text)))
        if not thing and npc and npc in self.present:
            told = re.sub(rf"^(?:her|him|them|{'|'.join(re.escape(w) for w in npc.name.lower().split())})\b ?(?:{'|'.join(re.escape(w) for w in npc.name.lower().split())})?", "", text.lower().partition(" show ")[2]).strip()
            thing = act_outcome.on_ones_body(intent.item, act.A["private_actions"]) or act_outcome.on_ones_body(intent.item and told, act.A["private_actions"])      # (f1172)
            thing = thing or self.shown_here(intent.item)
        if not thing:
            self.refuse("You don't have that to show.")
            return
        if not npc or npc not in self.present:
            if key and not intent.target:
                self.look_over(key)                                # (f1058)
                return
            self.narrate(f"The player takes out {thing} and looks it over.", text)
            return
        intent.target = npc.id
        intent.speech = (intent.speech.strip() + " " if intent.speech.strip() else "") + f"[They show you {thing}.]"
        self.on_talk(intent, text)

    def shown_here(self, phrase: str) -> str:
        """(f1180) What is no thing of the pack and is here all the same, for showing it: a pebble tipped out of a boot, by what the place remembers of it. "" for none."""
        said = " ".join(w for w in (phrase or "").lower().split() if w not in ("the", "a", "an", "my", "that", "this"))
        if one := next((o for o in objects.within_reach(self, self.acting) if said and {*said.split()} <= {*o.name.lower().split()}), None):
            return one.name
        return next((f"the {name}" for m in self.store.load_place(self.player_of(self.acting).location).marks if (name := m.partition(":")[0].strip().lower().removeprefix("the ")) == said), "")

    def look_over(self, key: KeyItem) -> None:
        """(f1058) A kept thing in the hand: what it is, and what stands written on it, word for word."""
        words = key.description or f"{cap_first(key.name)}."
        console.action_result(facts={"item": key.id, "consumer": None, "consumed": False})
        console.narrate(words)
        self.remember_receipt({"type": "narration", "text": words})
        self._wrote_turn = True

    # ---------- actions ----------

    def on_use(self, intent, text: str, *, lot_uid: str | None = None, item_words=False) -> None:
        player = self.player_of(self.acting)
        pack = player.character.inventory
        source_words = text
        if operation.current() is not None:
            self.store.require_current_pack(player)
        if lot_uid is not None:
            item = inv.by_uid(pack, lot_uid)
        else:
            if not item_words and self.held_off(intent, text):
                return
            if key := self.named_key(intent.item):
                self.look_over(key)                                # (f1058)
                return
            text = text if item_words else self.lot_words(intent, text, with_recipient=True)
            clause = text if item_words else self.lot_address(intent, text)[0]
            name, candidates = intent.item, pack
            bare_food = UNSPECIFIED_FOOD.fullmatch(clause)
            good = inv.GOODS.get(inv.is_good(name or ""))
            if bare_food or (name or "").strip().casefold() == "food" or (good and good.kind == "food"):
                candidates = [i for i in pack if i.good in inv.GOODS and inv.GOODS[i.good].kind == "food"]
                name = ""
            choice = self.picked_lot(intent, pack) or (inv.choose_lot(candidates, unambiguous=True) if bare_food else
                      inv.select_lot(candidates, name, clause=clause, world=self.world))
            if choice.refusal:
                self.ask_lot(choice, intent, source_words)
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
            console.action_result(facts={"item": item.uid if item else None, "consumer": None, "consumed": False})
            self.refuse("You have nothing like that you can use." if not item else f"{items.display_name(item)} can't be used like that.")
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
            if food or lot_uid is not None:
                intent = intent.model_copy(update={"count": 1})
            self.use_on(whom, item, intent, text)
            return
        g, c = inv.GOODS[item.good], player.character
        kept = ("use_kept" if not pools.restores_of(g) and not g.feeds
                else "" if g.feeds or pools.would_restore(c, g, bool(self.gift_new(c, item)))      # (f890, Q34) a thing eaten is never refused
                else "use_does_nothing")
        if kept:                                                   # (f890) a use that would change nothing is refused, nothing spent
            from engine import told
            console.action_result(facts={"item": item.uid, "consumer": None, "consumed": False})
            self.refuse(told.say(kept, self.store.meta.turn, thing=g.name))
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
        self.narrate(f"The player uses {items.display_name(used)} ({inv.GOODS[used.good].description}): {effect}.", text)      # (f889) what it changed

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

    def named_loose_lot(self, loose, stock, name, clause, choice):
        """(c273) An explicitly named loose object can share a word with several inventory lots."""
        if choice.qualified or choice.unavailable:
            return None
        for obj in loose:
            if (objects.same_thing(obj.name, name) and objects._head(obj.name) in objects._words(clause)
                    and not any(objects.same_thing(obj.name, it.name) for it in stock)):
                return obj
        return None

    def thing_meant(self, intent, text: str, kind: str, among: tuple[str, ...], missing: str) -> holding.Ref | None:
        """(f1176) The one thing in these stores the step's words choose, or None with the reason said."""
        if uid := getattr(intent, "_lot", ""):
            self.clear_lot()
            ref = next((r for r in holding.reach(self, self.acting, among) if r.store == "pack" and r.id == uid), None)
            if ref is None:
                self.refuse(missing)
            return ref
        if again := self.picked_lot(intent, self.player_of(self.acting).character.inventory):
            self.ask_lot(again, intent, text, missing)
            return None
        bound = holding.bind(self, self.acting, kind, intent.item, self.step_words(intent, text), among)
        if bound.refusal:
            self.ask_lot(bound.choice, intent, text)
        elif bound.how == "denied":
            self.hold_off()
        elif bound.ref is None:
            self.refuse(missing)
        return bound.ref

    def on_drop(self, intent, text: str, *, chosen: holding.Ref | None = None) -> None:
        """What the step names, set down where the character stands. `chosen`: the thing on_discard has already found."""
        missing = "You aren't carrying that."
        if chosen is None:
            if self.held_off(intent, text):
                return
            chosen = self.thing_meant(intent, text, "drop", ("hand", "pack", "key"), missing)
            if chosen is None:
                return
        if chosen.store == "key":
            self.refuse(f"{cap_first(chosen.name)} is a {'quest' if chosen.thing.kind == 'quest' else 'key'} item. You can't drop it.")
            return
        moved = holding.move(self, self.acting, chosen, "lying" if chosen.store == "hand" else "ground", n=max(1, intent.count))
        if moved.status == "none":
            self.refuse(missing)
            return
        if chosen.store == "pack":
            for piece in moved.things:
                self.salvage(piece)
            self.store.save_player(self.player_of(self.acting))
        what = " and ".join(row["facts"]["what"] for row in moved.rows)
        self.narrate(f"The player sets down {what} and leaves it here.", text)

    def on_pick_up(self, intent, text: str) -> None:
        here = self.player_of(self.acting).location
        ground, lying = inv.ground_items(self.store.load_place(here), self.minutes), objects.here(self.store, here, self.minutes)
        if self.held_off(intent, text, stock=ground):
            return
        clause, answered = self.lot_words(intent, text, stock=ground), self.picked_lot(intent, ground)
        if not clause and answered is None:
            self.refuse("I'm not sure what you meant. Could you say it another way?")
            return
        choice = answered or inv.select_lot(ground, intent.item, clause=clause, world=self.world, holder=inv.ground_names(self.world.places.get(here)))
        meant = None if answered else self.named_loose_lot(lying, ground, intent.item or clause, clause, choice)
        if not meant:
            if choice.refusal:
                self.ask_lot(choice, intent, text)
                return
            if choice.unavailable or choice.choices:
                self.refuse("You cannot find it in that spot.")
                return
            if not choice.item and self.coin_word(intent.item or text):     # (f384) loot coin goes straight to the purse
                self.refuse(f"There's no coin lying here. Any worth taking is already in your purse ({money.fmt(self.player.character.coins)}).")
                return
            meant = choice.item or objects.find(lying, intent.item or text)  # (f592) a thing lying here, made real by a ruling
        good = inv.is_good(intent.item or "")
        if meant:
            self.lift(meant, max(1, intent.count), text)
        elif good:                                           # (f677) one of the game's own goods, and none lies here: the engine says so
            from engine import told                          # (f680) in the good's own name, never the line's words
            self.refuse(told.say("none_here", self.store.meta.turn, thing=inv.good_name(good)))
        else:                                                # not an item the game keeps: an ordinary bit of the scenery is narrated, and kept nowhere
            from scenes import world_prompts as wp
            self.narrate(wp.SCENERY_PICKUP.format(thing=(intent.item or "it").strip()), text)

    def lift(self, thing, n: int, text: str) -> None:
        """(f1177) `n` of a pile, or a loose thing, moved from where it lies: a thing that is no good of the game goes to the hand."""
        pile = isinstance(thing, Item)
        if not pile:
            objects.number(self.store, thing)
        ref = next(r for r in holding.reach(self, self.acting, ("ground" if pile else "lying",)) if r.id == (thing.uid if pile else thing.ref))
        to = "pack" if pile or inv.is_good(ref.name) in inv.GOODS else "hand"
        got = holding.move(self, self.acting, ref, to, n=n, room=self.pack_slots())
        if got.delivered:
            what = got.rows[0]["facts"]["what"] if pile else ref.name
            self.narrate(f"The player picks up {what}{' and carries it' if to == 'hand' else ''}.", text)
            return
        operation.not_done(f"nothing picked up: {got.why}")         # (f1177) never told as done; for no room, its row says why
        self.failed(self.acting, why=got.why)                       # (f839) not got: its mark on the turn's record
        if got.why == "heavy":
            self.narrate(f"The player tries to lift {ref.name}, but it is far too heavy to carry off; it stays where it lies.", text)
        elif got.why == "full":
            held = ", ".join(o.name for o in objects.carried(self.store, self.acting))
            self.narrate(f"The player's hands are already full ({held}); {ref.name} stays where it lies.", text)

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
            purse.move(c, -amount, "gift", to=m["id"], say=f"The player has handed {first} {money.words(amount)}, to keep.")   # (f804) the amount told
            console.ledger(f"Gave {first} {money.fmt(amount)}. Purse: {money.fmt(c.coins)}")
            rules.remember(m, day, f"The player gave me {money.words(amount)}.", 2)
            what, used = "some coin", False
        else:
            if held is None:
                choice = self.lot_for_action(c.inventory, intent, text, unambiguous=True)
                held = choice.item
                if held is None:
                    self.ask_lot(choice, intent, text, "You aren't carrying that.")
                    return
            if not self.lot_recipient(intent, text, f"hire:{m['id']}"):
                self.refuse("Kept.")
                return
            n = self.how_many(intent, held)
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
            ledger.add("given", to=m["id"], **receipt, say=f"The player has handed {first} {what}" + (", and they use it at once." if used else ", to keep."))
        self.narrate(f"The player hands {first} {what}." + (f" {first} uses it at once." if used else ""), text)

    def on_give(self, intent, text: str, *, confirmed_use=False, selected=None) -> None:
        if selected is None and self.held_off(intent, text):
            return
        if getattr(intent, "target", "").startswith("fallen:"):
            intent._stock_gift = True
            choice = self.lot_for_action(self.player_of(self.acting).character.inventory, intent, text)
            if choice.refusal:
                self.ask_lot(choice, intent, text)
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
                self.ask_lot(choice, intent, text)
                return
            if not self.contract_asks(intent, text, f"hire:{hire['id']}", hire["name"], selected=choice.item):
                self.give_to_hire(hire, intent, text, held=choice.item)
            return
        npc = next((n for n in self.present if n.id == intent.target), None) or \
            (self.partner if self.partner in self.present else None)
        if not npc:
            key = self.find_key(intent.item, text)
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
                self.ask_lot(choice, intent, text, "Kept.")
                return
            selected = choice.item
        if self.coin_word(named) and selected is None:
            self.pay_with_coins(intent, text, npc)
            return
        key = None if selected else self.find_key(intent.item, self.lot_clause(intent, text))
        if key and not self.delivers(self.acting, npc, key):   # (f845) a key item is shown to anyone it is not meant for, never lost on a word
            intent.kind, intent.target = "show", npc.id
            self.on_show(intent, text)
            return
        if key:
            c = self.player.character
            c.key_items.remove(key)
            operation.transfer(self.acting, "out", key.name)
            from engine import reply as reply_rules
            ledger.add("given", of=self.acting, to=npc.id, item=key.id, count=1, told=True,   # (f910) the one it was meant for reads it as decided
                       say=reply_rules.R["owed"]["delivered"].format(name=npc.label(self.acting), item=key.name))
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
        n = 1 if using else self.how_many(intent, selected)
        delivery_job = self.surrender_job(to, selected, n) if pays and ready and not using else None
        if delivery_job is not None:
            from scenes.custody_give import Gift
            intent.target = to
            delivery = Gift(self.acting, self.player_of(self.acting).location, to, selected.uid, n, str(delivery_job["id"]))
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
        if not yes:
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
        if held is None:
            choice = self.lot_for_action(pack, intent, text, unambiguous=True)
            if choice.item is None:
                self.ask_lot(choice, intent, text, "You aren't carrying that.")
                return
            held = choice.item
        n = self.how_many(intent, held)
        if not confirmed:
            from scenes import custody_give
            said = getattr(intent, "_both_said", "") or (text if getattr(intent, "_lot", "") else self.last_text) or text
            if not custody_give.authorized(self, said, npc, items.display_name(held), n):
                self.refuse("Kept.")
                return
        moved = inv.move_lots(pack, npc.possessions, held.uid, n, R["pack_slots"])
        if not moved:
            self.refuse("Kept.")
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
        ledger.add("given", of=who, to=npc.id, item=item.uid, count=n, lots=[i.uid for i in moved],    # (f910) every gift that stands, any route
                   say=f"The player gave {self.counted(item, n)} to {npc.label(who)}.", told=True)
        console.ledger(f"Gave {inv.label(item, origin=True)} to {npc.label(who)}.")
        intent.target = npc.id
        intent.speech = (intent.speech.strip() + " " if intent.speech.strip() else "") + f"[They hand you {self.counted(item, n)}, asking nothing for it.]"
        if confirmed or player.quests:
            self.on_talk(intent, text, answer_only=True)
        else:
            self.on_talk(intent, text)

    def on_store(self, intent, text: str) -> None:
        if self.held_off(intent, text) or self.refuse_key(intent.item, "store", named=True):
            return
        player = self.player_of(self.acting)
        pack = player.character.inventory
        clause = self.lot_words(intent, text)
        choice = self.picked_lot(intent, pack) or inv.select_lot(pack, intent.item, clause=clause, world=self.world)
        if not choice.item and not choice.refusal and self.refuse_key(intent.item, "store", clause):
            return
        if not self.can_store():
            self.refuse("There's no item box here.")
            return
        if choice.refusal:
            self.ask_lot(choice, intent, text)
            return
        pieces = inv.take_pieces(pack, choice.item, max(1, intent.count or 99)) if choice.item else []
        if not pieces:
            self.refuse("You aren't carrying that.")
            return
        item = inv.as_one(pieces)
        kept = [left for piece in pieces if (left := inv.add(player.stash, piece, self.stash_cap()))]
        leftover = inv.as_one(kept) if kept else None
        if leftover:
            for piece in kept:
                inv.add(pack, piece, len(pack) + piece.quantity)     # (f982) back where it came from, whatever the pack's limit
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
        clause = self.lot_words(intent, text)
        choice = self.picked_lot(intent, player.stash) or inv.select_lot(player.stash, intent.item, clause=clause, world=self.world, holder=inv.STASH_NAMES)
        held = inv.select_lot(player.character.inventory, intent.item, clause=clause, world=self.world).item if intent.item else None
        if held is not None and not choice.item and not choice.refusal:
            console.note(f"{cap_first(inv.label(held))} is already in your pack.")     # (f429) "I pocket the wand" just picked up: a yes
            return
        if not self.can_store():
            self.refuse("There's no item box here.")
            return
        if choice.refusal:
            self.ask_lot(choice, intent, text)
            return
        pieces = inv.take_pieces(player.stash, choice.item, max(1, intent.count or 99)) if choice.item else []
        if not pieces:
            self.refuse("That isn't in your item box.")
            return
        kept = [s.kept for piece in pieces if (s := self.to_pack(piece)).kept]
        self.store.save_player(player)
        if kept:
            console.ledger(f"Took from the item box: {inv.label(inv.as_one(kept), origin=True)}.")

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
        if getattr(intent, "seek", "") and not self.forage_knows(intent.seek):
            if not self.forage_meeting():                  # (f882) Q9: rolled first, as gathering's is; a meeting stops the act
                self.rule_on_sought(intent, text)          # (f882) dry wood, mushrooms, moss: ruled on, never other plants
            return
        biome = self.place.biome
        herbs = [g for g in inv.GOODS.values() if biome in g.grows_in]
        want = self.plant_sought(getattr(intent, "seek", "") or "")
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
            self.refuse(f"You don't know how to make that. You can make: {names}.")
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

    @staticmethod
    def order_sum(item, own_material: bool) -> float:
        """(f1232) An order before anyone's perks: the labor, a share of a common one's worth, and the material when the crafter supplies it."""
        common_value = items.price(item.model_copy(update={"rarity": "common"}))
        materials_cost = 0 if own_material else crafting.units_for(items.base_of(item)) * items.price(crafting.unworked(item))
        return common_value * crafting.RULES["commission_labor"] + materials_cost

    def order_price(self, actor_id: str, item, own_material: bool) -> int:
        """(f972) What a crafter asks this character for making this piece, from the character's material or the crafter's: one sum for
        the charge (on_commission) and for the most the piece sells for (least_cost), so the two cannot drift apart."""
        c = self.player_of(actor_id).character
        haggle = 1 - (crafting.mechanic(c, "haggler") + crafting.mechanic(c, "commission_broker")) / 100
        return round(self.order_sum(item, own_material) * haggle)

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
        item.source = inv.MADE_TO_ORDER
        price = self.order_price(self.acting, item, bool(use_own))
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
                console.note(f"  {x['name']}: {x['total_text']} (from {x['buyer_name']})" + (f". {x['note']}" if x["note"] else ""))   # (f973)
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
        if self.held_off(intent, text) or self.refuse_key(intent.item, "sell", named=True):
            return
        clause = self.lot_words(intent, text)
        choice = self.picked_lot(intent, self.player_of(self.acting).character.inventory) or self.sale_selection(self.acting, intent.item, clause=clause)
        if choice.refusal:
            self.ask_lot(choice, intent, text)
            return
        item = choice.item
        if not item:
            if self.refuse_key(intent.item, "sell", clause):
                return
            worn = equipment.find(self.player_of(self.acting).character, intent.item or clause, "equipped")
            self.refuse(f"{cap_first(items.display_name(worn))} is equipped. Unequip it first." if worn else "You aren't carrying that.")
            return
        count, buyer = max(1, intent.count), intent.target or ""
        plain = self.reading_is_simple(intent, item, text)               # (f878) kept with "who buys?" when it asks
        bound = self.bind_sale(self.acting, item.uid, count, buyer, text,
                               ask_data={"simple": plain, "asked_in": intent._asked_in or (self.input_count[0] if self.input_count else None)})
        if bound is None:
            return
        if self.sale_is_simple(intent, bound, text):
            self.settle_sale(self.acting, item.uid, count, buyer, text)    # (f822) the one function
        else:
            self.propose_sale(self.acting, intent, bound, text, asked_in=intent._asked_in)   # (f878) the exact deal shown before anything moves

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
        if questions.yes_no(text) is False:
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
