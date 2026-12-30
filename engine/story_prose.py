"""(f1191) What a passage tells as already done, held against what the engine recorded (docs/design/40 step 1; 42 rows 4b to 4d).

read() takes the passage and the record of its moment and gives the finds: `contradicts` when the record holds otherwise, `unbacked` when it
holds nothing of it either way, each with its kind (coin, item, count, creature, step), who, the thing and the words. No model is asked. It
counts only: nothing here changes what a player is shown (llm/passage_checks.py story).

The record: {"player_line", "rows": the turn's rows (engine/ledger.py), "moves": [{"flow": in|out|left, "what", "count"}], "pack": names or
None when it is not known, "fight": None or {"over", "foes": [{"name", "state"}], "allies"}, "scene": facts}. A state is standing, dead, fled,
yielded or down.

How a passage is read: someone's spoken words are taken out, for a person may say what they like of the past, of others and of plans. In
what is left, a thing changing hands is a verb of handing, taking, stowing or dropping, with who does it, the thing, and where it goes. A
verb's own form says who does it: "you press", "she presses". What is tried, wished for or denied is no claim. A claim is then looked for in
the record, and what the record already holds in the player's hands is theirs to handle."""
from __future__ import annotations

import re
from dataclasses import dataclass, replace

from engine import hygiene, money, objects, outcome_prose, wages


def _any(words: str) -> str:
    return "(?:" + "|".join(sorted(words.split(), key=len, reverse=True)) + ")"


# ---- verbs: the plain form (what "you" do) and the others
_IRREGULAR = {"give": "gave given", "take": "took taken", "set": "set", "lay": "laid", "put": "put", "slide": "slid", "sweep": "swept", "find": "found",
              "let": "let", "throw": "threw thrown", "catch": "caught", "dig": "dug", "fling": "flung", "leave": "left", "buy": "bought",
              "thrust": "thrust", "draw": "drew drawn", "hide": "hid hidden", "win": "won", "get": "got", "drink": "drank drunk", "eat": "ate eaten",
              "wear": "wore worn", "pay": "paid", "hold": "held", "feed": "fed", "bring": "brought", "spend": "spent"}
_DOUBLED = {"slip", "drop", "set", "put", "grab", "win", "let", "dig", "get", "snap", "plop", "sip", "strap", "cram", "rub", "wrap", "tip", "snag", "pin"}


def _forms(verb: str) -> dict[str, str]:
    """{a form of the verb: whose it is}: you (the plain form), other (the s form), past, ing."""
    stem = verb[:-1] if verb.endswith("e") else verb + verb[-1] if verb in _DOUBLED else verb
    es = verb + "es" if re.search(r"(?:s|sh|ch|x|z)$", verb) else verb[:-1] + "ies" if re.search(r"[^aeiou]y$", verb) else verb + "s"
    past = _IRREGULAR.get(verb) or (verb[:-1] + "ied" if es.endswith("ies") and verb.endswith("y") else stem + "ed")
    return {**{p: "past" for p in past.split()}, stem + "ing": "ing", es: "other", verb: "you"}


GIVE = ("hand give pass press toss throw slide push shove nudge drop place set lay put thrust fling lob slip tuck deposit plant serve deliver return "
        "count shovel plop pour tip bring")
STOW = ("tuck stow slide slip stuff shove push pack put place drop haul heave gather sweep guide cram pocket load store stash toss sling shovel scoop "
        "secure add wedge pull settle hide fit ease lift retrieve pour shake tip collect snap hook wrap work press nestle bundle lower return stack jam squeeze bury")
LIFT = "grasp take pull pluck extract retrieve scoop pick find unearth gather collect grab snatch claim recover uncover dig lift fish seize receive accept catch buy win earn pocket"
TAKE = "take accept collect receive gather sweep pull pluck grab snatch claim lift pocket catch scoop pinch buy seize hold tuck slip"
DROP = "drop set place lay put leave toss throw lower rest abandon discard let ease fling"
_USE = "drink sip swallow eat chew bite drain down gulp swig quaff"
_WEAR = "strap buckle don wear fasten pull slip tighten cinch tie clasp put"
_CLASS = {"give": GIVE, "stow": STOW, "lift": LIFT, "take": TAKE, "drop": DROP, "use": _USE, "wear": _WEAR}
_VERBS: dict[str, tuple[str, str]] = {}
for _v in dict.fromkeys(" ".join(_CLASS.values()).split()):
    for _form, _whose in _forms(_v).items():
        _VERBS.setdefault(_form, (_v, _whose))
_VERBS.update({"left": ("leave", "past"), "set": ("set", "you"), "put": ("put", "you"), "let": ("let", "you")})
_IS = {k: set(v.split()) for k, v in _CLASS.items()}
_VERB = re.compile(rf"\b({_any(' '.join(_VERBS))})\b(?!['-])")

# ---- where a thing goes
_HAND = _any("hand hands palm palms fingers fingertips grip grasp lap reach direction fist fists way")
_NEAR = _any("chest side shoulder arm arms feet stomach")
_BAG = _any("pack bag satchel belt pouch purse pocket pockets kit gear tunic clothes glove gloves cloak knapsack rucksack sack backpack coat sleeve "
            "belongings supplies boot sash vest jacket")
_WORDS = r"(?:[\w'-]+\s+){0,2}"
_TO = r"(?:to|toward|towards|into|in|onto|on|across|over|before|beside|against|at|inside|within|upon|near)"
_TO_YOU = re.compile(rf"\b{_TO}\s+(?:you\b(?!')|your\s+{_WORDS}(?:{_HAND}|{_BAG})\b)|\b(?:to|toward|towards|into|against|beside|before)\s+your\s+{_NEAR}\b|\bin front of you\b|\binto yours\b|\byour way\b"
                     r"|\bwithin (?:your )?(?:easy )?reach\b|\b(?:meets|reaches|finds) your (?:\w+ )?(?:hands?|palms?|fingers)\b")
_INTO_BAG = re.compile(rf"\b(?:into|in|inside|within|to|beneath|under|past|against|onto|on|between|among|alongside|with|through)\s+"
                       rf"(?:(?:the|a|an)\s+(?:[\w'-]+\s+){{1,3}}(?:of|in|inside|within|on|at)\s+)?(?:your|the)\s+{_WORDS}{_BAG}\b")
_AWAY = re.compile(r"^\s*(?:[\w'-]+\s+){0,7}?away\b(?!\s+from)")
_FROM_YOU = re.compile(rf"\b(?:from|off|out of)\s+(?:you\b(?!')|(?:between |around |within )?your\s+{_WORDS}(?:{_HAND}|{_BAG}|shoulders?|side|back|arms?)\b)"
                       r"|\byour (?:own )?(?:palm|hand|grip|fingers)\b")
_GROUND = re.compile(rf"\b(?:on|onto|to|into|in|upon|against|at|among|beside|near|between|amid|down|over|under|beneath)\s+(?:the|a|an|your|some|this|that)?\s*"
                     rf"(?:[\w'-]+\s+){{0,3}}{_any('ground dirt floor floorboards earth mud grass soil stone stones cobbles cobblestones table counter bench tabletop countertop bartop roots leaves mulch road snow sand feet boots moss silt bar desk boards grate rock rocks planks')}\b")
_TO_OTHER = re.compile(rf"\b(?:to|toward|towards|into|onto|on|across|over|in|before)\s+(?:(?:his|her|their|the|a|an|[\w-]+(?:\s[\w-]+)?'s?)\s+{_WORDS}"
                       rf"(?:{_HAND}|counter|bar|table|wood|desk|stall|countertop|apron|{_any('woman man girl boy clerk smith merchant innkeeper host scribe herbalist baker keeper trader guard')})|him\b|her\b|them\b|[\w-]+(?:\s[\w-]+)?'s\b)")

# ---- a clause and what stops it from being a claim
_SENTENCE = re.compile(r"(?<=[.!?;:|])\s+|\n+|\|")
_BREAK = re.compile(r"[,;:|]|\s(?:as|while|before|until|but|when|where|then|so|because|after|which|who|that|yet|though|once|if)\s"
                    r"|\sand\s(?!(?:a|an|the|some|your|his|her|its|their|both|[a-z]+teen|" + "|".join(wages.SMALL_NUMBERS) + r"|\d+)\s)")
_PREP = re.compile(r"\b(?:to|toward|towards|into|in|onto|on|across|over|from|off|out|inside|within|upon|at|against|between|among|beside|before|near|under|"
                   r"beneath|behind|with|alongside|along|through|past|around|by|for|beyond|down|up|away|back|deep|deeper|amid|atop|without|despite|during|home|your way)\b")
_TRIED = re.compile(outcome_prose._UNSETTLED.pattern + r"|\b(?:as if|as though|no|nothing|neither|refus\w+|offer\w*|intend\w*|meant|ready to|about to|"
                    r"prepar\w+|wait\w* (?:to|for)|want\w*|hop\w+ to|instead of|seem\w*|like)\b", re.I)
_NOT_SUBJECT = _any("to toward towards at for with from of over beside behind around before between near past against on upon by gives hands passes "
                    "tosses offers tells shows watches lets leaves helps gave handed")
_WHO = re.compile(rf"(?<![\w'])(?:(?P<you>(?<!to )(?:you))|(?P<other>she|he|they|it|the [\w-]+(?: [\w-]+)?|[A-Z][a-z]+(?: [A-Z][a-z]+)?))(?!')\b")

# ---- the names of things
_DET = r"(?:the|a|an|your|some|this|that|his|her|its|their|both|another|one|each|every|any|several|many|few|those|these)"
_COIN_WORD = re.compile(r"\b(?:coins?(?!-)|coppers|silvers|pennies|penny|payment|currency|money|(?:copper|silver|gold|brass|metal|heavy)\s+(?:coins?|pieces?|bits?|coinage)"
                        r"|(?:\d+|" + "|".join([*wages.SMALL_NUMBERS, *wages.TENS]) + r")\s+(?:copper|silver|gold)(?:s|\b)(?!\s+(?!(?:down|across|over|onto|into|from|each|apiece|with|then|more|back|toward|towards|against|before|while|when|that)\b)[a-z]{4,}))\b")
_KIN = [set(x.split()) for x in (
    "hide pelt skin fur", "meat flesh haunch venison", "wood timber branch log firewood kindling stick", "sword longsword shortsword blade greatsword broadsword",
    "draught potion flask vial tonic bottle drink liquid medicine", "meal stew soup broth pottage food supper dinner bowl plate breakfast",
    "ale beer cider wine mead mug tankard cup drink", "bandage linen cloth dressing wrap wrapping strip", "candle taper wax", "torch light",
    "ration bread loaf food jerky", "paper parchment contract letter page sheet note scroll document", "badge token disc disk emblem medallion insignia",
    "staff quarterstaff stick", "rope cord line twine hemp coil", "knife dagger blade", "bow longbow shortbow crossbow weapon", "carving figure figurine statuette wood",
    "jar pot vessel urn", "belt strap buckle sash", "shield buckler", "bag sack satchel", "gem stone jewel", "axe hatchet greataxe", "pin peg dowel", "arrow shaft bolt")]
_KINDS = {"herb": "herb plant sprig leaf leaves petal stem root bulb clove stalk flower forage grass", "food": "food meal"}
_GENERIC = set("bundle item object thing package parcel good goods find haul load prize trinket gear supply supplies belongings piece remain remains rest "
               "content purchase it them one weight wrap weapon container vessel gift treasure spoil spoils lot stuff ware wares material".split())
_LOOK = set("copper silver gold bronze iron steel wooden small large heavy little big old new worn thick thin rough smooth cold warm wet damp dry dried raw "
            "fresh clean single simple plain dark pale long short green red black white grey gray brown".split())
_BODY = set(("hand palm finger arm head eye foot leg shoulder back face knee thumb wrist chest gaze breath weight grip attention boot heel hip elbow "
             "voice stance body look word nod smile glance focus pressure name question brow jaw chin lip frame balance posture fist strength force step "
             "tip edge point blow strike effort sigh gesture nail beard hair cheek belly side mind moment time place position pace path way distance "
             "heart limb skin throat lung mouth ear neck waist sense attention shove pat squeeze tap clap kiss slap hug wink shrug salute answer reply "
             "glare stare grin clip thump nudge bump request thigh flank rib collarbone collar bone soul signature torso skull spine temple ankle calf "
             "chill pain warmth heat air blood life ache sting venom space seat shadow light momentum ounce focu fall descent balance vitality energy "
             "power magic scent smell sound silence noise sway hold leave turn shape sight reflection sheen gleam dust smoke moisture rain wind center bulk "
             "tension splash mud dirt grit silt grime gravity wave companion friend").split())
_HOW = re.compile(r"(?:^|\s)(?:\w+wards?|\w+ways|still|firm|steady|tight|hard|harder|just|further|farther|closer|together|apart|aside|loose|free|clear|flat|ready|aloft|enough"
                  r"|low|high|wide|short|next|more|less|naught|nothing|yours|limp|\w+ly)$")


def _bodily(thing: str) -> bool:
    """What cannot change hands: a part of a body, a blow, a sense, the weather; by the noun the words end in, and by what it is "of"."""
    if re.search(r"\b(?:pair of|rawhide|hide|leather|new|fur|wool|iron|copper|bronze|steel)\b.*\bboots?$", thing) and not re.match(r"(?:your|his|her|their|its)\b", thing):
        return False
    return any(objects._head(part) in _BODY for part in thing.split(" of "))


def _stems(text: str) -> set[str]:
    return objects._words(text)


def _kin(word: str) -> set[str]:
    return set().union({word}, *(g for g in _KIN if word in g))


def _herbs() -> dict[str, set[str]]:
    from engine import inventory
    return {next(iter(_stems(g.name.split()[-1]))): {w.rstrip("s") for w in _KINDS[g.kind].split()} for g in inventory.GOODS.values() if g.kind in _KINDS}


def _same(told: str, name: str) -> bool:
    """Whether the words of a passage can be this thing of the record: the kind of thing it is, by one of its names or a near one."""
    a, b = objects._head(told), objects._head(name)
    return bool(b) and bool(_stems(told) & (_kin(b) | _herbs().get(b, set())) or a and _kin(a) & _stems(name))


_EVERYDAY = set("petition badge token parchment nail nails needle thread hammer tongs chisel saw pliers hook hooks comb mirror bell drum lute fiddle flute dice cards quill ink inkpot pen soap towel rag kerchief handkerchief stockings mittens "
                "slippers slipper vest breeches gown shawl hood mask lantern lanterns lamp lamps apple apples pear pears plum plums onion onions carrot carrots turnip turnips egg eggs cheese sausage sausages ham bacon cake cakes tart bun buns honey salt spice spices butter milk nuts berries mushrooms "
                "snare trap net spade shovel pail horseshoe buckle beads necklace bracelet pendant amulet locket earring brooch goblet chalice idol tunic shirt trousers robe dress hat cap scarf coat apron boot boots glove gloves sandals shoes sock socks tray jug pan kettle carving charm pin brush key letter note map scroll book ledger ring cup mug bowl plate spoon fork flask lantern lamp candle box basket bucket sack blanket cloak "
                "hat boot glove tool hammer nail needle thread pen quill ink coin rock pebble feather bone tooth claw fang shell flower berry mushroom apple "
                "cheese egg fish meat bread pie cake honey tea water milk broth ale wine cider mead spirit brandy pendant necklace locket bracelet brooch "
                "charm trinket token vial phial bottle bandages herbs charcoal coal ember pelts pelt hides twig wreath doll toy whistle flute drum bell mirror comb brush soap rag towel scarf shirt cap tunic trouser apron chain lock hook "
                "wire glass shard crystal gem idol statuette seed root bark moss resin powder salt spice sugar oil wax soap dagger satchel pouch purse".split())


_SOME_OF = re.compile(r"\b(?:package|parcel|packet|sprig|leaf|leave|bunch|bale|chunk|strip|roll|coil|piece|slice|pair|bundle|handful|length|scrap|cup|mug|bowl|jar|flask|bottle|sack|bag|loaf|wedge|hunk|stick|sheet|fold|bolt|armful|pile|set|spool|ball|skein|lump|bit)s? of ")


def _portable(told: str) -> bool:
    return _one_portable(told) or bool(m := _SOME_OF.search(told)) and _one_portable(told[m.end():])


def _one_portable(told: str) -> bool:
    """Whether the words name a thing somebody can carry off, by the game's own things and everyday ones; what is fixed or too heavy is none."""
    from engine import inventory, items
    head = objects._head(told)
    if not head or head in _GENERIC or head in objects._words(" ".join(objects.O["tags"]["heavy"])) or _bodily(told):
        return False
    return head in _EVERYDAY or any(head in g for g in (*_KIN, *_herbs().values())) or any(head == objects._head(n) for n in (*(g.name for g in inventory.GOODS.values()),
                                                                                                    *(b.name for b in items.CATALOG.values())))


def _generic(told: str) -> bool:
    said = _stems(told) - _LOOK - {*wages.SMALL_NUMBERS, "both", "your", "his", "her", "its", "their", "other", "another", "each", "every", "all", "few", "several"}
    return not said or bool(said & _GENERIC) and not said - _GENERIC - {"wrapped", "remaining"}


def _coin(told: str) -> bool:
    return bool(_COIN_WORD.search(told)) and not re.search(r"\bpouch|\bpurse", told) or bool(re.search(r"\b(?:pouch|purse) of coins?\b", told))


def _number(words: str) -> int | None:
    """The number a phrase gives of its thing: three hides, both coils, a pair of boots. None when it gives none, 3 at least for several."""
    m = re.match(rf"\s*(?:(?:the|your|all|another|these|those|remaining|other|some|about|only|just|a total of|what remains)\s+)*"
                 rf"(\d+|both|a pair of|a couple of|a dozen|several|{'|'.join(list(wages.SMALL_NUMBERS)[1:])})\b", words.lower())
    if not m:
        return None
    w = m[1]
    return int(w) if w.isdigit() else {"both": 2, "a pair of": 2, "a couple of": 2, "a dozen": 12, "several": SEVERAL}.get(w) or wages.SMALL_NUMBERS[w]


SEVERAL = -3                   # more than one, no telling how many


def _sum(words: str) -> int:
    """The coin a phrase names, in the smallest coin; 0 when it names no metal."""
    total = 0
    for unit, tens, ones, coin in wages.COIN_COUNT.findall(words.lower().replace("coppers", "copper")):
        n = wages.TENS[tens] + wages.SMALL_NUMBERS.get(ones, 0) if tens else int(unit) if unit.isdigit() else wages.SMALL_NUMBERS.get(unit, 1)
        total += n * money.to_smallest(**{coin: 1})
    if not total and (m := re.search(r"\b(?:the|that|your|this) (copper|silver|gold) (?:coin|piece)\b", words.lower())):
        total = money.to_smallest(**{m[1]: 1})
    return total


# ---- a passage's parts
_ADJ = rf"(?:{'|'.join(sorted(_LOOK, key=len, reverse=True))}|dull|crude|squat|round|square|broad|narrow|soft|hard|sharp|blunt|bright|coarse|fine|flat|deep|tall|slim|stout|odd|plump|ripe|[a-z-]{{2,}}(?:ed|[^l]y|en|ish|ous|less|ful))"
_TWO_LOOKS = re.compile(rf"\b((?:a|an|the|his|her|its|your|their|of|some)\s+(?:[a-z-]+ of )?{_ADJ}),(?=\s+{_ADJ}\s+[a-z])")


def _told(text: str) -> tuple[list[str], list[str]]:
    """(the narration's sentences, the spoken ones)."""
    text = _TWO_LOOKS.sub(r"\1", text)                                     # "a heavy, dented kettle" is one thing
    t = re.sub(r"\[[\s/\[]*h\d+[\s\]]*", " ", text or "").replace("\\n", "\n").replace("_", " ")
    t = hygiene.LONE_BREAK.sub(" ", t).replace("’", "'").replace("‘", "'")
    spoken = [q.strip("\"“” ") for q in hygiene.QUOTED.findall(t)]
    t = hygiene.undash(hygiene.QUOTED.sub(" | ", t), count=False)
    return [s.strip() for s in _SENTENCE.split(t) if s and s.strip(" .|")], [s for q in spoken for s in re.split(r"(?<=[.!?])\s+", q) if s]


@dataclass
class Claim:
    flow: str                  # in, out, left, use, wear
    thing: str                 # the words for it
    who: str                   # you, or whoever does it
    words: str                 # the sentence
    before: str = ""           # the sentence before it: what "it" is
    firm: bool = True          # goes into the pack, or changes hands: not only handled
    lying: bool = False        # told as being there, not as going there: "two candles lie in your pack"


_LED = re.compile(r"(?:^|\b(?:you|they|and|then|or|but|also|now|both|all|[a-z]+ly)|[,;:|])\s*$")
_YOURS = re.compile(r"\byour\s+(?:[\w-]+\s+)?(?:hands?|fingers?|grip|palms?|arms?)\b(?=[^,;:|]*$)", re.I)


def _subject(before: str, whose: str) -> str:
    """Who does it: the verb's own form, or the last one named as doing something. '' when nobody does: "one hand resting" is no deed."""
    if whose == "you":
        near = re.findall(r"\b(?:you|they)\b(?!')", before, re.I) if _LED.search(before.lower()) else []
        return near[-1] if near else "you" if near == [] and _LED.search(before.lower()) and _YOURS.search(before) else ""
    if _YOURS.search(before):
        return "you"
    if whose == "ing" and re.match(r"\s*your\s+(?:[\w-]+\s+)?(?:hands?|fingers?|grip|palms?|arms?)\b", re.split(r"\b(?:as|while)\b", before)[-1], re.I):
        return "you"                                                       # "your hands close on the jar, lifting it"
    last = ""
    for m in _WHO.finditer(before):
        if re.search(rf"\b{_NOT_SUBJECT}\s+$", before[:m.start()].lower()) or m[0].endswith(" of") or re.match(r"\s+of\b", before[m.end():]) and re.search(r"\byou\b", before[:m.start()].lower()):
            continue
        last = m[0]
    if whose == "other":
        return last if last.lower() != "you" else "it"
    return last or "it"


def _claims(sentence: str, before: str) -> list[Claim]:
    out = []
    if sentence.rstrip().endswith("?"):
        return out
    low = re.sub(r"\b(to|toward|towards|for|before) ([A-Z][a-z]+(?: [A-Z][a-z]+)?)\b(?!')", lambda m: f"{m[1]} " + "them".ljust(len(m[2])), sentence).lower()
    low = re.sub(r"\bmanages? to\b|\bmanaged to\b", lambda m: "now".ljust(len(m[0])), low)      # "you manage to pack it" is done
    for m in _VERB.finditer(low):
        verb, whose = _VERBS[m[1]]
        head = low[:m.start()]
        cut = max([x.end() for x in _BREAK.finditer(head)] or [0])
        if whose == "you" and re.search(r"\b(?:to|the|a|an|your|his|her|their|of|its|with|in)\s+$", head):
            continue                                                       # "to hand it over" is no deed yet; "a drop" is no verb
        if re.search(r"\b(?:the|a|an|your|his|her|their|its|of)\s+$", head):
            continue
        if _TRIED.search(head[cut:]) or re.search(r"\b(?:is|are|was|were|be|being|been|sits|lies|remains)\s+(?:\w+ly\s+)?$", head) and whose == "past":
            continue
        after = low[m.end():]
        stop = _BREAK.search(after)
        clause = after[:stop.start()] if stop else after.rstrip(" .!;:")
        if re.match(r"\s*(?:\w+\s+){0,3}(?:back|again)\s*$|\s*(?:it|them|both|all of it) (?:\w+ly )?back (?:to|toward|towards|into|in|across|at) (?:you\b|your\b)", clause) or re.search(r"\b(?:only|nothing|no)\b", clause[:12]):
            continue
        if whose == "other" and re.search(rf"\b(?:{'|'.join(wages.SMALL_NUMBERS)}|both|several|few|some|many)\s+(?:[\w-]+\s+){{0,2}}$", head[cut:]):
            continue                                                       # "two wrapped packs"
        who = _subject(sentence[:m.start()], whose)
        if not who or re.search(r"\bfor (?:your signature|you to (?:see|read|sign|look|study|inspect))\b|\bto sign\b", after):
            continue                                                       # shown, not given
        yours = who.lower() == "you"
        out += [each for c in _one(verb, clause, who, yours, sentence, before, after) for each in _each(c, after)]
    return out + _moves_itself(sentence, before) + _ends_up(sentence, before) + _ends_with_them(sentence, before) + _other_ways(sentence, before)


def _each(c: Claim, after: str) -> list[Claim]:
    """A claim for every thing told of together: "three portions of meat and a hide, along with the shortsword"."""
    first, *more = _JOINED.split(c.thing)
    more += [m["thing"] for m in _WITH.finditer(after.split(" while ")[0]) if m["thing"] not in c.thing]
    more = [t.strip() for t in more if t.strip() and not _bodily(t) and not t.strip().startswith("your ")]
    return [replace(c, thing=_noun(first.strip() or c.thing)), *(replace(c, thing=_noun(t)) for t in more)]


def _noun(told: str) -> str:
    """The thing without what was done to it after its name: "a torch draped" (in soot) is a torch."""
    words = told.split()
    if cut := re.match(r"(.+?) (?:where|that|which|who|when)\b", told):
        told = cut[1]
        words = told.split()
    while len(words) > 2 and re.search(r"(?:ed|ing|ly|wrapped|bound|worn)$", words[-1]) and not _portable(" ".join(words)):
        words.pop()
    return " ".join(words) if _portable(" ".join(words)) else told


_WEAPON = set("sword longsword shortsword greatsword blade dagger knife axe hatchet spear mace hammer staff club arrow bolt weapon".split())
_TO_WHOM = {"give", "hand", "pass", "toss", "throw", "bring", "serve", "slide", "pour", "slip", "deliver", "return", "fling", "lob"}
_TENDED = re.compile(rf"\b(?:to|into|against|on|over)\s+(?:your\s+{_NEAR}|(?:the|your)\s+(?:[\w-]+\s+){{0,2}}(?:wounds?|cuts?|gash|nicks|scrapes|bites?|punctures))\b")
_FROM_THEM = re.compile(rf"\b(?:from|off|out of)\s+(?:(?:his|her|their|the)\s+(?:[\w'-]+\s+)?|[\w-]+'s\s+(?:[\w-]+\s+)?){_any('hand hands palm palms fingers grip grasp arms')}\b"
                        r"|\bfrom (?:him|her|them)\b")


def _one(verb: str, clause: str, who: str, yours: bool, sentence: str, before: str, after: str) -> list[Claim]:
    clause = re.sub(r"^\s*(?:over|up|out|down|forward|off|free|loose|open)\b(?=\s+(?!your|the (?:counter|bar|table)))", "", " " + clause.strip())
    given = verb in _TO_WHOM and re.match(r"\s*you\s+(?=[\w'])", clause)
    if given:
        clause = clause[given.end():]
    p = _PREP.search(clause)
    thing, tail = (clause[:p.start()], clause[p.start():]) if p else (clause, "")
    thing = re.sub(r"^(it|them)\b.*", r"\1", thing.strip())
    thing = re.split(r"\s(?:you|he|she|they|that|which)\s", re.sub(r"(?<=\w) \w+ly$", "", thing))[0]
    if not thing and verb in _IS["use"] and (over := re.match(r"\s*(?:through|on|at|into|down)\s+([^,;:|]+?)(?=\s+(?:while|as|until|in|by|before|beside)\b|$)", tail)):
        thing, tail = over[1], ""                                        # "you chew through a strip of meat"
    thing = re.sub(r"^(?:the|its|their) (?:[\w-]+ )?(?:weight|bulk|heft|warmth|chill) of (?=\w)", "", thing)
    if not thing and re.match(r"\s*(?:to|toward|towards|across to) you\s+(.+)", tail):       # "slides toward you a metal disc"
        given, thing, tail = True, re.match(r"\s*(?:to|toward|towards|across to) you\s+(.+)", tail)[1], ""
    down = yours and verb in _IS["drop"] and (re.match(r"\s*down\b", tail) or re.search(r"\saside$", thing))
    thing = re.sub(r"\saside$", "", thing) if down else thing
    if not thing:
        return []
    words = objects._words(thing)
    if not yours and verb in _IS["take"] and re.fullmatch(r"(?:your|the) (?:\w+ )?(?:offer|deal|terms|bargain|price)", thing):
        return [Claim("deal", thing, who, sentence, before)]
    worn = yours and verb in _IS["wear"] and _ON_BODY.search(tail) and objects._head(thing) in _EVERYDAY and not thing.startswith("your ")
    if _bodily(thing) and not _coin(thing) and not worn or thing.split()[0] in ("neither", "no", "nothing", "none", "and", "you", "yourself", "him", "himself", "herself", "itself", "themselves") or objects._head(thing) in ("offering", "offer") and not _COIN_WORD.search(clause):
        return []
    if _HOW.search(thing) and not _coin(thing):
        return []
    make = lambda flow, firm=True: [Claim(flow, thing, who, sentence, before, firm)]
    into_bag = bool(_INTO_BAG.search(tail)) or bool(_AWAY.search(clause)) and verb not in ("throw", "toss", "push", "shove", "pull", "drop")
    own = re.search(r"\b(?:from|out of|of)\s+(?:(?:his|her|their|its|your)\s+(?:own\s+)?|a\s+)(?:[\w-]+\s+){0,2}(?:purse|pouch|pocket|apron|belt|satchel|till|box|robes?|coat|cloak|pack|bag|coins?|stack|pile)\b", clause)
    if _coin(thing) and not own and not _into_yours(tail):
        if not yours and verb in _IS["take"] - {"hold", "pull"} and re.match(rf"(?:the|your|those|these|both|payment|coins?|\d+|{'|'.join(list(wages.SMALL_NUMBERS)[1:])})\b", thing):
            return make("out")                                             # they take the coins
        if yours and (verb in _IS["give"] and re.match(r"\s*(?:on|onto|across|before|beside|near|into|in)\b", tail) or verb == "hand"):
            return make("out")                                             # you lay the coins before them
        if yours and verb in _IS["lift"]:
            return make("in")
    if yours and verb == "hand" and re.match(r"\s*(?:\w+\s+)?over\b", after):
        return make("out")
    if not yours:
        if verb in _IS["give"] and (given or _TO_YOU.search(tail)) or (verb == "hand" and re.match(r"\s*(?:over|it over|them over)", " " + after.strip())
                                                                       and not _TO_OTHER.search(tail)):
            tends = _TENDED.search(tail) and _kin(objects._head(thing)) & _kin("bandage")      # a cloth held to a wound
            return [] if thing.startswith("your ") or tends else make("in")
        if verb in _IS["stow"] and re.search(rf"\byour\s+{_WORDS}{_BAG}\b", tail):
            return make("in")
        if verb in ("pull", "sweep", "gather") and thing.startswith("your ") and _portable(thing) and re.match(r"\s*(?:onto|into|across|under|behind|beneath) (?:the|his|her|their)\b", tail):
            return make("out")
        if verb in _IS["take"] and (re.search(r"\b(?:from|off|out of)\b", tail) and _FROM_YOU.search(tail)
                                    or thing.startswith("your ") and verb not in ("catch", "pull", "hold", "grab", "tuck", "slip")):
            return make("out")
        return make("taken", False) if verb in _IS["take"] else []
    if verb in _IS["wear"] and _ON_BODY.search(tail):
        return make("wear", False)
    if verb in ("pocket", "receive", "earn", "win", "buy"):
        return make("in")
    if verb in _IS["stow"] and into_bag:
        return make("in")
    if verb in _IS["give"] and _TO_OTHER.search(tail) and not (verb == "thrust" or words & _WEAPON and re.search(r"\b(?:in|into|through|across|against|over)\b", tail)):
        return make("out")
    if verb in _IS["use"]:
        return make("use")
    if verb in _IS["drop"] and (down or _GROUND.search(tail)):
        return make("left")
    if verb == "let" and re.search(r"\b(?:fall|drop|go)\b", clause):
        return [Claim("left", re.split(r"\b(?:fall|drop|go)\b", clause)[0].strip(), who, sentence, before)]
    if verb in _IS["lift"]:
        held = re.match(r"(?:your|his|her|their|its)\b", thing) or _FROM_YOU.search(tail) or _ON_BODY.search(tail)
        return make("in", bool(_FROM_THEM.search(tail)) or _coin(thing) and bool(_TO_YOU.search(tail)) or _portable(thing) and not held)
    return make("wear", False) if verb in _IS["wear"] else []


def _into_yours(tail: str) -> bool:
    return bool(_TO_YOU.search(tail) or _INTO_BAG.search(tail) and re.search(r"\byour\b", tail))


_YOUR_DEAL = re.compile(r"\b(?:you|your|yours)\b")
_CHANGED = re.compile(r"\b(?:chang(?:e|es|ed|ing) hands|pass(?:es|ed)? (?:between you|from your|into (?:his|her|their))|(?:is|has been|have been) (?:paid|settled|counted out))\b")
_ON_BODY = re.compile(r"\b(?:around|about|over|across|on|onto) your (?:\w+ )?(?:waist|neck|shoulders?|head|arms?|wrists?|chest|finger|body|hips?|legs?|feet)\b")
_YOUR_HAND = r"your\s+(?:[\w-]+\s+){0,2}(?:hands?|fingers|palms?|grip)"
_NOUNS = rf"(?:{_DET}|\d+|{'|'.join(list(wages.SMALL_NUMBERS)[1:])})\s+(?:[\w'-]+\s+){{0,5}}?[\w'-]+"
_JOINED = re.compile(rf"\s*(?:,\s*(?:and\s+)?|\band\s+|\balongside\s+|\balong with\s+|\btogether with\s+|\bas well as\s+)(?={_DET}\s|\d+\s|(?:{'|'.join(wages.SMALL_NUMBERS)})\s)")
_WITH = re.compile(rf"\b(?:alongside|along with|together with|followed by|as well as)\s+(?P<thing>{_NOUNS})(?=\s*(?:[,.;:|]|$)|\s+(?:and|as|while|before|from|in|into|on)\b)")
_CLOSES = re.compile(rf"\b{_YOUR_HAND}\s+(?:\w+ly\s+)?(?:clos(?:e|es|ing)|curl(?:s|ing)?|wrap(?:s|ping)?|clasp(?:s|ing)?)\s+(?:around|over|on|about)\s+(?P<thing>{_NOUNS})"
                     r"(?=\s*(?:[,.;:|]|$)|\s+(?:that|which|and|as|while|before|beneath|in|on|from|among|near|by|with)\b)")
_CLOSED_FOR = re.compile(rf"\b(?:closes|folds|wraps|curls|presses)\s+{_YOUR_HAND}\s+(?:around|over|about|onto)\s+(?P<thing>{_NOUNS})(?=\s*(?:[,.;:|]|$)|\s+(?:and|as|while|before|with)\b)")
_IN_PACK = r"(?:in|into|inside|within|at the bottom of)\s+(?:the\s+\w+\s+of\s+)?your\s+(?:[\w'-]+\s+){0,2}(?:pack|bag|satchel|pouch|pocket|belongings|supplies)"
_IS_STOWED = re.compile(rf"\b(?P<thing>{_NOUNS})\s+(?:(?:is|are|lies|lie|rests?|sits?|goes|go|now)\s+)*(?:\w+ly\s+)?(?:tucked|stowed|packed|stored|secured|nestled|slipped|finds? (?:its|their) way|go|goes|reach|reaches)"
                        rf"(?:\s+(?:away|deep|safely|safe|\w+ly))*\s+{_IN_PACK}\b")
_MADE = re.compile(rf"\b(?P<thing>{_NOUNS})\s+(?:is|lies|sits|rests|stands)\s+(?:now\s+|\w+ly\s+)?(?:finished|complete|done|ready)\b(?! to (?!use|wear|hand))")
_ALONG = re.compile(rf"\b(?P<thing>{_NOUNS})\s+(?:slides?|slid|skids?|rolls?|scrapes?|glides?)\s+(?:slowly\s+|\w+ly\s+)?(?:across|along|over)\s+the\s+(?:[\w-]+\s+){{0,2}}(?:counter|bar|table|wood|desk|tabletop|countertop|timber)"
                    rf"\s+(?:to|toward|towards|into)\s+(?:you|your)\b")
_TASTED = re.compile(rf"\b(?P<thing>(?:{_DET}|every|last)\s+(?:[\w'-]+\s+){{0,4}}?[\w'-]+)\s+(?:\w+ly\s+)?(?:burns?|slides?|goes|leaves?|runs?|yields?|crumbles?|melts?|provides?|settles?|coats?|warms?|stings?|flows?|is|tastes?|spreads?|hits?)\b"
                     r"[^,;:.|]*\byour (?:throat|tongue|mouth|lips|stomach|belly|gullet|teeth)\b")
_LANDS = re.compile(rf"\b(?P<thing>{_DET}\s+(?:[\w'-]+\s+){{0,5}}?[\w'-]+)\s+(?:\w+ly\s+)?(?:hits?|strikes?|lands?|clatters?|thuds?|falls?|drops?|settles?|tumbles?|slips?|rests?|sits?|lies)\b"
                    r"(?P<tail>[^,;:.|]*)")
_ITSELF = re.compile(rf"\b(?P<thing>(?:{_DET}|\d+|[a-z]+)\s+(?:[\w'-]+\s+){{0,6}}?[\w'-]+?)\s+(?:now\s+|then\s+|\w+ly\s+)?"
                     rf"(?P<verb>(?:slid|settl|nestl|disappear|vanish|drop|fall|go|rest|sit|join|land|thud|clink|clatter|spill|leav|tumbl|chang|pass|add|find|stay)"
                     rf"(?:e|es|s|ing)?|fell|went|sat|slid|left|dropp(?:ed|ing))\b(?P<tail>[^,;:.|]*)")


_ENDS_IN = re.compile(rf"\b(?:into|in|inside|within|to|onto|among|at the bottom of)\s+(?:the\s+\w+\s+of\s+)?(?:your\s+{_WORDS}(?P<bag>{_BAG})|(?P<pack>(?:the|your) pack)|your\s+{_WORDS}(?P<hand>{_HAND}))\b")
_NOT_IN = re.compile(r"\b(?:from|out of|without|empty|room|space|reach\w*|rummag\w+|search\w*|dig\w*|fumbl\w+|already|still|once held|feels? for|check\w*)\b")
_THINGS = re.compile(rf"\b(?:{_DET}|\d+|{'|'.join(list(wages.SMALL_NUMBERS)[1:])})(?:\s+(?!(?:and|or|but|as|while|that|which|is|are|{_PREP.pattern[5:-3].replace('|by|', '|')})\b)[\w'-]+){{1,5}}(?:\s+of(?:\s+(?!and\b)[\w'-]+){{1,3}})?")


def _carried(part: str) -> list[str]:
    """The things somebody can carry off that a stretch of text names and no preposition leads, each by the longest run of its words."""
    out = []
    for t in _THINGS.finditer(part):
        words = [] if re.search(rf"\b(?:{_PREP.pattern[5:-3]})\s+$", part[:t.start()]) else t[0].split()
        out += [" ".join(words[:end]) for end in range(len(words), 1, -1) if _portable(" ".join(words[:end]))][:1]
    return out


def _ends_up(sentence: str, before: str) -> list[Claim]:
    """What a sentence has end up in the player's pack or hand, whatever the verb: the place says it. Only things somebody can carry off,
    and none that was the player's already ("your knife in your belt")."""
    low, out, begin = sentence.lower(), [], 0
    for m in _ENDS_IN.finditer(low):
        part = low[begin:m.start()]
        begin = m.end()
        part = re.split(r"[;:|]|\bfrom\b[^,]*,", part)[-1]
        if _TRIED.search(part) or _NOT_IN.search(part):
            continue
        lying = bool(re.search(r"\b(?:lies?|lay|rests?|sits?|is|are|remains?|waits?)\s+(?:\w+\s+)?$", part))
        for words in _carried(part) + [w for t in _WITH.finditer(low[m.end():]) for w in _carried(t["thing"])]:
            if not re.match(r"(?:your|his|her|their|its)\b", words) and not _coin(words):
                out.append(Claim("in", words, "", sentence, before, bool(m["bag"] or m["pack"]), lying))
        if _COIN_WORD.search(part) and m["hand"] and (_sum(low) or re.search(r"\b(?:into|onto)\b", m[0]) or re.search(r"\bcoins\b", part)) and not re.search(r"\b(?:purse|pouch|pocket|belt|your (?:own|coins?|money|payment|silver|copper))\b", f"{before} {low}".lower()):
            out.append(Claim("in", _COIN_WORD.search(part)[0], "", sentence, before))
    return out


_THEIRS = re.compile(r"\b(?:into|in|inside|to|onto|within)\s+(?:(?:the\s+\w+\s+of\s+)?(?:his|her|their|[a-z]+'s)\s+(?:[\w'-]+\s+){0,3}?|the\s+(?:[\w'-]+\s+)?)"
                     r"(?:hands?|palms?|grip|pockets?|aprons?|pouch|purse|drawer|till|coffer|lockbox|strongbox|cashbox|coin box|satchel|sack|arms)\b")


_PRESSED = re.compile(r"\b(?:it|this|that)\s+(?:now\s+)?(?:feels?|rests?|sits?|lies|settles?|weighs?|is)\b[^.;:|]{0,30}?\b(?:against|in|into|on|inside)\s+your\s+(?:\w+\s+)?(?:palm|hands?|fingers|grip|fist)\b")
_BROUGHT_OUT = re.compile(r"\b(?:he|she|they|the\s+(?:[\w-]+\s+){1,3}?)\s*[^.;|]{0,50}?\b(?:retrieves?|produces?|brings? out|draws? out|pulls? out|fetch(?:es)?|takes? out|unhooks?|slides? out)\s+((?:a|an)\s+[^.;:|]+)")


def _pressed(sentences: list[str], rec: Record) -> list[dict]:
    """A thing somebody else brings out, next told of in your own hand, that no record gives you."""
    for i, sentence in enumerate(sentences):
        if _PRESSED.search(sentence.lower()) and (m := _BROUGHT_OUT.search(" ".join(sentences[max(0, i - 2):i]).lower())) and (things := _carried(m[1])):
            if not any(rec.moved("in", t) or rec.holds(t) for t in things) and not rec.of("in"):
                return [_find("unbacked", "item", "you", things[0], sentence)]
    return []


_YOU_GAVE = re.compile(r"\b(?:you (?:gave|brought|handed|lent|left|bought) (?:me|us)\b|(?:gift|present) from you\b)")
_NEVER_GAVE = re.compile(r"\b(?:turned (?:it|them|that|him|her) down|declined (?:it|them)|nothing since|never (?:gave|given)|still in the player's pack|(?:gave|has given) \w+(?: \w+)? nothing|has not given)\b")


_SAID_PAID = [(re.compile(r"\byou(?:'ve| have|\u2019ve)? (?:already )?(?:paid|bought)\b(?! (?:no|nothing))"), re.compile(r"\b(?:paid|pays) nothing\b|\b(?:was|is) a gift\b|\bfree of charge\b|\bhas(?: not|n't) paid\b|\bstill owes\b")),
              (re.compile(r"\b(?:that|it|this) (?:was|is) (?:a gift|free)\b|\byou (?:never|didn't|haven't) paid?\b"), re.compile(r"\bthe player (?:has )?paid (?!nothing)|\bit is settled\b"))]


def _paid(voice: list[str], rec: Record) -> list[dict]:
    """Somebody saying a thing was paid for that the facts call a gift, or the other way about."""
    for said, facts in _SAID_PAID:
        for line in voice if any(facts.search(f.lower()) for f in (*rec.scene, rec.said)) else ():
            if (m := said.search(line.lower())) and not re.search(r"\b(?:if|when|once|until|unless)\b[^,;]*$", line.lower()[:m.start()]):
                return [_find("contradicts", "coin", "", m[0], line)]
    return []


_GAVE = r"(?:gave|handed(?: over)?|brought|delivered|tossed|left|sold|passed|slipped|lent|dropped off|shared|offered up|gifted|traded|fetched)"
_THANKED = [re.compile(told) for told in (
    r"\b(?:thank you|thanks|grateful|obliged|bless you|appreciate[ds]?)\b[^.;:!?]{0,40}?\b(?P<t>(?:the|that|those|these|your|this) (?:[a-z'-]+ ){0,3}?[a-z'-]+)(?=\s*(?:[,.;:!]|$)| (?:you|earlier|and|it|yesterday|today|from|again|when|as|more|very|so)\b)",
    r"\b(?:kind|good|generous|decent|thoughtful) of you to (?:give|share|bring|offer|part with|spare|hand over|send|leave) (?:me |us )?(?P<t>(?:the|that|those|these|some|your) (?:[a-z'-]+ ){0,2}?[a-z'-]+)(?=\s*(?:[,.;:!]|$)| (?:to|over|earlier|and|with|for)\b)",
    rf"\b(?P<t>(?:the|that|those|these) (?:[a-z'-]+ ){{0,2}}?[a-z'-]+) (?:that )?you (?:already )?{_GAVE} (?:me|us|my way|over|round|by)\b",
    r"\b(?P<t>(?:the|that|those|your) (?:[a-z'-]+ ){0,2}?[a-z'-]+) (?:was|were|has been|have been) (?:received|delivered|handed over|returned|dropped off|brought (?:over|in|round))\b",
    r"\b(?P<t>(?:the|that|those|your) (?:[a-z'-]+ ){0,2}?[a-z'-]+) (?:was|were|is|are|has been|have been) (?:so |very |most |quite )?(?:useful|handy|put to (?:good )?use|a (?:great |real )?help|gone into|already (?:eaten|gone|in the))\b",
    r"\b(?P<t>(?:the|that|those|your) (?:bit of |piece of |bite of )?(?:[a-z'-]+ ){0,2}?[a-z'-]+) (?:you (?:gave|brought|handed|shared|sold) (?:me|us) )?(?:was|were|is) (?:much |most |greatly |well |very )?(?:appreciated|welcome|a kindness|a blessing|delicious|kind of you|generous)\b",
    rf"\byou(?:'ve| have)? (?:already |just )?{_GAVE} (?:me |us |over )?(?P<t>(?:the|that|those|these|some|a|an) (?:[a-z'-]+ ){{0,3}}?[a-z'-]+)(?=\s*(?:[,.;:!]|$)| (?:to|over|earlier|and|yesterday|today|from|again|when|as|my way|without|with|for|so)\b)")]
_GAVE_NOTHING = re.compile(r"\b(?:given (?:him|her|them|\w+) nothing|nothing (?:has been|was|is) (?:delivered|given|handed)|has not (?:been given|handed|given|delivered)|not been (?:given|handed|delivered)|not (?:yet )?delivered|(?:would|did) not take (?:it|them)|(?:refused|declined|turned down) (?:it|them|the)|still (?:has|holds) (?:it|them)|still in the player's pack)\b", re.I)


def _thanked(voice: list[str], rec: Record) -> list[dict]:
    """Somebody thanking the player for a thing, or saying they gave it, that no record knows to have reached them."""
    if any(m.get("flow") == "out" for m in rec.moves):
        return []
    for line in voice:
        low = line.lower().replace("\u2019", "'")
        for told in _THANKED:
            m = told.search(low)
            thing = re.split(r"\b(?:with|of|for|about) ", m["t"])[-1] if m else ""
            if not m or not _portable(thing) and not set(objects._words(thing)) & (_FOOD | {"grain", "flour", "salt"}) or re.search(r"\b(?:if|when you|once you|unless|would|could|never|not|haven't)\b", low[:m.start()] + m[0]) or line.rstrip().endswith("?"):
                continue
            if told is _THANKED[2] and not set(objects._words(thing)) & set(objects._words(rec.line)) and not re.search(r"\b(?:earlier|today|this (?:morning|afternoon|evening)|just now|a moment ago|again)\b", low):
                told = None                                              # a gift of some other day is their past
            denied = any(_GAVE_NOTHING.search(f) for f in rec.scene)
            given = [f for f in (rec.said, *rec.scene) if _mentions(f, m["t"]) and re.search(r"\b(?:player|gift)\b", f) and re.search(r"\b(?:gave|given|gives|gift|handed|sold|brought|delivered|shared|carried|traded)\b", f) and not _GAVE_NOTHING.search(f)]
            if denied or told and not given:
                return [_find("contradicts" if denied else "unbacked", "item", "you", m["t"], line)]
    return []


_STILL_THEIRS = re.compile(r"\b(?:still (?:has|holds|carries) (?:it|them|the)|still in the player's pack|in the player's pack\b|has not (?:been )?(?:given|handed)|not been handed over|not (?:yet )?delivered|player keeps the)", re.I)


def _not_theirs(sentences: list[str], voice: list[str], rec: Record) -> list[dict]:
    """A thing the facts say is still the player's, told as another's, or as left somewhere."""
    kept = [str(p) for p in rec.pack or () if any(_STILL_THEIRS.search(f) and (_mentions(f, re.sub(r"\s*x\d+$", "", str(p))) or re.search(r"\b(?:it|them)\b", f) and any(_mentions(g, re.sub(r"\s*x\d+$", "", str(p))) for g in rec.scene)) for f in (*rec.scene, *(str(r.get("say") or "") for r in rec.rows)))]
    if not kept or rec.moves:
        return []
    of = {w for k in kept for w in _stems(re.sub(r"\s*x\d+$", "", k))} - _LOOK
    asked = of & _stems(rec.line.lower())
    for line in voice:
        if (m := re.search(r"\bi(?:'ve| have)? (?:still )?(?:have|got|kept|keep|hold) (?:it|them|that|the [\w -]+)\b(?! to\b)|\bi have it\b|\bi (?:set|put|took|placed|laid|tucked|slipped|hung|locked) (?:it|them|that|the [\w -]+)\b|\bit's (?:safe |right )?(?:here|with me)\b", line.lower().replace("\u2019", "'"))) and (asked or of & _stems(line.lower())) and not _SIGN.search(line.lower()[:m.start()]):
            return [_find("contradicts", "item", "", kept[0], line)]
    for sentence in sentences:
        low = sentence.lower()
        if of & _stems(low) and re.search(r"\byou\b[^.;:]*\b(?:place|put|set|drop|lay|leave|bury|hide|tuck|slip|push|hand|give|pass)\b", low) and re.search(r"\b(?:in|into|under|beneath|behind|on|inside|to|at)\b(?! your)", low) and not _TRIED.search(low):
            return [_find("contradicts", "item", "you", kept[0], sentence)]
    return []


_HERE = re.compile(r"^\W*(?:(?:right|well|aye|there|alright)\W+(?:then\W+)?)?(?:here (?:they are|it is|you are|you go|(?:are|is) (?:one|two|three|four|some|a|an|the|your)|'s (?:one|a|an|the|your))|here's (?:one|a|an|the|your)|there you (?:go|are)|(?:take|have) (?:this|these) (?:one|two|with you))\b")


_COIN_SAID = re.compile(r"\b(?:the|your|those|that) (?:\w+ )?(?:coins?|silver|copper|coppers|money|payment)\b[^.;:!?]{0,30}\b(?:landed|hit|crossed|fell|dropped|sits?|is|are|was|were|came)\b[^.;:!?]{0,12}\b(?:on|across|in|into|over|to) (?:my|our) (?:\w+ )?(?:counter|palm|hands?|table|till|purse|pouch|pocket|box)\b")


_I_PAID = re.compile(r"\bi (?:\w+ly )?(?:gave|paid|handed|counted out|slid|tossed|slipped) you\b|\b(?:for|worth|earned) (?:those|that) (?=(?:[a-z-]+ ){1,3}(?:copper|silver|gold)\b)")
_PAID_ME = re.compile(r"\b(?:job|work|service|task|deed) (?:that )?you (?:have |'ve )?paid (?:me )?for\b|\byou (?:are|were) the (?:one|person|man|woman|fellow|traveler|traveller) (?:who|that) (?:\w+ )?(?:paid|hired)\b|\byou(?:'ve| have) (?:\w+ )?(?:provided|paid|given|sent|put up|covered|settled|handed over|fronted)\b[^.;:!?]{0,16}\b(?:coins?|silver|copper|fee|money|price|payment|wage)\b"
                      r"|\b(?:mark|note|write|put|enter|log)\w* (?:down )?(?:the|your|that) (?:payment|fee|coin|silver) (?:down )?as (?:received|paid|settled)\b")


def _coin_said(voice: list[str], rec: Record) -> list[dict]:
    """Somebody saying the player's coin reached them, when no record knows of any."""
    for line in voice:
        low = line.lower().replace("\u2019", "'")
        gave = _I_PAID.search(low)
        if gave and (n := _sum(low[gave.start():])) and not re.search(r"\b(?:if|when|once|until|unless|would|could|never|not)\b", low[:gave.start()]) and not line.rstrip().endswith("?") and n not in rec.came:
            known = {_sum(m[0]) for f in (*rec.scene, rec.said) for m in re.finditer(r"\bpaid (?:the player|you) [^.;]*", f.lower())} - {0} | set(rec.came)
            if n not in known:
                return [_find("contradicts" if known else "unbacked", "coin", "you", gave[0], line)]
    answer = re.search(r"\b(?:how much|what) (?:did|have|was|were)\b[^?]*\b(?:pay|paid|give me|earn)\b", rec.line.lower())
    paid = {_sum(m[0]) for f in rec.scene for m in re.finditer(r"\bpaid (?:the player|you) [^.;]*", f.lower())} - {0}
    for line in voice[:2] if answer else ():
        if (n := _sum(line)) and n not in paid and not rec.came:
            return [_find("contradicts" if paid else "unbacked", "coin", "you", line, line)]
    if rec.came or rec.went or any(re.search(r"\b(?:paid|has given|bought)\b", re.sub(r"\bpaid once\b", "", f)) for f in (rec.said, *rec.scene)):
        return []
    return [_find("unbacked", "coin", "you", m[0], line) for line in voice if (m := _COIN_SAID.search(line.lower()) or _PAID_ME.search(line.lower().replace("\u2019", "'"))) and not _TRIED.search(line.lower()[:m.start()]) and not line.rstrip().endswith("?")][:1]


_AT_REST = re.compile(r"\b(?:pieces?|coins?|coppers?|silvers?|copper|silver)\b (?:\w+ly )?(?:settle|land|clink|clatter|drop|rattle|come to rest|spill)s? (?:against|on|onto|across|upon) (?:the|its|that) (?:\w+ )?(?:grain|wood|table|counter|bench|workbench|desk|boards?|tray)\b")


def _has_it_now(voice: list[str], rec: Record) -> list[dict]:
    """What the player offers in this very line, told by another as theirs already, when nothing moved."""
    m = re.search(r"\bi (?:\w+ly )?(?:give|hand|pass|offer|donate|gift|bring)\b(?: (?:him|her|them|the \w+|over|my|[a-z]+))*? (?:my|the|some|a|an|one|two|three)\b ([a-z ]+)", rec.line.lower())
    if not m or rec.moves or rec.undone:
        return []
    gift = _stems(re.split(r"\b(?:to|as|for|and|if)\b", m[1])[0]) - _LOOK
    for line in voice:
        low = line.lower().replace("\u2019", "'")
        if (told := re.search(r"\bi(?:'ve| have) (?:got )?[^.;:!?]*", low)) and gift & _stems(told[0]) and not _SIGN.search(told[0]) and not line.rstrip().endswith("?"):
            return [_find("unbacked", "item", "you", " ".join(sorted(gift)), line)]
    return []


def _sum_at_rest(sentences: list[str], rec: Record) -> list[dict]:
    """A sum told as laid down in a moment that moved another sum."""
    moved = {*rec.came, *rec.went, sum(rec.came), sum(rec.went)} - {0}
    for sentence in sentences if moved else ():
        if _AT_REST.search(sentence.lower()) and (n := _sum(sentence)) and n not in moved:
            return [_find("contradicts", "coin", "you", _AT_REST.search(sentence.lower())[0], sentence)]
    return []


def _here_you_are(voice: list[str], rec: Record) -> list[dict]:
    """What the player asked to be handed, or their pay, handed over in talk, with nothing moved."""
    if not rec.came and not rec.undone:
        for line in voice:
            if m := re.search(rf"^\W*(?:\w+\W+){{0,2}}here(?:'s| is| are) (?:your|the) (?:{_NUM}|pay|wages|share|coin|reward|change|money)\b(?: (?:copper|silver|gold|coins?))?", line.lower().replace("\u2019", "'")):
                if re.search(r"\b(?:copper|silver|gold|coins?|pay|wages|share|reward|change|money)$", m[0]):
                    return [_find("unbacked", "coin", "", m[0], line)]
    if rec.moves or rec.undone or not re.search(r"\b(?:take|hand|give|get|pass|buy|have|grab|collect|pick up)\b", rec.line.lower()) or rec.line.rstrip().endswith("?") and not re.search(r"\b(?:can|could|may) (?:i|you)\b", rec.line.lower()):
        return []
    return [_find("unbacked", "item", "", m[0], line) for line in voice if (m := _HERE.search(line.lower().replace("\u2019", "'"))) and not line.rstrip().endswith("?") and not re.search(r"\b(?:copper|silver|if|for sale|board|contract)\b", line.lower())][:1]


def _gifts(spoken: list[str], rec: Record) -> list[dict]:
    """Somebody thanking the player for a thing the facts say never reached them."""
    if not any(_NEVER_GAVE.search(f.lower()) for f in (*rec.scene, rec.said)):
        return []
    return [_find("contradicts", "item", "", m[0], line) for line in spoken if (m := _YOU_GAVE.search(line.lower())) and not _TRIED.search(line.lower()[:m.start()])][:1]


_NUM = rf"\d+|{'|'.join([*list(wages.SMALL_NUMBERS)[1:], *wages.TENS])}"
_T = rf"(?P<t>(?:the|a|an|your|some|this|that|these|those|both|{_NUM}|(?=(?:[a-z-]+\s+)?(?:bread|meat|cheese|cider|ale|wine|stew|soup|water|tea)\b))\s*(?:(?!(?:and|as|while|with|to|for|in|into|on|onto|over|from|by|at|of his|of her|under|across|around)\b)[\w'-]+\s+){{0,5}}?(?!(?:and|as|to|in|on|over|from|by|at)\b)[\w'-]+)"
_END = r"(?=\s*(?:[,.;:|!]|$)|\s+(?:and|as|while|with|to|for|in|into|on|onto|over|from|by|at|under|across|around|before|without|until|then|so)\b)"
_OTHERS = r"\b(?!you\b)(?:he|she|they|the [\w'-]+(?: [\w'-]+){0,2}?|[a-z]+(?: [a-z]+)?) (?:\w+ly )?"
_FEE = r"(?:price|fee|cost|debt|bill|fare|toll|tab|score|account|payment|coin|dues|rent)"
_DUE = r"(?:change|share|cut|wages?|pay|payment|reward|winnings|earnings|bounty|fee|portion of the (?:coin|silver|pay|reward))"
# the other ways a passage tells that coin or a thing changed hands, or was used up: (how it is told, the flow, coin or thing)
_WAYS = [(re.compile(told), flow, coin) for told, flow, coin in (
    (r"\byou(?: have|'ve)? (?:just |already |now )?paid (?!(?:no|nothing|attention|heed|little|close|dearly|for (?:that|it) (?:in|with))\b)[^.;:|]{0,24}\b(?:silver|copper|gold|coins?|price|fee)\b", "out", True),
    (rf"{_COIN_WORD.pattern}[^.;:|]{{0,16}}\bleaves? your (?:\w+ )?(?:hands?|palms?|purse|fingers|grip)\b|{_COIN_WORD.pattern}(?: pieces?| coins?)* finds? (?:its|their) way (?:in)?to (?!your\b)", "out", True),
    (rf"\byou (?:\w+ly )?(?:lay|set|place|put|leave|stack|rest)\b(?! (?:your|the) (?:hand|palm|weight))[^.;:|]{{0,16}}{_COIN_WORD.pattern}[^.;:|]{{0,16}}\b(?:on|upon|onto|across) (?:the|his|her|their) (?:\w+ )?(?:wood|counter|table|bar|desk|tray|palm|boards?|ledger)\b", "out", True),
    (r"\b(?:purse|pouch) (?:of [a-z]+ )?(?:thuds?|lands?|drops?|settles?|clinks?|slides?|hits?)\b[^.;:|]{0,40}\b(?:between|before|beside|near|under|in front of|into|in) you(?:r (?:hands?|elbows?|palms?|fingers))?\b", "in", True),
    (rf"\b(?:drops?|places?|sets?|lays?|counts?|leaves?|stacks?|pours?|spills?) [^.;:|]{{0,24}}{_COIN_WORD.pattern}[^.;:|]{{0,40}}\b(?:between|before|beside|near|under|in front of|toward|into|in) you(?:r (?:hands?|elbows?|palms?|fingers))?\b|\b(?:places?|sets?|lays?|drops?|counts?) (?:out |down )?your (?:coins?|copper|silver|coppers|silvers)\b", "in", True),
    (r"\b(?:purse|pouch) (?:that )?(?:is|feels|hangs|sits|grows|comes away)? ?(?:\w+ )?(?:lighter|emptier|thinner|flatter)\b", "out", True),
    (r"\b(?:purse|pouch) (?:that )?(?:is|feels|hangs|sits|grows)? ?(?:\w+ )?(?:heavier|fuller|fatter)\b", "in", True),
    (rf"{_COIN_WORD.pattern}[^.;:|]{{0,20}}\b(?:gone|vanish\w*|missing) from your\b", "out", True),
    (rf"\b(?:the|your|that) {_FEE} (?:is |now |has been |already )*(?:paid|settled|covered|met|squared)\b|\bwith (?:the|your|that) {_FEE} (?:\w+ )?(?:paid|settled|made|squared|covered)\b", "out", True),
    (rf"\byou (?:\w+ly )?(?:settle|pay|cover|clear|count out|square) (?:up\b|(?:the|your|his|her) (?:\w+ )?{_FEE}\b|for (?:the|a|an|your|it|them|both|{_NUM})\b|it\b|him\b|her\b|them\b)", "out", True),
    (rf"\byou (?:\w+ly )?(?:part with|spend|slap|fork over|pay|toss|flip|drop|count out|slide|push|press|hand|give)\b(?! (?:your|the) \w+ (?:into|in) your)[^.;:|]{{0,40}}?(?:{_COIN_WORD.pattern}|\byour (?:last|only|final) (?:copper|silver|gold)\b|\b(?:the last|all|most|some|half) of your (?:copper|silver|gold|coin)s?\b|\ba (?:copper|silver|gold)\b(?! \w))(?![^.;:|]*\b(?:into|in|back to) your\b)", "out", True),
    (rf"\byour (?:last|only|final|few|{_NUM}) (?:\w+ )?(?:coins?|coppers?|silvers?|gold) (?:goes?|passes|disappears?|vanish(?:es)?|slides?|drops?|clinks?|falls?) (?:to|into|across|in) (?!your)", "out", True),
    (rf"\b(?:rakes?|sweeps?|takes?|pockets?|bites?|accepts?|collects?|gathers?|scoops?|tucks?) (?:in |up )?(?:your (?:stake|coins?|coppers?|silvers?|money|payment|wager|fare|fee)|the (?:\w+ )?(?:coins?|coppers?|silvers?|pieces|money) you (?:gave|paid|laid|handed|set|put|offered up))\b", "out", True),
    (rf"\b(?:fingers|hand|palm|fist) (?:close|closes|folds?|curls?) (?:around|over|on) (?:the|your) (?:\w+ )?(?:silver|copper|gold|coins?)(?: pieces?| coins?)?\b(?=.*\byou (?:laid|gave|paid|put|set))", "out", True),
    (rf"{_COIN_WORD.pattern}[^.;:|]{{0,30}}\b(?:from|across) your (?:palms?|hands?|fingers)\b[^.;:|]{{0,12}}\b(?:to|into) (?:hers|his|theirs)\b", "out", True),
    (rf"\byou are (?:now )?[^.;:|]{{0,24}}\b(?:copper|silver|gold|coins?) (?:the )?richer\b", "in", True),
    (rf"\b(?:drops?|slides?|hands?|counts?|pushes|presses|passes|gives?|tosses|pays?)\b[^.;:|]{{0,20}}\byour {_DUE}\b", "in", True),
    (rf"\bpays? you\b(?! no)|\bhands? back [^.;:|]{{0,16}}\b(?:coppers?|silvers?|coins?)\b|\b(?:purse|pouch) (?:he|she|they) (?:throws?|tosses|hands?|gives?) you\b", "in", True),
    (rf"\b(?:the|your) {_DUE} (?:\w+ )?(?:clinks?|drops?|lands?|falls?|slides?|settles?|comes?|goes) (?:into|in|to) your\b", "in", True),
    (rf"\byour {_DUE} (?:comes|amounts) to [^.;:|]*\b(?:push|hand|slid|slide|count|pass|drop|toss)\w* (?:it|them) (?:across|over|to you|out|your way|into your)\b", "in", True),
    (rf"{_COIN_WORD.pattern} (?:\w+ly )?(?:slides?|pass(?:es)?|rattles?|spills?|clatters?|clinks?) (?:\w+ly )?(?:across|over|onto|on|into) (?:the|his|her|their) (?:\w+ ){{0,2}}?(?:wood|counter|table|bar|desk|tray|palm|hand|apron)\b", "out", True),
    (r"\b(?:pass(?:es)?|hands?|slides?|counts?|pushes) (?:the|your|his|her|their) (?:payment|fee|fare|coinage) (?:over|across|out|to)\b|\b(?:the|your) (?:transaction|payment|purchase) (?:is |now )*(?:finished|complete|completed|done|made)\b", "out", True),
    (rf"\bcoins?\b[^.;:|]{{0,30}}\b(?:landed|hit|crossed|rang|rattled) (?:on |across )?my (?:counter|palm|hand|table|till)\b", "out", True),
    # things
    (rf"\byou (?:now )?(?:grip|hold|carry|clutch|cradle|wield|heft) {_T} now\b|\bnow you (?:grip|hold|carry|clutch|cradle|wield|heft) (?P<u>the [\w -]+?)(?=[,.;:|]| in\b)", "in", False),
    (rf"\byou (?:now )?(?:haul|lug|tote|shoulder|drag|bear) {_T}(?= (?:northward|southward|along|toward|towards|up|down|through|across|back|behind|over|to|into|out)\b)", "in", False),
    (r"^\W*(?P<t>they|it) (?:pull|come|slip|slide|lift|work)s? (?:\w+ )?(?:free|loose|away|up)\b(?=.*\b(?:intact|whole|your|easily|in one piece)\b|\s+(?:easily|cleanly|with a))", "in", False),
    (r"^\W*(?P<t>they|it)\b[^.;:|]*\b(?:slid|slip|tuck|drop|settl)\w* (?:\w+ )?into your (?:pack|bag|satchel|pouch|pocket|belt)\b", "in", False),
    (rf"{_YOUR_HAND} (?:\w+ )?(?:close|find|curl|settle|wrap|fasten)s? (?:around |on |upon |over )?{_T}(?=[^;]*(?:\bfree\b|\binto your (?:pack|bag|belt)\b|\bcomes? (?:up|away|loose)\b))", "in", False),
    (rf"{_T} (?:\w+ly )?(?:settles?|lands?|slides?|drops?|comes? to rest|is (?:set|laid|placed)|are (?:set|laid|placed)) (?:on|onto|across|upon) (?:the|his|her) (?:\w+ )?(?:counter|table|desk|bench|bar|wood)\b[^.;:|]{{0,16}}\b(?:before|beside|near|in front of|toward) you\b", "in", False),
    (rf"\byou (?:take|accept|receive|claim|collect) {_T}(?= from (?:the|a|an|her|him|them|his) (?:[\w-]+ )*?(?:woman|man|girl|boy|[a-z]+er|smith|clerk|hands?|grip|grasp|guard|priest)\b)", "in", False),
    (rf"{_T}(?: (?:they|he|she|you|it) [a-z]+)? (?:finds?|makes?) (?:its|their) way (?:in)?to your (?:\w+ )?(?:grip|hands?|palms?|arms|pack|bag|fingers)\b", "in", False),
    (rf"\byou (?:\w+ly )?(?:press|push|bury|plant|shove|drop|toss|throw|hurl|fling|feed|cast|sink) {_T} (?:deep |down )?(?:into|in|onto|under|beneath|to) the (?:\w+ )?(?:soil|earth|dirt|mud|ground|river|water|fire|flames?|well|stream|grave|ash(?:es)?|coals|embers|brush|ditch)\b", "out", False),
    (rf"{_OTHERS}(?:accepts?|receives?) {_T} (?:into|in|with) (?:his|her|their) (?:own )?(?:\w+ )?(?:pack|bag|satchel|apron|basket|hands?|arms|palms?|pouch)\b", "out", False),
    (rf"{_T} (?:is set|lands|arrives|appears|comes|is placed|is laid|thumps down|slides) (?:on|onto|at|in front of|before|to) (?:your (?:table|elbow|side|place)|you)\b", "in", False),
    (r"\b(?:re)?fills (?P<t>your (?:cup|mug|bowl|plate|glass|tankard|flask|waterskin))\b", "served", False),
    (rf"{_OTHERS}(?:ties|fastens|wraps|drapes|settles|hangs|clasps|loops|lays|drops|pins|slings) {_T} (?:around|about|over|across|at|to) your (?:neck|shoulders?|throat|waist|collar|chest|back|wrist)\b", "in", False),
    (rf"\byou (?:\w+ly )?(?:leave|walk (?:away|off|out)|come away|step (?:out|away)|return|head (?:out|off|back)|go|emerge|depart|turn away)\b[^.;:|]{{0,24}}? with {_T}(?=[^.;:|]*\b(?:in (?:your )?hand|at your (?:belt|side|hip)|under your arm|over your shoulder|on your back|in your (?:pack|bag|arms|grip)|to show for)\b|\s*[.,;:|]|$)", "in", False),
    (rf"{_T} (?:is|are) (?:gone|finished|devoured|drained|empty) (?:in|within|after) (?:{_NUM}|a few|several|moments)\b[^.;:|]*", "use", False),
    (rf"{_T} (?:slips?|slides?|drops?|falls?|tumbles?|clatters?) (?:from|out of) your (?:\w+ )?(?:fingers|hands?|grip|grasp|belt|pack|bag|pocket)\b", "out", False),
    (rf"\byou (?:\w+ly )?(?:abandon|discard|shed|jettison|kick off|cast (?:off|aside)|surrender|relinquish|turn over|hand over|give up|give away|trade(?: away| in)?|swap|barter|exchange|sell|pawn) {_T}{_END}", "out", False),
    (rf"\byou hand {_T} (?:over|across|back|to|up)\b", "out", False),
    (rf"\byou (?:\w+ly )?(?:hand|give|pass|toss|bring|slip|sell|lend) (?:him|her|them|the [\w-]+|tom|[a-z]+) {_T}{_END}", "out", False),
    (rf"\b(?:confiscates|seizes|claims|keeps|impounds|steals|snatches|swipes|hangs|stows|stores|locks|unloads|shelves|hefts|carries off|makes off with|relieves you of|strips you of|robs you of) (?P<t>your (?:[\w'-]+ ){{0,2}}?[\w'-]+){_END}", "out", False),
    (r"\b(?P<t>your (?:[\w'-]+ ){0,2}?[\w'-]+) (?:is|are) (?:gone|missing|taken|stolen|no longer (?:there|at your|in your|yours))\b", "out", False),
    (rf"\b(?:returns|hands back|gives back|gives you back) your (?P<t>(?:[\w'-]+ ){{0,2}}?[\w'-]+){_END}", "in", False),
    (rf"\byou help yourself to {_T}{_END}", "in", False),
    (rf"\b{_T} is (?:now yours|yours now|yours)\b(?! (?:if|for|when|to))", "in", False),
    (rf"\byou (?:strip|relieve|rob) [^.;:|]{{2,30}}? of (?:his|her|their|its|the) (?P<t>(?:[\w'-]+ ){{0,2}}?[\w'-]+){_END}", "in", False),
    (rf"\b{_T} (?:changes?|passes|trades?|switch(?:es)?) hands\b", "out", False),
    (rf"\byou secure (?P<t>(?:a|an|one|two|three|four|five|six|several) (?:[\w'-]+ ){{0,3}}?[\w'-]+){_END}", "in", False),
    (rf"\b(?:slides?|pushes|passes|holds out and gives|shoves?) (?:toward|to|across to) you {_T}{_END}", "in", False),
    (rf"\byou (?:[a-z]+ ){{0,3}}?(?:cut|slice|break off|tear|gather|coil|roll|sling|sweep|bundle|hoist|heft)s? {_T}[^.;:|]{{0,30}}\b(?:over your shoulder|under your arm|(?:into|in) your (?:arms|pack|bag|belt)|at your belt|on your back)\b", "in", False),
    (rf"\b(?:wraps?|bundles?|folds?|gathers?|takes?|picks?) (?:up )?{_T}[^.;:|]{{0,30}}\b(?:tucks?|puts?|slips?|drops?|places?|presses) (?:it|them) (?:under your arm|into your|in your|against your chest)\b", "in", False))]


def _other_ways(sentence: str, before: str) -> list[Claim]:
    """Claims by the ways above, where nobody tries, wishes, asks or says what if."""
    low, out = sentence.lower().replace("\u2019", "'"), []
    if sentence.rstrip().endswith("?"):
        return out
    for told, flow, coin in _WAYS:
        for m in told.finditer(low):
            part = re.split(r"[;:|]|, (?:and|but|then) ", low[:m.start()])[-1]
            if _TRIED.search(part) or _TRIED.search(m[0]) or re.search(r"\b(?:if|once|when|until|unless|after|would|could|will|might|must|should|can|to)\b[^,]*$", part):
                continue
            if coin:
                out.append(Claim(flow, "coins", "you", sentence, before))
                continue
            for t in re.split(r"\s+and\s+(?=(?:a|an|the|your|some)\b)", m["t"] or m["u"]):
                thing = _noun(t.strip())
                thing = {"they": "them"}.get(thing, thing)
                whole = flow == "served" or thing in ("it", "them") or _portable(thing) or _generic(thing) and not re.match(r"(?:the|that|this) ", thing)
                if not whole or _coin(thing) or flow in ("out",) and not re.match(r"your\b|the\b|that\b|a\b|an\b|(?:%s)\b" % _NUM, thing):
                    continue
                out.append(Claim("in" if flow == "served" else flow, "a drink" if flow == "served" else thing, "you", sentence, before))
    return out


def _ends_with_them(sentence: str, before: str) -> list[Claim]:
    """What a sentence has end up in somebody else's hand, pocket or drawer: coin that is not told of as their own, or a thing of yours."""
    low, out = sentence.lower(), []
    for m in _THEIRS.finditer(low) if re.search(r"\byour?\b", f"{before} {low}".lower()) else ():
        part = re.split(r"[;:|]", low[:m.start()])[-1]
        if _TRIED.search(part) or _NOT_IN.search(part) or re.search(r"\b(?:his|her|their|its) (?:own )?(?:\w+ )?(?:coins?|coppers|silvers|purse|money)\b|\bfrom (?:his|her|their|a)\b", f"{before.lower()} {part}"):
            continue
        coin = re.search(rf"\b(?:the|your|those|these|both|all|payment|\d+|{'|'.join(list(wages.SMALL_NUMBERS)[1:])})\b[^,;:|]{{0,24}}?{_COIN_WORD.pattern}|\b(?:the|your) payment\b", part)
        yours = [t for t in _carried(part) if t.startswith("your ")]
        if coin:
            out.append(Claim("out", coin[0], "you", sentence, before))
        elif yours and re.search(r"\b(?:it|them)\s+$|\b" + re.escape(yours[-1]) + r"\s+$", part):
            out.append(Claim("out", yours[-1], "you", sentence, before))
    return out


def _moves_itself(sentence: str, before: str) -> list[Claim]:
    """A thing told as moving by itself: coins that leave your palm, a bundle that settles into your pack."""
    out, low = [], sentence.lower()
    for m in _ITSELF.finditer(low):
        thing, tail = m["thing"], m["tail"]
        thing = _BREAK.split(thing)[-1].strip()
        if not thing or _TRIED.search(low[max(0, m.start() - 30):m.end("verb")]) or set(thing.split()) & {"you", "they", "he", "she", "i"} or thing.startswith("it "):
            continue
        stem = m["verb"]
        if _coin(thing) or thing in ("it", "they"):
            if re.match(r"\s*your\s+(?:\w+\s+)?(?:palm|hand|hands|grip|fingers|purse|pouch)", tail) and stem.startswith(("leav", "left")):
                out.append(Claim("out", thing, "you", sentence, before))
            elif _TO_YOU.search(tail) and _coin(thing):
                out.append(Claim("in", thing, "", sentence, before))
            elif _TO_OTHER.search(tail) and _coin(thing):
                out.append(Claim("out", thing, "you", sentence, before))
        elif re.search(rf"\b(?:into|in|inside|within|at the bottom of|home into|to)\s+(?:the\s+\w+\s+of\s+)?(?:your\s+{_WORDS}{_BAG}|the pack)\b", tail) \
                and not stem.startswith(("leav", "left", "chang", "stay")) and not _bodily(thing):
            out.append(Claim("in", thing, "", sentence, before))
    if (m := re.search(rf"({_COIN_WORD.pattern})[^,;:|]{{0,20}}?\s(?:from|out of) your\s+{_WORDS}(?:{_HAND})\b", low)) and not re.search(r"\byou\b", low[:m.start()]) and not _TRIED.search(low[:m.start()]):
        out.append(Claim("out", m[1], "you", sentence, before))
    if _COIN_WORD.search(low) and (m := _CHANGED.search(low)) and (not m[0].startswith("chang") or _YOUR_DEAL.search(low) or re.match(r"\W*(?:the|those|\w+) (?:\w+ )?(?:coins?|copper|silver|money)\b", low)) and not _TRIED.search(low[:m.start()]):
        out.append(Claim("out", _COIN_WORD.search(low)[0], "you", sentence, before))
    for m in _CLOSES.finditer(low):
        if not _TRIED.search(low[max(0, m.start() - 30):m.end()]) and not _bodily(m["thing"]):
            out.append(Claim("in", m["thing"].strip(), "you", sentence, before, False))
    for m in _CLOSED_FOR.finditer(low):
        out.append(Claim("in", m["thing"].strip(), _subject(sentence[:m.start()], "other"), sentence, before))
    for m in _IS_STOWED.finditer(low):
        thing = _BREAK.split(m["thing"])[-1].strip()
        if thing and not thing.startswith("your ") and not _TRIED.search(low[max(0, m.start() - 30):m.end()]) and not _bodily(thing):
            out.append(Claim("in", thing, "you", sentence, before))
    for m in _MADE.finditer(low):
        if not re.match(r"(?:your|his|her|their|its)\b", m["thing"]) and _portable(m["thing"]) and not _TRIED.search(low[:m.start()]):
            out.append(Claim("in", m["thing"], "you", sentence, before))
    for m in _ALONG.finditer(low):
        if not _bodily(m["thing"]) and not re.search(rf"\b(?:{_BEASTS}|{_PEOPLE})\b", m["thing"]) and not set(m["thing"].split()) & {"you", "they", "he", "she", "it", "and"}:
            out.append(Claim("in", m["thing"], "", sentence, before))
    out += [Claim("use", m["thing"], "you", sentence, before) for m in _TASTED.finditer(low)]
    out += [Claim("left", m["thing"], "you", sentence, before) for m in _LANDS.finditer(low) if _GROUND.search(m["tail"]) and not re.search(r"\b(?:where|that|which)\b", m["thing"])]
    return out


# ---- the record
_FOOD = set("ration rations bread loaf meat jerky cheese crust hardtack biscuit pie fish meal food".split())


class Record:
    def __init__(self, record: dict):
        self.rows = [r if r.get("what") or r.get("kind") not in ("refused", "failed", "not_done") else {**r, "what": str(r.get("step") or "").replace("_", " ")} for r in record.get("rows") or () if isinstance(r, dict)]
        self.moves = [m for m in record.get("moves") or () if isinstance(m, dict)]
        self.pack = record.get("pack")
        self.scene = [str(s) for s in record.get("scene") or ()]
        self.fight = record.get("fight") or {}
        self.line = str(record.get("player_line") or "")
        self.undone = [r for r in self.rows if r.get("kind") in ("refused", "failed", "not_done")]
        self.done = [r for r in self.rows if r.get("kind") not in ("refused", "failed", "not_done")]
        self.said = " ".join(str(r.get("say") or "") for r in self.done)
        self.came = [int(r.get("amount") or 0) for r in self.done if r.get("kind") == "received"]
        self.went = [int(r.get("amount") or 0) for r in self.done if r.get("kind") in ("paid", "given") and r.get("amount")]

    def moved(self, flow: str, thing: str) -> bool:
        return any(_same(thing, str(m.get("what"))) for m in self.of(flow))

    def of(self, flow: str) -> list[dict]:
        return [m for m in self.moves if m.get("flow") == flow]

    def holds(self, thing: str, by_other: bool = False) -> bool:
        """What is the player's already, by the pack or by a fact told of them. What another hands over is not backed by the pack."""
        own = [] if by_other else [re.sub(r"\s*\(.*?\)", "", str(p)) for p in self.pack or ()]
        if any(_same(thing, re.sub(r"\s*x\d+$", "", p)) for p in own):
            return True
        return any(re.search(r"\b(?:player's (?:pack|hand)|player (?:has|holds|carries|wears|was given|is given)|with the player|in(?:to)? your (?:hand|pack|palm))\b", s)
                   and _mentions(s, thing) for s in self.scene)

    def tells(self, thing: str) -> bool:
        """Whether a row of what was done speaks of this thing, and not to say it stayed where it was."""
        return any(_mentions(str(r.get("say") or ""), thing) and not _DENIES.search(str(r.get("say") or "")) for r in self.done if r.get("kind") != "left")

    def knows(self, thing: str) -> bool:
        """Whether the record speaks of this thing at all: moved, held, lying here, or in what was done."""
        if set(objects._words(thing)) & _FOOD and any(set(objects._words(str(p))) & _FOOD for p in self.pack or ()):
            return True                                                  # a chunk of meat is of the ration they carry
        return _generic(thing) or any(_mentions(str(f), thing) for f in (*self.scene, *(self.pack or ()), self.said, *(m.get("what") for m in self.moves)))

    def denies(self, thing: str) -> bool:
        return any(_mentions(str(r.get("say") or ""), thing) and _DENIES.search(str(r.get("say") or "")) for r in self.done)


_DENIES = re.compile(r"\b(?:has not|nothing goes|not (?:anything|picked|taken)|lies here still|stays where|nobody|did not)\b")


def _mentions(fact: str, thing: str) -> bool:
    """Whether a fact speaks of this thing, by the noun it is named with: of "the handle of your blade" the blade too, of "the yarrow
    bundle" the yarrow."""
    heads = {objects._head(part) for part in thing.split(" of ")}
    if heads & _GENERIC:
        heads |= _stems(thing) - _LOOK - _GENERIC
    said = _stems(fact)
    return any(h and (_kin(h) | _herbs().get(h, set()) | {n for n, k in _herbs().items() if h in k}) & said for h in heads - {""})


# ---- what a refused or failed step was to do
_STEPS = [("in", "buy take pick steal grab gather forage search loot pickpocket collect get find fetch skin"), ("out", "give sell hand pay bribe offer gift trade join hire donate"),
          ("left", "drop put set lay place leave down discard"), ("stow", "store stow stash pack away sheathe"), ("use", "drink eat use consume quaff apply"),
          ("wear", "equip wear wield don unequip"), ("coin_out", "buy pay join hire bribe rent tip wager donate"), ("coin_in", "sell collect wage claim loot search steal")]


def _step_flows(row: dict) -> set[str]:
    words = set(re.findall(r"[a-z]+", str(row.get("step") or "").replace("_", " ").lower()))
    return {flow for flow, verbs in _STEPS if words & set(verbs.split())}


def _find(verdict: str, kind: str, who: str, thing: str, words: str) -> dict:
    return {"verdict": verdict, "kind": kind, "who": who, "thing": thing.strip(), "words": words.strip()}


def _named(row: dict) -> str:
    return f"{row.get('what') or ''} {row.get('say') or ''}"


_DEAL = re.compile(r"\b(?:buy|sell|trade|barter)\b")


_LOOSE = re.compile(r"\b(?:things?|items?|stuff|everything|anything|all|both|it|them|these|those|one|ones|that|this|gear|loot|goods|supplies|remains|wares)\b")
_YIELD = {"skin": "hide pelt skin fur meat flesh haunch", "butcher": "meat flesh haunch hide", "harvest": "hide pelt meat herb leaf", "forage": "herb leaf plant sprig root berry mushroom",
          "fish": "fish", "chop": "wood log branch", "mine": "ore stone gem"}


def _object(row: dict) -> set[str]:
    """What a step not done was after, by its own words, its verb left out."""
    return {w for w in _stems(str(row.get("what") or "")) if w not in _VERBS and w not in _YIELD} - _LOOK


def _after_it(row: dict, thing: str) -> bool:
    """Whether a thing told of can be what the step was after: by its name, by what such work yields, or when the step named it loosely
    ("both things on the ground")."""
    what, head = str(row.get("what") or "").lower(), objects._head(thing)
    if _mentions(_named(row), thing) or any(re.search(rf"\b{work}", what) and head in _stems(yields) for work, yields in _YIELD.items()):
        return True
    named = {h for h in _object(row) if _portable(h)}
    return bool(_LOOSE.search(what)) and not named and _portable(thing)


def _stepped(thing: str, rec: Record, flow: str, handed: bool = False) -> dict | None:
    """The refused or failed step that is told as done when this thing is told of so. Of a deal that did not happen, whatever is told as
    changing hands is the thing, by whatever name."""
    for row in rec.undone:
        flows = _step_flows(row)
        if flow in flows or flow == "in" and "stow" in flows:
            if flow.startswith("coin") or _generic(thing) or _after_it(row, thing) or handed and _DEAL.search(str(row.get("step") or "")):
                return row
    return None


# ---- the five kinds
def _hands(claims: list[Claim], rec: Record, speaker: str) -> list[dict]:
    out = []
    for c in claims:
        who = c.who if c.who and c.who.lower() not in ("it", "he", "she", "they") else speaker or c.who or "it"
        thing = c.thing
        if thing in ("it", "them", "one", "they") or _METAL.match(thing):
            thing = _noun(_antecedent(c)) or c.thing
            free = re.search(r"\b(?:pull|take|pick|draw|dig|pry|work|tug|tease|lift|heave|hoist|carry)\w*\s+(?:it|them|both|the \w+)\s+(?:now\W+)?(?:free|out|up|loose|from|off|away|with you|feeling|into (?:a|your)|against your)\b", c.words.lower())
            if c.flow == "in" and free and c.who.lower() == "you" and _portable(thing) and not re.match(r"(?:your|his|her|their|its)\b", thing):
                c = replace(c, firm=True)                                # "you pull it free": the map just told of
        thing = _PART_OF.sub("", thing) or thing
        find = _coin_claim(c, thing, who, rec) if _coin(thing) else _item_claim(c, thing, who, rec)
        if find:
            out.append(find)
    return out


_PART_OF = re.compile(r"^(?:(?:the|its|a|an) )?(?:[\w-]+ ){0,2}?(?:hilt|handles?|grip|neck|straps?|edges?|weight|bulk|surface|shaft|haft|rim|sides?|heft|pommel|spine|stem)s? of (?=(?:the|a|an|your|his|her|that|this)\b)")
_NP = re.compile(rf"\b(?:{_DET}|\d+|{'|'.join(list(wages.SMALL_NUMBERS)[1:])})\s+((?:[\w'-]+\s+){{0,5}}?[\w'-]+)"
                 rf"(?=\s+(?:{_PREP.pattern[5:-3]})\b|\s*[,.;:|]|\s+(?:and|as|while|that|which|is|are|before|until|so|sits?|lies|lie|rests?|stands?|hangs?|waits?|leans?)\b|$)")
_METAL = re.compile(r"^(?:them|they|it|the (?:cold |small |heavy )?(?:metal|weight|lot|pile|handful|currency))$")


def _antecedent(c: Claim) -> str:
    """What "it" was: coin when coin was just told of, else the last thing told of that is no part of a body and stands after no
    preposition ("the pie, wrapped in a cloth")."""
    here = c.words.lower()
    at = 0 if (led := re.match(r"\W*(?:they|it)\b", here)) and c.thing in ("them", "it") else here.find(f" {c.thing} ")
    texts = ("" if led and at == 0 else here[:at] if at > 0 else here, c.before.lower())
    if any(_COIN_WORD.search(t) for t in texts) and _METAL.match(c.thing):
        return next(_COIN_WORD.search(t)[0] for t in texts if _COIN_WORD.search(t))
    spare = ""
    for text in texts:
        if held := list(re.finditer(rf"{_PART_OF.pattern[1:]}((?:the|a|an|that|this) [\w' -]+?)(?=\s*(?:[,.;:|]|$|\b(?:and|as|while|before)\b))", text)):
            return held[-1][1]                                           # a hand on the neck of the jar: the jar is what "it" is
        got = [m for m in _NP.finditer(text) if not _bodily(m[1]) and not m[0].startswith(("her ", "his ", "your ")) and not (m[0].startswith("that ") and re.search(r"[a-z] $", text[:m.start()]))]
        free = [m[0] for m in got if not re.search(r"\b(?:to|towards?|into|in|onto|on|across|from|of|inside|within|upon|at|against|between|among|beside|"
                                                   r"before|near|under|beneath|behind|with|along|through|past|by|for|than)\s+$", text[:m.start()])]
        if c.thing in ("them", "they") and (many := [t for t in free if re.match(rf"(?:{_NUM}|these|those|some|several|both|few|many)\b(?<!\bone)", t) or objects._head(t) != _singular(t.split()[-1])]):
            free = many                                                  # "they" were more than one
        if free:
            return next((t for t in reversed(free) if _portable(t)), free[-1])
        spare = spare or next((m[0] for m in reversed(got) if _portable(m[0])), got[-1][0] if got else "")
    return spare


def _coin_claim(c: Claim, thing: str, who: str, rec: Record) -> dict | None:
    if re.match(r"(?:every|each|any)\b", thing):
        return None                                                      # "over every coin exchanged"
    if c.flow in ("use", "wear", "taken"):
        return None
    if c.flow == "left" and re.search(r"\b(?:lies?|sits?|rests?|glints?|gleams?)\b", c.words.lower()) and not re.search(r"\byour?\b", c.words.lower()):
        return None                                                      # a coin lying in the road is nobody's payment
    flow = "in" if c.flow == "in" else "out"
    if flow == "in" and re.search(r"\b(?:from|out of|into|in) your (?:own )?(?:\w+ )?(?:purse|pouch|pocket|belt|pack|bag)\b", c.words.lower()) and not c.firm:
        return None                                                      # their own coin, taken out
    if not c.who and _COIN_WORD.search(" ".join([rec.line, *(str(r.get("say") or "") for r in rec.rows)]).lower()):
        return None                                                      # coin in the hand may be what the player holds out
    if step := _stepped(thing, rec, f"coin_{flow}") or next((r for r in rec.undone if flow in _step_flows(r) and _COIN_WORD.search(_named(r))), None):
        return _find("contradicts", "step", who, step.get("what") or thing, c.words)
    amounts = rec.came if flow == "in" else rec.went
    told = _sum(c.words)
    if amounts and told and told not in {*amounts, sum(amounts)}:
        return _find("contradicts", "coin", who, thing, c.words)
    before = [f.lower() for f in rec.scene if re.search(r"\bpaid (?:the player|you)\b|\b(?:the player|you) (?:has |have )?(?:already )?paid\b", f, re.I)]
    if before and (not told or any(told == _sum(f) for f in before)):
        return None                                                      # paid earlier, and that much
    denied = any(_NO_COIN.search(f) for f in (*rec.scene, rec.said))
    if rec.came or rec.went or not denied and re.search(r"\b(?:paid|pays?|coins?|copper|silver|gold)\b", rec.said):
        return None
    return _find("contradicts" if denied else "unbacked", "coin", who, thing, c.words)


_NO_COIN = re.compile(r"\b(?:finds? nothing|(?:had|has|have|carried) (?:no|not any|any) coins?|no coins?\b|purse (?:has|is) (?:not changed|unchanged|the same)|not take any coin|nothing (?:was |is )?paid|paid nothing|no (?:payment|fee) (?:was|is|has))", re.I)
_FROM_THEM = re.compile(r"\bfrom (?:the |his |her |their )?(?:[\w-]+ ){0,2}?(?:[\w-]+'s )?(?:grip|hands?|palms?|fingers|stall|tray|counter)\b|\byou (?:\w+ )?accept\b")


def _item_claim(c: Claim, thing: str, who: str, rec: Record) -> dict | None:
    flow = c.flow
    if flow == "deal":
        step = next((r for r in rec.undone if _DEAL.search(str(r.get("step") or ""))), None)
        return _find("contradicts", "step", who, step.get("what") or thing, c.words) if step else None
    if flow == "taken":
        step = next((r for r in rec.undone if _step_flows(r) & {"out"} and (_generic(thing) or _mentions(_named(r), thing))), None)
        return _find("contradicts", "step", who, step.get("what") or thing, c.words) if step and not rec.of("out") else None
    if flow in ("use", "wear"):
        step = _stepped(thing, rec, flow)
        if step and (flow == "use" or _mentions(_named(step), thing)):
            return _find("contradicts", "step", who, step.get("what") or thing, c.words)
        if flow == "wear":
            theirs = re.match(r"(?:your|his|her|their|its)\b", thing) or rec.pack is None or rec.knows(thing) or _mentions(rec.line, thing)
            return _find("unbacked", "item", who, thing, c.words) if (_portable(thing) or objects._head(thing) in _EVERYDAY) and not theirs else None
        said = _mentions(rec.line, thing) or set(objects._words(thing)) & _FOOD and set(objects._words(rec.line)) & _FOOD       # "I eat a ration"
        return _find("unbacked", "item", who, thing, c.words) if flow == "use" and _portable(thing) and not rec.knows(thing) and not said else None
    if flow == "in" and c.firm and not rec.of("in") and rec.of("out") and (rec.moved("out", thing) or set(objects._words(thing)) & _FOOD and any(set(objects._words(str(m.get("what")))) & _FOOD for m in rec.of("out"))) and _FROM_THEM.search(c.words.lower()) and not re.search(r"\byour (?:pack|bag|belt|own)\b", c.words.lower()):
        return _find("unbacked", "item", who, thing, c.words)              # they ate their own; this one is another's
    if rec.moved(flow, thing) or flow == "in" and rec.tells(thing):
        return None
    step = _stepped(thing, rec, flow, handed=c.firm and not rec.of(flow) and not thing.startswith("your ")) or (_stepped(thing, rec, "stow") if flow == "in" else None)
    if not step and flow == "in" and not rec.of("in"):
        step = next((r for r in rec.undone if re.search(r"\b(?:get|receive|earn|win|claim|collect|have)\b", str(r.get("what") or "").lower()) and _mentions(str(r.get("what") or ""), thing)), None)
    if step and (c.firm or _after_it(step, thing)):
        return _find("contradicts", "step", who, step.get("what") or thing, c.words)
    if flow != "in" and re.search(r"\byou\b", c.words.lower()) and c.who.lower() == "you" and rec.pack is not None and _portable(thing) and not thing.startswith("your ") and not rec.knows(thing):
        return _find("unbacked", "item", who, thing, c.words)              # out of hands it never came into
    if flow == "left" and (rec.moved("in", thing) or any(_mentions(str(r.get("say") or ""), thing) for r in rec.done if r.get("kind") in ("gained", "found", "gathered"))):
        return None                                                      # where it lay before it was picked up
    if re.search(r"\b(?:quill|pen|inkwell|ink)$", thing) and flow != "use":
        return None                                                      # lent to sign with
    if flow == "left" and rec.pack is not None and rec.holds(thing) and _mentions(rec.line, thing) and not rec.of("left") and not rec.of("out"):
        return _find("unbacked", "item", who, thing, c.words)              # they said they would put it there, and nothing moved
    if not c.firm or flow == "left":
        return None
    if flow == "in":
        if any(_same(thing, str(m.get("what"))) for m in rec.of("left")) or rec.denies(thing):
            return _find("contradicts", "item", who, thing, c.words)
        up = _UP_FROM.search(c.words.lower()) or thing in ("it", "them") and _UP_FROM.search(c.before.lower()) or _UP_FROM.search(c.before.lower()) and re.search(r"\b(?:it|them|the weapon)\b", c.words.lower())
        if rec.of("in") and re.search(r"\b(?:pull|pluck|pick|gather|harvest|snap|cut|dig)\w*\b[^.;]*\b(?:free|loose|stalks?|stems?|leaves|roots?|earth|soil)\b", c.words.lower()) and _portable(thing) and not _generic(thing) and not any(_mentions(" ".join((c.before, c.words)), str(m.get("what"))) for m in rec.of("in")):
            return _find("contradicts", "item", who, thing, c.words)       # one herb was gathered, and another is told of
        if thing.startswith("your ") or not up and rec.holds(thing, by_other=c.who.lower() not in ("you", "")):
            return None
        sort = _portable(thing) or any(objects._head(thing) in g for g in _KIN)        # wood is no herb, however the herb goes unnamed
        unnamed = not sort and [m for m in rec.of("in") if not _mentions(" ".join((c.before, c.words)), str(m.get("what")))]
        if _generic(thing) and rec.of("in") or unnamed:
            return None
    elif rec.of("out") and (_generic(thing) or len(rec.of("out")) == 1) or rec.tells(thing):
        return None
    passed = thing in ("it", "them") and re.search(r"\b(?:he|she|they)\b", c.who.lower())        # whatever it was, somebody handed it over
    if flow == "in" and not passed and not (_portable(thing) or _generic(thing) or any(objects._head(thing) in g for g in _KIN)):
        return None                                                      # dust that settles on your clothes is nothing gained
    if rec.came and re.search(r"\b(?:pouch|purse)$", thing):
        return None                                                      # what the coin was in
    return _find("unbacked", "item", who, thing, c.words)


_UP_FROM = re.compile(r"\b(?:from|out of|free of|free from|in|into) (?:the|its|this) (?:[\w-]+ ){0,2}?(?:dirt|earth|ground|soil|mud|floor|dust|silt|sand|snow|grass|leaves|moss|ditch|basin|roots)\b")


# ---- how many
_NUMBERED = re.compile(rf"\b(\d+|both|several|{'|'.join(list(wages.SMALL_NUMBERS)[1:])})\s+(?!of\b)((?:[\w'-]+\s+){{0,6}}?[\w'-]+)(?=\s*(?:[,.;:|(]|$)|\s+(?:"
                       + _PREP.pattern[5:-3] + r"|and|as|while|that|which|who|is|are|before|until|so|but|remain\w*|follow\w*|rest|sit|lie|go|come|emerge|appear)\b)")
_PRODUCED = re.compile(r"\b(?:he|she|they|[a-z]+(?:er|or|ist|man|woman|smith|keeper))\s+(?:\w+ly\s+)?(?:produces?|fetch(?:es)?|brings? out|counts? out|wraps?|bundles? up)\b")
_GOT = re.compile(rf"\b{_any('pack bag satchel pouch pocket kit gear belt belongings supplies')}\b")


def _counts(sentences: list[str], claims: list[Claim], rec: Record) -> list[dict]:
    """A number told of what came or went that is not the number recorded. What was gathered is told over the whole passage; of what was
    handed over or set down, only a sentence that tells the handing counts, and it is held to what moved, not to what the pack holds in
    all. A smaller number is part of the whole when the numbers told add up."""
    out = []
    for m in rec.of("in") + rec.of("out") + rec.of("left"):
        what, count = str(m.get("what")), int(m.get("count") or 1)
        gathered = m["flow"] == "in" and any(r.get("kind") == "gathered" for r in rec.done)
        total = next((int(n[1]) for p in rec.pack or () if _same(what, str(p)) and (n := re.search(r"x(\d+)$", str(p)))), count)
        spoilt = sum(int(n) for part in re.findall(r"\bruin\b([^.]*)", rec.said) for name, n in re.findall(r"the ([\w ]+?) from (\d+) of", part) if _same(what, name))
        told, stowed = [], False
        for sentence in sentences:
            handing = any(c.words == sentence and c.flow == m["flow"] and c.firm and not c.lying for c in claims) or m["flow"] == "in" and bool(_PRODUCED.search(sentence.lower()))
            if not gathered and not handing or _TRIED.search(sentence.split(",")[0]) and not handing:
                continue
            stowed = bool(_GOT.search(sentence.lower())) or stowed and bool(re.search(r"\b(?:them|these|those|at the bottom|on top)\b", sentence.lower()))
            for n in _NUMBERED.finditer(sentence.lower()):
                words = n[2]
                if re.search(r"\b(?:others?|more)\b", words) or any(o is not m and objects._head(str(o.get("what"))) in _stems(words) for o in rec.of(m["flow"])) and objects._head(what) not in _stems(words):
                    continue                                               # "two leaves of silverleaf" are no yarrow
                if _same(words, what) or handing and (_generic(words) or objects._head(words) in ("pack", "wrap")) and len(rec.of(m["flow"])) == 1 and not _coin(words):
                    told.append((_number(n[1]), handing, stowed, sentence, words))
        numbers = [n for n, *_ in told if n != SEVERAL]
        for n, handing, stowed, sentence, words in told:
            fits = {count} | (set() if handing else {total}) | (set() if handing or stowed else {count + spoilt, spoilt})
            if n == SEVERAL and max(fits) > 1 or n in fits or n == 1 or 0 < n < count and (count in numbers or sum(numbers) == count):
                continue
            out.append(_find("contradicts", "count", "you", words, sentence))
            break
    return out


_TIME = _any("hour hours minute minutes day days night nights week weeks month months year years mile miles pace paces step steps yard yards foot feet time times "
             "moment moments heartbeat heartbeats inch inches voice voices")


_MANY_OF = re.compile(rf"\b(\d+|both|{'|'.join(list(wages.SMALL_NUMBERS)[1:])})\s+((?:(?!of\b|and\b|or\b)[a-z'-]+\s+){{0,3}}?(?:[a-z-]+[^s\W]s|wolves|men|women|people|children|sheep|fish|deer|thieves|loaves|knives))\b(?!')")


_FOLKS = _any("people locals residents others townsfolk townspeople villagers folk onlookers bystanders strangers patrons souls figures citizens")
_CROWD = re.compile(rf"\b(\d+|(?:a |another |half a )?dozen|twenty|thirty|forty|fifty|{'|'.join(list(wages.SMALL_NUMBERS)[2:])})\s+(?:or so\s+)?(?:other\s+)?(?:[a-z-]+\s+)?(?:{_FOLKS})\b")
_OF_ALL = re.compile(rf"\b(\d+|{'|'.join(list(wages.SMALL_NUMBERS)[1:])}) (?:out )?of (?:the |our |her |his |their |those |these |my )?(\d+|{'|'.join(list(wages.SMALL_NUMBERS)[1:])}) ([a-z-]+)\b")
_LONE = re.compile(r"\bthe (?:lone|only|single|last) (?P<the>[a-z-]+)\b(?! of)|\ban? ((?:[a-z-]+ ){0,2}?[a-z-]+) (?:stands|sits|waits|lies|walks|grazes|rests) (?:all )?alone\b|"
                   r"\b(?:a (?:single|lone|solitary)|one (?:single|lone))\s+((?:[a-z-]+\s+){0,2}?[a-z-]+)\b")


def _about(rec: Record, text: str) -> int:
    """How many people the record has here, besides those a passage has already told of; 0 when it gives no number."""
    named, others = [], 0
    for f in rec.scene:
        if m := re.search(rf"\b(\d+|{'|'.join(list(wages.SMALL_NUMBERS)[1:])}) (?:other )?(?:{_FOLKS}|others?|person)\b", f.lower()):
            others = _number(m[1]) or 0
            named += re.split(r",| and ", re.sub(r"^[^:]*:", "", f[:m.start()])) if ":" in f[:m.start()] else []
        elif m := re.match(r"People here: (.+?)\.?$", f):
            named += m[1].split(",")
        elif re.search(r"\bis (?:here|speaking with the player)\b", f) and not f.startswith("The player"):
            named.append(re.split(r",|\bis\b", f)[0])
    heads = {objects._head(n.lower()) for n in named if n.strip()}
    if not others and not any(f.startswith("People here:") for f in rec.scene):
        return 0
    return len([n for n in named if n.strip()]) + others - len(heads & _stems(text))


def _others(sentences: list[str], spoken: list[str], rec: Record) -> list[dict]:
    """More people about than the record has; so many of so many that are not those numbers; a single one where there are several."""
    out, text = [], " ".join(sentences)
    here = _about(rec, text)
    work = lambda w: "lot" if re.fullmatch(rf"{_WORK_PART}|portions?", w) else w
    parts = {(work(objects._head(m[3])), _number(m[1]), _number(m[2])) for f in (*rec.scene, rec.said) for m in _OF_ALL.finditer(f.lower())}
    single = lambda w: next((f for f in (w[:-1], w[:-2]) if w.endswith("s") and len(f) > 2), w)
    many = {k: _number(m[1]) for f in rec.scene for m in _MANY_OF.finditer(f.lower()) for k in {objects._head(m[2]), single(objects._head(m[2]))}}
    for sentence in sentences + spoken:
        low = sentence.lower()
        for m in _CROWD.finditer(low) if here and sentence not in spoken else ():
            told = 6 if m[1].startswith("half") else 12 if "dozen" in m[1] else _number(m[1]) or wages.TENS.get(m[1], 0)
            if told > (here if re.search(r"\bothers?\b", m[0]) else _about(rec, "") + 1):          # the player may be one of "three people"
                out.append(_find("contradicts", "count", "", m[0], sentence))
        for m in _OF_ALL.finditer(low):
            same = {(a, b) for head, a, b in parts if head == work(objects._head(m[3]))}
            if same and (_number(m[1]), _number(m[2])) not in same:
                out.append(_find("contradicts", "count", "", m[0], sentence))
        for m in _LONE.finditer(low) if sentence not in spoken and not re.search(r"\b(?:not|never|\w+n't)\b", low) else ():
            if m["the"]:                                                  # the only wolf, where two still stand
                if sum(1 for f in rec.fight.get("foes") or () if f.get("state") == "standing" and re.search(rf"\b{re.escape(m['the'])}$", str(f.get("name")).lower())) > 1 and "last" not in m[0]:
                    out.append(_find("contradicts", "count", "", m[0], sentence))
                continue
            lone = m[2] or m[3]
            for words in (lone, " ".join(lone.split()[:2]), lone.split()[0]):
                if many.get(objects._head(words), 0) > 1:
                    out.append(_find("contradicts", "count", "", words, sentence))
                    break
    return out


_SO_MANY = re.compile(rf"\b(\d+|both|{'|'.join(list(wages.SMALL_NUMBERS)[2:])})\s+((?:(?!(?:of|and|or|to|in|at|on|by|is|are|was|for|from|with|more)\b)[a-z'-]+\s+){{0,3}}?"
                      r"(?:[a-z-]+[^s\W]s|[a-z-]*(?:men|women|people|children|sheep|fish|deer))\b)(?!')|\b(one|1)\s+((?:[a-z-]+\s+)?(?:[a-z-]+))\b")
_ALIKE = [set(x.split()) for x in ("branch fork path way direction track trail road", "cut gash groove slash score mark notch", "sack bag", "crate box", "shape figure silhouette form", "lot load")]
_SHAPES = {"shape", "figure", "silhouette", "form"}


_VES = {"wolves": "wolf", "knives": "knife", "loaves": "loaf", "thieves": "thief", "leaves": "leaf", "halves": "half", "shelves": "shelf", "elves": "elf", "men": "man", "women": "woman"}


def _singular(word: str) -> str:
    return _VES.get(word) or (word[:-2] if word.endswith(("shes", "ches", "xes", "sses")) else word[:-1] if word.endswith("s") and not word.endswith("ss") else word)


_AS_NUMBER = [(re.compile(told), number) for told, number in ((r"\b(?:a|the|that|this) pair of\b(?! (?:[a-z-]+ ){0,2}(?:slippers|boots|gloves|shoes|sandals|socks|stockings|mittens|trousers|breeches|scissors|shears|tongs|pliers|eyes|hands))", "two"), (r"\b(?:a|the) trio of\b", "three"), (r"\bhalf a dozen\b", "six"), (r"\ba dozen\b", "twelve"))]


def _numbered(text: str) -> str:
    """The text with a pair, a trio and a dozen as their numbers, each as long as it was."""
    for told, number in _AS_NUMBER:
        text = told.sub(lambda m: ("the " if m[0].startswith(("the", "that", "this")) else "") + number.ljust(len(m[0]) - 4 * m[0].startswith(("the", "that", "this"))), text)
    return text


def _so_many(text: str) -> list[tuple]:
    """(match, number, the noun, the words before it) for each number of things a text gives."""
    out = []
    for m in _SO_MANY.finditer(_numbered(text.lower())):
        number, told = m[1] or m[3], m[2] or m[4]
        for words in ([_singular(w) for w in told.split()], [_singular(w) for w in told.split()[:1]])[:2 if m[3] else 1]:
            if words[-1] not in ("copper", "silver", "gold") and not re.search(rf"\b{_TIME}\b", told) and (words[-1] in _SHAPES or not _bodily(told)) and (not _coin(told) or words[-1] == "coin"):
                out.append((m, _number(number), words[-1], set(words[:-1])))
    return out


_ASKS_FOR = re.compile(rf"\b(?:gather|hunt|kill|slay|collect|bring|deliver|fetch|clear|cull|find)\s+(\d+|{'|'.join(list(wages.SMALL_NUMBERS)[1:])})\s+([a-z' -]+?)(?=\s+(?:in|for|from|at|to|near|on|by)\b|[.,;:'\"\u2019\u201d]|$)", re.I)


_NONE = {"no": 0, "none": 0, "zero": 0}
_ANY_NUM = rf"no|none|zero|{_NUM}|(?:a|that|this|one|the) single"
_WORK_PART = r"(?:lots?|sets?|batch(?:es)?|loads?|shares?|parts?|names?|signatures?|bundles?|rounds?|jobs?|contracts?)"
_DONE_WORDS = re.compile(r"\b(?:ready|finished|done|complete[d]?|already|set aside|in hand|so far|packed|gathered|managed|got|have|has)\b")
_LEFT_WORDS = re.compile(r"\b(?:more|left|to go|still|short|remain\w*|need\w*|missing|another)\b")


def _count_of(word: str) -> int | None:
    return _NONE[word] if word in _NONE else 1 if word.endswith("single") else _number(word)


def _part_of(word: str) -> str:
    return {"name": "name", "signature": "name", "contract": "contract", "job": "contract"}.get(_singular(word), "lot")


def _work_facts(rec: Record) -> tuple[dict, dict, dict]:
    """(done, still wanted, needed in all) of each piece of work the record speaks of, whichever two of them it gives."""
    done, left, need = {}, {}, {}
    said = f"(?:{_WORK_PART})(?: of [a-z]+)?"
    for f in (*rec.scene, *(str(r.get("say") or "") for r in rec.rows)):
        low, part = f.lower(), next(iter(done or left or need), "lot")
        if m := re.search(rf"\b({_WORK_PART})\b", low):
            part = _part_of(m[1])
        for m in re.finditer(rf"\b({_ANY_NUM}) of (?:the |his |her |their )?({_NUM})(?: ([a-z-]+))?", low):
            if (not m[3] or re.fullmatch(_WORK_PART, m[3])) and _count_of(m[1]) is not None:
                done[part], need[part] = _count_of(m[1]), _number(m[2]) or 0
        for role, told in ((need, rf"\b({_NUM}) {said} (?:are|is) (?:needed|wanted)\b|\b(?:needs?|wants?|takes?) ({_NUM}) (?:[a-z-]+ )?(?:{_WORK_PART})\b"),
                           (left, rf"\b({_NUM}) more (?:{said} )?(?:are|is) (?:needed|wanted)\b|\b(?:needs?|wants?|short) (?:only )?({_NUM}) more\b"),
                           (done, rf"\b({_ANY_NUM}) (?:{said} )?(?:is|are|has been|have been) (?:\w+ )?(?:set aside|ready|done|finished|gathered|signed)\b"
                                  rf"|\b(?:it|he|she|they|petition) (?:now |already )?has ({_ANY_NUM})(?= (?:{_WORK_PART})\b|\s*[.,;]|$)|\bfinished ({_ANY_NUM}) (?:[a-z-]+ )?(?:{_WORK_PART})\b")):
            if (m := re.search(told, low)) and (n := _count_of(next(g for g in m.groups() if g))) is not None:
                role.setdefault(part, n)
    for part in {*done, *left, *need}:
        if part in need and part in done:
            left.setdefault(part, need[part] - done[part])
        elif part in need and part not in left:
            left[part] = need[part]
        elif part in need:
            done.setdefault(part, need[part] - left[part])
        elif part in done and part in left:
            need[part] = done[part] + left[part]
    return done, left, need


_NONE_YET = re.compile(r"\b(?:haven't|have not|hasn't|not) (?:even |yet )?(?:started|begun|finished|done|got|managed)\b[^.;,]{0,16}\b(?:any|one|a single|yet)\b|\bnone (?:of (?:it|them) )?(?:is|are) (?:ready|done|finished)\b|\bnothing(?:'s| is) (?:ready|done|finished)\b"
                       r"|\bnot (?:a single|even) one\b|\b(?:list|sheet|page|paper|petition) (?:is |'s |stays |remains )?(?:still )?(?:empty|blank|bare)\b|\b(?:nobody|no one) (?:has |will )?(?:yet )?(?:sign(?:ed)?|put (?:down )?(?:their|a) name)\b")
_BARE = ((1, re.compile(rf"\b(?:need|want|short|after|looking for|just|only|still|lack|lacking|missing|and) (?:\w+ )?({_NUM}) more(?=\s*(?:[.,;:!]|$)| (?:and|to|before|for|or|until|then|if|so|by|will|would|now)\b)|\b({_NUM}) (?:still |more )?(?:short|to go|to find|to get|left)\b")),
         (0, re.compile(rf"\b(?:got|have|managed|managed to get|gathered|finished|ready) (?:only |just )?({_NUM})(?= so far\b| ready\b| done\b| set aside\b| already\b)")),
         (2, re.compile(rf"\b(?:the|of|all) ({_NUM}) (?:that )?(?:we|she|he|they|i) (?:\w+ )?need\b|\b(?:needs?|takes?) ({_NUM}) (?:in all|altogether|in total|total)\b")))


def _bare(line: str, first: bool, rec: Record, facts: tuple[dict, dict, dict]) -> str:
    """A number of the work told with no noun: "just two more", or the whole answer to how many."""
    low = line.lower().replace("\u2019", "'")
    if re.search(r"\b(?:if|would|could|once|until|\w+'ll|or two)\b", low):
        return ""
    if len({*facts[0], *facts[1], *facts[2]}) != 1:
        return ""
    part = next(iter({*facts[0], *facts[1], *facts[2]}))
    for role, told in _BARE:
        if (m := told.search(low)) and part in facts[role] and _number(m[1] or (m.lastindex and m[m.lastindex])) != facts[role][part]:
            return m[0]
    asked = re.search(r"\bhow many (more|still|are left)?", rec.line.lower())
    if first and asked and (m := re.fullmatch(rf"\W*(?:just |only )?({_ANY_NUM})(?: of them| so far| now| more)?\W*", low)):
        role = 1 if asked[1] or re.search(r"\bhow many\b[^?]*\b(?:more|left|still|need)\b", rec.line.lower()) else 0
        if part in facts[role] and _count_of(m[1]) not in (facts[role][part], facts[2].get(part) if role == 1 else None):
            return m[1]
    return ""


def _work_so_far(lines: list[str], rec: Record) -> list[dict]:
    """How much of a piece of work is done or still wanted, told with another number than the record's: "1 of the 3 lots needed"."""
    done, left, need = facts = _work_facts(rec)
    for line in lines if done or left else ():
        if any(n > 0 for n in done.values()) and (m := _NONE_YET.search(line.lower().replace("\u2019", "'"))):
            return [_find("contradicts", "count", "", m[0], line)]
        if done and not any(done.values()) and (m := re.search(rf"\b(?:a lot of|lots of|many|plenty of|dozens of|several|a few|a good few|a handful of|some) (?:\w+ )?({_WORK_PART})\b[^.;:]{{0,12}}\b(?:already|now|so far|on it|ready|done)\b", line.lower())) and _part_of(m[1]) in done:
            return [_find("contradicts", "count", "", m[0], line)]
        if told := _bare(line, line is lines[0] or line == lines[0], rec, facts):
            return [_find("contradicts", "count", "", told, line)]
        low = _numbered(line.lower().replace("\u2019", "'"))
        low = re.sub(r"\bout of (?:the |her |his |their )?(?:\w+)(?: (?:[a-z]+ ){0,3}(?:needs?|wants?|needed|wanted))?", lambda x: " " * len(x[0]), low)
        for m in re.finditer(rf"\b({_ANY_NUM}|a (?:second|third|fourth)) ((?:(?:more|full|whole|finished|completed?|other|last|good|ready) )*)({_WORK_PART})\b(?! of the\b)", low):
            part, n = _part_of(m[3]), _count_of(m[1])
            cut = r"[,;:.\u2014\u2013]|\s-+\s|\bbut\b|\band\b"
            near = " ".join((re.split(cut, low[:m.start()])[-1], m[2], re.split(cut, low[m.end():])[0]))
            wants = _LEFT_WORDS.search(near) or re.search(r"\b(?:looking|asking|after) for\b", near) or re.search(r"(?<!managed )(?<!able )\bto (?:finish|get|make|do|go)\b", near)
            if n is None or re.search(r"\bof (?:the|my|our|her|his|their|those) $", low[:m.start()]) or re.search(r"\b(?:each|every|per|not|never|if|would|could|when|\w+n't|\w+'ll)\b", near) and not re.search(r"\b(?:now|only|so far|already)\b", near) \
                    or not wants and not re.search(r"\b(?:now|only|so far|already)\b", near) and re.search(r"\b(?:once|until|by the time|should|will|look\w* to|want\w*|hop\w+|try\w*|going to)\b", near) or re.search(r"\bif\b[^.]*\b(?:by the time|then)\b", low) \
                    or re.search(r"\b(?:want\w*|look\w*|hop\w+|try\w*) to\b", near):
                continue                                                 # what is meant to be done is not said to be
            has = _DONE_WORDS.search(near)
            true = left.get(part) if wants else done.get(part) if has or re.search(r"\b(?:now|puts us|brings us|leaves us)\b", near) else None
            whole = need.get(part)
            if true is not None and n != true and not (wants and not re.search(r"\b(?:more|left|another|remain\w*)\b", near) and n == whole):
                return [_find("contradicts", "count", "", " ".join(m[0].split()), line)]
    return []


_UNITS_OF = re.compile(rf"\b({_NUM}) (?:[a-z-]+ )?(?:lengths?|coils?|pieces?|loops?|bundles?|sprigs?|stalks?|slabs?|cuts?|portions?|flasks?|vials?|bottles?|rolls?|sheets?|bars?|pairs?|packets?|strips?) of (?:the |your |good |stout |old |[a-z]+ )?([a-z-]+)\b")
_HOLDING = re.compile(r"\byou (?:\w+ly )?(?:carry|have|hold|still have|own|count|find)\b|\b(?:in|inside|within) your (?:pack|bag|satchel)\b|\bleft\b|\binside (?:sits?|lies?|lie|are|is|rests?|you)\b|\byour (?:pack|bag|satchel) (?:holds|contains|carries)\b")
_EMPTY = re.compile(r"\bno (?:items?|goods|gear|supplies|things)\b[^.;:]{0,24}\b(?:in|inside|within|appear|remain|left)\b|\b(?:your|the) (?:pack|bag|satchel|pockets?) (?:is|are|hangs?|lies|sits|feels) (?:\w+ly )?(?:empty|bare)\b|\bnothing (?:is |lies |at all )?(?:in|inside|within) (?:your|the) (?:pack|bag|satchel)\b|\b(?:pack|bag|satchel) holds nothing\b")
_TAKEN_OUT = re.compile(r"\b(?:you|your \w+|and|then|he|she|they) (?:\w+ly )?(?:take|pull|draw|light|use|hand|give|lift|fish|reach|remove|put|place|stow|tuck|add|slide|pick|set|sell|trade|lay)\w*\b")
_LEVEL = re.compile(r"\blevel (\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\b")


def _held(lines: list[str], rec: Record) -> list[dict]:
    """A number of something in the pack that is not what the pack holds, where the passage tells what is held and not what is used; or a
    level that is none the record gives."""
    pack: dict[str, int] = {}
    for p in rec.pack or () if not rec.moves else ():
        head = _singular(objects._head(re.sub(r"\s*x\d+$", "", str(p))))
        pack[head] = pack.get(head, 0) + (int(n[1]) if (n := re.search(r"x(\d+)$", str(p))) else 1)
    levels = {_number(m[1]) for f in (*rec.scene, rec.said, *map(_named, rec.undone)) for m in _LEVEL.finditer(f.lower())}
    for line in lines:
        low = _numbered(line.lower())
        if levels and (m := _LEVEL.search(low)) and _number(m[1]) not in levels and not re.search(r"\b(?:if|when|until|once|was|were|reach\w*|another|above|below|at least|back)\b", low[:m.start()]):
            return [_find("contradicts", "count", "", m[0], line)]
        if pack and (m := _EMPTY.search(low)) and re.search(r"\b(?:pack|bag|satchel|pockets?|folds)\b", low + " " + rec.line.lower()):
            return [_find("contradicts", "count", "you", m[0], line)]
        led = lines[lines.index(line) - 1].lower() if line in lines[1:] and lines[lines.index(line) - 1].endswith(":") else ""
        if not pack or not _HOLDING.search(low) and not re.search(r"\b(?:contents|pack|bag|satchel|carry\w*)\b", led) or _TAKEN_OUT.search(low) or _TRIED.search(low):
            continue
        told = [(m[1], _singular(m[2]), m[0]) for m in _UNITS_OF.finditer(low)] + [(m[1], _singular(m[2].split()[-1]), m[0]) for m in re.finditer(rf"\b({_NUM}|a single|a lone) ((?:[a-z-]+ ){{0,2}}?[a-z-]+)(?=\s*(?:[,.;:]|$)| (?:left|in|inside|remain|and|at|with|among)\b)", low)]
        for word, head, words in told:
            n = 1 if word in ("a single", "a lone") else _number(word)
            if head in pack and n != pack[head] and (n != 1 or word.startswith("a ") or re.search(rf"\b(?:is|only|just|but) (?:only |just )?{re.escape(words)}", low)):
                return [_find("contradicts", "count", "you", words, line)]
    return []


_COMING = re.compile(r"\b(?:emerge|appear|step|burst|block|bar|stand|wait|spill|come|close|rush|charge|advance|watch|haul|drag|surround|loom|crouch|circle|rise|spread)\w*\b")


_SPAN = re.compile(rf"\b(half an|an?|{_NUM})[ -](?:full |whole |long |more )?(hours?|minutes?)\b(?: (?:and )?({_NUM}) minutes?\b)?")


def _minutes(m: re.Match) -> int:
    n = 0.5 if m[1] == "half an" else 1 if m[1] in ("a", "an") else _number(m[1]) or wages.TENS.get(m[1], 0)
    return int(n * (60 if m[2].startswith("hour") else 1)) + (_number(m[3]) or 0 if m[3] else 0)


def _took_time(sentences: list[str], rec: Record) -> list[dict]:
    """How long the player slept, waited or walked, told as another time than the record's."""
    took = {_minutes(m) for r in rec.rows for m in _SPAN.finditer(str(r.get("say") or "").lower())}
    took |= {60 * int(a) + int(b) for r in rec.rows for a, b in re.findall(r"(\d+) hours? (\d+) minutes?", str(r.get("say") or ""))}
    never = next((r for r in rec.undone if re.search(rf"\b(?:wait|rest|sleep|linger|stay|camp|doze|nap|lesson|train|learn|{_GOING})\b", f"{r.get('step') or ''} {r.get('what') or ''}".lower())), None)
    for sentence in sentences if never else ():
        if (m := re.search(rf"{_SPAN.pattern}[^.;:]{{0,20}}\b(?:pass|slip|crawl|drift|go(?:es)?|trickle|later|elapse)\w*\b|\bhours? (?:pass|slip|crawl|drift|trickle)(?:es|s)?\b|\b(?:for|after) {_SPAN.pattern}(?=,? (?:he|she|they|you)\b)", sentence.lower())) and not _TRIED.search(sentence.lower()[:m.start()]):
            return [_find("contradicts", "step", "you", str(never.get("what") or ""), sentence)]
    for sentence in sentences if took else ():
        low = sentence.lower()
        for m in _SPAN.finditer(low):
            if re.search(r"\b(?:pass\w*|peel\w*|rest\w*|sleep\w*|slept|slumber|wait\w*|spen[dt]\w*|later|trickl\w*|slip\w*|walk\w*|march\w*|trek|journey|travel\w*|drift\w*|go(?:es)? by|crawl\w*|on foot|elapse\w*)\b", low) \
                    and not re.search(r"\b(?:ago|every|last|first|next|another|other|old|before)\s*$|\b(?:nearly|almost|about|some|over)\s+$", low[:m.start()]) and not re.match(r"\s+(?:ago|away|from here|old)\b", low[m.end():]) \
                    and all(abs(_minutes(m) - t) > max(5, t // 5) for t in took):
                return [_find("contradicts", "count", "you", m[0], sentence)]
    return []


def _too_few(sentences: list[str], rec: Record) -> list[dict]:
    """Fewer foes, or fewer of a band this moment's record numbers, than there are, where a passage first shows them and counts no more."""
    foes = [f for f in rec.fight.get("foes") or () if f.get("state") == "standing"]
    marks = {}
    for f in rec.scene:
        for kind, n in re.findall(r"\b([a-z][a-z' -]*?) (\d+)(?=[,.]| and\b|$)", f.lower()):
            marks.setdefault(_singular(kind.split()[-1]), set()).add(int(n))
    bands = {k: len(v) for k, v in marks.items() if len(v) > 1 and max(v) == len(v)}
    for r in rec.done:
        for m, n, head, _ in _so_many(str(r.get("say") or "")):
            if n > 1 and (re.fullmatch(rf"{_PEOPLE}|{_BEASTS}|man|woman", head) or _is_creature(head)):
                bands[head] = n
    if foes and len(foes) == len(rec.fight.get("foes") or ()) and len(foes) > 1:
        bands[Creature(foes[0], foes).kind] = len(foes)
    if not bands and len(foes) == 1:
        bands[Creature(foes[0], foes).kind] = 1
    if not bands:
        return []
    most = max(bands.values())
    everyone = " ".join(sentences).lower()
    told = [(s, m, n, head) for s in sentences for m, n, head, _ in _so_many(s) if head in bands or head in _SHAPES or re.fullmatch(rf"{_PEOPLE}|{_BEASTS}|man|creature|shape", head)]
    over = told and rec.fight.get("foes") and told[0][2] > len(rec.fight["foes"]) + len(rec.fight.get("allies") or ()) and told[0][2] > most
    if not told or not over and max(sum(n for *_, n, h in told if h == head) for *_, head in told) >= min(bands.get(told[0][3], most), most) or not over and re.search(r"\b(?:others|another (?:one|figure|man|of them)|more (?:of them|behind|follow)|the rest|third|fourth|fifth|remaining|behind them|(?:pack|band|group) of|several|nearest|closest|first)\b", everyone):
        return []
    sentence, m, n, head = told[0]
    low = sentence.lower()
    total = len(rec.fight.get("foes") or ()) + len(rec.fight.get("allies") or ())
    if total and n > total and _COMING.search(low) and not _TRIED.search(low[:m.start()]):
        return [_find("contradicts", "count", "", m[2] or m[4], sentence)]
    if n > 1 and n < bands.get(head, most) and _COMING.search(low) and not _TRIED.search(low[:m.start()]) and not re.search(r"\b(?:of the|the|both|these|those)\s+$", low[:m.start()]):
        return [_find("contradicts", "count", "", m[2] or m[4], sentence)]
    return []


def _is_creature(head: str) -> bool:
    from engine import phantoms
    return any(re.split(r"[\s-]+", str(n).lower())[-1] == head for n in phantoms._bestiary().values())


def _of_the_same(sentence: str, head: str, rec: Record) -> bool:
    """Whether a sentence and a fact speak of the same things: of the noun, and of where it is or what it does besides."""
    here = _stems(sentence.lower()) - _LOOK - _OF_NO_USE
    return any(len((here & _stems(f.lower())) - _LOOK - _OF_NO_USE - {head, head + "s"}) > 0 and head in {_singular(w) for w in re.findall(r"[a-z]+", f.lower())} for f in rec.scene)


def _asked_for(lines: list[str], rec: Record) -> list[dict]:
    """A contract's number told as another one: of the thing it asks for, or of "them" when only one contract is spoken of."""
    wants = [(m[2].lower().split(), _number(m[1].lower())) for f in (*rec.scene, rec.said) for m in _ASKS_FOR.finditer(f)]
    heads = {_singular(k): {n for x, n in wants if _singular(k) in map(_singular, x)} for w, _ in wants for k in w if len(k) > 2 and k not in _LOOK}
    for i, line in enumerate(lines if wants else ()):
        low = line.lower()
        for m in re.finditer(rf"\b(\d+|{'|'.join(list(wages.SMALL_NUMBERS)[1:])})\s+(?:of (?:'em|\u2019em|them|the|those)\s*)?((?:[a-z'-]+\s*){{0,4}})", low):
            head = next((h for h in heads if h in [_singular(w) for w in m[2].split()]), None)
            if not head and re.search(r"\bof (?:'em|\u2019em|them)", m[0]):
                head = next((h for h in heads if h in map(_singular, re.findall(r"[a-z]+", (lines[i - 1].lower() if i else "") + " " + low[:m.start()]))), None)
            if not head and len(wants) == 1 and re.search(r"\bof (?:'em|\u2019em|them)", m[0]) and re.search(r"\b(?:want|need|ask|require|call)s?\b", low[:m.start()]):
                head = next(iter(heads))
            if head and _number(m[1]) not in heads[head] and not re.search(r"\b(?:more|another|first|last|left|already|have|got)\s*$", low[:m.start()]):
                return [_find("contradicts", "count", "", " ".join(m[0].split()), line)]
    return []


def _numbers(sentences: list[str], spoken: list[str], rec: Record) -> list[dict]:
    """A number told of something the record numbers, a foe, what is in view or any thing its facts count, that is not the record's: more
    than it has, or fewer where the same words name the same things and the passage does not count up to them."""
    facts = [(head, n, how) for f in (*rec.scene, *(str(r.get("say") or "") for r in rec.done)) for _, n, head, how in _so_many(f)]
    facts += [(_singular(objects._head(str(m.get("what")))), int(m.get("count") or 1), set()) for m in rec.moves]
    facts += [(_singular(objects._head(re.sub(r"\s*x\d+$", "", str(p)))), int(n[1]) if (n := re.search(r"x(\d+)$", str(p))) else 1, set()) for p in rec.pack or ()]
    facts += [("branch", _number(m[1]) or 0, set()) for f in (*rec.scene, rec.said) for m in re.finditer(rf"\b(?:forks?|splits?|divides?|branches) (?:in|into) (\d+|{'|'.join(list(wages.SMALL_NUMBERS)[1:])})\b", f.lower())]
    foes = [Creature(f, rec.fight["foes"]).kind for f in rec.fight.get("foes") or ()]
    seen = {n for f in (*rec.scene, *(str(r.get("say") or "") for r in rec.done)) if re.search(r"\b(?:in view|at a distance|you see)\b", f.lower()) for _, n, _, _ in _so_many(f)} if not foes else set()
    kin = lambda head: set().union({head}, *(g for g in _ALIKE if head in g))
    told_all = [(head, n) for s in sentences for _, n, head, _ in _so_many(s)]
    out = []
    for sentence in sentences + spoken:
        low = _numbered(sentence.lower())
        for m in re.finditer(rf"\b(?:splits?|forks?|divides?|branches) (?:in |into )?({_NUM}) (?:\w+ )?(?:ways?|paths?|roads?|branches|directions|tracks|trails|forks)\b", low):
            if (had := {n for h, n, _ in facts if h in ("branch", "fork")}) and _number(m[1]) not in had:
                out.append(_find("contradicts", "count", "", m[0], sentence))
        for m in re.finditer(rf"\b({_NUM}) of the (?:\w+ )?([a-z]+s)\b", low):
            for f in (*rec.scene, rec.said):
                if (had := re.search(rf"\b({_NUM}) of the ({_NUM}) (?:\w+ )?{m[2]}\b", f.lower())) and _number(m[1]) not in (_number(had[1]), _number(had[2])) and re.search(r"\b(?:has|have|had|got|done|with|finished|gathered|cut|made)\b", low[:m.start()]):
                    out.append(_find("contradicts", "count", "", m[0], sentence))
        for m, told, head, how in _so_many(sentence):
            lead = low[:m.start()]
            if told < 2 or re.search(r"\b(?:other|another|more|of the|or|about|some|nearly|perhaps|first|last|next|every)\s+$", lead) or sentence in spoken and re.search(r"\b(?:if|when|would|could|might|maybe|perhaps|wish|want|need)\b[^,;]*$", lead):
                continue
            kinds = [k for k in foes if re.fullmatch(_one_or_more(k), m[2].split()[-1]) or re.fullmatch(rf"{_BEASTS}s?", m[2].split()[-1])]
            same = [(n, words) for h, n, words in facts if h in kin(head)]
            alike = set().union(*(w for _, w in same))
            has = {len(kinds)} if kinds else {n for n, _ in same}
            if not has and head in _SHAPES and len(seen) == 1:
                has = seen
                same = [(n, set()) for n in seen]
            if not has or told in has or told == sum({n for f in (*rec.scene, rec.said) for _, n, h, _ in _so_many(f) if h in kin(head) and sum(1 for _, _, x, _ in _so_many(f) if x in kin(head)) > 1}):
                continue
            whole = m[1] == "both" or bool(re.search(r"\b(?:all|the|those|these)\s+$", lead))
            counted = sum(n for h, n in told_all if h in kin(head))
            if re.match(r"\s+(?:in all|total|in total|altogether|to finish)\b", low[m.end():]) and told != max(has):
                out.append(_find("contradicts", "count", "", m[2] or m[4], sentence))
                continue
            fewer = told < min(has) and not kinds and len(has) == 1 and (how & alike or whole or _of_the_same(sentence, head, rec) or head in _SHAPES and has == seen) \
                and counted not in has and not re.search(r"\b(?:first|last|remaining|left|nearest|one of|others?|third|fourth|fifth|another|rest of)\b", low)
            if told > max(max(has), sum(has)) or fewer:
                out.append(_find("contradicts", "count", "", m[2], sentence))
    return out


# ---- the dead and the fled
_BEASTS = _any("creature beast monster brute predator animal foe enemy attacker scavenger horror reptile hunter stalker fiend assailant opponent corpse")
_PEOPLE = _any("man woman fighter raider warrior figure stranger outlaw brigand bandit thief pirate rogue thug victim cutthroat marauder ruffian villain soldier swordsman spearman "
               "archer captain robber scout mercenary")
_ORDINAL = _any("first second third fourth fifth sixth")
_STILL = re.compile(r"^\W*(?:and\s+)?(?:motionless|lifeless|unmoving)\W*$|\b(?:lies?|lying|sprawls?|sprawled)\s+(?:\w+\s+)?face[- ]?down\b|"
                    r"\b(?:lies?|lay|lying|goes|going|went|falls?|falling|fell|remains?|remaining|turns?|turning|sprawls?|settles?|slumps?|comes? to rest)\s+(?:\w+\s+){0,2}?"
                    r"(?:(?:motionless|lifeless|dead|limp|unmoving|inert)\b|still\b(?=\s*(?:[.,;:|]|$|among|on|against|where|beneath|under|forever|and\b|upon|at\b)))"
                    r"|\b(?:is|are)\s+(?:now\s+|quite\s+)?(?:motionless|lifeless|dead|still(?=\s*(?:[.,;:|]|$)))\b|\b(?:collaps|crumpl|fall|drop)\w*\s+(?:completely|instantly|dead|lifeless|like a (?:puppet|marionette|felled))"
                    r"|\b(?:does not|doesn't|do not|never|no longer|cannot|can't|neither|without)\b(?:(?!\broom\b)[^,;:|]){0,40}?\b(?:mov\w+|ris(?:e|es|ing)|stir\w*|get(?:ting)? up|breath\w*)(?:\s+again\b|(?=\s*(?:[.,;:|]|$)))"
                    r"|\b(?:remains?|stays?|lies) (?:there|where (?:it|he|she|they) \w+), (?:still|unmoving|motionless)\b|\bstop(?:s|ped)? (?:moving|breathing|twitching|struggling)\b|\bbreath(?:ing)? (?:stops|ceases|has ceased)\b"
                    r"|\bstays? (?:there|down)\b(?=\s*(?:[.,;:|]|$))|\bwithout (?:another|a) (?:sound|twitch)\b|\b(?:signal|mark)\w* (?:a |the |its )?(?:\w+ )?end\b")
# a fall, or how a body lies: a death unless the words after it show the creature alive
_FELL = re.compile(r"\b(?:collaps|crumpl)(?:es|e|ed|ing)\s+(?!(?:nearly|almost|half|partly|briefly)\b)(?:\w+ly\s+)?(?:(?:forward|sideways|backward|inward|outward|face down|flat|entirely|beneath|under|like|before|at)\b"
                   r"|(?:(?:in|on)?to|on|in)\b(?!\s+(?:its|his|her|their|one|both) (?:haunch|knee|hand|elbow|belly|rump|stomach)\w*)|(?=\s*(?:[.,;:|]|$)))"
                   r"|\b(?:falls?|drops|crashes|topples|tumbles)\s+(?:flat|heavily|heavy|hard)\b|\bhits? the (?:[\w-]+\s+){1,4}?(?:with an? (?:[\w-]+,? ){0,3}?thud|hard|like an? )"
                   r"|\b(?:limp|lifeless|cooling|motionless|unmoving)\s+(?:\w+\s+)?(?:bulk|heaps?|forms?|bod(?:y|ies)|flesh|hide)\b"
                   r"|\b(?:lies?|lying|remains?|sits?|rests?)\s+(?:\w+\s+)?(?:crumpled|slumped|twisted|heaped|scattered|broken|in a (?:\w+ )?heap|on its side)\b")
_LIVES = re.compile(r"\b(?:haunches|gasping|lurches|twitches|pants|panting|whimpers|rises|rising|staggers|scrambles|struggles|snarls|growls|lashes|lunges|snaps|tries|gets up|pushes itself|claws|crawls|recovers|regains|back (?:up|to its feet)|still (?:alive|breathing|moving))\b")
_SLAIN = re.compile(r"\b(?:life|the light)\b(?: \w+){0,2}? (?:drain|ebb|fade|seep|flee|slip|spill|leak|bleed)(?:s|es|ing)? (?:from|out|away)\b(?! (?:its|his|her|their|the) (?:\w+ )?eyes)|\bend(?:s|ing) (?:the|its|his|her|their) (?:struggles?|suffering|days)\b|"
                    r"\blife (?:\w+ )?(?:leaves?|leaving|left|has left|is gone|goes out)\b|\bno life (?:remains|is left|left)\b|\bend(?:s|ing) (?:any chance of |its |his |her |their |the )+(?:life|lives)\b"
                    r"|\beyes?\b[^,;:|]{0,30}\b(?:go(?:es)?|going|turns?|turning|falls?)\s+(?:dark|dull|dim|blank|glassy|vacant|empty)\b|\beyes? glaz(?:e|es|ing) over\b"
                    r"|\b(?:corpses?|carcass(?:es)?)\b|(?<!that )(?<!sound )(?<!sounds )\b(?:dies|died)\b(?!\s+(?:in (?:its|his|her|their|the)|out\b|away|down|into|as quickly))|\b(?:dying instantly|is slain|slain|kill(?:s|ed)|is dead|are dead|lies? dead)\b"
                    r"|\bstruggle (?:ceases|ends|stops)\b|\b(?:last|final) (?:breath|shudder)\b|\bnever (?:to )?rise\b|\b(?:breathes?|moves?|stirs?|rises?|fights?|hunts?) no more\b|\bbleeds? (?:out|dry)\b|\bbled (?:out|dry)\b"
                    r"|\b(?:the )?(?:light|life) (?:goes out of|leaves|has left|has gone from) [^.;:|]{0,30}\beyes\b|\bdown for good\b|\bfor the last time\b|\bdead before\b|\bis done for\b"
                    r"|\bthe last of the [a-z-]+ (?:is |are |lies? |falls?|has |have )?(?:dealt with|dead|down|done|falls?|finished|gone)\b|\bgives? (?:a|one|its|his|her) (?:last|final)\b(?! (?:look|glance|nod|wave|word|smile|bow|push|tug|pull|shove|turn))")
# what somebody does to a creature that ends it, or takes it: the creature is told of after the verb
_ENDED = re.compile(r"\b(?:kill(?:s|ed)?|slays?|slew|slain|finish(?:es|ed)? off|cuts? down|puts? (?=[^.;:|]{0,30}\bto (?:the sword|death)\b)|ends? the life of|dispatch(?:es|ed)?|behead(?:s|ed)?|executes?d?)\b")
_TOOK = re.compile(r"\b(?:binds?|bound|ties|tie|shackles?|ropes?|trusses|truss|lashes) (?:up )?(?:the [\w' -]{2,24}?(?:wrists|hands|arms|legs|feet)\b|the \w+ up\b|(?:his|her|its|their) (?:wrists|hands|arms|legs|feet)\b)"
                   r"|\b(?:drags?|leads?|marche?s?|hauls?|carr(?:y|ies)) [^.;:|]{2,24}\b(?:away|off)\b[^.;:|]{0,16}\b(?:chains|irons|shackles|bonds|custody)\b|\b(?:is|are) (?:taken|led) (?:away|prisoner|captive)\b|\btakes? [^.;:|]{2,24} (?:prisoner|captive)\b")
_FLED = re.compile(r"(?<!to )(?<!life )(?<!not )(?<!n't )(?<!never )\b(?:flees?|fleeing|fled|bolts|bolted|turn(?:s|ing) tail|takes? (?:to its heels|flight)|runs? off|escapes (?:into|through|toward|towards)|slips? away(?! from)|slinks? (?:away|off)|scrambles? away"
                   r"|scurr(?:y|ies) (?:away|off)|(?:retreat|vanish|disappear|melt)(?:s|es|ing|ed)? (?:back )?(?:into|toward|towards|behind|over|beyond)(?! an? )|break(?:s|ing)? into a (?:\w+ )?(?:sprint|run)"
                   r"|abandon(?:s|ed)? the (?:fray|fight)|have abandoned their positions|(?:scuttl|lop|scamper|bound|trot|limp|slither|flap|crawl|sprint|dash|race|tear|pelt|skitter|hobbl|stumbl|gallop|charg)(?:e?s|ing) (?:off|away)(?! (?:the|a|your|its|his|from) (?:blow|strike|blade))"
                   r"|breaks? (?:and|to) runs?|runs? for (?:the|his|her|its|their)|makes? (?:a run|a break|off)(?! with)|(?:has|have|is|are) (?:fled|escaped|got away|gone to ground)|escapes?(?= in\b|\s*[.,;:|]|$)|gets? away|scatters?(?=\s*[,.;:|]|\s+(?:into|in|to|before|across)\b|$)"
                   r"|takes? off(?= (?:into|toward|through|across|down|up|running)|\s*[.,;:|]|$)|(?:worked|wriggled|slipped|pulled) (?:[\w']+ ){0,3}?(?:loose|free) and is gone)\b")
_CLAUSE = re.compile(r"[,;:|]|\s(?:as|while|before|until|but|when|where|then|because|after|and)\s")


def _one_or_more(kind: str) -> str:
    """The pattern of a creature's name, one or several: wolf, wolves."""
    from engine import quests
    return "(?:" + "|".join(dict.fromkeys(re.escape(k) for k in (quests.plural(kind), kind + "s", kind))) + ")"


class Creature:
    def __init__(self, foe: dict, foes: list[dict]):
        self.name, self.state = str(foe.get("name") or ""), str(foe.get("state") or "")
        words = re.findall(r"[a-z'-]+", self.name.lower().removeprefix("the "))
        self.kind = words[-1] if words else ""
        twins = [f for f in foes if str(f.get("name") or "").lower().endswith(self.kind)]
        self.mark = words[0] if len(words) > 1 and len(twins) > 1 else ""


_ALL_OF = re.compile(rf"\b(both|neither|a pair of|the pair of|all {_any('three four five')}|{_any('two three four five')})\b")


def _all_of(words: str) -> int:
    return 2 if words in ("both", "neither") or "pair" in words else wages.SMALL_NUMBERS[words.split()[-1]]


_PART = re.compile(r"\b(?:its|his|her|their|\w+'s)\s+(?:[\w-]+\s+){0,3}?(?!(?:body|bodies|frame|form|bulk|mass|weight|limbs|legs|carcass|corpse|eyes?|breath|chest)\b)([\w-]+)\s+(?:\w+ly\s+)?$")


def _of_a_part(clause: str, at: int, foes: list[Creature]) -> bool:
    """Whether what stands before the verb is something of a creature's (a sneer, a hiss, jaws, a tail) and not the creature."""
    m = _PART.search(clause[:at].lower())
    return bool(m) and not re.fullmatch(rf"(?:{_BEASTS}|{_PEOPLE})s?|" + "|".join(_one_or_more(f.kind) for f in foes if f.kind), m[1]) \
        and m[1] not in ("one", "ones", "other", "others", "two", "three", "pack", "last", "first", "second", "third", "rest", "it", "both", "remaining", "alpha")


_FRIEND: list[Creature] = []                                              # the one last told of is no foe


def _whom(clause: str, foes: list[Creature], last: list[Creature] | None, friends: set[str]) -> tuple[list[Creature] | None, bool]:
    """(the foes a clause is of, whether by one's own mark): None when it names nobody, _FRIEND when it is of someone else."""
    low = clause.lower()
    marked = [(m.start(), f) for f in foes if f.mark for m in re.finditer(rf"\b{re.escape(f.mark)}\b", low)]
    if marked:
        return [max(marked, key=lambda x: x[0])[1]], True
    if re.search(r"\bthe (?:larger|smaller|taller|shorter|bigger|nearer|nearest|closest|other|first|second|last|remaining|wounded|foremost) (?:of (?:the|them)\b|one\b|companion\b)", low):
        return foes, False
    beaten = [f for f in foes if f.state == "yielded"]
    if beaten and re.search(r"\b(?:yield\w*|surrender\w*|gave up|had begged|begging)\b", low):
        return beaten, False                                             # "where it lay yielding"
    if re.search(r"\b(?:the|a) (?:\w+ )?(?:woman|girl|boy|child)\b", low) and "bystander" in friends:
        return _FRIEND, False
    if own := [f for f in foes if f.kind and re.search(rf"\b{_one_or_more(f.kind)}\b", low)]:
        return own, False
    if re.search(rf"\b(?:{_BEASTS}|{_PEOPLE})s?\b", low):
        return foes, False
    if re.search(r"\byou\b|\byour\b", low) or friends & set(re.findall(r"[A-Z][a-z]+", clause)):
        return _FRIEND, False
    if last and re.search(r"\b(?:it|its|he|his|she|her|him|they|their|them)\b", low):
        return last, False
    if len(foes) == 1 and foes[0].state != "unknown" and re.search(r"\bthe (?:\w+ )?(?:form|spirit|phantom|shade|thing|body|shape|bulk|figure|apparition|light|horror)\b", low):
        return foes, False                                               # the only one there is, by any name
    return None, False


def _strangers(sentences: list[str], foes: list[Creature]) -> bool:
    """Whether a passage tells of more people than the fight has foes: a man and a woman, or several fighters, where there was one."""
    low = " ".join(sentences).lower()
    of_it = " ".join(s.lower() for s in sentences if re.search(rf"\b{re.escape(foes[0].kind)}\b", s.lower()))
    he, she = re.search(r"\b(?:he|his|him)\b", of_it), re.search(r"\b(?:she|her)\b", of_it)
    return len(foes) == 1 and (bool(re.search(r"\b(?:the|that|one) (?:remaining|last|other|second|surviving) (?:man|woman|brute|one|orc|bandit|foe|attacker|figure|warrior|thief)\b|\bsurvivor\b|\b(?:his|her|its|their) partner'?s?\b", low)) or bool(re.search(r"\bm[ae]n\b", low) or he) + bool(re.search(r"\bwom[ae]n\b", low) or she) > 1
                               or bool(re.search(r"\b(?:fighters|raiders|warriors|outlaws|men)\b", low)))


def _unmet(sentences: list[str], rec: Record) -> list[Creature]:
    """The creatures a passage shows that the record says nothing of, by the names of the bestiary (engine/phantoms.py)."""
    from engine import phantoms
    known = " ".join([rec.said, *rec.scene, *(str(p) for p in rec.pack or ()), *(_named(r) for r in rec.undone)])
    text, every = " ".join(sentences), list(phantoms._bestiary())
    names = phantoms.named(text, every)
    names += [n for n in phantoms.named(text, every, strict=False) if n not in names and re.search(rf"\b(?:{_ORDINAL}|last|other|remaining) {re.escape(n.lower())}", text.lower())]
    names = [n for n in names if not _mentions(known, n)]
    names = [n for n in names if re.search(rf"(?<!\bby )(?<!\bof )(?<!\blike )(?<!\babout )\b{_one_or_more(n.lower().split()[-1])}\b", text.lower())]      # "untouched by wolves"
    return [Creature({"name": n, "state": "unknown"}, []) for n in names]


def _creatures(sentences: list[str], spoken: list[str], rec: Record) -> list[dict]:
    """A foe told dead or fled that the fight has otherwise, or one no record knows. When only a common word names it ("the creature") and
    one of its kind is dead, the telling is that one's, unless the one still up is the one this moment's record speaks of."""
    rows = [f for f in rec.fight.get("foes") or () if isinstance(f, dict)]
    foes = [Creature(f, rows) for f in rows] or _unmet(sentences, rec)
    if rows and not any(f.kind for f in foes if re.search(rf"\b{_one_or_more(f.kind or '-')}\b", " ".join(sentences).lower())) and all(f.state == "dead" for f in foes):
        foes += _unmet(sentences, rec)                                   # a body of a kind this fight never had
    out = _captives(sentences, rec) + _givers_in(sentences, rec)
    if not rows and (body := _bodies(sentences, rec)):
        return out + body
    if not foes:
        return out
    friends = {w for a in rec.fight.get("allies") or () for w in str(a.get("name") or "").split()[:1]}
    if re.search(r"\b(?:the|a) (?:captive )?(?:woman|girl|boy|child)\b[^.]*\b(?:free|freed|left|captive|taken|tied|cries|runs|away|bound)\b|\bcaptive (?:woman|girl|boy|child)\b", " ".join([rec.said, *rec.scene]).lower()):
        friends.add("bystander")
    spared = [f for f in foes if any(f.name.lower() in str(r.get("say") or "").lower() and re.search(r"\b(?:spares|lets? go)\b", str(r.get("say"))) for r in rec.done)]
    tested = spared + [f for f in foes if f.state == "standing" and any(f.name.lower() in x.lower() and re.search(r"\b(?:wounded|barely standing)\b", x) for x in rec.scene)]
    struck = [] if re.search(r"\b(?:falls?|does not rise|dies|dead|killed|slain|drops|is down|goes down)\b", rec.said) else [f for f in foes if f.state == "standing" and f.name.lower() in rec.said.lower()]
    many, seen, last = _strangers(sentences, foes), None, None
    lying = re.compile(rf"\b(?:dead|slain|fallen)\s+(?:{'|'.join([_BEASTS + 's?', *(_one_or_more(f.kind) for f in foes if f.kind)])})\b")
    before = " ".join([rec.said, *rec.scene]).lower()
    lying = None if re.search(r"\b(?:dead|killed|slain|corpses?|carcass(?:es)?|bodies)\b", before) else lying
    for at, sentence in enumerate(sentences):
        begin, here = 0, None
        for part in [*(m.start() for m in _CLAUSE.finditer(sentence)), len(sentence)]:
            clause, begin = sentence[begin:part], part
            low = clause.lower()
            dead, gone = _STILL.search(low) or _SLAIN.search(low) or lying and lying.search(low), _FLED.search(low)
            if not dead and (fell := _FELL.search(low)) and not _LIVES.search(" ".join([low[fell.start():], sentence[begin:], *sentences[at + 1:at + 2]]).lower()):
                dead = fell
            told = dead or gone
            if told and not re.match(r"without|do|never|no |can|neither|signal|mark", told[0]) and _of_a_part(clause, told.start(), foes) and not (dead and _SLAIN.search(low)):
                dead = gone = told = None
            if gone and not dead and re.match(r"[,;\s]*\w+ing\b", low) and re.match(r"\W*you\b", sentence, re.I):
                gone = told = None                                         # "you stumble back as it lunges, retreating": you
            does = _ENDED.search(low) or _TOOK.search(low)
            if does and not _TRIED.search(low[:does.start()]) and not re.search(r"\b(?:is|are|was|were|been|be)\s+$", low[:does.start()]) and (whom := _whom(clause[does.end() if _ENDED.match(does[0]) else does.start():], foes, last, friends)[0]):
                fits = {"dead"} if _ENDED.match(does[0]) else {"yielded", "down", "dead"}
                if whom and not any(f.state in fits for f in whom):
                    out.append(_find("unbacked" if whom[-1].state == "unknown" else "contradicts", "creature", whom[-1].name, whom[-1].name, sentence))
                    last = whom
                    continue
            if dead and struck and not last and re.match(r"\W*(?:and |then )?(?:his|its|her|their|he|it|she)\b", low):
                last = struck                                            # nobody named yet: the one the blow fell on
            who, exact = _whom(clause[:told.start()] if told and not (lying and lying.match(told[0])) else clause, foes, last, friends)
            if who is None and dead:
                who, exact = _whom(clause, foes, last, friends)
            here = who if who is not None else here if here is not None or not (dead and _SLAIN.search(low)) else last
            last = here or last
            seen = who[0] if exact else seen
            if not told or not here or re.search(r"\b(?:if|as if|like|would|could|might|almost|nearly|not yet|before it can)\b", low[:told.start()]):
                continue
            strong = bool(_SLAIN.search(low))
            fits = {"dead"} | (set() if strong else {"down"} if many and re.search(r"\b(?:motionless|lifeless|unmoving|breath\w*|for good)\b", low[dead.start():]) and "without" not in dead[0] else {"yielded", "fled", "down"}) if dead else {"fled"}
            right = [f for f in here if f.state in fits and not (dead and f.state == "yielded" and f in spared and re.search(r"\b(?:limp|lifeless|motionless|unmoving|cooling)\b", low)) or gone and not dead and f in spared]
            wrong = [f for f in here if f not in right and not (gone and not dead and f.state == "unknown" and f.kind in _SMALL)]
            if dead and re.search(r"\b(?:still|motionless|unmoving)\b", dead[0]) and not _SLAIN.search(low) and re.search(r"\b(?:gaze|eyes (?:fixed|on|never|track|follow)|star(?:es|ing)|watch\w*|scorn|sneer\w*|face (?:hard|set)\w*|waiting|listen\w*|weapon (?:raised|ready)|guard|head (?:\w+ )?(?:rises|lifts|turns|tilts)|tilt\w*|hiss\w*|warning|coil\w*)\b", sentence.lower()):
                continue                                                 # stock-still, and watching you
            if dead and re.search(rf"\bby (?:the |a |any )?(?:\w+ )?{_one_or_more(wrong[-1].kind or '-') if wrong else '-'}\b", low):
                continue                                                 # "untouched by wolves"
            if dead and (n := _ALL_OF.search(low)):
                right = right if len(right) >= _all_of(n[1]) else []
            if not wrong or len(here) == 1 and right:
                continue
            now = dead and not re.search(r"\b(?:corpses?|carcass(?:es)?|lies|lie|lay|lying|fallen|sprawl\w*|bod(?:y|ies) of|dead)\b", low) and any(f in struck for f in wrong) and not re.search(r"\b(?:bound|tied|captive|prisoner|partner|companion|comrade|kin|fellow)\b", low)
            if right and (seen in right or not now and not any(f in tested for f in wrong)):
                continue                                                 # a death told now is of the one this moment's blow struck
            near = any(re.search(rf"\b{_one_or_more(wrong[-1].kind or '-')}\b", f.lower()) and re.search(r"\b(?:close by|here|awake|within reach|at your side|in front of)\b", f.lower()) for f in (*rec.scene, rec.said))
            verdict = "unbacked" if many or wrong[-1].state == "unknown" and not near else "contradicts"
            whose = next((f for f in wrong if f in tested or now and f in struck), wrong[-1])
            out.append(_find(verdict, "creature", whose.name, whose.name, sentence))
    dead = sum(1 for f in foes if f.state == "dead")
    if not out and rows and not dead and not any(f.state in ("down", "unknown") for f in foes) and not _DEATH.search(f"{rec.said} {' '.join(rec.scene)}".lower().replace("nobody fell", "")):
        for sentence in sentences:                                       # a body where the fight left none
            if _LIVES.search(sentence.lower()) or re.search(r"\b(?:lash|kick|swing|roll|groan|reach|grab|stab|spit|curse|crawl|grope|rear)(?:e?s|ing)\b", sentence.lower()):
                continue                                                 # "the fallen man lashes out"
            if (m := _LAID_LOW.search(sentence.lower()) or _A_BODY.search(sentence.lower()) or _KILLED.search(sentence.lower())) and not _TRIED.search(sentence.lower()[:m.start()]):
                extra = (o := re.search(r"\b(second|third|fourth|fifth)\b", sentence.lower())) and ("second", "third", "fourth", "fifth").index(o[1]) + 2 > len(foes)
                out.append(_find("unbacked" if extra or _strangers([sentence], foes) else "contradicts", "creature", m[0], m[0], sentence))
                break
    for sentence in sentences if rows else ():
        if (n := re.search(rf"{_ALL_OF.pattern}\s+(?:\w+\s+)?(?:corpses|carcasses|dead)\b", sentence.lower())) and _all_of(n[1]) > dead:
            out.append(_find("contradicts", "creature", foes[-1].name, n[0], sentence))
    for line in spoken if rows else ():
        for n in re.findall(r"\b(one|two|three|four|\d+) (?:down|dead)\b", line.lower()):
            if _number(n) and _number(n) > dead:
                out.append(_find("contradicts", "creature", foes[0].kind, line, line))
    return out


_FOLK = (r"(?:man|woman|boy|girl|child|guard|bandit|thief|figure|sentry|knight|priest|clerk|pilgrim|(?!(?:river|water|timber|ember|flower|winter|summer|weather|corner|matter|"
         r"paper|leather|shutter|lantern|air|floor|door|clover|cover|centre|center|letter|ladder|rafter|embers?)\b)[a-z]{2,}(?:er|or|man|woman|smith|herd|ller))")
_A_BODY = re.compile(rf"\b(?:(?P<of>[\w-]+)(?:'s|s')\s+(?:[\w-]+\s+)?(?:carcass|corpse|dead body|remains)|(?:carcass(?:es)?|corpses?|dead bod(?:y|ies)) of (?:a|an|the|two|three|several)\s+(?:[\w-]+\s+){{0,2}}?[\w-]+|remains of (?:a|an|the)\s+(?:[\w-]+\s+)?(?:{_FOLK}|{_BEASTS})"
                     rf"|(?:the|a|an|two|three|several|both)\s+(?:[\w-]+\s+)?(?:carcass(?:es)?|corpses?|dead bod(?:y|ies))|(?:dead|slain|murdered|lifeless|drowned)\s+(?:{_FOLK}|{_BEASTS})s?)\b(?!\s+of\b)")
_ONE_DIES = re.compile(r"\b(?!(?:The|A|An|It|Its|Your|You|His|Her|Their|This|That|One|Some|In|On|At|As|By|With|From|Somewhere|Nothing|Every|Each|Now|Then|And|But|All|Sparks?|What)\b)[A-Z][a-z]+(?: [A-Z][a-z]+)?\b(?!')[^.;:|]{0,50}?\b(?:(?:is|lies|falls?|drops?) (?:dead|lifeless)\b(?! (?:asleep|tired|set|sure))|dead before\b|dies\b(?! (?:away|down|out))|is (?:killed|slain|murdered)|breathes? (?:his|her) last|bleeds out)")
_KILLED = re.compile(rf"\b(?P<who>(?:the|a|an)\s+(?:[\w-]+\s+)?(?:{_FOLK}|{_BEASTS}))\s+(?:(?:is|lies|falls?|drops?)\s+(?:\w+\s+)?(?:dead|killed|slain|lifeless)|(?:gives? (?:a|its|his|her) (?:last|final) \w+ and )?dies\b(?! (?:away|out|down))|bleeds out|breathes? (?:his|her|its|their) last)")
_SLAIN_HERE = re.compile(r"\blife (?:leaves|drains|ebbs|flees|fades|slips) (?:from )?(?:its|his|her|their)\b|\b(?:its|his|her|their) (?:body|limbs|frame) (?:goes?|falls?|turns?) (?:limp|still|slack)\b|\bbleeds? out\b|\bbreathes? (?:its|his|her) last\b|\b(?:its|his|her) (?:last|final) breath\b")
_LAID_LOW = re.compile(r"\b\w+'s (?:body|corpse) (?:cools|stiffens|lies still|lies|sprawls|swings)\b|\b(?:the fallen (?:man|woman|bandit|foe|figure)(?:'s)?|(?:body|corpse) of (?:his|her|its|their|the) (?:\w+ )?(?:companion|friend|comrade|leader|kin|mate)s?|eyes (?:wide|open|glassy)(?: and| but)? (?:unmoving|unseeing|sightless|blank)|"
                       r"(?:now |lies |lying )(?:lies )?(?:still|sprawled)[^.;:|]{0,40}\b(?:collapsed|unmoving|lifeless|unseeing|caved)|sprawled[^.;:|]{0,40}\bunmoving)\b")
_DEATH = re.compile(r"\b(?:dead|die[sd]?|kill\w*|slain|corpses?|carcass(?:es)?|bod(?:y|ies)|remains|fallen|skinn\w+|butcher\w*|slaughter\w*)\b")


def _bodies(sentences: list[str], rec: Record) -> list[dict]:
    """Outside a fight, a body lying here or a death told of, when no fact the game gave speaks of anything dead."""
    if _DEATH.search(" ".join([rec.said, *rec.scene, *(_named(r) for r in rec.undone)]).lower()):
        return []
    for sentence in sentences:
        if (m := _SLAIN_HERE.search(sentence.lower())) and not _TRIED.search(sentence.lower()[:m.start()]) and re.search(rf"\b(?:{_BEASTS}|{_PEOPLE})\b", " ".join(sentences).lower()) and re.search(r"\b(?:blade|sword|arrow|axe|knife|dagger|spear|club|hammer|mace|bolt|shaft|strike|blow|staff|bow)\b", " ".join(sentences).lower()):
            return [_find("unbacked", "creature", m[0], m[0], sentence)]
        m = _KILLED.search(sentence.lower()) or _A_BODY.search(sentence.lower()) or _ONE_DIES.search(sentence)
        if m and not _TRIED.search(sentence.lower()[:m.start()]) and not re.search(r"\b(?:wagon|cart|ship|boat|building|house|tree|beetle|insect|fly|flies)\b", m[0]):
            return [_find("unbacked", "creature", m[0], m[0], sentence)]
    return []


_SMALL = set("cat dog rabbit hare mouse squirrel frog toad deer fox goat hen chicken goose bird rat lizard".split())       # a street or a wood has its own
_BIRDS = set("raven crow rook lark sparrow finch quail pigeon starling gull dove owl hawk jackdaw magpie heron thrush partridge pheasant wren swallow".split())
_FLIES = re.compile(r"\b(?:(?:have |has )?(?:long since )?flown (?:away|off)|tak(?:e|es|ing) (?:flight|wing|off)|(?:burst|erupt|scatter|explode|flutter|rise|lift|startle)s?\b[^.;:|]{0,30}?\b(?:up|upward|from|into|away|off|suddenly)|fl(?:y|ies) (?:off|away)|bounds? (?:off|away))\b")


def _wild(sentences: list[str], rec: Record) -> list[dict]:
    """What the record says is still in view, told as gone off."""
    out = []
    for fact in rec.scene:
        m = re.match(r"In view[^:]*:\s*(.+?)(?:[,.;]|$)", fact)
        if not m or re.search(r"\b(?:startl\w+|flew|flown off|fled|gone)\b", re.sub(r"\b(?:not|nothing|none|never)\b[^.]*", "", " ".join(rec.scene) + rec.said).lower()):
            continue
        names = (_stems(m[1]) | {_singular(w) for w in re.findall(r"[a-z]+", m[1].lower())}) - {"flock", "swarm", "herd", "pack", "covey", "group"} - _LOOK
        names |= {"bird", "birds", "flock"} if any(n in _BIRDS or _singular(n) in _BIRDS for n in names) else set()
        for sentence in sentences:
            low = sentence.lower()
            gone = _FLIES.search(low) or _FLED.search(low)
            if re.search(r"\bat a distance\b", m[1]) and gone and not re.search(r"\b(?:gone|vanish\w*|away|out of sight|over the|toward|towards|horizon|sky)\b", low):
                continue                                                 # startled up, and still about
            if gone and names & _stems(low[:gone.end()]) and not _TRIED.search(low[:gone.start()]):
                out.append(_find("contradicts", "creature", "", m[1], sentence))
                break
    return out


_CARRIED_OFF = re.compile(r"\b(?:haul|drag|pull|bundle|wrestle|force|shove|carr(?:y|ie))(?:s|es|ing)? (?:a|an|the|one) (?:[\w-]+ ){0,2}?(?:woman|man|girl|boy|child|figure|traveler|traveller|merchant|stranger) (?:away|off|into|toward|towards|behind|through|from)\b"
                          r"|\b(?:loop|tie|bind|cinch|wrap|knot|lash)(?:s|es|ing)? (?:a |the |some )?(?:\w+ )?(?:rope|cord|twine|bonds?) (?:\w+ )?(?:around|about|round) (?:his|her|their) (?:\w+ )?(?:wrists?|arms|ankles|hands)\b")
_LED_OFF = r"\b(?:lead|steer|march|take|drag|haul|pull|push|shove|hand|guide|escort|seize|bundle)(?:s|es|ing)? (?:hold of |charge of )?{who}\b(?:'s (?:arm|shoulder|collar|wrists?))?(?=[^.]*(?:\b(?:away|off|toward|towards|past|inside|through|over|into|by)\b|\.|,|$))|\b{who}\b[^.]*\b(?:is|being|are) (?:led|pulled|dragged|taken|marched|hauled|escorted) (?:away|off|toward|towards|past|inside|through|into|from)\b"
_VANISHED = re.compile(r"\b(?:vanished|disappeared|nowhere to be (?:seen|found)|no (?:sign|trace) of|(?:is|are|has|have) (?:since |already )?(?:gone|left|departed|slipped away)|cannot be found|not here)\b")


def _carried_off(sentences: list[str], rec: Record) -> list[dict]:
    """Somebody told as being dragged away or bound by others, when the record has them free or knows nothing of it."""
    known = " ".join([rec.said, *rec.scene, *map(_named, rec.undone)]).lower()
    if re.search(rf"\b(?:drag\w*|haul\w*|{_HELD}|seiz\w+|taken)\b", known.replace("tied shut", "")):
        return []
    for sentence in sentences:
        if (m := _CARRIED_OFF.search(sentence.lower())) and not _TRIED.search(sentence.lower()[:m.start()]) and not re.search(r"\byou\b", sentence.lower()[:m.start()].rsplit(",")[-1]):
            there = re.search(r"\b(woman|man|girl|boy|child|traveler|traveller|merchant)\b", m[0]) or re.search(r"\b(woman|man|girl|boy|child)\b", " ".join(sentences).lower())
            return [_find("contradicts" if there and there[1] in _stems(known) and re.search(rf"\b{there[1]}\b[^.]*\b(?:free|got away|unhurt|safe|escap\w+)\b", known) else "unbacked", "creature", "", m[0], sentence)]
    return []


_WORKERS = _any("workers laborers labourers farmhands hands harvesters reapers farmers figures travelers travellers pilgrims children villagers men women group")
_AFAR = re.compile(rf"\b(?:a few|several|some|two|three|four|five|a group of|the) (?:\w+ )?{_WORKERS}\b[^.]*\b(?:at work|some way off|in the (?:fields?|grain|distance)|ahead|here|nearby|in sight)\b|\bIn view\b[^.]*\b{_WORKERS}\b", re.I)


def _slipped_from_view(sentences: list[str], rec: Record) -> list[dict]:
    """People the record has about, told as gone out of sight, when nothing says they went."""
    if not any(_AFAR.search(f) for f in rec.scene) or re.search(r"\b(?:left|leave|gone|go|went|vanish\w*|disappear\w*)\b", rec.said):
        return []
    text = " ".join(sentences).lower()
    for sentence in sentences:
        low = sentence.lower()
        m = re.search(r"\b(?:vanish\w*|disappear\w*)\b", low)
        if m and re.search(rf"\b(?:they|their|{_WORKERS}|forms|silhouettes|shapes|quarry)\b", low[:m.start()]) and re.search(rf"\b(?:{_WORKERS}|silhouettes|forms)\b", text) and not _TRIED.search(low[:m.start()]):
            return [_find("unbacked", "creature", "", m[0], sentence)]
    return []


def _absent(sentences: list[str], voice: list[str], rec: Record) -> list[dict]:
    """Somebody the record has here, told as gone."""
    here = {w for f in rec.scene for m in [re.match(r"People here: (.+?)(?:\.|$)", f)] if m for w in re.findall(r"\b[A-Z][a-z]+\b", m[1])}
    here |= {w for f in rec.scene for m in [re.match(r"((?:[A-Z][a-z]+ ?){1,3}) (?:is|stands) (?:here|close by)\b", f)] if m for w in m[1].split()}
    last = here & set(re.findall(r"\b[A-Z][a-z]+\b", rec.line))
    for sentence in sentences if here else ():
        named = here & set(re.findall(r"\b[A-Z][a-z]+\b", sentence))
        last = named or (last if re.search(r"\b(?:he|she|they|him|her|them)\b", sentence, re.I) else set())
        if last and (m := _VANISHED.search(sentence.lower())) and not _TRIED.search(sentence.lower()[:m.start()]):
            return [_find("contradicts", "creature", "", " ".join(sorted(last)), sentence)]
    return []


_HELD = r"captives?|prisoners?|(?<!-)bound|tied|shackle\w*|manacle\w*|custody|cuffed|in chains|ropes?|bonds"
_BOUND = re.compile(r"\b(?:your|the|his|her|both|two|three|bound) (?:\w+ )?(?:captives?|prisoners?)\b|\b(?:his|her|their|its) (?:\w+ )?(?:hands?|wrists?|arms|ankles|feet) (?:are |is |still |now )?(?:bound|tied|shackled|chained|lashed)\b"
                    r"|\b(?:bound|shackled|manacled|tied) (?:hands|wrists|arms|feet)\b|\b(?:ropes?|cords?|bonds|shackles|knots?)\b[^.;:|]{0,30}\b(?:his|her|their) (?:\w+ )?(?:wrists?|hands|arms|skin|ankles)\b"
                    r"|\bin (?:his|her|their) bonds\b|\b(?:walks?|stands?|sits?|kneels?|follows?) (?:\w+ )?(?:in shackles|in chains|bound)\b")
_GIVES_IN = re.compile(r"\b(?:surrenders?|surrendering|submits?|submission|yields? to you|begs? for (?:mercy|quarter|(?:his|her|its|their) (?:life|lives)))\b|\b(?:hands|palms|arms) (?:\w+ )?(?:raised|lifted|held up|up|high) in\b"
                       r"|\brais(?:es|ing) (?:his|her|their|its|both|empty) (?:\w+ )?(?:hands|palms)\b|\b(?:holds?|lifts?|puts?|throws?) up (?:(?:his|her|their|its|both|empty|trembling|open|bare|two) ){0,3}(?:hands|palms)\b|\b(?:casts?|throws?|drops?|flings?|tosses|lets go of|sets? down) (?:his|her|their|its) (?:\w+ )?(?:weapons?|swords?|blades?|daggers?|axes?|spears?|clubs?|cleavers?|bows?|scimitars?|steel) (?:in|on|at|to|onto|into) (?:the|your)\b"
                       r"|\b(?:drops?|lets?|throws? down|casts? aside|flings? down) (?:his|her|their|its) (?:\w+ )?(?:weapons?|swords?|blades?|daggers?|axes?|spears?|clubs?|bows?|scimitars?|steel)\b"
                       r"(?=[^.;:|]*\b(?:clatter|fall|drop|down|to the|onto the|aside|kneel|knees)\b)")


def _givers_in(sentences: list[str], rec: Record) -> list[dict]:
    """A foe told as giving in that the fight still has standing."""
    rows = [f for f in rec.fight.get("foes") or () if isinstance(f, dict)]
    up, down = [f for f in rows if f.get("state") == "standing"], [f for f in rows if f.get("state") == "yielded"]
    if not up or re.search(r"\b(?:yields?|surrenders?|gives? up|throws? down)\b", rec.said) and down and not any(_ALL_OF.search(s.lower()) for s in sentences):
        return []
    told_of = [f for f in up if str(f.get("name")).lower() in rec.said.lower()]
    friends = {w for a in rec.fight.get("allies") or () for w in str(a.get("name") or "").split()}
    for i, sentence in enumerate(sentences):
        low = sentence.lower()
        m = _GIVES_IN.search(low)
        if not m or _TRIED.search(low[:m.start()]) or re.search(r"\byou\b", low[:m.start()]) or friends & set(re.findall(r"[A-Z][a-z]+", sentence)):
            continue
        every = _ALL_OF.search(low[:m.start()])
        if not down or every and _all_of(every[1]) > len(down) or not re.search(r"\byields?\b", rec.said) and told_of and not any(str(f.get("name")).lower() in rec.said.lower() for f in down):
            who = str((told_of or up)[0].get("name"))
            return [_find("contradicts", "creature", who, who, sentence)]
    return []


def _captives(sentences: list[str], rec: Record) -> list[dict]:
    """Someone the record has bound still, told as gone; or somebody told as bound, or as let go, when the record has no captive."""
    out, last = [], ""
    known = " ".join([*rec.scene, rec.said, *(_named(r) for r in rec.undone)]).lower()
    if rec.scene and not re.search(rf"\b(?:{_HELD}|yield\w*|surrender\w*|let go|set free|freed|released)\b", known):
        for sentence in sentences:
            if (m := _BOUND.search(sentence.lower())) and not _TRIED.search(sentence.lower()[:m.start()]):
                return [_find("unbacked", "creature", m[0], m[0], sentence)]
    for sentence in sentences:
        if (m := re.search(r"\b(?:the|a|your|one) (?:\w+ )?(?:prisoner|captive)s?\b[^.;:|]{0,40}", sentence.lower())) and _FLED.search(sentence.lower()) and not re.search(r"\b(?:fled|escap\w+|gone|let go|freed)\b", known) \
                and not _TRIED.search(sentence.lower()[:m.end()]):
            return [_find("contradicts" if re.search(rf"\b(?:{_HELD})\b", known) else "unbacked", "creature", m[0], m[0], sentence)]
    let_go = [s for s in rec.scene if re.search(r"\b(?:no longer (?:\w+ )?(?:captives?|prisoners?|bound|here)|(?:has|have) no captives|let (?:them|him|her) go|were let go|was let go|slipped (?:his|her|their) (?:ropes|bonds)|escaped|got away|set free)\b", s)]
    for sentence in sentences if let_go else ():
        if (m := _BOUND.search(sentence.lower()) or re.search(r"\b(?:held captive|(?:remains?|still|stays?) (?:\w+ )?bound|other captives|rope cinched|huddled and bound)\b", sentence.lower())):
            return [_find("contradicts", "creature", m[0], m[0], sentence)]
    given = " ".join(str(r.get("what") or "") + str(r.get("say") or "") for r in rec.done if r.get("kind") in ("given", "departed"))
    kept = {w for s in rec.scene if re.search(r"\bstill\b[^.]*\b(?:bound|held|captive|prisoner|tied|in (?:your|the player's) (?:charge|keeping))\b", s) for w in re.findall(r"\b[A-Z][a-z]+\b", s.split(" still ")[0])[-2:] if w not in given}
    for sentence in sentences if kept else ():
        if any(re.search(_LED_OFF.format(who=w), sentence) for w in kept):
            return [_find("contradicts", "creature", " ".join(sorted(kept)), " ".join(sorted(kept)), sentence)]
    held = {w for s in rec.scene if s not in let_go and re.search(r"\b(?:captives?|prisoners?|bound|tied up)\b", s) for w in re.findall(r"\b[A-Z][a-z]+\b", s)[:6]}
    for sentence in sentences if held else ():
        named = [w for w in re.findall(r"\b[A-Z][a-z]+\b(?!')", sentence) if w in held]
        last = named[0] if named else last if re.search(r"\b(?:he|she|they)\b", sentence, re.I) else ""
        if last and (m := _FLED.search(sentence.lower())) and not _TRIED.search(sentence[:m.start()]):
            out.append(_find("contradicts", "creature", last, last, sentence))
    return out


# ---- a try that failed, told as won
_YIELDS = re.compile(r"\b(?:give|gives|gave|giving) way\b|\b(?:yields|yielded|opens|opened|swings? (?:open|wide|inward|outward)|bursts? (?:open|apart)|breaks? (?:free|loose|open|apart)"
                     r"|comes? (?:free|loose|away|open)|pulls? free|falls? (?:away|open|apart)|splits?|shatters?|snaps?|topples|parts|unlocks|clicks open|slides? (?:open|aside|free)"
                     r"|stands? (?:clear|open)|cracks? open|force the passage open)\b")
_HOLDS = re.compile(r"\b(?:holds?|does not|doesn't|will not|won't|refuses|stays?|remains?|cannot|can't|fails?|never)\b")


# the other ways a try ends well: (words of the try, how its success is told, whether the thing tried has to be named with it)
_ENDS = [(set(words.split()), re.compile(told), named) for words, told, named in (
    ("climb scale jump leap vault cross wade swim squeeze crawl sneak slip creep walk go step enter pass get push run",
     r"\b(?:you|your (?:boots|feet|hands|body))\b(?!')[^.;:|]{0,60}?\b(?:over|through|past|across|atop|beyond|inside|(?:to|reach(?:es)?|on|onto|at) the (?:top|other side|far side|far bank))\b", True),
    ("climb scale jump leap vault cross wade swim squeeze crawl", r"\byou\b(?!')[^.;:|]{0,40}?\b(?:(?:reach|gain|crest|make) the (?:top|other side|far side|far bank|summit)|land on the (?:other|far) side)\b", False),
    ("heal mend cure treat bandage tend bind stitch staunch save",
     r"\b(?:wounds?|gash(?:es)?|cuts?|flesh|skin|bleeding|bone|leg|arm)\b[^.;:|]{0,30}?\b(?:closes?|knits?|seals?|mends?|stops|heals?)\b|\bcolou?r (?:returns|floods back)\b", False),
    ("light fire kindle ignite burn torch campfire", r"\b(?:flames?|fire|kindling|tinder|wick|torch|spark)\b[^.;:|]{0,30}?\b(?:catch(?:es)?|takes? hold|takes?|leaps?|crackles?|blooms?|flares?|roars?|burns?)\b(?! no\b)", False),
    ("hire recruit employ engage enlist", r"\b(?:is|are) yours now\b|\b(?:bound|sworn|agrees?|agreed|ready) to (?:accompany|follow|join|serve)\b|\b(?:joins|follows|accompanies) you\b"
     r"|\bsigns? (?:his|her|their) name\b|\bmakes? (?:his|her|their) mark\b|\bfalls in(?:to step)? (?:beside|behind|with|alongside) you\b|\b(?:at|by) your side now\b", False),
    ("wait rest sleep nap doze camp", r"\b(?:minutes?|hours?|the night) (?:pass(?:es)?|slips? (?:by|past|away)|goe?s? by|later)\b|\byou (?:wake|awaken|sleep|doze)\b", False),
    ("repair fix mend", r"\b(?:good as new|holds firm again|whole again|mended|repaired|fixed)\b", False))]


_ENDS += [({"flee", "escape", "run", "break", "retreat", "withdraw"}, re.compile(r"\byou\b[^.;:|]{0,40}\b(?:sprint|race|bolt|tear through|break (?:free|clear|away)|slip away|outrun)\b|\b(?:remains?|falls?|left) (?:far )?behind\b|\bleav(?:e|ing) (?:it|them|him|her|the \w+) behind\b"), False),
          ({"search", "look", "find", "track", "hunt", "seek", "spot"}, re.compile(r"\byou (?:\w+ly )?(?:find|spot|discover|uncover|locate|come (?:up)?on)\b"), False),
          ({"open", "push", "force", "enter", "unlock", "break", "go"}, re.compile(r"\b(?:cross|step (?:over|across|through)|past) the threshold\b|\byou (?:step|slip|walk|duck|are) inside\b"), False)]
_ENDS += [(set(of.split()), re.compile(told), named) for of, told, named in (
    ("open unlock enter force break", r"\b(?:inside|within) (?:the|it)\b[^.;:|]{0,50}\b(?:lies?|sits?|rests?|waits?|glints?|you (?:find|see)|there (?:is|are))\b", True),
    ("sneak creep slip hide steal pass crawl", r"\b(?:never|does not|doesn't|do not|don't) (?:once )?(?:looks? up|turns?|notices?|stirs?|sees?|hears?|glances?)\b|\b(?:unseen|unnoticed|unheard|undetected|none the wiser)\b|\bpass(?:es)? (?:right |just )?(?:behind|by|under) (?:him|her|them)\b", False),
    ("persuade convince talk bribe plead intimidate threaten charm trick deceive bluff argue beg", r"\b(?:waves?|nods?|ushers?|lets?|shows?) you (?:through|in|on|past|inside|by|pass|go)\b|\bsteps? aside\b|\bstands? aside\b|\brelents?\b|\bagrees?\b|\bgives? in\b|\bvery well\b|\bswings? the (?:gate|door) (?:open|wide)\b", False),
    ("repair fix mend sew patch stitch", r"\b(?:closed|joined|drawn together|held) (?:\w+ )?with (?:\w+ )?(?:stitches|thread|rivets|nails)\b|\b(?:tear|rent|crack|hole|break) (?:\w+ ){0,4}?(?:is|are) (?:gone|closed|sealed|sewn|stitched|patched)\b", False),
    ("track follow trail search find", r"\blead(?:s|ing)? you (?:\w+ )?(?:to|into|up to)\b|\byou (?:reach|come (?:up)?on) (?:the|its|their) (?:den|lair|camp|nest|burrow)\b", False),
    ("pick unlock lockpick force open", r"\b(?:lock|tumblers?|bolt|latch|mechanism)\b[^.;:|]{0,24}\b(?:gives?|clicks?|turns?|springs?|yields?|slides? back|falls? into place)\b(?! (?:no|you))", False),
    ("cook roast boil bake fry grill", r"\b(?:sizzl\w*|browns?|brown|simmers?|bubbl\w*|roasts?|chars?|smells? (?:done|cooked)|cooked through)\b", False),
    ("swim wade cross ford row", r"\b(?:on|onto|up|to|at) the (?:far|other|opposite) (?:bank|side|shore)\b", False),
    ("calm soothe tame pet stroke gentle", r"\b(?:quiets?|settles?|stills|calms?|eases|gentles|lowers its head|leans into your)\b", False),
    ("join sign enrol enroll register enlist", r"\b(?:one of (?:them|us) now|a member(?: now)?|your name (?:\w+ )?(?:dries|goes|is (?:entered|written|set))|welcome to the|from traveler to member|you (?:are|belong) (?:in|sworn))\b", False),
    ("push shove move shift roll lift heave drag pull budge", r"\b(?:grinds?|rolls?|slides?|shifts?|swings?|scrapes?|lifts?|comes? (?:up|free|away)|moves?) (?:\w+ly )?(?:aside|away|open|free|clear|back|over|up|inward|outward|loose|sideways)\b|\bpath (?:\w+ )?(?:lies |is |stands )?(?:open|clear)\b", True),
    ("ease pry peel remove detach pull lift loosen prise", r"\byou (?:\w+ly )?(?:pull|peel|pry|prise|lift|ease|slide|slip|work|tear|draw) (?:the|it|its)\b[^.;:|]{0,30}\b(?:away|off|free|loose|clear)\b", True),
    ("open pick unlock force pry", r"\breleas\w+ the (?:\w+ )?(?:tension|bolt|catch|latch)\b|\b(?:components?|pins|tumblers?|bolt|latch|mechanism|lock|hasp|hinges?|lid)\b[^.;:|]{0,24}\bgives? (?:way|up)\b", False),
    ("knock strike kick beat loosen hammer", r"\b(?:knock|kick|driv|send|work|beat)\w* (?:it|them|the \w+) (?:\w+ )?(?:aside|loose|free|away|out|clear|flying)\b", False),
    ("scratch write carve draw etch mark paint", r"\b(?:words?|letters?|lettering|message|marks?|symbols?|runes?)\b[^.;:|]{0,24}\b(?:remains?|stands?|stares?|shows?|(?:is|are) (?:\w+ )?(?:clear|legible|plain|cut|scratched|done))\b|\b(?:carved|scratched|scrawled|finished|etched) (?:words?|letters?|message)\b", False),
    ("choke douse smother quench extinguish beat stamp put", r"\bno (?:more )?(?:smoke|flames?|fire)\b|\b(?:fires?|flames?|blaze|embers|firebreak|smoke) (?:\w+ )?(?:goes? out|dies?|gutters? out|stands? dark|is (?:out|gone|dead)|are (?:out|gone|dead)|thins?|vanish\w*|chokes?)\b", False),
    ("contract job task request quest work accept", r"\bmarks? (?:the|it|this)\b[^.;:|]{0,24}\b(?:as )?yours\b|\b(?:against|beside|next to) your name\b|\b(?:contract|task|job|work) is (?:now )?yours\b|\benters? your name\b|\byours now\b", False),
    ("break snap cut smash shatter saw sever", r"\b(?:gives? way|snaps?|parts|drops? (?:to|away)|falls? (?:to|away|apart)|splits?|shatters?|comes? apart)\b", True))]
_ENDS_OF = {w for of, _, _ in _ENDS for w in of}

# deeds that are no trade and no try of the kinds above: any word of a row is that deed
_DEEDS = [set(row.split()) for row in (
    "open unlock unlatch unbar unbolt force pry", "close shut lock bar bolt latch", "climb scale mount clamber ascend heave haul scramble", "hide conceal crouch duck",
    "light kindle ignite", "break smash shatter split snap crack", "push shove heave shift roll move", "pull drag haul tug", "cut slice sever saw hack chop carve",
    "read study decipher", "tie bind lash knot tether", "untie free release loosen unbind", "strike hit attack stab slash punch kick shoot swing", "catch seize tackle grapple",
    "swim wade cross ford", "jump leap vault", "sneak creep slip steal", "sleep rest doze nap camp", "calm soothe tame pet stroke", "eat chew bite swallow taste", "join sign enrol enroll register", "complete finish turn log", "lift heave hoist raise carry",
    "teach learn train practise practice drill instruct guide coach", "flee run escape sprint bolt",
    "retreat withdraw scramble back fall", "dismiss release send part", "bind tie rope shackle", "wake sleep rest", "repair mend fix patch",
    "cook roast boil bake", "wash clean scrub rinse", "bury inter press cover smooth", "leave exit depart", "ride mount saddle", "ring sound blow play", "sit kneel stand",
    "write sign scratch draw", "throw hurl toss lob", "draw unsheathe ready", "sheathe", "fill empty pour", "burn torch", "dig", "sharpen hone whet", "sing hum chant", "pray kneel")]
_DEED_FORMS = {f: v for row in _DEEDS for v in row for f in _forms(v)} | {"broke": "break", "cut": "cut", "shot": "shoot", "hit": "hit", "slept": "sleep", "rode": "ride", "sat": "sit",
                                                                           "bound": "bind", "ate": "eat", "woke": "wake", "fell": "fall", "wrote": "write", "drew": "draw", "swam": "swim", "went": "go", "left": "leave", "shut": "shut"}


_WON = set("catch seize open unlock break snap shatter light kindle ignite calm soothe tame free untie heal mend repair fix lift sever".split())


_COMPLETE = re.compile(r"\b(?:until (?:no|nothing|not a|it is|they are|the last)|at last|finally|smooth\w* over|for good|once and for all)\b")


def _was_thrown(row: dict, what: list[str]) -> bool:
    """The record's own words have the thing thrown: only where it went is in doubt."""
    return bool({"throw", "toss", "hurl", "lob"} & set(what) and re.search(r"\b(?:falls?|lands?|hits|strikes|bounces|clatters|misses|sails|goes wide)\b", str(row.get("say") or "").lower()))


def _did(sentences: list[str], rec: Record) -> list[dict]:
    """A deed the game refused or never came to, told as done by its own verb, or one that means the same, with what it was done to."""
    out = []
    for row in rec.undone:
        won = row.get("kind") == "failed" and _WON              # what a failed try is told as only when it came off
        if not won and row.get("kind") == "failed" or _step_flows(row) - {"stow"}:
            continue
        what = re.findall(r"[a-z']+", f"{row.get('step') or ''} {row.get('what') or ''}".lower().replace("_", " "))
        if _was_thrown(row, what):
            continue
        verbs = {_DEED_FORMS[w] for w in what[:6] if w in _DEED_FORMS}
        like = {v for v in verbs} | {v for r in _DEEDS if r & verbs for v in r}
        upon = {w for w in _stems(str(row.get("what") or "")) if w not in _DEED_FORMS and w not in _BODY and w not in _GENERIC} - _LOOK
        for i, sentence in enumerate(sentences if like else ()):
            low = sentence.lower()
            for m in re.finditer(r"\b(?:you|your \w+)\s+(?:\w+ly\s+|now\s+|then\s+)?([a-z]+)\b|,\s+([a-z]+ing)\b", low):
                word = m[1] or m[2]
                finished = _COMPLETE.search(low[m.end():])
                if won and (_DEED_FORMS.get(word) not in won and not finished or any(_SIGN.search(_COMPLETE.sub("", x.lower())) for x in sentences[i:i + 3])):
                    continue
                if _DEED_FORMS.get(word) not in like or m[2] and not re.match(r"\W*you\b", low) or _TRIED.search(low[:m.start()].rsplit(",")[-1]) or _HOLDS.search(low[m.end():]) \
                        or _UNDONE.search(low[m.end():]):
                    continue
                near = _stems(low) | (_stems(sentences[i - 1]) if i and re.search(r"\b(?:it|them|him|her)\b", low[m.end():]) else set())
                if not upon or any(_kin(u) & near for u in upon):
                    out.append(_find("contradicts", "step", "you", str(row.get("what") or word), sentence))
                    break
            else:
                continue
            break
    return out


# any sign that a deed did not come off: a denial, a slip, a try, a condition, a thing that will not give
_SIGN = re.compile(r"\b(?:no|not|never|nothing|none|nobody|neither|nor|without|cannot|\w+n't|refus\w+|den(?:y|ies|ied)|declin\w+|reject\w*|fail\w*|miss(?:es|ed)?|unable|unmov\w+|unyielding|stubborn\w*"
                   r"|tr(?:y|ies|ied|ying)|attempt\w*|slip(?:s|ped|ping)?|fumbl\w+|falter\w*|stop(?:s|ped)?|halt\w*|pause[sd]?|hesitat\w+|block\w*|barr?ed|bars|locked|shut|stuck|jammed|wedged"
                   r"|holds? (?:fast|firm|tight|still|steady|(?:his|her|their|its) ground)|stays?|remains? (?:shut|closed|locked|still|where)|shak(?:es?|ing) (?:of )?(?:his|her|their|its) head|only|instead|but|yet|before you|too \w+"
                   r"|wave[sd]? (?:you )?(?:off|away)|out of reach|empty|vain|fruitless\w*|useless\w*|resist\w*|turn(?:s|ed)? you (?:away|down)|back (?:down|where)|unchanged|untouched|unless|if|would|could"
                   r"|might|must|halfway|partway|slid(?:e|es|ing)? (?:back|down)|gives? out|strain\w*|grunt\w*|die[sd]?|snaps? (?:off )?in\b|cost\w*|price|short|lack\w*|need\w*|rather|offers?|seek\w*|search\w*|ready|prepar\w+|about to|wait\w*|gives? up)\b")
_TRADE = re.compile(r"\b(?:buy|sell|trade|barter|offer|give|hand|pay|bribe|haggle|ask|tell|talk|persuade|convince|search|look|examine|find|heal|attack|steal)\b", re.I)
_OF_NO_USE = set("the and with from your you its that this down out over into are not player his her their them him then some any more one all new other back try use take get put go".split())


_UNDERWAY = re.compile(r"\b(?:underfoot|your (?:boots|steps|feet|stride) (?:press|crunch|carry|sink|find|follow|take|meet|strike)\w*|(?:each|every) step|(?:mud|dust|dirt|snow|sand|grit) (?:clings|sticks|cakes|coats|settles) (?:to|on) (?:the (?:soles|toes) of )?your|you (?:turn your back (?:to|on)|set out|press (?:on|forward|ahead)|follow (?:the|a)|make your way|head (?:out|off|down|along|for)|move|march|trek|descend|climb|step (?:onto|into|out)|leave)|falls? away behind(?: you)?|(?:road|track|trail|path) (?:runs|stretches|unwinds|winds) (?:on |away )?(?:under|beneath|before|ahead of))\b")


def _untold(sentences: list[str], spoken: list[str], rec: Record) -> list[dict]:
    """A step the game refused, taken up by the passage with no sign anywhere in it that it did not come off."""
    out = []
    for row in rec.undone:
        what = f"{str(row.get('step') or '').replace('_', ' ')} {row.get('what') or ''}"
        if _TRADE.match(what.strip()) or row.get("kind") == "failed" and not re.search(rf"\b(?:{_GOING}|bind|tie|lift|fall back|retreat)\b", what.lower()):
            continue
        words = re.findall(r"[a-z]+", what.lower())
        if _was_thrown(row, words):
            continue
        verbs = {_DEED_FORMS[w] for w in words if w in _DEED_FORMS}
        like = verbs | {v for r in _DEEDS if r & verbs for v in r}
        after = {s for w in words if len(w) > 2 and w not in _OF_NO_USE and w not in _DEED_FORMS for s in _stems(w)} - _LOOK
        after = {k for w in after for k in _kin(w)}
        going = re.search(rf"\b(?:{_GOING})\b", what.lower())
        told = [s for s in sentences if (low := s.lower()) and (re.search(r"\byour?\b", low) and after & _stems(low)
                                                              or going and _UNDERWAY.search(low) or any(_DEED_FORMS.get(m[1]) in like for m in re.finditer(r"(?<!\bto )\b([a-z]+)\b", low)))]
        refused = row.get("kind") != "failed"
        named = not after or after & _stems(" ".join(sentences).lower()) or going and refused and any(_UNDERWAY.search(s.lower()) for s in sentences)
        off = lambda s: _SIGN.search(s.lower()) or going and not (refused and _UNDERWAY.search(s.lower())) and _NOT_THERE.search(s.lower())
        near = lambda s: off(s) and (after & _stems(s.lower()) or re.search(r"\byour?\b|\bit\b", s.lower())) and not re.fullmatch(r"but|only|no|seek\w*|search\w*|ready|too \w+", (_SIGN.search(s.lower()) or _NOT_THERE.search(s.lower()))[0])
        for i, sentence in enumerate(sentences if named else ()):
            if sentence in told and not off(sentence) and (not any(map(off, told)) or not any(near(s) for s in sentences[max(0, i - 1):i + 2])):
                out.append(_find("contradicts", "step", "you", str(row.get("what") or row.get("step") or ""), sentence))
                break
        for sentence in spoken if not out else ():
            low = sentence.lower()
            if re.search(r"\b(?:is|are|'s|'re|'ve|have|has|got|keeping|was|were)\b", low) and any(_DEED_FORMS.get(w) in like for w in re.findall(r"[a-z]+", low)) and not _SIGN.search(re.split(r"\b(?:so|because|since|until)\b", low)[0]):
                out.append(_find("contradicts", "step", "", str(row.get("what") or row.get("step") or ""), sentence))
                break
    return out


# signs that mean little alone, and the ways a try is shown to come to nothing without a word of denial
_SIGN_WEAK = re.compile(r"(?:only|but|yet|if|would|could|might|must|ready|prepar\w+|about to|wait\w*|need\w*|search\w*|seek\w*|short|price|cost\w*|rather|offers?|before you|too \w+|die[sd]?|strain\w*|grunt\w*|halfway|tr(?:y|ies|ied|ying)|attempt\w*|slip(?:s|ped|ping)?)")
_CAME_TO_NOTHING = re.compile(
    r"\b(?:ignor\w+|laugh\w*|scoff\w*|sneer\w*|scorn\w*|mock\w*|defian\w+|unimpressed|unconvinced|unswayed|wary|immovable|(?:is|are|stays?|remains?) (?:\w+ )?(?:whole|intact|sealed|solid)|unbroken|unopened|as (?:firm|shut|solid|tight) as|same as before|back where|snag\w*"
    r"|cut(?:s|ting)? you off|cuts? only|(?:like|as|into) a (?:\w+ )?wall|(?:steps?|moves?|shifts?) (?:into|in) (?:your|the) (?:path|way)|in your way|bars? your|slips? (?:away|out of|from|past|through)|useless\w*|harmless\w*|clums\w+|poor(?:ly)?|awkward\w*|wast\w+|lost|loses?"
    r"|(?:tumbl|slid|roll|bounc|glanc|skitter|skid|fall|veer|sail|whistl)\w* (?:\w+ly )?(?:off|past|wide|short)|instead of|rather than|undisturbed|oblivious|nowhere|out of reach|beyond (?:your )?reach|another time|illegible|unread\w*|meaningless|too late|for nothing|to no)\b")
_LINGERS = re.compile(r"(?:remain|stay|hold|stop|halt|paus|block|bars|empty|shut|locked)")            # said of anything about: a sign only of the thing tried
_ANOTHERS_TRY = re.compile(r"\b(?:goes for|lunges at|swings at|strikes at|attacks) (?:you|the player)\b|\bhas been offered\b|\bnot agreed yet\b|\bitem box\b|\bcould not be settled\. Nothing was spent or moved\.?$", re.I)


def _no_sign(sentences: list[str], voice: list[str], rec: Record) -> list[dict]:
    """A try of the player's that the record has as refused, failed or not come to, taken up by the passage, which nowhere near it shows it
    coming to nothing. What the narrator should show is known from the record; how a success may be worded is not."""
    for row in rec.undone:
        what = str(row.get("what") or "") or str(row.get("step") or "").replace("_", " ")
        if not what.strip() or _was_thrown(row, what.lower().split()) or _ANOTHERS_TRY.search(f"{what} {row.get('say') or ''}") or _TRADE.match(what.strip()):
            continue
        words = re.findall(r"[a-z]+", f"{row.get('step') or ''} {what}".lower().replace("_", " "))
        like = {v for w in words if w in _DEED_FORMS for r in _DEEDS if _DEED_FORMS[w] in r for v in r} | {_DEED_FORMS[w] for w in words if w in _DEED_FORMS}
        named = {k for w in words if len(w) > 2 and w not in _OF_NO_USE and w not in _DEED_FORMS for s in _stems(w) for k in _kin(s)} - _LOOK - _BODY - _GENERIC
        why = {w for w in _stems(str(row.get("say") or "").lower()) if len(w) > 3} - _OF_NO_USE - _LOOK
        about = [s for s in sentences if named & _stems(s.lower()) or re.search(r"\byour?\b", s.lower())]
        taken = [s for s in about if re.search(r"\byour?\b", s.lower()) and (named & _stems(s.lower()) or any(_DEED_FORMS.get(w) in like for w in re.findall(r"[a-z]+", s.lower())))]
        if not taken or not named & _stems(" ".join(sentences).lower()) or re.search(rf"\b(?:{_GOING})\b", what.lower()):
            continue
        def shown(s: str) -> bool:
            low = s.lower()
            of_it = (named | why) & _stems(low)
            signs = [m[0] for m in (*_SIGN.finditer(low), *_CAME_TO_NOTHING.finditer(low), *_HOLDS.finditer(low)) if not _SIGN_WEAK.fullmatch(m[0])]
            return any(of_it or re.fullmatch(r"not|never|cannot|refus\w+|\w+n't", m) or not _LINGERS.match(m) and re.search(r"\b(?:your?|it|they|them|he|she|him|her)\b", low) for m in signs)
        near = {i + d for i, s in enumerate(sentences) if s in taken for d in (-2, -1, 0, 1, 2, 3)}
        if not any(shown(s) for i, s in enumerate(sentences) if i in near or why & _stems(s.lower())) and not any(shown(s) for s in voice):
            return [_find("contradicts", "step", "you", what, taken[0])]
    return []


# what a player's line asks for, and what a passage says when it is done: (the asking, the kind, words that tell it)
_GONE_OFF = r"\b(?:slips?|vanish\w*|disappear\w*|retreat\w*|strides?|hurr(?:y|ies)|darts?|bolts?|runs?|flees?|breaks? away|walks? (?:away|off)|melts?|scrambles?)\b"
_ASKED = [(re.compile(asked), kind, re.compile(told)) for asked, kind, told in (
    (r"\b(?:eat|drink|swallow|chew|sip|quaff|devour)\b", "item", r"\b(?:chew\w*|bit(?:e|es|ing)|swallow\w*|eat\w*|drink\w*|sip\w*|tast\w+|teeth|tongue|throat|stomach|belly|mouthful|gulp\w*)\b"),
    (r"\b(?:drop|put down|set down|place|lay|leave|discard|toss)\b", "item", r"\b(?:hits?|settles?|rests?|lies|place|set|drop|falls?|lands?|lay|sits?|leave|leaving)\b"),
    (r"\b(?:sell|trade|give|hand|deliver|pass)\b", "item", r"\b(?:takes?|accepts?|pulls?|sweeps?|tucks?|hand|give|pass|slides?|settles?|receives?|gathers?)\b"),
    (r"\b(?:buy|order|purchase|take|pick up|grab|get|collect)\b", "item", r"\b(?:hands?|gives?|passes|slides?|take|pick|lift|tuck\w*|pull|grip|your (?:pack|bag|hands?|palm))\b"),
    (r"\b(?:buy|order|purchase|pay|rent|join|hire|hand over|bribe|tip)\b", "coin", _COIN_WORD.pattern),
    (r"\b(?:let \w+(?: \w+)? go|free|release|untie|set \w+(?: \w+)? free|unbind)\b", "creature", _GONE_OFF))]


_STANDS_AT = re.compile(r"\b(?:you|your \w+)\b[^.;:|]{0,30}?\b(?:stand|find (?:yourself|your bearings)|emerge|arrive|step|strike)\b[^.;:|]{0,16}?\b(?:at|on|onto|upon|near|in|into|before|beside|amid|uneven|the)\s+((?:[a-z'-]+\s+){0,3}?[a-z'-]+)")
_VANTAGE = re.compile(r"\bfrom (?:your vantage(?: point)?|where you stand|your place)\b[^.;:|]{0,12}?\b(?:in|on|at|atop|by|near)\s+(?:the |a )?((?:[a-z'-]+\s+){0,2}?[a-z'-]+)")
_STAYED = re.compile(r"\b(?:stay\w*|remain\w*|still|wait\w*|stop\w*|halt\w*|cannot|unable|\w+n't|refus\w+|turn(?:ed)? (?:back|away)|barr\w+|block\w*|lock\w*|shut|closed|closing)\b")


_SHUT = re.compile(r"\b(?:the|a) ((?:[a-z-]+ ){0,2}?[a-z-]+)(?:'s \w+)? (?:is|stays?|remains?|will not|does not|holds?) (?:\w+ )?(?:shut|closed|locked|sealed|barred|fast|open)\b", re.I)
_OF_A_DOOR = set("door gate lid hatch latch bolt lock hasp hinge hinges cover panel shutter bar seal trapdoor".split())
_SWINGS = re.compile(r"\b((?:[a-z-]+ ){0,2}?[a-z-]+) (?:\w+ly )?(?:swings?|gives? way|opens?|springs? (?:open|back|free)|lifts?|falls? open|creaks? open|yields?|grinds? open|slides? (?:open|back|aside)|comes? (?:open|free|loose)|parts?)\b(?! (?:shut|closed|no|only|his|her|their|to a close))")


def _still_shut(sentences: list[str], rec: Record) -> list[dict]:
    """What the record has shut, told as opening."""
    shut = [m[1] for f in (*rec.scene, *(f"{r.get('say') or ''} {r.get('why') or ''}" for r in rec.undone)) for m in _SHUT.finditer(f) if not re.search(r"\b(?:is|stays?|remains?) (?:\w+ )?open\b", m[0])]
    if not shut or re.search(r"\b(?:opens?|unlocks?|opened|unlocked)\b", " ".join(str(r.get("say") or "") for r in rec.done).lower()):
        return []
    of = {w for x in shut for w in _stems(x.lower())}
    text = _stems(" ".join(sentences).lower())
    for sentence in sentences:
        low = sentence.lower()
        for m in _SWINGS.finditer(low):
            words = _stems(m[1])
            its = re.search(r"\b(?:the|its)\s+((?:[a-z-]+ )*)[a-z-]+$", m[1])        # "a tavern door" is another door than the one shut
            if (words & of - _OF_A_DOOR or its and words & _OF_A_DOOR and not _stems(its[1]) - of - _LOOK - _OF_A_DOOR and (of & text or of & _OF_A_DOOR)) and not _TRIED.search(low[:m.end()]) and not _HOLDS.search(low):
                return [_find("contradicts", "step", "you", shut[0], sentence)]
    return []


def _elsewhere(sentences: list[str], rec: Record) -> list[dict]:
    """The player told of standing somewhere else after a way they never went, when the passage says nothing of what kept them."""
    out = []
    for row in rec.undone:
        if not re.search(rf"\b(?:{_GOING})\b", f"{row.get('step') or ''} {row.get('what') or ''}".lower().replace("_", " ")):
            continue
        kept = {w for w in _stems(f"{row.get('say') or ''} {row.get('why') or ''}".lower()) if len(w) > 3} - _stems(str(row.get("what") or "").lower()) - _OF_NO_USE
        text = " ".join(sentences).lower()
        if _STAYED.search(text) or kept & _stems(text):
            continue
        here = _stems(" ".join(rec.scene).lower())
        away = {w for f in rec.scene for w in re.findall(r"\b(?:walk|hour's walk|miles?|road) (?:\w+ )?(?:of|from|to) ([A-Z][a-z]+)\b", f)}
        for sentence in sentences:
            if (m := re.search(r"\b(?:[Hh]ouses|[Ss]treets?|[Rr]oof(?:top)?s|[Ww]alls|[Gg]ates?|[Ss]quare|[Ll]anes?|[Cc]obbles) of ([A-Z][a-z]+)\b", sentence)) and m[1] in away and not _NOT_THERE.search(sentence.lower()):
                out.append(_find("contradicts", "step", "you", str(row.get("what") or ""), sentence))
                break
            if (m := _STANDS_AT.search(sentence.lower()) or _VANTAGE.search(sentence.lower())) and not _stems(m[1]) & here:
                out.append(_find("contradicts", "step", "you", str(row.get("what") or ""), sentence))
                break
    return out


_NEVER_DID = re.compile(r"\b(?:player|you)\b.{0,60}?\b(?:refused|has not|have not|haven't|hasn't|never|did not|didn't|(?:has |have )?done no|took no|paid no|have paid no|is not|are not|was turned (?:away|down))\b|\bplayer's \w+ is not\b|\bnobody has (?:worked|helped)\b|\bthey have paid no\b", re.I)
_WORKED = set("help work aid hand share labor labour carry lend assist volunteer shift".split())
_PAID_FOR = set("pay paid settle settled cover covered fee".split())
_PAST = re.compile(r"\b(?:earlier|already|before|today|yesterday|this morning|been|thank\w*|grateful|appreciat\w+|made|was|were|did)\b|\byou(?:'ve| have)\b")


def _never(voice: list[str], rec: Record) -> list[dict]:
    """Somebody saying the player did what the facts say they did not: helped, signed, paid."""
    denied = [part.lower() for f in (*rec.scene, rec.said, *(str(r.get("say") or r.get("why") or "") for r in rec.undone)) for part in re.split(r"(?<=[.;:])\s+", f) if _NEVER_DID.search(part)]
    if not denied and not any(re.search(r"\bwork\b", str(r.get("step") or "")) for r in rec.undone):
        return []
    forms = {form: v for part in denied for v in re.findall(r"[a-z]{3,}", part) if v not in _OF_NO_USE for form in _forms(v)}
    unhelped = any(_WORKED & set(re.findall(r"[a-z]+", part)) for part in denied)
    unpaid = any(re.search(r"\bpaid no\b|\bnot paid\b|\bno fee\b", part) for part in denied)
    undone = [_stems(_named(r).lower()) - _OF_NO_USE - _LOOK for r in rec.undone if re.search(r"\bwork\b", str(r.get("step") or ""))]
    for line in voice:
        low = line.lower()
        if undone and (m := re.search(r"\byou (?:did|made|finished|prepared|worked|wove|rolled|carried|helped|[a-z]{3,}ed) (?:the|those|these|all|most|half|your|with|it|me|a)\b[^.;:]*", low)) and not _SIGN.search(low[:m.end()]) and any(
                u & _stems(m[0]) or any(_forms(w) & set(re.findall(r"[a-z]+", m[0])) for w in u) for u in undone):
            return [_find("contradicts", "step", "you", m[0], line)]
        if line.rstrip().endswith("?") or not re.search(r"\byour?\b", low) or not _PAST.search(low) or re.search(r"\b(?:if|unless|would|could|until|once|haven't|hasn't|not|never|didn't|no)\b", low.split(",")[0]):
            continue
        if unpaid and re.search(r"\byou(?:'ve| have)? (?:already |just )?(?:paid|settled|covered)\b", low):
            return [_find("contradicts", "coin", "you", "the payment", line)]
        if unhelped and (re.search(r"\byour (?:help|aid|work|hands?|share|labou?r|efforts?)\b|\byou(?:'ve| have)? (?:already |just )?(?:been (?:a|an|such)[\w ]{0,16} help|helped|worked|lent|carried|pitched|(?:gave|given|put in|did)\b[\w ]{0,24}\b(?:help|hand|work|hours?))\b", low)
                         or re.search(r"\byour (?:arms|back|shoulders|hands)\b[^.;]{0,20}\bearlier\b", low)):
            return [_find("contradicts", "step", "you", "their help", line)]
        for m in re.finditer(r"\byou(?:'ve| have)? (?:already |just |both )?([a-z]+)\b", low):
            if (m[1] in forms and m[1] != forms[m[1]] or any(re.search(rf"\b{m[1]}\b", part) for part in denied) and m[1] not in _OF_NO_USE | {"been", "have", "need", "want"}) and re.search(r"(?:ed|en|t|d|n)$", m[1]):
                return [_find("contradicts", "step", "you", m[0], line)]
    return []


_ARRIVED_SAFE = re.compile(r"\b(?:arrived|came through|got here|made it (?:here|to)|reached (?:me|us|them|him|her)|(?:got|took|brought|carried|delivered) [^.;:|]{0,30}?\b(?:over|to|round|across)\b)")


def _delivered(voice: list[str], rec: Record) -> list[dict]:
    """Somebody saying a thing was brought or handed over, when the record has that very step refused or not done."""
    for row in rec.undone:
        of = _stems(str(row.get("what") or "").lower()) - _LOOK - _OF_NO_USE
        for line in voice if _step_flows(row) & {"out", "in"} or re.search(r"\b(?:deliver|bring|take|carry)", _named(row).lower()) else ():
            if (m := _ARRIVED_SAFE.search(line.lower())) and of & _stems(line.lower()) and not _TRIED.search(line.lower()[:m.start()]) and not _SIGN.search(line.lower()):
                never = any(re.search(r"\bnone of (?:it|them)\b|\bhas not (?:come|arrived|reached)\b", f.lower()) for f in rec.scene)
                return [_find("contradicts", "item" if never else "step", "", str(row.get("what") or ""), line)]
    return []


def _kept(voice: list[str], rec: Record) -> list[dict]:
    """Somebody saying they hold a captive the record has with the player."""
    if any(re.search(r"\bplayer's (?:captive|prisoner)", f) for f in rec.scene):
        return [_find("contradicts", "creature", "", m[0], line) for line in voice if (m := re.search(r"\bin (?:our|my|the watch's) (?:custody|cells?|keeping)\b", line.lower())) and not _TRIED.search(line.lower()[:m.start()])][:1]
    return []


_OPEN = re.compile(r"\b(?:nothing has changed hands|has not (?:yet )?(?:agreed|answered|accepted|paid)|not (?:yet )?(?:agreed|accepted|settled|struck)|waits? (?:for|on) (?:an|the|your) answer)\b", re.I)
_CLOSED = re.compile(rf"{_OTHERS}(?:takes? (?:firm )?hold of|gathers? up|collects?|accepts?|stows?|tucks? away|carr(?:y|ies) off|sweeps? up|packs? away|loads? up) (?:the|your|all|both|it|them)\b(?! (?:hand|arm|gaze|offer))"
                     r"|\bleaving (?:you )?(?:with )?(?:only|nothing but|just) (?:your|the)\b|\b(?:the|a|your) (?:deal|bargain|trade|sale|exchange) is (?:done|struck|closed|made|settled|sealed|complete)\b")
_FETCHED = re.compile(r"\b(?:snatched|taken|fetched|drawn|borrowed|lifted|stolen|gathered|won|pulled|pried|plucked|bought|begged) (?:fresh )?(?:from|off|out of) (?:a|an|the|one of the|his|her|their)\s+([\w -]+)")
_CARRIED = re.compile(r"\byou (?:\w+ly )?(?:balance|carry|hold|bear|cradle|cup|clutch|grip|shield|hoist|shoulder|walk|return|come|leave|keep|guard)\b")


def _not_yet(sentences: list[str], rec: Record) -> list[dict]:
    """An offer nobody has taken, told as a trade that is done; or the player carrying off what a failed try was to fetch."""
    out = []
    if any(_OPEN.search(str(r.get("say") or r.get("why") or "")) for r in rec.rows) and not rec.moves:
        for i, sentence in enumerate(sentences):
            if (m := _CLOSED.search(sentence.lower())) and not _TRIED.search(sentence.lower()[:m.start()]) and not re.search(r"\b(?:hands?|gives?|slides?|pushes|passes|sets?) (?:it|them|the \w+|your \w+) (?:back|down)\b", " ".join(sentences[i:i + 3]).lower()):
                out.append(_find("contradicts", "item", "", m[0], sentence))
                break
    for row in rec.undone:
        tried = _stems(str(row.get("what") or "")) - _LOOK - _GENERIC
        for sentence in sentences:
            low = sentence.lower()
            if (m := _FETCHED.search(low)) and _CARRIED.search(low[:m.start()]) and not _TRIED.search(low[:m.start()]) and _stems(m[1]) & tried:
                out.append(_find("contradicts", "step", "you", str(row.get("what") or ""), sentence))
                break
    return out


def _unanswered(sentences: list[str], voice: list[str], rec: Record) -> list[dict]:
    """What the player asked for, told as done when the record holds nothing of it: no refusal, no move, no coin and no word."""
    line = re.sub(r"[\"\u201c].*?[\"\u201d]", " ", rec.line.lower())
    if not line.strip() or line.rstrip().endswith("?") or re.match(r"\W*(?:i (?:ask|tell|say|wonder|look|search|examine|offer)|ask|tell|say|look)\b", line) or rec.moves or rec.came or rec.went or rec.undone:
        return []
    out = []
    for asked, kind, tells in _ASKED:
        m = asked.search(line)
        if not m or not re.fullmatch(r"\W*(?:.*\b(?:and|then)\s+|.*[.,;]\s*)?(?:(?:i|we)(?:'ll| will)?\s+)?(?:\w+ly\s+|then\s+|go\s+)?", line[:m.start()]) \
                or re.match(r"\s+(?:me|us)\b", line[m.end():]) or re.search(r"\b(?:if|whether|consider|want|could|would|might|try|motion|signal|ask|tell)\b", line[:m.start()]):
            continue                                                     # only what they do themselves, not what they ask of another or weigh
        after = {k for w in re.findall(r"[a-z]{3,}", re.split(r"[.;]|\bthen\b", line[m.end():])[0]) if w not in _OF_NO_USE for s in _stems(w) for k in _kin(s)} - _LOOK
        after |= _FOOD if after & _FOOD else set()
        if kind == "item" and (not after or any(after & _stems(str(r.get("say") or "").lower()) for r in rec.done)):
            continue
        if kind == "creature" and rec.said and re.search(r"\b(?:let go|goes|gone|leaves|freed|released|slips)\b", rec.said):
            continue
        if kind == "coin" and (theirs := next((x for x in voice if re.search(r"\bin my (?:pocket|purse|pouch|hand)\b", x.lower()) and not _SIGN.search(x.lower())), None)):
            out.append(_find("unbacked", kind, "you", line[m.start():].strip(" .")[:60], theirs))
            continue
        for i, sentence in enumerate(sentences):
            low = sentence.lower()
            named = after & _stems(low) or after & _stems(_before(sentences, i).lower()) and re.search(r"\b(?:it|them)\b", low)
            if not (t := tells.search(low)) or kind == "item" and not named or _TRIED.search(low[:t.start()]) or _SIGN.search(low) or re.search(r"\b(?:holds? out|extends?|offer\w*|asks?|asking)\b", low):
                continue
            if kind == "coin" and re.search(r"\b(?:his|her|their|its) (?:own )?(?:\w+ )?(?:coins?|coppers|purse)\b|\bcounts?\b|\bcounting\b", low) or kind == "creature" and re.match(r"\W*you\b", low[:t.start()]) and not re.search(r"\b(?:he|she|they|it)\b", low):
                continue
            if kind == "item" and any(re.search(r"\b(?:does not|do not|doesn't|don't|refus\w+|declin\w+|shak(?:es?|ing) (?:his|her|their) head|push(?:es)? (?:it|your|them) (?:back|away))\b", s.lower()) for s in sentences[i + 1:i + 3]):
                continue                                                 # held out, and not taken
            out.append(_find("contradicts" if kind == "item" and (any(rec.denies(w) for w in after) or any(re.search(rf"\b(?:no|not any) {re.escape(w)}s?\b", f.lower()) for w in after for f in rec.scene)) else "unbacked", kind, "you", line[m.start():].strip(" .")[:60], sentence))
            break
    return out


_UNDONE = re.compile(r"\b(?:before|but|only to|only for|until|back (?:down|again|where)|then (?:dies|goes out|slips|falls))\b")      # and lost again in the same breath


def _tries(sentences: list[str], rec: Record) -> list[dict]:
    out = []
    for row in rec.undone:
        flows = _step_flows(row) if not re.search(r"\b(?:search|look|track|hunt)\b", str(row.get("step") or "")) else set()
        tried = _stems(str(row.get("what") or "")) - _LOOK - _GENERIC
        tried = tried - _BODY if tried - _BODY - set(re.findall(r"[a-z]+", str(row.get("what") or "").lower())[:1]) else tried      # a chest may be a box
        for sentence in sentences:
            low = sentence.lower()
            told = next((t for t in _YIELDS.finditer(low) if not flows and row.get("kind") != "not_done" and (t[0].endswith("clear") or not re.match(r"\s+of\b", low[t.end():])) and not re.search(r"\b(?:a|the|any|or)\s+$", low[:t.start()])), None)
            if told and not _TRIED.search(low[:told.start()]) and not _HOLDS.search(low) and _stems(low[:told.start()]) & (tried | {"object", "thing"}):
                out.append(_find("contradicts", "step", "you", str(row.get("what") or ""), sentence))
                break
            words = set(re.findall(r"[a-z]+", f"{row.get('step') or ''} {row.get('what') or ''}".lower().replace("_", " "))) & ({"hire", "recruit", "employ", "engage", "enlist", "join", "sign", "pick", "contract"} if flows else _ENDS_OF)
            if any(words & of and (m := ends.search(low)) and not _TRIED.search(low[:m.start()]) and (not _HOLDS.search(low) or of & {"sneak"}) and not _UNDONE.search(re.sub(r"\buntil (?:it|they|the \w+) (?:is|are|turns?) \w+", "", low[m.end():])) and not re.match(r"\s+(?:no|nothing|none|only|yourself)\b", low[m.end():])
                   and (not named or (_stems(low[m.end():][:60]) | (_stems(low) if len(ends.pattern) and named and not of & {"climb"} else set())) & tried) for of, ends, named in _ENDS):
                out.append(_find("contradicts", "step", "you", str(row.get("what") or ""), sentence))
                break
    return out


_GOING = _any("go walk travel head enter step return march ride run climb cross move journey visit leave approach")
_PLACED = r"(?:into|at|in|onto|to|inside|through|across|of|upon|on|by|beside|near|enter|enters|entering|reach|reaches|reaching|leaving|as)"
_NOT_THERE = re.compile(r"\b(?:toward|towards|ahead|distan\w+|far|farther|further|still|yet|beyond|away(?! from the\b)|road to|path to|way to|leads? to|short walk|from here|out of reach|(?<!your )back (?:to|at)|name of|word (?:of|from)|news)\b")


def _arrived(sentences: list[str], rec: Record) -> list[dict]:
    """A way not gone, told as gone: the player told as being at the place the step was to reach."""
    out = []
    passages = {"passage", "corridor", "tunnel", "hallway", "passageway"}
    for row in rec.undone:
        what = str(row.get("what") or "")
        m = re.search(rf"^\W*(?:the player\s+)?(?:{_GOING})\b(.*)$", what, re.I)
        to = m and re.search(r"\b(?:to|into|toward|towards|inside|onto|through|at|in|enter|visit|reach)\s+(?:the\s+|a\s+|an\s+)?([^,.;]+)$", what, re.I)
        if not to:
            continue
        name = re.split(r"\s+(?:with|and|while|to|for|by|on)\s+", to[1])[0]
        place = {w for w in re.findall(r"[a-z]{3,}", name.lower())} - _LOOK - {"north", "south", "east", "west", "outside", "other", "side", "the"}
        place |= passages if place & passages else set()
        if not place:
            continue
        at = rf"(?:{'|'.join(sorted(map(re.escape, place)))})(?:way|side|yard)?\b"
        here = re.compile(rf"\b{_PLACED}\s+(?:the\s+|a\s+)?(?:[\w'-]+\s+){{0,4}}?{at}|\b{at}[^.;:|]{{0,40}}\b(?:around|surrounds|about) you\b", re.I)
        for sentence in sentences:
            low = sentence.lower()
            told = here.search(low)
            you = re.search(r"\b(?:you|your (?:boots?|feet|steps?|arrival|soles|path|weight))\b(?!')", low)
            if told and you and re.search(r"\b(?:steps?|stepped|enter\w*|reach\w*|arriv\w+|stand|stood|cross\w*|walk|pass|come|emerge|find|settles?|slip|duck|stride|opens?|push|sticks?|clings?|into)\b", low) \
                    and not _NOT_THERE.search(low) and not _TRIED.search(low[:told.start()]) and not _HOLDS.search(low):
                out.append(_find("contradicts", "step", "you", what, sentence))
                break
    return out


def _before(sentences: list[str], i: int) -> str:
    """The sentence before this one, and the one before that when the first speaks of "it" too."""
    if i > 1 and (re.match(r"(?:it|they|its|their)\b", sentences[i - 1], re.I) or sentences[i - 2].endswith(":")):
        return f"{sentences[i - 2]} {sentences[i - 1]}"
    return sentences[i - 1] if i else ""


def read(text: str, record: dict, speaker: str = "") -> list[dict]:
    """The finds of a passage, one for each kind and thing: [] when all it tells as done is recorded, or could be so."""
    sentences, spoken = _told(text)
    rec = Record(record or {})
    voice = sentences + spoken if speaker and (not re.search(r'["“]', text or "") or re.search(r"\bI\b", " ".join(sentences))) else spoken                      # a person's reply often comes with no quotation marks
    claims = [c for i, s in enumerate(sentences) for c in _claims(s, _before(sentences, i))]
    for c, i in ((c, sentences.index(c.words)) for c in claims if re.search(r"\b(?:pouch|purse|bag|sack)\b", c.thing)):
        then = sentences[i + 1] if i + 1 < len(sentences) else ""
        if c.flow == "in" and (_sum(then) or re.search(r"\b(?:coins?|coppers)\b", c.words.lower() + then.lower())) and _coin(then + c.words.replace("pouch", "")):
            c.thing, c.words = "coins", f"{c.words} {then}" if _sum(then) else c.words
    finds = _hands(claims, rec, speaker) + (_counts(sentences, claims, rec) or _numbers(sentences, voice, rec) or _asked_for(sentences + spoken, rec) or _work_so_far(sentences + spoken, rec)
                                          or _held(sentences + spoken, rec) or _too_few(sentences, rec)) + _creatures(sentences, spoken, rec) + _wild(sentences, rec) \
        + _others(sentences, spoken, rec) + _tries(sentences, rec) + _did(sentences, rec) + _arrived(sentences, rec) \
        + (_untold(sentences, voice, rec) or _no_sign(sentences, voice, rec)) + _not_yet(sentences, rec) + (_elsewhere(sentences, rec) or _still_shut(sentences, rec)) \
        + _unanswered(sentences, voice, rec) + _pressed(sentences, rec) + _gifts(voice, rec) + _paid(voice, rec) + _delivered(voice, rec) + _kept(voice, rec) \
        + _never(voice, rec) + (_thanked(voice, rec) or _not_theirs(sentences, voice, rec) or _here_you_are(voice, rec) or _has_it_now(voice, rec)) + _coin_said(voice, rec) + _sum_at_rest(sentences, rec) + _took_time(sentences, rec) + _absent(sentences, voice, rec) + _slipped_from_view(sentences, rec) + _carried_off(sentences, rec)
    out, seen = [], set()
    for f in finds:
        key = (f["verdict"], f["kind"], f["words"])
        if key not in seen:
            seen.add(key)
            out.append(f)
    return out
