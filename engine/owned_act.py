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


def _verbs(words: str) -> set[str]:
    """The pay and hand words of the step's own words used as verbs: any of act.yaml pay_words or hand_words, except one right after
    a word of noun_markers or a name's 's, which is a noun ("the back of my hand", "the tip of my finger")."""
    A = _rules()
    marks, wanted = set(A["noun_markers"]), set(A["pay_words"]) | set(A["hand_words"])
    t = _tokens(words)
    return {w for i, w in enumerate(t) if w in wanted and not (i and (t[i - 1] in marks or t[i - 1].endswith("'s")))}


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
    verbs = _verbs(words)
    pays = bool(verbs & set(A["pay_words"]))                   # (f893) the step pays someone ("my hand" pays no one)
    hands = bool(verbs)                                        # or hands coin over, to whoever the ruling names
    if paid:
        code, target = payee(ws, T, paid)
        changes = [*v.ruling.changes, *(ch for ch, _ in v.dropped)]
        elsewhere = [ch for ch in changes if (t := T.get(ch.target)) is None or t.code != code]
        other = [n for n in v.ruling.needs if n not in claimed]
        if target and hands and not elsewhere and not other and len(claimed) <= 1 and actor_id == giver and not continuing:
            return v.ruling, "", (target, claimed[0].name if claimed and ws.coin_word(claimed[0].name) else "coin")
        return v.ruling, told.say("coin_bought", turn), None
    used = any((t := T.get(u)) is not None and t.kind == "person" for u in v.ruling.uses)
    if pays or (hands and used):                     # (f893) Q45 a: the step pays someone the ruling does not name
        return v.ruling, told.say("coin_bought", turn), None
    return v.ruling.model_copy(update={"needs": [n for n in v.ruling.needs if n not in claimed]}), "", None


# ---------- (f894) a thing the player holds, named by its code, is used and never made again


def plain(thing) -> str:
    """(f894) How a held thing is named in its use: its own name as the player sees it in the pack, the article off and its case kept
    ("copper longsword", "rawhide jerkin", "brass spyglass", "Sealed letter to Orenna"), and a note in brackets after it off ("guild
    badge (rank E)" is the guild badge), as a row's readers take its name."""
    name = re.sub(r"\s*\([^()]*\)\s*$", "", (thing.name or "").strip())
    return re.sub(r"^(?:the|an?)\s+", "", name, flags=re.I)


def holds(ws, actor_id, T, codes) -> list[str]:
    """(f894) The codes among these that name a thing this character holds: an h row, or a thing in their own hands as
    holding.reach lists them (never read from the row's words)."""
    from engine import holding
    hands, out = None, []
    for u in codes:
        t = T.get(u)
        if t is not None and t.kind == "object" and hands is None:
            hands = {r.id for r in holding.reach(ws, actor_id, ("hand",))}
        if t is not None and (t.kind == "held" or t.kind == "object" and t.ref in hands):
            out.append(t.code)
    return out


def held_ref(ws, actor_id, t):
    """(f894) An h row's thing found again by its store and id (and its place among theirs of that id, for a "#2"), as holding.reach
    lists it for this character; None when it is gone since."""
    from engine import holding, targets
    store, _, rest = t.ref.partition(":")
    uid, mark, nth = rest.rpartition("#")
    uid, nth = (uid, int(nth)) if mark and nth.isdigit() else (rest, 1)
    found = holding.reach(ws, actor_id, (store,))
    found = targets.in_slot_order(found) if store == "worn" else found   # (f894) "#n" counted as held_rows counts it
    same = [r for r in found if r.id == uid and (store != "pack" or r.n > 0)]
    return same[nth - 1] if len(same) >= nth else None


def held(ws, actor_id, T, v) -> list[tuple[str, str]]:
    """(f894) The things this character holds that a checked ruling (v) uses by their code, each (display name, plain name), in the
    order of its uses: an h row's thing found again by its store and id (and its place among theirs of that id, for a "#2"), or a
    thing in their hands at which no change of the ruling is aimed, kept or dropped. A thing gone since is skipped; none with
    act.yaml held_codes off. No need is ever compared with them: a thing named both ways is made as before."""
    from core.models import Item
    from engine import holding, items
    if not _rules().get("held_codes"):
        return []
    aimed = {t.code for ch in [*v.ruling.changes, *(ch for ch, _ in v.dropped)] if (t := T.get(ch.target)) is not None}
    out: list[tuple[str, str]] = []
    for code in holds(ws, actor_id, T, v.ruling.uses):
        t = T.get(code)
        if t.kind == "held":
            ref = held_ref(ws, actor_id, t)
        elif code in aimed:
            continue
        else:
            ref = next((r for r in holding.reach(ws, actor_id, ("hand",)) if r.id == t.ref), None)
        if ref is None:
            continue
        pair = (items.display_name(ref.thing) if isinstance(ref.thing, Item) else ref.thing.name, plain(ref.thing))
        if pair not in out:
            out.append(pair)
    return out


# ---------- (f897) a held thing marked spent, given or altered: never made by the act; a good used up goes to the use path


SPENT = "spent"                                  # (f897) the one mark a good of the pack may be handed to the use path on (Q54 a)


def marks(T, v) -> list[tuple]:
    """(f897) A checked ruling's (v) marks, each (change, its row): every change, kept or dropped by the chain, whose word lands on held
    alone (targets.held_only) and whose target is an h row, whether or not the code is also in its uses; none unless both keys are on."""
    from engine import targets
    if not targets.marking():
        return []
    out = []
    for ch in [*v.ruling.changes, *(ch for ch, _ in v.dropped)]:
        t = T.get(ch.target)
        if t is not None and t.kind == "held" and targets.held_only(ch.becomes):
            out.append((ch, t))
    return out


def whom(ws, actor_id, T, ch) -> str | None:
    """(f897) Whom a mark's good is used on, in the form the use path reads (used_on): "" when the mark names no one and nothing (the
    user's own); else the first of its `who` and `about` the use path can take: a person here (a p row) by their id, a permanent hire
    with the character (a c row) as "hire:<id>", a situation's part whose person is here as that person's id. None when it names codes
    and none is one of those (a part, a thing, a held thing, a companion who is no hire, someone not here): nothing is handed."""
    from engine import party
    named = [x for x in (ch.who, ch.about) if x]
    if not named:
        return ""
    here = {t.ref for t in T.rows if t.kind == "person" and t.code.startswith("p")}
    mine = ws.player_of(actor_id)
    hires = {str(m.get("id")) for m in mine.party if m.get("permanent") and party.stationed_here(mine, m.get("station"))}
    for x in named:
        t = T.get(x)
        if t is None:
            continue
        if t.kind == "person" and t.code.startswith("p"):
            return t.ref
        if t.kind == "person" and t.code.startswith("c") and t.ref in hires:
            return "hire:" + t.ref
        if t.code.startswith("s") and t.who in here:
            return t.who
    return None


def spent(ws, actor_id, T, v, marked) -> tuple[list[tuple[str, str]], list[str]]:
    """(f897) A ruling's marks as the use path would take them: when every mark is spent on a good of the pack of a kind of act.yaml
    held_spent_kinds, naming no one or someone the use path takes (whom), each such good once, in order, as (its name, whom it is used
    on); else none. And what else the ruling holds beside its marks: "change" (another, kept or dropped by the chain), "check", "need",
    "place effect"."""
    from core.models import Item
    from engine import inventory as inv
    kinds = set(_rules().get("held_spent_kinds") or ())
    goods: list[tuple[str, str]] = []
    seen: set[str] = set()
    for ch, t in marked:
        ref = held_ref(ws, actor_id, t) if ch.becomes == SPENT and t.ref.startswith("pack:") else None
        it = ref.thing if ref is not None and isinstance(ref.thing, Item) else None
        g = inv.GOODS.get(it.good) if it is not None and it.good else None
        to = whom(ws, actor_id, T, ch)
        if g is None or g.kind not in kinds or to is None:      # (f897) a recipient the use path cannot take is never the user
            goods = []
            break
        if it.good not in seen:
            seen.add(it.good)
            goods.append((g.name, to))
    r = v.ruling
    beside = [x for x, there in (("change", len(r.changes) + len(v.dropped) > len(marked)), ("check", bool(r.stakes.check)),
                                 ("need", bool(r.needs)), ("place effect", bool(getattr(r, "place_effect", None)))) if there]
    return goods, beside


def handed(ws, actor_id, T, v, marked) -> list[tuple[str, str]]:
    """(f897) The goods a marked act hands to the use path, each (name, whom): its ruling nothing but spent marks on goods the use path
    takes, and nothing beside them (Q54 a, Q55 a); else none."""
    goods, beside = spent(ws, actor_id, T, v, marked)
    return goods if goods and not beside else []


def kept_names(ws, actor_id, T, marked) -> str:
    """(f897) The things a refused act's marks name, each by its plain name once, in order, joined by "and" (held_kept's {thing})."""
    import types
    names: list[str] = []
    for _, t in marked:
        ref = held_ref(ws, actor_id, t)
        name = plain(ref.thing if ref is not None else types.SimpleNamespace(name=re.sub(r"\s*\([^()]*\)\s*$", "", t.line)))
        if name not in names:
            names.append(name)
    return " and ".join(names)
