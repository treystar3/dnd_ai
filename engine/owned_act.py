"""Resolve a ruling's requirement for an existing possession against the acting character (c187)."""
from __future__ import annotations

import re

from engine import markers, objects, told


_CONTAINER = r"(?:backpack|pack|pouch|pocket|satchel|inventory)\b"
_INSIDE = r"\b(?:in|inside|from|out of)\s+"
_OWN_PACK = re.compile(_INSIDE + r"my\s+" + _CONTAINER)
_PACK = re.compile(_INSIDE + r"(?:(?:the|my|your|their|his|her|(?:the )?(?:player|character|traveler)'s)\s+)?" + _CONTAINER)
_BOUNDARY = re.compile(r"[,.;:!?\"()]|\s+(?:and|but|then|while|with|using|from|in|into|on|onto|at|to|against|by|for|beside|under|before|after|without|is|was|has|now)\b")


def _normal(text):
    return " ".join(text.casefold().replace("’", "'").split())


def _possessions(source):
    for match in re.finditer(r"\bmy\s+", source):
        phrase = _BOUNDARY.split(source[match.end():], maxsplit=1)[0].strip()
        if phrase:
            yield phrase, bool(re.search(r"\b(?:with|using)\s*$", source[:match.start()]))


def _answers(asked, name):
    return objects.same_thing(asked, name) and objects._words(asked) <= objects._words(name)


def check(ws, actor_id, targets, ruling, text):
    """Return a supported ruling or the existing reason to decline, before either facts or prose are kept."""
    source = _normal(text)
    needs = [n for n in ruling.needs if n.kind == "thing"]
    possessions = list(_possessions(source))
    if not possessions and not any(_PACK.search(_normal(n.where)) for n in needs):
        return ruling, "", ""
    me = ws.player_of(actor_id)
    saved = ws.store.load_player(actor_id)
    held = objects.carried(ws.store, actor_id)
    names = [e.name for e in held]
    for item in [*saved.character.inventory, *saved.character.equipment.values(), *saved.character.key_items]:
        if item is not None and getattr(item, "quantity", 1) > 0:
            names.append(item.name)

    ground = objects.here(ws.store, me.location, ws.minutes)
    named = [*names, *(e.name for e in ground), *(n.name for n in needs)]
    claims = {}
    for phrase, instrument in possessions:
        if any(objects.same_thing(phrase, name) for name in named):
            claims[phrase] = claims.get(phrase, True) and instrument
    for match in _OWN_PACK.finditer(source):
        for name in named:
            bare = objects.name_of(_normal(name)).removeprefix("the ")
            if re.search(rf"\b{re.escape(bare)}\s*$", source[:match.start()]):
                claims[bare] = False
    for n in needs:
        if _PACK.search(_normal(n.where)) and not any(objects.same_thing(phrase, n.name) for phrase in claims):
            claims[objects.name_of(n.name).removeprefix("the ")] = False
    if not claims:
        return ruling, "", ""
    if me.location != saved.location:
        return ruling, markers.words("absent_item"), ""

    for phrase, instrument in claims.items():
        matches = [name for name in names if _answers(phrase, name)]
        if not matches:
            if any(objects.same_thing(phrase, n.name) for n in needs) and phrase in source:
                return ruling, told.say("lacks_good", ws.store.meta.turn, thing=phrase), ""
            return ruling, markers.words("absent_item"), ""
        if len(matches) > 1:
            return ruling, markers.words("ambiguous"), ""
        # (c187) Generic success prose is no writer for a change to a carried item.
        if not instrument:
            return ruling, "That won't work, not this way. Do something else.", ""

    carried_refs = {e.ref for e in held}
    for code in {*ruling.uses, *(ch.target for ch in ruling.changes)}:
        t = targets.get(code)
        e = ws.store.load_entity(t.ref) if t and t.kind == "object" else None
        if e and any(objects.same_thing(phrase, e.name) for phrase in claims):
            if e.ref not in carried_refs or any(ch.target == code for ch in ruling.changes):
                return ruling, markers.words("ambiguous"), ""
    remaining = [n for n in ruling.needs if n.kind != "thing"
                 or not any(objects.same_thing(phrase, n.name) for phrase in claims)]
    # (c201) The checked possession establishes only the use of that instrument.
    used = [next(name for name in names if _answers(phrase, name)) for phrase in claims]
    return ruling.model_copy(update={"needs": remaining, "works": ""}), "", "use " + " and ".join(used)


# ---------- (f893) coin a ruling needs from the player's own purse is never made, and nothing it buys with coin is granted unpaid


def _rules():
    from engine.act import A
    return A


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z]+(?:'[a-z]+)?", _normal(text or ""))


def _own_spans(t: list[str]) -> list[tuple[int, int]]:
    """Where an own possessive (act.yaml own_possessives) stands among these words: (first, last) of each."""
    out = []
    for p in _rules()["own_possessives"]:
        pw = p.split()
        out += [(i, i + len(pw) - 1) for i in range(len(t) - len(pw) + 1) if t[i:i + len(pw)] == pw]
    return out


def own_purse(where: str) -> bool:
    """A need's `where` names the character's own money: a purse word with an own possessive within own_reach words of it ("from your
    coin purse", "the purse at your belt"), or an own possessive before a word of own_about ("on your person"); never with another
    person's possessive anywhere in it ("her purse", "the guard's purse at your belt")."""
    A = _rules()
    t = _tokens(where)
    spans = _own_spans(t)
    inside = {i for a, b in spans for i in range(a, b + 1)}
    others = set(A["others_possessives"])
    if any((w in others or w.endswith("'s")) and i not in inside for i, w in enumerate(t)):   # (f893) another's money
        return False
    reach = int(A["own_reach"])
    for i, w in enumerate(t):
        if w in A["own_purse"] and any(0 < i - b <= reach or 0 < a - i <= reach for a, b in spans):
            return True
    return any(b + 1 < len(t) and t[b + 1] in A["own_about"] for _, b in spans)


def _my_coin(ws, words: str) -> bool:
    """The step's own words say the coin is the player's: a first-person word (act.yaml own_first) with a coin word within own_reach
    words after it ("my last copper"; "your gold" in the player's words is someone else's)."""
    A = _rules()
    t, reach = _tokens(words), int(A["own_reach"])
    return any(w in A["own_first"] and ws.coin_word(" ".join(t[i + 1:i + 1 + reach])) for i, w in enumerate(t))


def _clauses(words: str) -> list[str]:
    """The step's words by clause, parted at a mark and at a word of act.yaml clause_joins ("flip a coin | give a shout")."""
    joins = "|".join(_rules()["clause_joins"])
    return re.split(rf"[;:!?()&+/]|\s-+\s|[,.](?!\d)|\b(?:{joins})\b", _normal(words or ""))


def _verbs(t: list[str], nouns: list[str]) -> set[str]:
    """The pay and hand words of act.yaml this clause uses as its verb: none right after a word of nouns or a name's 's, where it is a
    noun or someone else's act ("the back of my hand", "who pays")."""
    wanted = {*_rules()["pay_words"], *_rules()["hand_words"]}
    return {w for i, w in enumerate(t) if w in wanted and not (i and (t[i - 1] in nouns or t[i - 1].endswith("'s")))}


def _stays(t: list[str]) -> bool:
    """These words say where a coin stays and nothing else: words of act.yaml place_words that end at one of coin_places ("in my open
    hand"), or "in the air", or "from hand to hand". Never someone else's hand."""
    A = _rules()
    return t in A["kept_phrases"] or t[-1:] != [] and t[-1] in A["coin_places"] and all(w in A["coin_places"] or w in A["place_words"] for w in t)


def _asks(t: list[str]) -> bool:
    """These words are what a coin decides: act.yaml coin_settles, then nothing or a short question in which no one is paid but by its
    own "who" ("to see who pays"; not "to see who wins i lose so i pay him")."""
    A = _rules()
    if t[:1] != ["to"] or t[1:2] == [] or t[1] not in A["coin_settles"]:
        return False
    asked = t[2:]
    return not asked or asked[0] in A["questions"] and len(asked) <= A["kept_reach"] and not _verbs(asked, ["who"])


def _coin_kept(ws, t: list[str]) -> bool:
    """This whole clause does something with a coin that stays the player's: a word of act.yaml coin_uses, the coin, then where it stays
    or what it decides ("flip a coin in the air"); or a gesture given to the coin ("give the coin a flip")."""
    A = _rules()
    at = next((i for i, w in enumerate(t) if ws.coin_word(w)), 0)
    if at not in (1, 2) or at == 2 and t[1] not in A["one_coin"]:
        return False
    tail = t[at + 1:]
    if t[0] in A["pay_words"] and t[0] not in A["money_words"]:
        return len(tail) == 2 and tail[0] in ("a", "an") and tail[1] in A["gestures"]
    if tail and ws.coin_word(" ".join(tail)):
        return False
    return t[0] in A["coin_uses"] and (_stays(tail) or _asks(tail) or not tail and t[0] not in A["hand_words"])      # "toss a coin": to whom?


def _harmless(t: list[str]) -> bool:
    """This whole clause, which says no coin, hands nothing over: a gesture alone or given ("grin", "give the old guard a wave"), a set
    phrase ("pay the guard no mind", "tip my hat"), a hand of the player's ("one hand behind my back"), or the coin caught or passed
    between their own hands."""
    A = _rules()
    if not t or len(t) == 1 and t[0] in A["gestures"] or _stays(t):
        return True
    if t[0] in A["caught"]:
        return t[1:2] == ["it"] and (_stays(t[2:]) or t[2:] == [] and t[0] not in A["hand_words"])
    if t[0] in A["hand_nouns"]:
        return t[1:2] in (["hand"], ["hands"]) and len(t) == 5 and t[2] in A["thing_ends"] and t[3] == "my"
    after = t[1:]
    end = next((i for i, w in enumerate(after) if w in A["thing_ends"]), len(after))
    thing, rest = after[:end], after[end:]
    if not thing or len(thing) > A["kept_reach"] or len(rest) > A["kept_reach"] or rest and rest[0] != "to" or _verbs(rest, []):
        return False
    if t[0] in A["money_words"]:
        return thing[-1] in A["unpaid_things"] and (len(thing) == 1 or thing[-2] in A["unpaid_marks"])
    return t[0] in A["pay_words"] and not rest and thing[-1] in A["gestures"] and (len(thing) == 1 or bool({"a", "an"} & set(thing[-3:-1])))


def _pays_no_one(ws, words: str) -> bool:
    """(f893) The step's words show that no coin leaves the player: some clause keeps a coin, and every other one keeps it too or hands
    nothing over. A clause of any other shape, or a number, pays."""
    clauses = [[w for w in _tokens(c) if w != "i"] for c in _clauses(words)]
    kept = [_coin_kept(ws, c) for c in clauses]
    return any(kept) and all(k or _harmless(c) and not ws.coin_word(" ".join(c)) for k, c in zip(kept, clauses)) and not any(
        ch.isdigit() for c in _clauses(words) for ch in c)


def mine(ws, n, words: str) -> bool:
    """A thing need is the player's coin: coin (f420's one test) or a payment by its head (act.yaml payment_nouns), never the purse
    itself, and either from their own purse or said to be theirs in the step's own words."""
    A = _rules()
    stem = lambda w: next(iter(objects._words(w)), "")
    head = objects._head(n.name)
    coin = ws.coin_word(n.name) or head in {stem(w) for w in A["payment_nouns"]}
    return bool(coin and head not in {stem(w) for w in A["own_purse"]} and (own_purse(n.where) or _my_coin(ws, words)))


def coin_changes(v) -> list:
    """Every change of the ruling resting on coin, those the chain kept and those it dropped: a bribe the chain refused is a payment."""
    return [ch for ch in v.ruling.changes if ch.because == "coin"] + [ch for ch, _ in v.dropped if ch.because == "coin"]


def payee(ws, T, paid) -> tuple[str, str]:
    """The one person every coin change lands on, outside any situation: (their code, the give path's target: an npc id, or
    "hire:<id>" for a permanent hire); ("", "") for a part, a thing, a situation's part or person, another companion, or two."""
    rows = {(t.code if (t := T.get(ch.target)) is not None else "") for ch in paid}
    t = T.get(next(iter(rows))) if len(rows) == 1 and "" not in rows else None
    if t is None or t.kind != "person":
        return "", ""
    if t.code.startswith("p") and not any(x.who == t.ref for x in T.rows):
        return t.code, t.ref
    if t.code.startswith("c") and ws.hire_by_id(f"hire:{t.ref}") is not None:
        return t.code, f"hire:{t.ref}"
    return "", ""


def coin(ws, actor_id: str, T, v, words: str, continuing: str = "", giver: str = ""):
    """(f893) The player's coin in a checked ruling (v), read on the step's own words: (ruling, reason, handoff). A reason refuses
    the act; a handoff (target, item) is the give path's to pay; else the ruling, a new one only when the player's coin is used (the
    claimed needs taken out, never made). Who is paid is what the ruling says, never a reading of the words again (Q44 a)."""
    A = _rules()
    claimed = [n for n in v.ruling.needs if n.kind == "thing" and mine(ws, n, words)]
    paid = coin_changes(v)
    if not claimed and not paid:
        return v.ruling, "", None
    turn = ws.store.meta.turn
    if ws.player_of(actor_id).character.coins <= 0:
        return v.ruling, told.say("lacks_good", turn, thing="coin"), None
    clauses = [_tokens(c) for c in _clauses(words)]             # (f893) the words that pay or hand something over
    acts = any(_verbs(c, [*A["noun_markers"], *A["others_act"]]) for c in clauses)
    handed = set().union(*(_verbs(c, A["noun_markers"]) for c in clauses))
    if _pays_no_one(ws, words):
        handed -= set(A["pay_words"])
    if paid:
        code, target = payee(ws, T, paid)
        changes = [*v.ruling.changes, *(ch for ch, _ in v.dropped)]
        elsewhere = [ch for ch in changes if (t := T.get(ch.target)) is None or t.code != code]
        other = [n for n in v.ruling.needs if n not in claimed]
        if target and acts and not elsewhere and not other and len(claimed) <= 1 and actor_id == giver and not continuing:
            return v.ruling, "", (target, claimed[0].name if claimed and ws.coin_word(claimed[0].name) else "coin")
        return v.ruling, told.say("coin_bought", turn), None
    used = any((t := T.get(u)) is not None and t.kind == "person" for u in v.ruling.uses)
    if handed & set(A["pay_words"]) or (handed and used):      # (f893) Q45 a: the step pays someone the ruling does not name
        return v.ruling, told.say("coin_bought", turn), None
    return v.ruling.model_copy(update={"needs": [n for n in v.ruling.needs if n not in claimed]}), "", None
