"""(f594) An act a character tries, ruled on by the dungeon master and kept (docs/design/02 sections 3, 5 and 8; data/rules/act.yaml).

One call gives the ruling and what the act changes if it works (llm/contracts.py ActRuling), the targets named by their codes
(engine/targets.py) and the changes from the closed list (data/rules/changes.yaml). It is asked before the transaction
(data/rules/budget.yaml asked_outside). The engine then checks it, reading only (validate): what the character can do, that each thing
it relies on is there, and each change in order as one chain, a situation's parts by the situation ruling's own rules
(engine/situation_parts.py ruled). A ruling is kept per character (the save's `act_rulings` row) with what it read, a no among them:
the same act at the same place and time of day, the targets it named and the things lying here in the same state, and the character able
to do the same, is ruled the same with no call (the reuse rule).
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from core import yamlio
from engine import targets
import config

A = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "act.yaml").read_text(encoding="utf-8"))
_STOP = set(A.get("filler") or ())
EARLIER_KINDS = ("refused", "failed")           # (f839) the rows of a step not done that the ruling is told of and never makes
RULING_PROTOCOL = 2  # (c181) A recording retains the request contract its model actually saw.
DOES, DOES_ASKS, ASKS = "does it", "does it and asks how it goes", "only asks or supposes"      # (f1018) the kinds of line SYSTEM3 tells apart
STAYS = "where they were"                       # (f1016) the ruling's word for an act that moves them to no other part
PURSE = "coin purse"                            # (f1002) what the character's coin is called where a ruling can leave it somewhere


def protocol() -> int:
    """(f1002) The form a ruling is asked in now: 3 while standing facts are in play (engine/lasting.py enabled), else what is set here."""
    from engine import lasting
    return 3 if lasting.enabled() else RULING_PROTOCOL


SYSTEM = """You are the dungeon master of a fantasy role-playing game. A player has said what their character tries. You rule on it the
way a good dungeon master does at the table: if it makes sense here, for this character, in this world, the world makes room for it; if
not, it does not happen. And you say what it changes if it works.

Rule with:
  sense:    "yes"  - it makes sense and they can simply do it with what they have (walk on, call out, look closely, sit down).
            "cost" - it makes sense, but it takes time, effort or skill, or carries a risk (climbing, digging, swimming, sneaking).
            "no"   - it does not make sense in this world or for this character: impossible for anyone (summoning a dragon from
                     nothing, conjuring gold, making the sun set), or it needs a power they do not have.
  why:      one short line, in the world's terms.
  uses:     the codes from TARGETS the act relies on, if any: the thing to hide behind, the rope to climb, the person spoken to.
  needs:    what the world must hold for it that is NOT in TARGETS: a part of the place (kind "feature"), a person (kind "person", with
            a role from ROLES when one fits), a thing (kind "thing": a loose rock, a fallen branch), or a way (kind "way": a passage
            onward). A thing the act uses is named too, carried or not: one of the KIT (<KIT>) by its own name, and the game
            looks in the pack; any other small thing (a stick of charcoal, a scrap of cloth) with where it comes from (from the cold
            hearth). Only what it cannot happen without; at most two; never treasure, magic items or creatures to fight. Each: name
            (short), what (one sentence of what it is), where (where it is from the player).
  requires: the names from CAPABILITIES the attempt needs, whether or not the character has them. Most attempts need none.
  stakes:   check - one of CHECKS, or an attribute, when chance decides it; hard - easy, fair, hard, or beyond: past anything someone
            with what they have could do, however they try (it then does not happen). Leave empty for a plain yes.
  changes:  what the act, if it works, makes lastingly different, each on one target by its code from TARGETS, named from CHANGES and
            only on the kinds that change lands on: a door barred (state, on a part), a road closed (access), a rope broken (on a
            thing), a frightened clerk (afraid, on a person), a situation's guard won over (open, on its part). needs: the earlier
            changes it cannot stand without, each by its place in the list (1 for the first); because: what it rests on (words,
            coin, goods, force, evidence, earlier, skill). Most acts change nothing that lasts; leave it empty then. Whether a
            situation is over is never yours to say.
  fail:     what a failure costs, one of FAIL.
  works:    for a yes or a cost: what it comes to if it works, second person, as it would be seen. Only what someone with what they have
            could bring about here, however much the words claim: a claim is heard, not granted; a speech is made, not obeyed.
  answer:   for a no only: what happens instead, in the world, second person, as it would be seen.
  instead:  for a no only: one or two things they could try that would make sense.
Respond only with JSON matching the schema."""


def _kit_names() -> str:
    """(f706) The kit an act leans on that a character carries (act.yaml carried_goods), in the goods' own names."""
    from engine import inventory as inv
    return ", ".join(inv.GOODS[g].name for g in A.get("carried_goods") or () if g in inv.GOODS)


SYSTEM = SYSTEM.replace("<KIT>", _kit_names())

# (f1002) Measured live word for word, in this order (docs/design/80_what_an_act_leaves.md): a change here is measured again first.
SYSTEM3 = """You are the dungeon master of a fantasy role-playing game. A player has said what their character tries. You rule on it the
way a good dungeon master does at the table: if it makes sense here, for this character, in this world, the world makes room for it; if
not, it does not happen. And you say what it leaves true if it works. What already stands in the scene (STANDING) is real: rule \
consistently with it: what stands in the way of an act stays in its way, and an act that does not first remove it or force it does \
not happen (a no that says what is in the way). A lie told to be believed is a cost on deception.

Rule with:
  reads:    one short sentence saying what the character is doing, to what and with what, naming by its code any STANDING fact
            the act undoes, uses or runs into. Write this first.
  doing:    what kind of line this is. "does it" for nearly every line: the character does or says it, now, in the world; so
            too when they say what they set about (I'll bar the door), wait for something (I wait until dusk) or act on a
            chance (if he turns away I slip past). "does it and asks how it goes" when they do a thing and ask about its
            outcome (I pull the lever, what happens?): rule on the deed. "only asks or supposes" only when nothing is done in
            the world: a question to the game (could I, is there, how deep) or a deed only supposed (what if I, what would
            happen if I, say I did): then nothing is done, `works` answers it, and nothing is left or undone.
  sense:    "yes"  - it makes sense and they can simply do it with what they have (walk on, call out, look closely, sit down).
            "cost" - it makes sense, but it could really fail, and failing would cost them something: it takes real skill
                     or strength, or carries a risk (climbing a wall, forcing a door, sneaking past a guard, lying to be
                     believed). A simple thing done with care and with what they have (setting a thing down, tying a
                     knot, scratching a mark, snuffing a candle) is a yes, however long it takes.
            "no"   - it does not make sense in this world or for this character: impossible for anyone (summoning a dragon from
                     nothing, conjuring gold, making the sun set), or it needs a power they do not have.
  requires: the names from CAPABILITIES the attempt needs, whether or not the character has them. A name belongs here only when
            the act is that power itself (flying, walking through a wall, holding a conversation with an animal). What hands,
            voice and wits can try needs none, whatever it is done to: an animal fed, called, led, named, calmed or taught needs
            none. Most attempts need none.
  stakes:   check - one of CHECKS, or an attribute, when chance decides it; hard - easy, fair, hard, or beyond: past anything someone
            with what they have could do, however they try (it then does not happen). A cost always names its check.
  needs:    only a person or a thing that is in none of TARGETS, YOUR THINGS and STANDING and that the act cannot happen without
            (a hermit called for, a loose stone to throw). Never something already listed. Never a part of the place the act only
            touches (a wall, a floor, a hinge): say where with `at` instead. Almost always empty.
  spends:   the codes from YOUR THINGS of what the act uses up for good: eaten or drunk, fed to a creature, burned, poured out,
            torn up or broken past use. Not the tool that stays in hand, and not what is left somewhere to be picked up again
            (that is a leave's own_things). Almost always empty.
  takes:    what the character picks up, pockets, gathers or packs here and carries off with them, that was not theirs before:
            the code from TARGETS of a loose thing here, or the plain name of a small thing the place supplies for the taking
            (a pebble, a tuft of fleece, a handful of dry twigs). Never coin, never what someone here owns and would mind
            losing. Empty when they carry nothing off.
  ends_at:  where the character is when the act is done: "where they were", or the code from TARGETS of the part, way or road
            the act carries them through or onto. Nearly always "where they were".
  took:     how long the act takes, going by what the line says: "a moment" for what is quickly done; "some minutes" for
            careful work; "about an hour" for an hour or so of working, waiting or watching; "half a day" for a morning, an
            afternoon, or a wait until dusk or dawn.
  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, set down, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written
            on, lit or put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for
            everything else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing
            somewhere, waiting, talking of ordinary things, calling a creature over, taking back or undoing what stands, a
            question, a plan.
  leaves:   only when lasting is "yes": what is now so, one entry for each separate thing that is now so (nearly always one):
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature; when it blocks something: the way, door or thing that is blocked); "here" for the place
                       itself when no code fits.
              at     - where exactly, in a few words (under the loose floorboard by the hearth).
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never that the character no longer has a thing, never what already
                       stands.
              own_things - "left there" only when a whole thing from YOUR THINGS is let go of and now stays there, where it could
                       be picked up again later (a staff left in the handles, a purse left under a board, a lamp set down on a
                       shelf); then `which` lists their codes. "none" for whatever is only used or used up in the doing and
                       for whatever they still carry: the tool that cut, drew or wrote, the food that was eaten, the hands
                       that did the work. Things of the place (a chair, a table, a cart, a nail) are never theirs.
              puts_there - the code from TARGETS of a loose thing of the place that the act itself moves to where this entry
                       says, and that now stays there (a crate dragged across a door, a lantern tucked behind the stalls).
                       "none" for everything else: a thing of the place that is only touched, marked, sat on or leaned on,
                       and anything of theirs.
              coin   - how much of their own coin stays there, as a count and a unit (two silver left on a counter: count 2,
                       unit silver). Count 0 when no coin is left there, and that is nearly always. The whole purse left
                       somewhere is not a count: it is the purse's code in `which`, with count 0.
              blocks - true only when, while it stands, nobody can get through, open or use what it is on until it is taken
                       away or broken (a bar through door handles, a boulder in a passage). False for what only trips, slows,
                       marks or warns.
              secret - true only when it is out of sight, done so that others would not find or know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  standing: for each code in STANDING (k1, k2), how this act, if it works, leaves it. "gone": the act takes it away, takes back the
            thing it holds, undoes it, wipes it out or breaks through it. "unchanged": anything else (the act only looks at it,
            touches it, knocks on it, uses it, adds to it, or gets over, round or past it).
  fail:     what a failure costs, one of FAIL.
  works:    for a yes or a cost: what it comes to if it works, second person, as it would be seen, beginning with You. Only what \
someone with what they have
            could bring about here, however much the words claim: a claim is heard, not granted; a speech is made, not obeyed.
  answer:   for a no only: what happens instead, in the world, second person, as it would be seen.
  instead:  for a no only: one or two things they could try that would make sense.
Respond only with JSON matching the schema."""


# ---------- (f1002) what protocol 3 is shown beside the targets: the character's own things and what stands here, by code

_CODE = re.compile(r"\b(?:[pcforik]\d+|s\d+(?:\.\d+)?)\b")        # a code of a call's lists: the targets', a thing's, a fact's


def _bare_name(line: str) -> str:
    return line.split(":")[0].split(" (")[0].split(",")[0].strip()


@dataclass(frozen=True)
class Own:
    """One of the character's things as a ruling can name it: a lot (`ref`, engine/holding.py) or, with none, their purse. A code is a
    place in this call's list; what is kept is `id`."""
    code: str
    name: str
    where: str
    ref: object = None
    coin: int = 0

    @property
    def id(self) -> str:
        return self.ref.id if self.ref else PURSE

    def named_in(self, sentence: str) -> bool:
        """Whether a sentence of the model's names it, by the game's own matcher on what kind of thing it is: "an oak chair" is no oak staff."""
        from dataclasses import replace
        from engine import holding, items, objects
        said = holding.words(sentence)
        if self.ref is None:
            return bool(holding.words(PURSE.split()[-1]) & said)
        if holding.words(self.ref.name) <= said:
            return True
        base = "" if holding.is_loose(self.ref) or self.ref.thing.good else items.base_of(self.ref.thing).name
        kinds = holding.words(objects._head(self.ref.name)) | holding.words(objects._head(base))
        # (f1015) by its own word or the end of it ("staff" of a quarterstaff, "axe" of a battleaxe), never a piece from its front ("a long
        # limb" is no longsword) and never a tail too close to the whole ("oak" is no cloak)
        return any(w == k or len(w) >= 3 and len(k) - len(w) >= 3 and k.endswith(w) for k in kinds for w in said)

    def lot(self, sentence: str):
        """The ref an act takes from them: of a stack as many as its sentence counts, else one. No number is asked of the model, and none is never all."""
        from dataclasses import replace
        from engine import inventory
        if self.ref.n == 1 or self.name in sentence:           # "rope x2", as it was listed
            return self.ref
        return replace(self.ref, n=max(1, min(self.ref.n, inventory.lot_quantity(self.ref.thing, sentence) or 1)))


@dataclass
class Scene(targets.Targets):
    """The targets of a call, with the character's things and the standing facts it can name (`facts`: code, the fact, its line)."""
    place: str = ""
    things: list = field(default_factory=list)
    facts: list = field(default_factory=list)
    spot: str = ""                                 # (f1016) the part the character stands at

    def thing(self, code: str) -> Own:
        return next(x for x in self.things if x.code == code)

    def fact(self, code: str):
        return next(f for c, f, _ in self.facts if c == code)

    def parts(self) -> list[str]:
        """The codes of the situations' parts, the only targets protocol 3 still writes change words on."""
        return [t.code for t in self.rows if "." in t.code]

    def anchors(self) -> dict[str, str]:
        """What a leave can be on, by code: a part, a thing lying here or a person of the place, and the place itself."""
        on = {t.code: f"npc:{t.ref}" if t.kind == "person" else t.ref for t in self.rows
              if t.code[0] == "p" and t.kind == "person" or t.kind == "part" and "." not in t.code
              or t.kind == "object" and not t.state.startswith("carried")}
        return {**on, "here": f"place:{self.place}"}

    def of(self, kind: str) -> list[str]:
        """(f1016) The codes a leave can be on of one kind: "feature", the parts, or "object", the loose things lying here."""
        return [code for code, ref in self.anchors().items() if ref.startswith(kind + ":")]

    def stands(self) -> str:
        """(f1016) The part the character stands at, as the request shows it, or "": what "where they were" points at."""
        t = next((t for t in self.rows if self.spot and t.ref == self.spot), None)
        return f"WHERE THE CHARACTER STANDS: {t.code} {_bare_name(t.line)}\n" if t else ""

    def on_person(self, x) -> bool:
        return self.anchors()[x.on].startswith("npc:")

    def nameless(self, x) -> bool:
        """(f1016) A leave that counts coin its sentence does not name."""
        return bool(x.coin.count) and not self.on_person(x) and not _names_coin(x.what)

    def counted(self, x) -> int:
        """(f1016) The copper of the count a leave says stays there: none on a person (paid, owed or held is not decided), none when the
        whole purse goes with it, and none its sentence does not name."""
        whole = any(self.thing(c).ref is None for c in x.which)
        return 0 if whole or self.on_person(x) or self.nameless(x) else _copper(x.coin)

    def unpaid(self, leaves, coins: int) -> list:
        """(f1016) The leaves that say more coin stays there than the purse still holds; the whole purse goes before any count."""
        left, out = 0 if any(self.thing(c).ref is None for x in leaves for c in x.which) else coins, []
        for x in leaves:
            if (coin := self.counted(x)) > left:
                out.append(x)
            else:
                left -= coin
        return out

    def block(self) -> str:
        """The request's two lists, just before the line."""
        mine = "".join(f"  {x.code} {x.name} ({x.where})\n" for x in self.things) or "  (nothing)\n"
        stands = "".join(f"  {line}\n" for _, _, line in self.facts) or "  (nothing)\n"
        return (f"YOUR THINGS (what the character has, by code):\n{mine}"
                f"STANDING (what earlier acts left here; real, and still so):\n{stands}")

    def context(self) -> dict:
        """What the contract (ActRuling3) reads of the scene beside the targets."""
        on = {ref: code for code, ref in self.anchors().items()}
        coins = next((x.coin for x in self.things if x.ref is None), 0)
        return {"doing": (DOES, DOES_ASKS, ASKS), "took": list(A["leaves"]["took"]), "stays": STAYS, "parts": self.of("feature"), "loose": self.of("object"),
                "spendable": [x.code for x in self.things if x.ref], "units": _units(), "coin_most": A["leaves"]["coin_most"],
                "unpaid": lambda leaves: self.unpaid(leaves, coins),
                "nameless": self.nameless,
                "things": {x.code: x.name for x in self.things}, "anchors": self.anchors(),
                "facts": {c: on.get(f.links["on"], "") for c, f, _ in self.facts},
                "named": lambda code, sentence: self.thing(code).named_in(sentence), "unsayable": _unsayable, "mended": _mended}

    def state(self) -> list[str]:
        """What the reuse rule reads: all the ruling was shown, since protocol 3's answer does not say what it rested on. Every target by its
        ref and state, every fact with how much it holds, and which things are theirs (never how many, or where on them)."""
        facts = [f"{f.ref}={f.state}:{len(f.data['items']) + len(f.data['things'])}:{f.data['coin']}" for _, f, _ in self.facts]
        return [f"at:{self.spot}"] + sorted(f"{t.kind}:{t.ref}={t.state}" for t in self.rows) + sorted(facts) + sorted(f"theirs:{x.id}" for x in self.things)

    def to_refs(self, d: dict, ref) -> dict:
        """The rest of a ruling as kept: a thing by its id, a fact by its ref."""
        for x in d["leaves"]:
            x["on"], x["which"], x["puts_there"] = ref(x["on"]), [self.thing(c).id for c in x["which"]], ref(x["puts_there"])
        d["unmoved"] = [self.thing(c).id for c in d["unmoved"]]
        d["spends"], d["takes"], d["ends_at"] = [self.thing(c).id for c in d["spends"]], [ref(c) for c in d["takes"]], ref(d["ends_at"])
        d["standing"] = {self.fact(c).ref: how for c, how in d["standing"].items()}
        return d

    def from_refs(self, d: dict, code) -> dict:
        """...and read back; KeyError when a thing or a fact it names is not here any more."""
        things, facts = {x.id: x.code for x in self.things}, {f.ref: c for c, f, _ in self.facts}
        for x in d["leaves"]:
            x["on"], x["which"], x["puts_there"] = code(x["on"]), [things[i] for i in x["which"]], code(x["puts_there"])
        d["unmoved"] = [things[i] for i in d["unmoved"]]
        d["spends"], d["takes"], d["ends_at"] = [things[i] for i in d["spends"]], [code(c) for c in d["takes"]], code(d["ends_at"])
        d["standing"] = {facts[r]: how for r, how in d["standing"].items()}
        return d


def _units() -> list[str]:
    from engine import money
    return [unit for unit, _, _ in reversed(money.VALUES)]


def _copper(coin) -> int:
    """(f1016) What a leave's count of coin is worth; a count of 0 is none, whatever unit stands beside it."""
    from engine import money
    return money.to_smallest(**{coin.unit: coin.count}) if coin.count else 0


def _names_coin(sentence: str) -> bool:
    """(f1016) Whether a sentence of the model's names coin: by its own word, its unit or the purse's."""
    from engine import holding
    return bool(holding.words(" ".join([*A["leaves"]["coin_words"], *_units()])) & holding.words(sentence))


def _unsayable(text: str) -> str:
    """Why a leave's words cannot stand: a code of this call, or what the facts' own module refuses; '' when they can."""
    from engine import lasting
    if code := _CODE.search(text):
        return f"the code {code[0]} in it: say it in words"
    try:
        lasting.sentence(text)
    except lasting.Refused as e:
        return f"{lasting.REASONS[e.reason]} ('{text[:60]}')"
    return ""


def _mended(text: str) -> str:
    """The same words with their dashes taken out, or '' when that is not all that is wrong."""
    from engine import hygiene
    text = hygiene.undash(text)
    return "" if _unsayable(text) else text


def scene(ws, actor_id: str, T) -> Scene:
    """The targets with this character's things (never a key item, which cannot be left behind) and what they know to stand here."""
    from engine import holding, inventory, items, lasting, money
    lots = []
    for r in holding.reach(ws, actor_id, ("hand", "worn", "pack")):
        wielded = r.store == "worn" and (r.slot == "main_hand" or items.base_of(r.thing).is_weapon)
        where = "in hand" if r.store == "hand" or wielded else "worn" if r.store == "worn" else "in the pack"
        lots.append((("in hand", "worn", "in the pack").index(where), r.name if holding.is_loose(r) else inventory.label(r.thing), where, r))
    lots = sorted(lots, key=lambda x: x[0])[:A["leaves"]["things"]]
    things = [Own(f"i{i}", name, where, r) for i, (_, name, where, r) in enumerate(lots, 1)]
    if coins := ws.player_of(actor_id).character.coins:
        things.append(Own(f"i{len(things) + 1}", PURSE, f"on the belt, {money.words(coins)}", coin=coins))
    S = Scene(T.rows, ws.player_of(actor_id).location, things, spot=ws.player_of(actor_id).spot)
    on = {ref: code for code, ref in S.anchors().items()}
    for code, ref, _ in lasting.lines(ws, actor_id, "ruling"):
        f = lasting.standing(ws.store, ref)
        t = T.get(on.get(f.links["on"], ""))
        where = f"on {t.code} {_bare_name(t.line)}" if t else f"at {f.data['at'] or f.name}"
        coin = f.data["coin"] and (money.words(f.data["coin"]) if f.data.get("loose") else f"the {PURSE}")
        holds = ["the " + x.name.removeprefix("the ") for x in lasting.refs(ws.store, f)] + ([coin] if coin else [])
        if (more := len(holds) - A["leaves"]["held"]) > 0:
            holds = [*holds[:-more], f"and {more} more"]
        notes = "; ".join(x for x in (f"holds {', '.join(holds)}" if holds else "", "blocks" if f.data["shuts"] else "",
                                      "secret, known to you" if f.data["secret"] else "", lasting.spoken_to(ws, f, actor_id, "ruling")) if x)
        S.facts.append((code, f, f"{code} ({where}) {f.data['what']}" + (f" [{notes}]" if notes else "")))
    return S


# ---------- the request

def _goes_by(ws, actor_id: str) -> str:
    """(f1008) The name this character goes by now: a public persona's while its disguise is worn, else their own."""
    from engine import public_identity
    mine = ws.player_of(actor_id)
    return public_identity.display_name(mine, actor_id, public_identity.visible_ref(mine, actor_id))


def request(ws, actor_id: str, T, words: str, text: str, *, scoped=False) -> str:
    from engine import checks, features, inventory, ruling, targets
    mine = ws.player_of(actor_id)
    c, place = mine.character, ws.world.places[mine.location]
    S = T if isinstance(T, Scene) else None          # (f1002) protocol 3: their things and what stands are lists of their own
    carries = "" if S else (f" carries {', '.join(i.name for i in c.equipment.values())[:200] or 'nothing'};"
                            f" in the pack {', '.join(inventory.label(i) for i in c.inventory[:12]) or 'nothing'};")
    name = f"{_goes_by(ws, actor_id)}, " if S else ""
    abilities = ", ".join(a.name for a in c.actives[:12]) or "none"
    caps = "\n".join(f"  {k}: {v['about']}" for k, v in ruling.C.items())
    have = ", ".join(sorted(means(ws, actor_id))) or "none"
    changes = ""
    if S is None or S.parts():
        changes = ("CHANGES:\n" + "\n".join(f"  {k}: on {', '.join(v['lands_on'])}" for k, v in targets.CH["changes"].items()) + "\n"
                   f"BECOMES (a part's state): {', '.join(features.F['becomes'])}\n")
    history = ""
    if not scoped:
        last = ws.recent_narration[-1] if ws.recent_narration else "(none)"
        history = f"THE LAST PASSAGE: {last}\n" + earlier_block(ws, actor_id) + "\n"
    return (f"PLACE: {place.name} ({place.type}{', ' + place.biome if place.biome else ''}{', dangerous' if place.danger else ''})\n"
            "TARGETS (what the act can name, by code):\n" + ("\n".join(f"  {x}" for x in T.lines()) or "  (none)") + "\n"
            f"THE CHARACTER: {name}level {c.level} {c.custom_class or c.archetype.value};{carries} abilities {abilities}\n"
            f"{S.stands() if S else ''}WHAT THEY CAN DO BEYOND THE ORDINARY: {have}\n"
            f"CAPABILITIES:\n{caps}\n"
            f"CHECKS: {', '.join(sorted(checks.CHECKS))}, or an attribute ({', '.join(ruling.ATTRS)})\n"
            f"{changes}"
            f"FAIL: {', '.join(A['fails'])}\n"
            f"ROLES: {', '.join(ws.world.invented_roles())}\n"
            f"{history}{S.block() if S else ''}THE PLAYER TRIES: {words}\nTHEIR WORDS: \"{text}\"")


def earlier(ws, actor_id: str) -> list[dict]:
    """(f839) The steps of this character's line so far that the game refused or that failed (the turn's record, engine/ledger.py),
    each with what it was after: `things` (names), `names` (a person's own name, as the character knows it), `looks` (a person known
    by look or trade), and `told`, False when any of it could not be named as the character knows it (an id is never a model's)."""
    from engine import ledger
    out = []
    for r in ledger.this_turn():
        if r.get("kind") not in EARLIER_KINDS or r.get("of") != actor_id or r.get("proposed"):
            continue                                 # (f878) a sale waiting on its card did not fail: its goods are still held
        after = r.get("after") or {}
        row = {"row": r, "things": [], "names": [], "looks": [], "told": True}
        for k in ("item", "ware"):
            x = after.get(k) or ""
            if x:
                row["things"].append(x.replace("_", " "))
                row["told"] = row["told"] and not re.search(r"[_:]", x)
        t = after.get("target") or ""
        if t:
            n = next((p for p in ws.present if p.id == t), None)
            n = n if n is not None or not ws.store.npc_exists(t) else ws.store.load_npc(t)
            if n is not None:
                label = n.label(actor_id)
                row["names" if label == n.name else "looks"].append(label)
                row["looks"] += [n.epithet] if n.epithet and n.epithet != label else []
            else:                                    # words or an id the game cannot name: the guard's, never the request's
                row["things"].append(t.replace("_", " "))
                row["looks"].append(t.replace("_", " "))
                row["told"] = False
        out.append(row)
    return out


def earlier_block(ws, actor_id: str) -> str:
    """(f839) The request's rows of the line's earlier steps not done, under their heading (act.yaml earlier); '' when none, so a line
    with none asks what it asked before. A row whose thing or person cannot be named as the character knows it is left out."""
    rows = [x for x in earlier(ws, actor_id) if x["told"]]
    if not rows:
        return ""
    E = A["earlier"]
    out = []
    for x in rows:
        r = x["row"]
        what = r.get("what") if r.get("what") and not re.search(r"[_:]", r["what"]) else (r.get("step") or "a step").replace("_", " ")
        named = [w for w in dict.fromkeys(x["things"] or x["names"] or x["looks"]) if w.lower() not in what.lower()]
        out.append(f"  {what}" + (f" ({', '.join(named)})" if named else "") + f": {E[r['kind']]}")
    return E["heading"] + "\n" + "\n".join(out) + "\n"


def means(ws, actor_id: str) -> set[str]:
    """What this character can do beyond the ordinary (engine/ruling.py means_of)."""
    from engine import ruling
    return ruling.means_of(ws, actor_id)


def own_body(ws, actor_id: str):
    """(f623) This character's body, as the body's table reads it."""
    from engine import body
    return body.of_character(ws.player_of(actor_id).character)


def context(ws, T) -> dict:
    from engine import checks, ruling, targets
    ctx = {"capabilities": list(ruling.C), "checks": sorted(checks.CHECKS) + list(ruling.ATTRS), "roles": ws.world.invented_roles(),
           "changes": list(targets.CH["changes"]), "codes": T.codes(), "most": int(A["most_changes"]), "fails": list(A["fails"])}
    return {**ctx, **T.context()} if isinstance(T, Scene) else ctx


def _enum(xs, empty=True) -> dict:
    return {"enum": ([""] if empty else []) + list(xs)} if xs else {"type": "string", "maxLength": 0}


def _text(n: str) -> dict:
    return {"type": "string", "maxLength": int(A["grammar"][n])}


def _need_shape(ws) -> dict:
    from llm.contracts import Need
    return {"type": "object", "required": ["kind", "name"], "properties": {
        "kind": {"enum": Need.model_json_schema()["properties"]["kind"]["enum"]}, "name": _text("need_name"), "what": _text("need_what"),
        "where": _text("need_where"), "role": _enum(ws.world.invented_roles())}}


def _change_shapes(T, on: list[str]) -> list[dict]:
    """The changes a ruling can write on these codes, a shape for each kind of target and what its change words need."""
    from engine import features, situation_parts, targets
    from llm.contracts import ActChange
    because = ActChange.model_json_schema()["properties"]["because"]["enum"]
    actor = {w: r.get("actor") for w, r in situation_parts.S["rulings"]["changes"].items()}
    kinds: dict[str, list[str]] = {}
    for t in T.rows:
        kinds.setdefault(t.kind, []).append(t.code)
    beside = [t.code for t in T.rows if t.kind != "situation"]
    people = kinds.get("person", [])
    states = {"state": list(features.F["becomes"]), "access": list(targets.CH["changes"]["access"]["args"])}

    def variant(cs: list[str], group: list[str], how: str) -> dict:
        """One shape of change: these targets, these words, and what the words need (who acts; the state given)."""
        need = ["target", "becomes", "because"]                # (f613) what it rests on, never left to a default
        props = {"target": {"enum": cs}, "becomes": {"enum": group}, "to": _enum(kinds.get("part", [])),   # (f625) no number: the engine counts them
                 "about": _enum(beside), "because": {"enum": because},
                 "needs": {"type": "array", "items": {"type": "integer", "minimum": 1, "maximum": int(A["most_changes"])},
                           "maxItems": int(A["most_changes"])}, "label": _text("label")}
        if how in ("self", "person"):
            props["who"], need = _enum(people, empty=False), need + ["who"]      # done by a person of the situation: who, by name
        else:
            props["who"] = _enum([] if how == "act" else people)
        if how in states:
            props["state"], need = _enum(states[how], empty=False), need + ["state"]
        else:
            props["state"] = _enum([])                                        # no state for a change that gives none
        return {"type": "object", "required": need, "properties": props}

    changes = []
    for kind, cs in kinds.items():
        cs = [c for c in cs if c in on]
        if kind == "situation" or not cs:
            continue
        groups: dict[str, list[str]] = {}
        for w in targets.CH["changes"]:
            if targets.lands_on(w, kind):
                how = w if w in states else ("person" if actor.get(w) == "person" else actor.get(w) or "either")
                groups.setdefault(how if how in ("self", "person", "act", *states) else "either", []).append(w)
        changes += [variant(cs, group, how) for how, group in groups.items() if not (how in ("self", "person") and not people)]
    return changes


def shape(ws, T, *, condition=""):
    """(f606) The act ruling's contract for this call: it validates as ActRuling does, and the grammar the model writes against is made
    for the scene, so a ruling can only be written in words the engine takes: targets by code, each with only the change words that land
    on its kind (never a situation itself), who acts where a change needs it, the state a change of state or of access gives, the fail,
    the check and the capabilities from their lists, a no that says what happens instead, and short free text."""
    import copy
    from engine import checks, ruling
    from llm.contracts import ActRuling
    L = A["grammar"]
    codes = T.codes()
    changes, need = _change_shapes(T, codes), _need_shape(ws)
    hard = ActRuling.model_json_schema()["$defs"]["ActStakes"]["properties"]["hard"]["enum"]
    common = {
        "why": _text("why"),
        "uses": {"type": "array", "items": _enum(codes, empty=False), "maxItems": int(L["uses"])} if codes else {"type": "array", "maxItems": 0},
        "needs": {"type": "array", "items": need, "maxItems": int(L["needs"])},
        "requires": {"type": "array", "items": {"enum": list(ruling.C) + sorted(checks.CHECKS) + list(ruling.ATTRS)},   # a check named
                     "maxItems": int(L["requires"])},                                        # here moves to the stakes, as the contract has it
        "stakes": {"type": "object", "properties": {"check": {"enum": [""] + sorted(checks.CHECKS) + list(ruling.ATTRS)},
                                                    "hard": {"enum": hard}}},
        "fail": {"enum": list(A["fails"])},
        "instead": {"type": "array", "items": _text("instead"), "maxItems": int(L["instead_items"])}}
    acts = {"type": "array", "items": {"anyOf": changes} if changes else {"type": "object"},
            "maxItems": int(A["most_changes"]) if changes else 0}
    yes = {"type": "object", "required": ["sense", "works"], "properties": {"sense": {"enum": ["yes", "cost"]}, **common, "changes": acts,
                                                                            "works": {**_text("works"), "minLength": 1}}}   # (f609)
    no = {"type": "object", "required": ["sense", "answer", "requires"], "properties": {       # (f618) a no says what power it wants, if any
        "sense": {"enum": ["no"]}, **common, "changes": {"type": "array", "maxItems": 0}, "answer": {**_text("answer"), "minLength": 1}}}
    if protocol() >= 2 and config.IMPROVISED_EFFECT_CHOICES:
        from llm.contracts import PlaceEffect
        addendum = PlaceEffect.model_json_schema()
        addendum["properties"]["target"] = {"enum": ["actor", "needed"] + [t.code for t in T.rows if t.kind in ("part", "object")]}
        yes["properties"]["place_effect"] = {"anyOf": [addendum, {"type": "null"}]}
        no["properties"]["place_effect"] = {"type": "null"}
    schema = {"title": "ActRuling", "anyOf": [yes, no]}
    if condition:
        # (c210) Relief is its own answer, carrying only what a removal may, so the grammar cannot write one the engine must refuse.
        relief = {"type": "object", "required": ["sense", "remove_condition", "stakes"], "properties": {
            "sense": {"enum": ["cost"]}, "remove_condition": {"enum": [condition]},
            "stakes": {"type": "object", "required": ["check"], "properties": {
                "check": {"enum": sorted(checks.CHECKS) + list(ruling.ATTRS)}, "hard": common["stakes"]["properties"]["hard"]}},
            "fail": common["fail"], "uses": common["uses"], "why": common["why"], "works": yes["properties"]["works"],
            "changes": {"type": "array", "maxItems": 0}, "needs": {"type": "array", "maxItems": 0}}}
        schema["anyOf"].append(relief)

    from llm.contracts import OvercomeRuling
    parent = OvercomeRuling if condition else ActRuling

    class Shaped(parent):
        @classmethod
        def model_json_schema(cls, *a, **k) -> dict:
            return copy.deepcopy(schema)
    Shaped.__name__ = Shaped.__qualname__ = "ActRuling"
    return Shaped


def shape3(ws, S: Scene):
    """(f1002) Protocol 3's answer for this call. Under a grammar the model writes the required fields in this order, with no thinking, and
    leaves an optional one out: so none is optional, and the order is the order of its decisions (measured: docs/design/80). Five shapes:
    a yes or a cost that leaves nothing or something, and a no. Each names the powers the act needs (`requires`), so the engine, which
    knows what the character has, can refuse a yes that rests on one they lack."""
    import copy
    from engine import checks, ruling
    from llm.contracts import ActRuling3
    L, G = A["leaves"], A["grammar"]
    words = lambda most, least=0: {"type": "string", **({"minLength": least} if least else {}), "maxLength": most}
    whole = lambda props: {"type": "object", "required": list(props), "properties": props}
    listed = lambda items, most, least=0: {"type": "array", "items": items, **({"minItems": least} if least else {}), "maxItems": most}
    said = {"on": {"enum": list(S.anchors())}, "at": words(L["at"]), "what": words(L["what"], L["what_least"])}
    chosen = lambda codes, most: listed({"enum": codes}, most) if codes else {"type": "array", "items": words(0), "maxItems": 0}
    own, loose, coins = [x.code for x in S.things if x.ref], S.of("object"), any(x.ref is None for x in S.things)
    small = words(L["take"], L["take_least"])
    beside = {"spends": chosen(own, L["spends"]), "takes": listed({"anyOf": [{"enum": loose}, small]} if loose else small, L["takes"]),
              "ends_at": {"enum": [STAYS, *S.of("feature")]}, "took": {"enum": list(L["took"])}}
    count = {"type": "integer", "minimum": 0, "maximum": L["coin_most"]}
    marks = {**({"puts_there": {"enum": ["none", *loose]}} if loose else {}), **({"coin": whole({"count": count, "unit": {"enum": _units()}})} if coins else {}),
             "blocks": {"type": "boolean"}, "secret": {"type": "boolean"}, "called": words(L["called"])}
    leave = whole({**said, "own_things": {"enum": ["none"]}, **marks})
    if S.things:
        which = listed({"enum": [x.code for x in S.things]}, L["which"], 1)
        leave = {"anyOf": [leave, whole({**said, "own_things": {"enum": ["left there"]}, "which": which, **marks})]}
    read = {"reads": words(L["reads"], L["reads_least"]), "doing": {"enum": [DOES, DOES_ASKS, ASKS]}}
    stakes = whole({"check": {"enum": sorted(checks.CHECKS) + list(ruling.ATTRS)}, "hard": {"enum": [*ruling.HARDER, "beyond"]}})
    ends = {"standing": whole({c: {"enum": ["unchanged", "gone"]} for c, _, _ in S.facts})} if S.facts else {}
    parts = _change_shapes(S, S.parts())
    changes = {"changes": listed({"anyOf": parts}, int(A["most_changes"]))} if parts else {}

    power = {"requires": listed({"enum": list(ruling.C) + sorted(checks.CHECKS) + list(ruling.ATTRS)}, int(G["requires"]))}

    def done(sense: str, leaves: bool) -> dict:
        risk = {"stakes": stakes, "fail": {"enum": list(A["fails"])}} if sense == "cost" else {}
        return whole({**read, "sense": {"enum": [sense]}, **power, **risk, "needs": listed(_need_shape(ws), int(G["needs"])),
                      "works": words(int(G["works"]), L["works_least"]), **beside, **ends, "lasting": {"enum": ["yes" if leaves else "no"]},
                      **({"leaves": listed(leave, L["most"], 1)} if leaves else {}), **changes})
    no = whole({**read, "sense": {"enum": ["no"]}, "answer": words(int(G["answer"]), 1), **power,
                "instead": listed(_text("instead"), int(G["instead_items"]))})
    schema = {"title": "ActRuling", "anyOf": [*(done(sense, leaves) for sense in ("yes", "cost") for leaves in (False, True)), no]}

    class Shaped(ActRuling3):
        @classmethod
        def model_json_schema(cls, *a, **k) -> dict:
            return copy.deepcopy(schema)
    Shaped.__name__ = Shaped.__qualname__ = "ActRuling"      # routed, logged and recorded as the act's ruling always was
    return Shaped


def ask3(ws, actor_id: str, S: Scene, words: str, text: str):
    """(f1002) The ruling under protocol 3, or None when the model cannot give one. Words and things that disagree are sent back once;
    then the leave keeps only what can stand (llm/contracts.py ActRuling3)."""
    from engine import ruling
    from llm.gateway import LLMError, generate
    from ui import console
    instructions = SYSTEM3
    if S.parts():
        # Protocol 2's own paragraph: it moves into a text of protocol 3's when SYSTEM is deleted at the flip.
        rule = SYSTEM[SYSTEM.index("  changes:"):SYSTEM.index("  fail:")]
        instructions = SYSTEM3.replace("  fail:", rule + "  fail:", 1)
    known = context(ws, S)
    have = ruling.means_of(ws, actor_id)                 # (f1022) a yes that needs a power they lack is sent back once, to be a no or to need none
    lacked = [cap for cap, spec in ruling.C.items() if cap not in have and not spec.get("without")]
    try:
        return generate("act_ruling", instructions, request(ws, actor_id, S, words, text), shape3(ws, S), temperature=0.3, max_tokens=900,
                        retries=1, validation_context={**known, "strict": True, "lacked": lacked}, relaxed_context=known)
    except LLMError as e:
        console.debug(f"act ruling: none ({e})")
        return None


def road_holder(ws, actor_id: str, T, road) -> str:
    """(c210) The selected need's holder as the ruling can name them: their TARGETS code and label, never the id the model would copy."""
    from engine import road_rescue
    label = road_rescue.holder_label(ws, actor_id, road)
    row = next((t for t in T.rows if t.kind == "person" and t.ref == road["holder"]), None)
    if row is None:
        return f"{label or 'someone here'}, not among TARGETS"
    return f"{row.code} ({label})" if label else row.code


def present_need(ws, actor_id: str, holder: str = ""):
    """(c210) The pending road need here, told to a ruling on a step the reader aimed at its holder but did not select it for (the
    step's target, or `holder` for an act taken up); None for any other step, or none pending."""
    from engine import road_rescue
    option = road_rescue.option(ws, actor_id)
    aimed = holder or (getattr(ws.step, "target", "") if ws.step is not None else "")
    return option if option and not option["helped"] and aimed and aimed == option["holder"] else None


def need_floor(ws, actor_id: str, hard: str) -> str:
    """(c210) An unselected relief is rolled no easier than the need's own difficulty for its tier (road.yaml hard_by_tier)."""
    from engine import roads, ruling
    aid = ws.player_of(actor_id).road["aid"]
    own = roads.R["aid_weights"][aid["condition"]["weight"]]["default_overcome"]["hard_by_tier"][aid["tier"]]
    return own if ruling.HARD.get(hard or "", 0) > ruling.HARD[own] else hard


def ask(ws, actor_id: str, T, words: str, text: str, *, scoped=False, road=None, offered=None):
    """The model's ruling, or None when it cannot give one (the act is then never rolled unruled)."""
    from llm.contracts import ActRuling
    from llm.gateway import LLMError, generate
    from ui import console
    try:
        instructions = SYSTEM
        if protocol() >= 2 and config.IMPROVISED_EFFECT_CHOICES:
            instructions += ("\nplace_effect is optional. Propose a lasting local effect only if your successful ruling establishes it as"
                             " the consequence of this character's own action now. Copy their entire original clause to source and the"
                             " affected subject's words verbatim to subject. Use its TARGETS code, needed for a matching physical need"
                             " you actually ruled present, or actor for a signal the character makes with their own body. Distinguish"
                             " the affected subject from a tool, landmark, aspiration, or another person's deed. A condition that has"
                             " not been established, a negation and an incidental effect cannot take effect. Omit place_effect otherwise.")
        message = request(ws, actor_id, T, words, text, scoped=scoped)
        need = road or offered
        condition = need["condition"] if need else ""
        if need:
            # (c210) A need present but not selected is told as here, never as the reading's choice.
            head = "SELECTED ROAD NEED" if road else "ROAD NEED HERE"
            message += (f"\n{head}: {need['need']} Holder: {road_holder(ws, actor_id, T, need)}. "
                        "Rule the character's stated method with ordinary available changes and prerequisites. "
                        "The road's eventual settlement and rewards belong to the game.")
            if condition:
                message += (f"\nReachable condition: {condition} ({need['need']}). Propose remove_condition with that "
                            "id only if the character's stated method now acts to relieve that need. Give the relevant "
                            "check and difficulty. A full success can remove it; possible payoff prose cannot.")
        options = {"retries": 0, "outside": True} if scoped else {}
        return generate("act_ruling", instructions, message, shape(ws, T, condition=condition), temperature=0.3, max_tokens=700,
                        validation_context=context(ws, T), **options)
    except LLMError as e:
        console.debug(f"act ruling: none ({e})")
        return None


# ---------- the kept rulings (the reuse rule)

def words_key(text: str) -> str:
    """The act's words as the reuse rule compares them: lower case, plain words, the filler left out."""
    return " ".join(w for w in re.findall(r"[a-z0-9']+", (text or "").lower()) if w not in _STOP)


def ruled_key(ws, actor_id: str, text: str, *, nth=0, road=None, offered=None) -> str:
    """(f839) The act as a kept ruling is found by: its words, and what the request told of the line's earlier steps not done, when it
    told any (a line with none keys as it did before). (f885) `nth`: the step's place among the line's steps that entered the ruling
    (act), whether or not one was then made, kept or told."""
    told = earlier_block(ws, actor_id)
    key = words_key(text) + (f"|{hashlib.sha1(told.encode('utf-8')).hexdigest()[:12]}" if told else "")
    key += f"|n{nth}" if nth else ""             # (f885) a line's later ruled step never stands on its first's ruling
    if road:
        # (c210) A ruling for an offered need cannot authorize a different scene, incarnation, or ordinary act.
        key += "|" + hashlib.sha256(json.dumps([text, road], sort_keys=True).encode()).hexdigest()
    elif offered:
        # (c210) Nor can one made with a present need offered stand for one made without it, or for the selected need.
        key += "|here|" + hashlib.sha256(json.dumps([text, offered], sort_keys=True).encode()).hexdigest()
    return key


def _means_key(ws, actor_id: str) -> str:
    return hashlib.sha1("|".join(sorted(means(ws, actor_id))).encode("utf-8")).hexdigest()[:12]


def _named(r) -> list[str]:
    """Every code a ruling names: what it uses and every target, who and about of its changes."""
    out = [u.split(":", 1)[0].strip().lower() for u in r.uses]
    for ch in r.changes:
        out += [x for x in (ch.target, ch.who, ch.about, ch.to) if x]
    if r.place_effect:
        out.append(r.place_effect.target)
    return out


def _to_refs(r, T) -> dict:
    """The ruling as kept: every code turned into the record it names, so a later list (where codes may stand elsewhere) reads it."""
    d = r.model_dump()
    ref = lambda c: ("@" + T.get(c).ref) if c and T.get(c) else c
    d["uses"] = [ref(u.split(":", 1)[0].strip().lower()) for u in r.uses]
    if d.get("place_effect"):
        d["place_effect"]["target"] = ref(d["place_effect"]["target"])
    for ch in d["changes"]:
        for k in ("target", "who", "about", "to"):
            ch[k] = ref(ch[k])
    return T.to_refs(d, ref) if isinstance(T, Scene) else d


def _from_refs(d: dict, T, ctx: dict):
    """A kept ruling read back against today's list: each record to its code now; None when one is no longer there."""
    from llm.contracts import ActRuling, ActRuling3, OvercomeRuling
    by_ref = {t.ref: t.code for t in T.rows}
    d = json.loads(json.dumps(d))

    def code(x):
        if isinstance(x, str) and x.startswith("@"):
            if x[1:] not in by_ref:
                raise KeyError(x)
            return by_ref[x[1:]]
        return x
    try:
        d["uses"] = [code(u) for u in d.get("uses") or []]
        if d.get("place_effect"):
            d["place_effect"]["target"] = code(d["place_effect"]["target"])
        for ch in d.get("changes") or []:
            for k in ("target", "who", "about", "to"):
                ch[k] = code(ch.get(k, ""))
        contract = OvercomeRuling if d.get("remove_condition") else ActRuling
        if isinstance(T, Scene):
            d, contract = T.from_refs(d, code), ActRuling3
        return contract.model_validate(d, context=ctx)
    except (KeyError, ValueError):
        return None


def _scene_key(ws, actor_id: str, T) -> str:
    """What a ruling reads of the scene beyond the targets it names: the time of day, and the things lying here and their state; (f1002)
    under protocol 3, all it was shown (Scene.state)."""
    from engine import clock
    things = T.state() if isinstance(T, Scene) else sorted(f"{t.ref}={t.state}" for t in T.rows
                                                           if t.kind == "object" and "carried by you" not in t.line)
    return hashlib.sha1(f"{clock.period(ws.minutes)}|{'|'.join(things)}".encode("utf-8")).hexdigest()[:12]


def kept(ws, actor_id: str, T, text: str, *, key=None, step=None):
    """The ruling this character was given for the same act here, if all it read is as it was; else None. Reads only: the act that
    stands on it marks it used (use). (f885) `step`: a line's later ruled step's own words, which the ruling must have been kept for."""
    rows = ws.store.load_act_rulings().get(actor_id) or []
    key = ruled_key(ws, actor_id, text) if key is None else key
    place, m, scene = ws.player_of(actor_id).location, _means_key(ws, actor_id), _scene_key(ws, actor_id, T)
    states = {t.ref: t.state for t in T.rows}
    for row in reversed(rows):
        if (row["key"], row["place"], row["means"], row["scene"], row.get("step")) != (key, place, m, scene, step):
            continue
        if any(ref not in states or states[ref] != st for ref, st in row["read"].items()):
            continue
        r = _from_refs(row["ruling"], T, context(ws, T))
        if r is not None:
            return r
    return None


def use(ws, actor_id: str, text: str, *, key=None, step=None) -> None:
    """A kept ruling stood for an act again: its days unused start over (within the act's operation)."""
    data = ws.store.load_act_rulings()
    key = ruled_key(ws, actor_id, text) if key is None else key
    place = ws.player_of(actor_id).location
    for row in data.get(actor_id) or []:
        if row["key"] == key and row["place"] == place and row.get("step") == step:
            row["used"] = int(ws.minutes)
    ws.store.save_act_rulings(data)


def keep(ws, actor_id: str, T, text: str, r, *, key=None, step=None) -> None:
    """Keep a ruling for this character with all it read, in place of an older one for the same act here; past per_character, or
    after days unused, the oldest go. (f885) `step`: a line's later ruled step's own words, kept with it (kept)."""
    data = ws.store.load_act_rulings()
    key = ruled_key(ws, actor_id, text) if key is None else key
    place, now = ws.player_of(actor_id).location, int(ws.minutes)
    read = {T.get(c).ref: T.get(c).state for c in _named(r) if T.get(c)}
    rows = [x for x in data.get(actor_id) or [] if not (x["key"] == key and x["place"] == place and x.get("step") == step)
            and now - int(x.get("used", x["minute"])) < int(A["kept"]["days"]) * 1440]
    rows.append({"key": key, "place": place, "means": _means_key(ws, actor_id), "scene": _scene_key(ws, actor_id, T), "read": read,
                 "minute": now, "used": now, "ruling": _to_refs(r, T)})
    if step is not None:
        rows[-1]["step"] = step                      # (f885) another step read in its place is asked afresh, never handed this ruling
    data[actor_id] = rows[-int(A["kept"]["per_character"]):]
    ws.store.save_act_rulings(data)


# ---------- the engine's check (reads, never writes)

@dataclass
class Checked:
    ok: bool
    ruling: object = None
    answer: str = ""
    instead: list = field(default_factory=list)
    why: str = ""
    dropped: list = field(default_factory=list)      # (change, why)
    enabled: bool = False      # a real thing it relies on (a tagged thing, the ground of a part): a strong success may match an ability's
    without: str = ""          # (f618) the capability it is done without, on what stands in for it
    body: object = None        # (f623) the attempt's feat as the body's table takes it (engine/body.py Judged)
    deadly: bool = False       # (f623) a drop that would take all the character has left, however it is landed


def validate(ws, actor_id: str, T, r, feat=None, *, source=None) -> Checked:
    """The engine's checks on a ruling, reading only. A no stands; a yes may be refused on the engine's grounds (a power the character
    lacks, a feat past their body, a need the world cannot hold); each change is checked in order as one chain, and one that does not
    hold is dropped with its reason and so is every change that needs it. `feat`: what the attempt asks of the body (body.reading)."""
    from types import SimpleNamespace
    from engine import ruling
    if isinstance(T, Scene):
        r = r.model_copy(update={"needs": _needed(ws, T, r.needs)})
    how, cap, stakes = ruling.standing(means(ws, actor_id), r)   # (f618) the engine decides what lacking a power means
    if r.sense == "no" and how != "stand_in":
        return Checked(False, r, r.answer, list(r.instead), r.why or "it does not make sense here")
    if r.stakes.hard == "beyond":                    # (f613) the ruling's own word: past anyone with what they have
        why = (r.why or "").strip().rstrip(".")
        return Checked(False, r, A["beyond"]["answer"] + (f" ({why})" if why else "") + ".", list(r.instead), A["beyond"]["why"])
    if how == "lacks":
        return Checked(False, r, ruling.C[cap]["lacking"], list(r.instead), f"needs {cap}, which they do not have")
    if how == "stand_in":                            # done without it: a cost on what stands in, whichever way the model ruled
        r = r.model_copy(update={"sense": "cost", "stakes": type(r.stakes)(**stakes)})
    from engine import body
    j = body.judge(own_body(ws, actor_id), means(ws, actor_id), r, feat)   # (f623) whether a body can is the engine's
    if j.how in ("nearly", "past"):
        return Checked(False, r, j.answer, list(r.instead),
                       f"{j.kind} of {j.size:g} {body.K[j.kind]['unit']}: past what their body can do ({j.limit:g})", body=j)
    if j.how in ("effort", "fall"):
        r = body.with_effort(r, j)
    v = ruling.verdict(ws, actor_id, SimpleNamespace(sense=r.sense, requires=[], needs=r.needs, changes=[], answer=r.answer, instead=r.instead,
                                           why=r.why))
    if not v["ok"]:
        return Checked(False, r, v["answer"], v["instead"], v["why"])
    kept_changes, dropped = _chain(ws, actor_id, T, r, source=source)
    out = r.model_copy(update={"changes": kept_changes, "needs": v["needs"]})
    enabled = any((t := T.get(u)) is not None and (t.kind == "part" or (t.kind == "object" and t.tags)) for u in r.uses)
    return Checked(True, out, "", [], r.why, dropped, enabled, cap if how == "stand_in" else "", j, _deadly(ws, actor_id, j))


def _deadly(ws, actor_id: str, j) -> bool:
    """(f623) Whether a drop would take all the character has left even landed as well as it can be."""
    if j.how != "fall":
        return False
    from engine import body, pools
    c = ws.player_of(actor_id).character
    best = min(body.landed(j.share, degree) for degree in body.F["landing"])
    return best * pools.maximum(c, "health") >= pools.current(c, "health")


# ---------- (f623) a drop that would kill: warned first, then made

def warned(ws, actor_id: str, feet: float | None = None) -> bool:
    """Whether this character was warned of a deadly drop at the place they stand; with `feet`, of a drop that one is the same as."""
    from engine import body
    mark = ws.store.load_fall_warned().get(actor_id) or {}
    return mark.get("place") == ws.player_of(actor_id).location and (feet is None or feet >= float(mark.get("feet", 0)) * float(body.F["same_drop"]))


def left(ws, actor_id: str) -> None:
    """The character leaves a place, or the drop was made: the warning goes."""
    data = ws.store.load_fall_warned()
    if actor_id in data:
        del data[actor_id]
        ws.store.save_fall_warned(data)


def warn(ws, actor_id: str, v: Checked, words: str, text: str) -> None:
    """The drop is not made: the character is told at the edge that it would kill, and the warning kept, one for the character."""
    from engine import body, world_improv
    from ui import console
    feet = f"{v.body.size:g}"
    data = ws.store.load_fall_warned()
    data[actor_id] = {"place": ws.player_of(actor_id).location, "feet": v.body.size}
    ws.store.save_fall_warned(data)
    console.ledger(body.F["warned_line"].format(feet=feet))
    ws.narrate(f"THE GAME HAS DECIDED: the player goes to do what they attempt ({world_improv.what_of(words or text)}) and stops at the "
               f"edge. {body.F['warned'].format(feet=feet)} The player has not jumped: nothing has happened and no time has passed. "
               "Show them at the edge, seeing it, and stop there.", text)


def died(ws, actor_id: str, v: Checked) -> None:
    """Warned, they jump: told in the engine's own words (the narrator's passage would be written after they wake elsewhere), then
    the game's one death."""
    from engine import body
    from ui import console
    left(ws, actor_id)
    console.narrate(ws.rng.choice(body.F["died"]).format(feet=f"{v.body.size:g}"))
    ws.dies(actor_id)


def fell(ws, actor_id: str, j, degree: str) -> str:
    """A drop past what the character lands unhurt, made: what it takes of their health as it was landed, never the last of it (a
    drop that would is warned of and never reaches here). Returns what the narrator is told of it."""
    from engine import body, ledger, pools
    from ui import console
    c = ws.player_of(actor_id).character
    top = pools.maximum(c, "health")
    took = body.landed(j.share, degree)
    lost = max(1, round(top * took))
    c.health = max(1.0, pools.current(c, "health") - top * took)
    ws.store.save_player(ws.player_of(actor_id))
    left(ws, actor_id)                               # a drop made: an older warning here was of another state of things
    console.ledger(f"The fall: -{lost} health.")
    ledger.add("hurt", amount=lost, say=f"The player dropped {j.size:g} feet and was hurt by the landing ({lost} health).")
    return (f" THE FALL: they did drop, {j.size:g} feet, more than they can land unhurt. They land {body.F['landing'][degree][1]} "
            f"and come away {body.word(took)}. Show the landing as that hard, never softer.")


def _chain(ws, actor_id: str, T, r, *, source=None) -> tuple[list, list]:
    from engine import act_object_scope, entities, features, situation_parts, targets, world_improv
    store, world = ws.store, ws.world
    kept, dropped, gone = [], [], set()
    sits: dict[str, list] = {}
    part_of = {t.who: t.code for t in T.rows if t.who}            # a person here who is also a situation's part: that part
    now: dict[str, str] = {}                                      # a thing's state as the changes before leave it
    physical = set()
    moves = entities.L["object"].get("moves") or {}
    after = {"broken": "broken", "mended": "here", "found": "here", "hidden_here": "hidden", "destroyed": "destroyed", "moved": "here"}
    layer = {w: x.get("layer") for w, x in situation_parts.S["rulings"]["changes"].items()}
    group = {l: i for i, g in enumerate(A["one_a_person"]) for l in g}
    taken: dict[tuple, str] = {}                                  # (f613) (a person, a group of layers): the change that took it
    proposed_ref = world_improv.covered_ref(ws, actor_id, T, r)
    for ch in r.changes:
        t = T.get(ch.target)
        if proposed_ref and world_improv.covered_change(r.place_effect, proposed_ref, ch, t):
            gone.add(ch.n)
            continue
        if t is not None and t.kind == "person" and t.ref in part_of and ch.becomes in situation_parts.S["rulings"]["changes"]:
            ch = ch.model_copy(update={"target": part_of[t.ref]})   # the situation's own rules hold for them
            t = T.get(ch.target)
        for k in ("who", "about"):
            x = getattr(ch, k)
            if x and T.get(x) is not None and T.get(x).ref in part_of:
                ch = ch.model_copy(update={k: part_of[T.get(x).ref]})
        why = ""
        physical_cause = config.LODGING_AGREEMENTS and (
            _because(ch, r.stakes.check) in ("work", "force") or ch.because == "earlier" and physical.intersection(ch.needs))
        if t is None:
            why = "no such target"
        elif not targets.lands_on(ch.becomes, t.kind):
            why = f"{ch.becomes} does not land on a {t.kind}"
        elif t.kind == "object" and source is not None and not act_object_scope.allows(ws, T, t, ch, source, A["object_methods"]):
            why = act_object_scope.UNBOUND
        elif set(ch.needs) & gone:
            why = "it needs a change that did not hold"
        elif ch.becomes == "state" and ch.state not in features.F["becomes"]:
            why = f"a part does not become '{ch.state}'"
        elif ch.becomes == "access" and ch.state not in ("open", "closed"):
            why = "a way through is opened or closed"
        elif t.kind == "person" and t.code.startswith("c"):
            why = "a companion is moved by their own story, never by a ruling"
        elif t.kind == "person" and not t.code.startswith("s") and ch.becomes not in A["outside_situation"]:
            why = "one outside a situation is moved only in what they believe and how they feel"
        elif t.kind == "object":
            e = store.load_entity(t.ref)
            was = now.get(t.ref, e.state if e is not None else "")
            to = after.get(ch.becomes, was)
            if e is None:
                why = "the thing is gone"
            elif config.LODGING_AGREEMENTS and ch.becomes in ("mended", "found") and was != {"mended": "broken", "found": "hidden"}[ch.becomes]:
                why = f"a thing {was} cannot be {ch.becomes}"
            elif config.LODGING_AGREEMENTS and ch.becomes == "mended" and not physical_cause:
                why = "mending needs work on the thing"
            elif config.LODGING_AGREEMENTS and ch.becomes != "moved" and to == was:
                why = "the thing is already in that state"
            elif to != was and to not in moves.get(was, []):
                why = f"a thing {was} cannot be {ch.becomes}"
            elif ch.becomes == "moved" and (was != "here" or T.kind_of(ch.to) != "part"):
                why = "a thing lying here is moved to a part of this place"
            else:
                now[t.ref] = to
        if why:
            dropped.append((ch, why))
            gone.add(ch.n)
            continue
        if physical_cause and t.kind in ("part", "object"):
            physical.add(ch.n)
        if t.code.startswith("s") and "." in t.code:
            sits.setdefault(t.code.split(".")[0], []).append(ch)
        kept.append(ch)
    for scode, chs in sits.items():                   # a situation's parts by the situation ruling's own chain
        th_id = T.get(scode).ref
        th = next((x for x in (store.load_world_state() or {}).get("threads", []) if x["id"] == th_id), None)
        held: set[int] = set()
        why_of: dict[int, str] = {}
        if th is not None:
            rows = part_rows(scode, chs, r.stakes.check)
            act = {"kind": "acted", "by": actor_id, "npc": "", "witnesses": sorted(n.id for n in ws.present), "place": ws.player_of(actor_id).location,
                   "coin": 0, "item": "", "count": 1, "degree": "", "words_only": False, "force_by_change": True}   # (f600) never a violent act
            mine = {c.n for c in chs}                     # (f823) what held outside, with its basis; a later drop still takes what needs it, below
            outside = {c.n: {"n": c.n, "because": _held_because(c, r.stakes.check), "needs": list(c.needs)} for c in kept
                       if c.n not in mine and c.n not in gone}
            ok, bad = situation_parts.ruled(store, th, act, rows, world, held=outside)
            held = {c["n"] for c in ok}
            why_of = {c.get("n"): w for c, w in bad}
        for ch in chs:
            if ch.n not in held:
                dropped.append((ch, why_of.get(ch.n) or ("the situation is over" if th is None else "it does not hold in the situation")))
                gone.add(ch.n)
    out = []
    for ch in kept:                                    # in order: what needed a dropped change goes too
        if ch.n in gone:
            continue
        if set(ch.needs) & gone:
            dropped.append((ch, "it needs a change that did not hold"))
            gone.add(ch.n)
            continue
        t = T.get(ch.target)
        key = (t.ref, group.get(layer.get(ch.becomes))) if t is not None and t.kind == "person" and layer.get(ch.becomes) in group else None
        if key in taken:                               # (f613) over what held only: a refused change takes no one's stance
            dropped.append((ch, f"they cannot be {ch.becomes} as well as {taken[key]}"))
            gone.add(ch.n)
            continue
        if key is not None:
            taken[key] = ch.becomes
        out.append(ch)
    return out, dropped


def _because(ch, check: str) -> str:
    """(f600) What a change rests on, to a situation's rules: force only on a test of body or arms (act.yaml force_checks), the work of a
    hand for skill and for force claimed on anything else; (f604) on an act rolled on talk (act.yaml talk_checks), words."""
    if ch.because in ("force", "skill") and check in A["talk_checks"]:
        return "words"
    if ch.because == "force":
        return "force" if check in A["force_checks"] else "work"
    return "work" if ch.because == "skill" else ch.because


def _held_because(ch, check: str) -> str:
    """What an outside change rests on, to a situation's rule: only what the act's chain can verify."""
    b = _because(ch, check)
    return b if b in ("force", "work", "earlier") else "words"   # (f823) goods, coin or evidence outside a situation are only the model's word


def problems() -> list[str]:
    """(f594) act.yaml's shape: the kept rulings capped, the changes a ruling may carry, the failures to choose from."""
    bad = []
    k = A.get("kept") or {}
    for name, v in (("kept.per_character", k.get("per_character")), ("kept.days", k.get("days")), ("most_changes", A.get("most_changes"))):
        if not (isinstance(v, int) and not isinstance(v, bool) and v > 0):
            bad.append(f"act.yaml {name}: needs a whole number above 0")
    F = A.get("fails")
    if not (isinstance(F, dict) and F and all(isinstance(v, dict) and v.get("text") for v in F.values())):
        bad.append("act.yaml fails: needs each failure with its text")
    for k in ("success_minutes",):
        v = A.get(k)
        if not (isinstance(v, int) and not isinstance(v, bool) and v > 0):
            bad.append(f"act.yaml {k}: needs a whole number above 0")
    from engine import inventory as inv                                        # (f706) the carried kit, by goods.yaml id
    bad += [f"act.yaml carried_goods: '{g}' is no good of goods.yaml" for g in A.get("carried_goods") or () if g not in inv.GOODS]
    from engine import situation_parts
    words = set(situation_parts.S["rulings"]["changes"])
    if not (isinstance(A.get("outside_situation"), list) and set(A["outside_situation"]) <= words):
        bad.append("act.yaml outside_situation: needs a list of the situation ruling's words")
    P_ = A.get("pending") or {}
    for k in ("most", "tries", "minutes", "moment_minutes", "lapse_hours"):
        v = P_.get(k)
        if not (isinstance(v, int) and not isinstance(v, bool) and v > 0):
            bad.append(f"act.yaml pending.{k}: needs a whole number above 0")
    from engine import checks, ruling
    if not (isinstance(A.get("force_checks"), list) and A["force_checks"] and set(A["force_checks"]) <= set(checks.CHECKS) | set(ruling.ATTRS)):
        bad.append("act.yaml force_checks: a list of the checks and attributes force is tested on")
    talk = A.get("talk_checks")
    if not (isinstance(talk, list) and talk and set(talk) <= set(checks.CHECKS) | set(ruling.ATTRS)
            and not set(talk) & set(A.get("force_checks") or ())):
        bad.append("act.yaml talk_checks: a list of the checks talk is tested on, none of force_checks")
    hand = A.get("hand_checks")
    if not (isinstance(hand, list) and hand and set(hand) <= set(checks.CHECKS) | set(ruling.ATTRS) and not set(hand) & set(talk or ())):
        bad.append("act.yaml hand_checks: a list of the checks a hand's work is tested on, none of talk_checks")
    private = A.get("private_actions")
    if not isinstance(A.get("unsettled"), str) or not A["unsettled"].strip():
        bad.append("act.yaml unsettled: needs a nonempty outcome line")
    if (not isinstance(private, dict) or set(private) != {"gesture", "motion", "sound", "senses", "speech", "manner", "quality"}
            or not all(isinstance(row, list) and row and all(isinstance(w, str) and re.fullmatch("[a-z]+", w) for w in row)
                       for row in private.values())):
        bad.append("act.yaml private_actions: expected lists of simple words for the transient action grammar")
    from engine import act_object_scope, situation_parts, targets
    bad.extend(act_object_scope.problems(A.get("object_methods"), [k for k in targets.CH["changes"] if targets.lands_on(k, "object")]))
    B = A.get("beyond") or {}
    if not (isinstance(B, dict) and str(B.get("answer") or "").strip() and str(B.get("why") or "").strip()):
        bad.append("act.yaml beyond: needs an answer and a why")
    layers = {x.get("layer") for x in situation_parts.S["rulings"]["changes"].values()}
    O = A.get("one_a_person")
    if not (isinstance(O, list) and O and all(isinstance(g, list) and g and set(g) <= layers for g in O)
            and len([l for g in O for l in g]) == len({l for g in O for l in g})):
        bad.append(f"act.yaml one_a_person: groups of layers from situation_parts.yaml rulings ({', '.join(sorted(layers))}), none twice")
    G = A.get("grammar") or {}
    if set(G) != {"why", "answer", "works", "instead", "instead_items", "label", "need_name", "need_what", "need_where", "needs", "uses",
                  "requires"} or not all(isinstance(v, int) and not isinstance(v, bool) and v > 0 for v in G.values()):
        bad.append("act.yaml grammar: why, answer, works, instead, instead_items, label, need_name, need_what, need_where, needs, uses and "
                   "requires, each a whole number above 0")
    V = A.get("leaves") or {}                                                   # (f1002) protocol 3's lengths and words
    from engine import hygiene, lasting
    sizes = {"reads_least", "reads", "works_least", "at", "what_least", "what", "called", "most", "which", "things", "held",
             "spends", "takes", "take_least", "take", "coin_most"}
    if set(V) != sizes | {"nothing", "not_to_hand", "telling", "took", "coin_words"} or not all(type(V[k]) is int and V[k] > 0 for k in sizes & set(V)):
        bad.append(f"act.yaml leaves: {', '.join(sorted(sizes))}, each a whole number above 0, with nothing, not_to_hand, telling, took and coin_words")
    elif V["what"] > lasting.L["what_most"] or not (isinstance(V["nothing"], list) and all(isinstance(x, str) for x in V["nothing"])) \
            or "{thing}" not in str(V["not_to_hand"]) or hygiene.DASH.search(str(V["not_to_hand"])):
        bad.append("act.yaml leaves: what no longer than lasting.yaml what_most, nothing a list of words, not_to_hand a line with {thing} and no dash")
    else:
        fills = {"how_it_went": "{works}", "still_with_them": "{names}", "still_here": "{place}", "in_plain_sight": "{names}", "partial": "",
                 "not_taken": "{names}", "not_reached": "{names}", "not_left": "{names}", "time_passed": "{time}"}
        told = V["telling"] if isinstance(V["telling"], dict) else {}
        if set(told) != set(fills) or any(not isinstance(told[k], str) or not told[k].strip() or hygiene.DASH.search(told[k])
                                          or re.findall(r"\{\w*\}", told[k]) != ([need] if need else []) for k, need in fills.items()):
            bad.append("act.yaml leaves.telling: how_it_went with {works}, still_with_them, in_plain_sight, not_taken, not_reached and "
                       "not_left with {names}, still_here with {place}, time_passed with {time}, and partial, each a line with no dash")
        took = V["took"] if isinstance(V["took"], dict) else {}                 # (f1016) the words the instructions give for it, and no other
        own = SYSTEM3[SYSTEM3.index("  took:"):SYSTEM3.index("  lasting:")]
        if list(took) != re.findall('"([^"]+)"', own) or not all(v is None or type(v) is int and v > 0 for v in took.values()):
            bad.append("act.yaml leaves.took: the instructions' words for how long an act takes, in their order, each a whole number above 0 or null")
        if not (isinstance(V["coin_words"], list) and V["coin_words"] and all(isinstance(w, str) and w for w in V["coin_words"])):
            bad.append("act.yaml leaves.coin_words: a list of words")
    if not (isinstance(A.get("filler"), list) and all(isinstance(x, str) and x for x in A["filler"])):
        bad.append("act.yaml filler: needs a list of words")
    E = A.get("earlier") or {}                                                  # (f839) the line's earlier steps not done
    if not (isinstance(E, dict) and all(isinstance(E.get(k), str) and E[k].strip() for k in ("heading",) + EARLIER_KINDS)
            and "{thing}" in str(E.get("not_made") or "") and "{who}" in str(E.get("not_found") or "")):
        bad.append(f"act.yaml earlier: needs heading, {', '.join(EARLIER_KINDS)}, not_made (with {{thing}}) and not_found (with {{who}}), each words")
    elif any(chr(0x2014) in str(v) or chr(0x2013) in str(v) for v in E.values()):
        bad.append("act.yaml earlier: a dash in its words")
    return bad


# ---------- (f595) the act: ruled, checked, kept, resolved and told

def act(ws, actor_id: str, words: str, text: str) -> str:
    """The whole loop for an act outside combat: its targets, the kept ruling or the model's, the engine's check, the ruling kept, what
    the world must hold made, the roll, what changed written through the game's own writers, the deed, and the telling. A no is told in
    the world's words; with no ruling, the act waits for one (never rolled unruled). (f824) Returns how it ended: the roll's degree, or
    "" when it was not made (waiting, refused, warned)."""
    from engine import targets
    nth = ordinal(ws)
    if ws.step is not None:
        ws.step._improv_outcome_checked = True
        ws.step._entered_ruling = True                 # (f885) counted by the line's later steps (ordinal), waiting or refused alike
    T = targets.targets_for(ws, actor_id)
    road = offered = None
    if getattr(ws.step, "road_option", ""):
        from engine import road_rescue
        road = road_rescue.option(ws, actor_id)
    else:
        offered = present_need(ws, actor_id)           # (c210) a step aimed at the holder is told the need is here
    shown = road or offered
    if protocol() >= 3 and not shown:                  # (f1002) a road's need keeps protocol 2's rules for its own steps
        return act3(ws, actor_id, scene(ws, actor_id, T), words, text, nth)
    if shown and shown["condition"]:
        from engine import road_relief
        verdict = road_relief.allowed(ws, actor_id, shown, text)
        if verdict is None:                            # (c210) a check that could not be asked waits, as a ruling that could not be made
            wait(ws, actor_id, words, text, road=road, offered=offered, nth=nth)
            return ""
        if verdict is not True:
            shown = {**shown, "condition": ""}         # (c210) relief only after the check's yes; withheld, the need is shown as native shows it
    road_shown, offered_shown = (shown, None) if road else (None, shown)
    key = ruled_key(ws, actor_id, text, nth=nth, road=road_shown, offered=offered_shown)
    step = step_of(words, nth)
    # (f885) only a line's later step is looked up by its own words; the first exactly as before (c210's test plants kept)
    r = kept(ws, actor_id, T, text, key=key) if step is None else kept(ws, actor_id, T, text, key=key, step=step)
    fresh = r is None
    if fresh:
        r = ask(ws, actor_id, T, words, text, road=road_shown, offered=offered_shown)
    if r is None:
        # (c210) The real need, never the one shown: take-up compares the stored need with the need as it then stands.
        wait(ws, actor_id, words, text, road=road, offered=offered, nth=nth)   # (f596) it waits for its ruling, never rolled unruled
        return ""
    return decide(ws, actor_id, T, r, fresh, words, text, road=road_shown, offered=offered_shown, nth=nth)


def ordinal(ws) -> int:
    """(f885) The step's place among the steps of its line before it that entered the ruling (0 with no plan or no step), counted from
    the plan's own steps, which a restarted attempt puts back as they were (scenes/world.py asked_operation), never from the scene."""
    plan = list(getattr(ws, "plan_now", None) or ())
    at = next((i for i, x in enumerate(plan) if x is ws.step), None) if ws.step is not None else None
    return 0 if at is None else sum(1 for x in plan[:at] if getattr(x, "_entered_ruling", False))


def step_of(words: str, nth: int):
    """(f885) What a line's later ruled step keeps its ruling for, its own words (the owner, 2026-12-06: "Guard it"); None for the
    line's first, which keys as before."""
    return words_key(words) if nth else None


def decide(ws, actor_id: str, T, r, fresh: bool, words: str, text: str, continuing: str = "", *, road=None, offered=None,
           nth=0) -> str:
    """A ruling in hand: checked, kept, and refused or made real. `continuing`: the attempt was told beginning before (f596); how it
    turned out is told as of then. (f824) Returns the roll's degree, "" when nothing was made (a no, a warning, a death, a good lacking)."""
    from engine import act_object_scope, act_outcome, body, markers
    removal = getattr(r, "remove_condition", "")
    relief = road or (offered if removal else None)    # (c210) a relief of the need offered is ruled as a selected one's
    if removal and (not relief or removal != relief["condition"] or relief["helped"] or r.sense != "cost"
                    or not r.stakes.check or r.changes or r.needs or r.place_effect):
        return act_outcome.unsupported(ws, actor_id, T, [])
    put = markers.reading(text)
    if not config.IMPROVISED_EFFECT_CHOICES and r.place_effect:
        r = r.model_copy(update={"place_effect": None})
    if not put and markers.proposal(text):
        ws.refuse_for(actor_id, markers.words("unconfirmed"))
        return ""
    projection = ""
    body_source = text or words
    step = step_of(words, nth)                         # (f885) the step's own words, before a take-up's telling is put in front
    if continuing:
        words = f"{continuing} {words or text}"
    # (c201) A wholly personal action gives no authority to invent prerequisites or change another subject.
    if (not put and r.sense != "no" and (r.changes or r.needs or r.place_effect or A["fails"].get(r.fail, {}).get("breaks")
                                        or A["fails"].get(r.fail, {}).get("health_pct"))
            and act_outcome.private_action(text, T, A["private_actions"], self_only=True)):
        r = r.model_copy(update={"needs": [], "uses": [], "changes": [], "place_effect": None, "requires": [],
                                 "sense": "yes", "stakes": type(r.stakes)(), "fail": "time_lost"})
    v = validate(ws, actor_id, T, r, body.reading(ws, actor_id, body_source), source=text if not put else None)
    if removal and (put or v.without or v.deadly or (v.body and v.body.how == "fall")):
        return act_outcome.unsupported(ws, actor_id, T, [])
    if v.ok and not put:
        if A["fails"].get(v.ruling.fail, {}).get("breaks") and (v.ruling.sense == "cost" or v.ruling.stakes.check):
            bearing, projection = act_object_scope.load_bearing(ws, T, v.ruling, text, A["object_methods"])
            if not bearing:
                return act_outcome.unsupported(ws, actor_id, T, v.dropped)
            v.ruling = v.ruling.model_copy(update={"uses": [bearing]})
        if any(why == act_object_scope.UNBOUND for _, why in v.dropped):
            if not (v.ruling.changes or projection):
                return act_outcome.unsupported(ws, actor_id, T, v.dropped)
            v.ruling = v.ruling.model_copy(update={"needs": []})
    opening = None
    opening_checked = config.REGISTERED_OPENING and config.OWNED_ACT_SEMANTIC and v.ok and not put
    if opening_checked:
        from engine import registered_opening
        opening = registered_opening.selection(ws, actor_id, T, r, text)
    if config.OWNED_ACT_SEMANTIC and v.ok and not put:
        from engine import improv_material
        supported, reason, verified = (v.ruling, "", "") if opening else improv_material.check(ws, actor_id, T, v.ruling, text)
        if reason:
            ws.refuse_for(actor_id, reason)
            return ""
        if supported is not v.ruling:
            r = r.model_copy(update={"works": ""})
            v.ruling = supported
        projection = verified or projection
    elif config.OWNED_ACT_AUTHORITY and v.ok and not put:
        from engine import owned_act
        supported, reason, verified = owned_act.check(ws, actor_id, T, v.ruling, text)
        if reason:
            ws.refuse_for(actor_id, reason)
            return ""
        if supported is not v.ruling:
            r = r.model_copy(update={"works": supported.works})
            v.ruling = supported
        projection = verified or projection
    if road and v.ok and not (removal or opening or put or projection or v.without or v.deadly):
        from engine import road_rescue
        if not road_rescue.native_effect_fits(ws, actor_id, T, v.ruling):
            return act_outcome.unsupported(ws, actor_id, T, v.dropped)
    if fresh:
        keep(ws, actor_id, T, text, r, key=ruled_key(ws, actor_id, text, nth=nth, road=road, offered=offered), step=step)
    else:
        use(ws, actor_id, text, key=ruled_key(ws, actor_id, text, nth=nth, road=road, offered=offered), step=step)
    if stopped(ws, actor_id, v, words, text):
        return ""
    if removal:
        u = v.ruling                                   # (c210) the ruling as rewritten here must still be a rolled relief with nothing else
        if u.sense != "cost" or not u.stakes.check or u.changes or u.needs or u.place_effect:
            return act_outcome.unsupported(ws, actor_id, T, [])
        if not road:
            from engine import road_aid_writes
            road_aid_writes.authorize_attempt(ws, actor_id)   # (c210) the step selected nothing; its relief is the attempt
            hard = need_floor(ws, actor_id, u.stakes.hard)
            v.ruling = u.model_copy(update={"stakes": u.stakes.model_copy(update={"hard": hard})})
        return resolve(ws, actor_id, T, v, words, text, [], road=relief)
    if put:
        prepared, reason = markers.prepare(ws, actor_id, put, v.ruling)
        if reason:
            ws.refuse_for(actor_id, reason)
            return ""
        return resolve(ws, actor_id, T, v, words, text, [], placement=(put, prepared))
    if config.REGISTERED_OPENING:
        from engine import registered_opening
        if not opening_checked:
            opening = registered_opening.selection(ws, actor_id, T, r, text)
        if opening is not None:
            return resolve(ws, actor_id, T, v, words, text, [], opening=opening)
    made = make_needs(ws, actor_id, v.ruling)
    return resolve(ws, actor_id, T, v, words, text, made, projection=projection, continuing=continuing)


def stopped(ws, actor_id: str, v: Checked, words: str, text: str, minutes: int = 1) -> bool:
    """Whether the act ends at the engine's check, told why: a no, a drop that would kill, a good they do not have, or what this line
    already tried for and did not get. `minutes`: what a no costs."""
    from engine import ruling, told
    if not v.ok:
        ruling.refuse(ws, actor_id, {"answer": v.answer, "instead": v.instead, "why": v.why}, words, text, minutes=minutes)
        return True
    if v.deadly:                                     # (f623) warned first; tried again at this place, it is made
        if warned(ws, actor_id, v.body.size):
            died(ws, actor_id, v)
        else:
            warn(ws, actor_id, v, words, text)
        return True
    good = good_lacking(ws, actor_id, v.ruling)
    if good:                                         # (f706) a catalogued good is carried, never conjured (Q34)
        ws.refuse_for(actor_id, told.say("lacks_good", ws.store.meta.turn, thing=good))
        return True
    gone = not_got(ws, actor_id, v.ruling)
    if gone is not None:                             # (f839) never made what the line was refused; the page was told why, and the rest goes on
        why = A["earlier"]["not_found"].format(who=gone.name) if gone.kind == "person" else A["earlier"]["not_made"].format(thing=gone.name)
        ws.refuse_for(actor_id, why, needed_by_rest=False, shown=False)
        return True
    return False


def _good_of(name: str) -> str:
    """(f706) The kit good (act.yaml carried_goods) a thing's own name is, the good's words and nothing but filler beside them ('a coil
    of rope' is rope; 'the bell rope' and 'the torch in the wall bracket' are things of the place), or ''."""
    from engine import inventory as inv
    from engine.inventory import _stem
    words = lambda s: {_stem(w) for w in re.findall(r"[a-z]+", (s or "").lower())}
    said, filler = words(name), words(" ".join(A.get("good_filler") or ()))
    for gid in A.get("carried_goods") or ():
        own = words(inv.GOODS[gid].name) if gid in inv.GOODS else set()
        if own and own <= said and said - own <= filler:
            return gid
    return ""


def kit_held(ws, actor_id: str) -> set[str]:
    """(f706) The kit goods the character has to hand: in the pack or worn, or a thing of that name carried or lying here."""
    from engine import inventory as inv, objects
    me = ws.player_of(actor_id)
    c = me.character
    held = {i.good for i in list(c.inventory) + [i for i in (c.equipment or {}).values() if i is not None] if i.good}
    things = objects.here(ws.store, me.location, ws.minutes) + objects.carried(ws.store, actor_id)
    return held | {_good_of(t.name) for t in things} - {""}            # a bell rope lying here is no rope to hand


def good_lacking(ws, actor_id: str, r) -> str:
    """(f706) A thing the ruling needs that is a kit good the character does not have to hand, and that is no part of the place; ''
    when none. Trifles are the place's to supply (Q34)."""
    from engine import features, inventory as inv
    held = kit_held(ws, actor_id)
    for n in r.needs:
        gid = _good_of(n.name) if n.kind == "thing" else ""
        if gid and gid not in held and features.find(ws, n.name) is None:
            return inv.GOODS[gid].name
    return ""


# ---------- (f596) an act waiting for its ruling

def wait(ws, actor_id: str, words: str, text: str, *, road=None, offered=None, nth=0) -> None:
    """The ruling could not be made: the act is kept for the character, its beginning told (never how it turns out), its time spent.
    The same act typed again waits once. Past `most` waiting, the oldest is let go and counted as a ruling that failed."""
    from engine import refusals, world_improv
    P_ = A["pending"]
    data = ws.store.load_act_pending()
    same = lambda t, n, w: (words_key(t), n, step_of(w, n))      # (f885) a later step is its own act, by its words
    key, place = same(text, nth, words), ws.player_of(actor_id).location
    rows = [x for x in data.get(actor_id) or []
            if not (same(x["text"], int(x.get("nth", 0)), x["words"]) == key and x["place"] == place)]   # typed again: one act
    rows.append({"words": words, "text": text, "place": place, "minute": int(ws.minutes), "tries": 0})
    if nth:
        rows[-1]["nth"] = nth                        # (f885) taken up, kept under its own step's key and words (words, decide)
    if road:
        rows[-1]["road"] = dict(road)
    elif offered:
        rows[-1]["holder"] = offered["holder"]       # (c210) aimed at the need's holder: taken up, it is told the need if still theirs
    for old in rows[:-int(P_["most"])]:
        refusals.note("ruling_failed", old["text"], "let go: newer acts were waiting", old["place"], ws.store.meta.turn)
    data[actor_id] = rows[-int(P_["most"]):]
    ws.store.save_act_pending(data)
    if not road:
        ws.advance(int(P_["minutes"]))
    ws.narrate(f"THE GAME HAS NOT DECIDED YET: the player begins what they attempt ({world_improv.what_of(words or text)}). Show only the "
               "attempt beginning, as it would be seen: never how it turns out, and nothing it would change.", text)


def waiting(ws, actor_id: str) -> list[dict]:
    return ws.store.load_act_pending().get(actor_id) or []


def take_up(ws, actor_id: str, text: str) -> None:
    """(f596) At the next input, before its line is read: the oldest act this character left waiting is ruled on, or lapses (they have
    left the place, or it has waited past lapse_hours), or after its tries is told as come to nothing and counted as a ruling that
    failed. One a line. `text` is the new line, never handed the narrator for the waiting act: the act's own words are."""
    from engine import targets, world_improv
    P_ = A["pending"]
    data = ws.store.load_act_pending()
    rows = data.get(actor_id) or []
    if not rows:
        return
    row = rows[0]
    what = world_improv.what_of(row["words"] or row["text"])
    since = int(ws.minutes) - int(row.get("minute", ws.minutes))
    if row["place"] != ws.player_of(actor_id).location or since > int(P_["lapse_hours"]) * 60:
        _end(ws, actor_id, data, row, "lapsed: " + ("the character left the place" if row["place"] != ws.player_of(actor_id).location else "it waited too long"),
             f"THE GAME HAS DECIDED: what the player began earlier ({what}) was left unfinished; it came to nothing. Tell how it was left.")
        return
    road = row.get("road")
    if road:
        from engine import road_aid_writes, road_rescue
        road_aid_writes.authorize_attempt(ws, actor_id)
        if road_rescue.option(ws, actor_id) != road:
            _end(ws, actor_id, data, row, "need no longer available", "The earlier attempt has lapsed. It changed nothing.")
            return
    # (c210) Aimed at the holder when it began, and the need here still theirs: re-asked with it told, never from the new line's step.
    offered = present_need(ws, actor_id, row["holder"]) if not road and row.get("holder") else None
    shown = road or offered
    if shown and shown["condition"]:
        from engine import road_relief
        verdict = road_relief.allowed(ws, actor_id, shown, row["text"])   # (c210) on the stored words, never the new line's
        if verdict is None:
            missed(ws, actor_id)
            return
        if verdict is not True:
            shown = {**shown, "condition": ""}
    road_shown, offered_shown = (shown, None) if road else (None, shown)
    T = targets.targets_for(ws, actor_id)
    if three := protocol() >= 3 and not shown:
        T = scene(ws, actor_id, T)
        r = ask3(ws, actor_id, T, row["words"], row["text"])
    else:
        r = ask(ws, actor_id, T, row["words"], row["text"], road=road_shown, offered=offered_shown)
    if r is None:
        missed(ws, actor_id)
        return
    data[actor_id] = rows[1:]
    ws.store.save_act_pending(data)
    when = "the attempt they began a moment ago," if since <= int(P_["moment_minutes"]) else "the attempt they began earlier,"
    if three:
        decide3(ws, actor_id, T, r, True, row["words"], row["text"], continuing=when, nth=int(row.get("nth", 0)))
        return
    decide(ws, actor_id, T, r, True, row["words"], row["text"], continuing=when, road=road_shown, offered=offered_shown,
           nth=int(row.get("nth", 0)))


def missed(ws, actor_id: str) -> None:
    """(f596) A try at the oldest waiting act did not stand (no ruling, or its operation failed for any reason): one of its tries spent,
    in an operation of its own; past them it is told as come to nothing and counted as a ruling that failed."""
    from engine import world_improv
    data = ws.store.load_act_pending()
    rows = data.get(actor_id) or []
    if not rows:
        return
    row = rows[0]
    row["tries"] = int(row.get("tries", 0)) + 1
    if row["tries"] >= int(A["pending"]["tries"]):
        what = world_improv.what_of(row["words"] or row["text"])
        _end(ws, actor_id, data, row, f"no ruling after {row['tries']} tries",
             f"THE GAME HAS DECIDED: what the player began ({what}) comes to nothing in the end: it peters out, unfinished, and nothing is "
             "changed by it. Tell how it ends.")
        return
    ws.store.save_act_pending(data)


def _end(ws, actor_id: str, data: dict, row: dict, why: str, telling: str) -> None:
    """A waiting act ended without a ruling: let go, counted as a ruling that failed, and told ending in its own words."""
    from engine import refusals
    data[actor_id] = [x for x in data.get(actor_id) or [] if x is not row]
    ws.store.save_act_pending(data)
    refusals.note("ruling_failed", row["text"], why, row["place"], ws.store.meta.turn)
    ws.narrate(telling, row["text"])


def _to_make(ws, actor_id: str, r) -> list:
    """Skip goods the validated ruling can use from the ground or the character's pack."""
    from engine import objects
    fresh = []
    carried = kit_held(ws, actor_id)
    for n in r.needs:
        if n.kind == "thing" and objects.find(objects.here(ws.store, ws.player_of(actor_id).location, ws.minutes), n.name) is not None:
            continue
        if n.kind == "thing" and _good_of(n.name) in carried:      # (f706) the good they carry is the one it uses: none is made
            continue
        fresh.append(n)
    return fresh


def denied(ws, actor_id: str, n) -> bool:
    """(f839) Whether a need (a thing or a person) is what a step of this line was refused or failed to get, by the game's own test
    that two names are one thing (engine/objects.py same_thing): a person's own name by its words alone, a look or a trade and a
    thing by their head word too."""
    if n.kind not in ("thing", "person"):
        return False
    from engine import objects
    for x in earlier(ws, actor_id):
        if n.kind == "thing" and any(objects.needs_failed_item(w, n.name) for w in x["things"]):
            return True
        if n.kind == "person" and (any(objects.same_thing(w, n.name, head=False) for w in x["names"])
                                   or any(objects.same_thing(w, n.name) for w in x["looks"])):
            return True
    return False


def not_got(ws, actor_id: str, r):
    """(f839) A need the act would make that this line already tried for and did not get; None when none."""
    return next((n for n in _to_make(ws, actor_id, r) if denied(ws, actor_id, n)), None)


def make_needs(ws, actor_id: str, r, *, bare=False) -> list[str]:
    """What the world must hold for the act and does not yet (engine/ruling.py make_room), never made twice (_to_make), and never what a
    step of this line was refused or failed to get (f839)."""
    from engine import ruling
    fresh = [n for n in _to_make(ws, actor_id, r) if not denied(ws, actor_id, n)]
    return ruling.make_room(ws, actor_id, r.model_copy(update={"needs": fresh}), bare=bare) if fresh else []


def _said(T, ch) -> str:
    t = T.get(ch.target)
    name = (t.line.split(":")[0].split(" (")[0] if t else ch.target)
    return f"{name}: {ch.becomes.replace('_', ' ')}" + (f" {ch.state}" if ch.state else "")


def resolve(ws, actor_id: str, T, v: Checked, words: str, text: str, made: list[str], *, placement=None, opening=None,
            projection="", continuing="", road=None) -> str:
    """The roll and what came of it. A plain yes needs no roll; a cost is rolled on the ruling's check and how hard it is. A strong
    success counts as such only when a real thing enables it (the owner, 2026-11-11); a partial success makes only what can be half
    made (a part's state, for less time). The narrator is told what changed and what the engine refused, never to show the latter.
    The act is a deed when anything was at stake, made or changed. Returns the degree."""
    from engine import act_outcome, checks, ruling, world_improv
    from engine.domain_events import Acted
    from ui import console
    r = v.ruling
    if road:
        from engine import road_relief, road_rescue
        if road["helped"] or road_rescue.option(ws, actor_id) != road:
            return act_outcome.unsupported(ws, actor_id, T, [])
        if not road_relief.granted(actor_id, road["condition"], text):   # (c210) refused before the die, as remove would refuse after it
            return act_outcome.unsupported(ws, actor_id, T, [])
    c = ws.player_of(actor_id).character
    what = world_improv.what_of(words or text)
    if opening is not None:
        from engine import registered_opening
        _, reason, eyes = registered_opening.check(ws, actor_id, opening)
        if reason:
            ws.refuse_for(actor_id, reason, eyes=eyes)
            return ""
    moment = projection or act_outcome.private_action(text, T, A["private_actions"])
    if not moment:
        moment = act_outcome.addressed_step(ws, actor_id, T, text)
    if not moment and ws.step and ws.step.kind == "talk" and getattr(ws.step, "force", False):
        spoken = getattr(ws.step, "speech", "")
        if spoken and re.fullmatch(r'[^"“”]+[.!?]\s+["“]' + re.escape(spoken.rstrip(".!?")) + r'[.!?]?["”]', text):
            moment = "speak"
    if not moment and v.body and v.body.kind:
        from engine import body
        moment = f"{v.body.kind.replace('_', ' ')} ({v.body.size:g} {body.K[v.body.kind]['unit']})"
    if not (road or placement or opening or r.place_effect or moment or v.without or made or r.changes):
        return act_outcome.unsupported(ws, actor_id, T, v.dropped)
    rolled = not (r.sense == "yes" and not r.stakes.check)
    if not rolled:
        degree = "success"
    else:
        odds = ruling.odds(ws, actor_id, "attempt", {"check": r.stakes.check, "hard": r.stakes.hard})
        degree, _ = checks.roll(odds, ws.rng, c=c)
    if degree == "strong success" and not v.enabled:
        degree = "success"
    if road:
        success = degree in ("success", "strong success")
        cost = ""
        if success:
            if not road_rescue.remove(ws, actor_id, road["condition"], text):
                return act_outcome.unsupported(ws, actor_id, T, [])
            ws.advance(int(A["success_minutes"]))
        elif degree == "partial":
            ws.advance(int(A["partial"]["minutes"]))
        else:
            failure = A["fails"][r.fail]
            cost = " " + failure["text"] + fail(ws, actor_id, T, r, failure)
        road_rescue.show_status(road["need"], success)
        ws.notice(Acted(minute=ws.minutes, place=road["stop"], what=road_rescue.attempt_status(degree), degree=degree, by=actor_id,
                        changes=("overcome",) if success else (),
                        heat=0.0 if success or degree == "partial" else float(A["fails"][r.fail].get("heat", 0))))
        road_rescue.tell_attempt(ws, text, degree, cost)
        return degree
    if opening is not None:
        minutes = A["success_minutes"]
        if degree not in {"success", "strong success"}:
            missed = A["partial"] if degree == "partial" else A["fails"].get(r.fail, A["fails"]["time_lost"])
            minutes = missed.get("minutes", 0)
        return registered_opening.finish(ws, actor_id, opening, degree, int(minutes))
    falls = v.body is not None and v.body.how == "fall"
    drop = fell(ws, actor_id, v.body, degree) if falls else ""      # (f623) made however it goes, and paid for
    worked = degree in ("success", "strong success", "partial")
    if placement:
        from engine import markers
        if degree in ("success", "strong success"):
            fact = markers.place_marker(ws, actor_id, *placement)
        else:
            cost = fail(ws, actor_id, T, r, A["fails"][r.fail], health=not falls) if not worked else ""
            fact = markers.words("failed") + cost
        ws.notice(Acted(minute=ws.minutes, place=ws.player_of(actor_id).location, what=what, degree=degree, by=actor_id))
        console.narrate(fact)
        ws.remember_narration(fact)
        return degree
    changes = list(r.changes) if worked else []
    refused = [(ch, why) for ch, why in v.dropped]
    if degree == "partial":
        changes, half_done = _halved(changes)
        refused += half_done
    F = A["fails"].get(r.fail) or A["fails"][next(iter(A["fails"]))]
    no = {ch.becomes for ch, _ in refused} | {ch.state for ch, _ in refused if ch.state}
    if config.LODGING_AGREEMENTS and any(ch.becomes == "mended" for ch in r.changes):
        # (c155) Force used for a repair cannot publish a second, contradictory break or rumor.
        no.update(("broken", "destroyed"))
    proposed = bool(getattr(r, "place_effect", None))
    # (c201) Record only changes the writer made; situation rulings retain their deed's sequence number.
    local = [ch for ch in changes if "." not in ch.target]
    situations = [ch for ch in changes if "." in ch.target]
    effects = []
    applied = []
    told = apply(ws, actor_id, T, local, degree, check=r.stakes.check, effects=effects, applied=applied) if local else []
    method = moment or (ruling.C[v.without]["without"]["told"] if v.without else "")
    if worked and not (method or proposed or told or situations or made or drop):
        return act_outcome.unsupported(ws, actor_id, T, refused)
    if (rolled and (method or not worked)) or proposed:
        console.ledger(f"Attempt: {degree.replace('_', ' ')}")
    if (rolled or applied or situations or made or drop) and not (proposed and worked and not (applied or situations or made or drop)):
        details = told + [_said(T, ch) for ch in situations] + made
        deed = " ".join(details) or method or "an attempt"
        if not worked:
            deed = world_improv.what_of(text)
        ws.notice(Acted(minute=ws.minutes, place=ws.player_of(actor_id).location, what=deed, degree=degree, by=actor_id,
                        changes=tuple(ch.becomes for ch in applied + situations), heat=0.0 if worked else float(F.get("heat", 0) or 0),
                        considered=tuple(t.ref for t in T.rows if t.kind == "situation")))
    if situations:
        seq = int((ws.store.load_world_state() or {}).get("seq") or 0)
        told += apply(ws, actor_id, T, situations, degree, seq, r.stakes.check)
    room = (" THE WORLD NOW HOLDS (made for this, and real from now on; show it): " + "; ".join(made) + ".") if made else ""
    lasting = (" WHAT IS DIFFERENT NOW (real from now on; show it): " + " ".join(told)) if told else ""
    nots = (" WHAT DID NOT HAPPEN (the game refused it; never show it happening): " + "; ".join(_said(T, ch) for ch, _ in refused) + ".") \
        if refused and worked else ""
    lack = ""
    if v.without:                                    # (f618) how it is done by one who lacks the power it would take
        W = ruling.C[v.without]
        lack = f" THEY DO NOT HAVE THIS POWER: {W['about']}. They do it {W['without']['told']}. Tell it that way, never as that power."
    if degree in ("success", "strong success"):
        ws.advance(int(A["success_minutes"]))
        if effects:
            from scenes import lodging_agreement
            for evidence in effects:
                if evidence.effect == "mended":
                    lodging_agreement.settle_object(ws, evidence)
    if worked and proposed:
        # (c181) A ruling's success prose can already assert its unconfirmed consequence.
        if degree == "partial":
            ws.advance(int(A["partial"]["minutes"]))
        if room or lasting or drop:
            act_outcome.tell(ws, (room + lasting + drop).strip())
        world_improv.offer_effect(ws, actor_id, T, r, text, degree, no)
        return degree
    if worked:
        if ws.step is not None and moment and not (told or made or falls or v.without):
            ws.step._improv_personal = True  # (c201) A private action supplies no change to a road stop.
        if degree == "partial":
            ws.advance(int(A["partial"]["minutes"]))
        if not rolled:
            if told or made:
                console.note(" ".join(told + made))
            elif moment:
                from engine import told as wording
                console.note(wording.say("act_done", ws.store.meta.turn, what="you " + moment))
        outcome = "half works" if degree == "partial" else "WORKS" if method else "was resolved"
        subject = f"the attempt to {method}" if method else "the attempt"
        if v.without:
            subject = "the stand-in"
        event = f"THE GAME HAS DECIDED: {continuing + ' ' if continuing else ''}{subject} {outcome}. Show only what is established and nothing beyond it."
        if not (told or made or drop):
            event += " Nothing lasting is different. Nothing is gained that was not there."
        act_outcome.tell(ws, event + lack + room + lasting + nots + drop)
        return degree
    _tell_failure(ws, actor_id, T, r, F, text, room, drop, falls)
    return degree


def _halved(changes) -> tuple[list, list]:
    """What stands of these changes on a partial success, and what does not, each with why."""
    half, not_so, gone = [], [], set()
    for ch in changes:                               # (f823) in order: a state kept only while what it needs stood
        why = "it only half worked" if ch.becomes != "state" else "it needs a change that did not hold" if set(ch.needs) & gone else ""
        if why:
            not_so.append((ch, why))
            gone.add(ch.n)
        else:
            half.append(ch)
    return half, not_so


def _tell_failure(ws, actor_id: str, T, r, F: dict, text: str, room: str, drop: str, falls: bool) -> None:
    from engine import world_improv
    cost = fail(ws, actor_id, T, r, F, health=not falls)
    ws.narrate(f"THE GAME HAS DECIDED: what the player attempts ({world_improv.what_of(text)}) FAILS: {F['text']}. Show the failure as it happens and what it "
               "costs them, and stop there; nothing it was meant to change has changed, no one gives them anything, and nobody speaks "
               "beyond a look or a word." + room + cost + drop, text)


def fail(ws, actor_id: str, T, r, F: dict, health: bool = True) -> str:
    """What a failure costs (act.yaml fails): time, health, the thing relied on broken. Returns what the narrator is told of it.
    (f623) `health` False: a fall has already taken what the landing cost."""
    from engine import objects, pools
    c = ws.player_of(actor_id).character
    ws.advance(int(F.get("minutes", 0) or 0))
    out = ""
    if health and F.get("health_pct"):
        top = pools.maximum(c, "health")
        c.health = max(1.0, pools.current(c, "health") - top * float(F["health_pct"]) / 100)
        ws.store.save_player(ws.player_of(actor_id))
    if F.get("breaks"):
        for u in r.uses:
            t = T.get(u)
            e = ws.store.load_entity(t.ref) if t is not None and t.kind == "object" else None
            if e is not None and e.state == "here":
                objects.change(ws.store, e, "broken", ws.minutes, "gave way")
                out = f" {e.name} breaks."
                break
    return out


def feature_state(change):
    return change.state if change.becomes == "state" else {"open": "opened", "closed": "barred"}.get(change.state, "")


def apply(ws, actor_id: str, T, changes, degree: str, seq: int = 0, check: str = "", *, effects=None, applied=None) -> list[str]:
    """Each checked change written through the game's own writers; returns what the narrator is told is different now."""
    from engine import entities, features, objects
    store = ws.store
    told: list[str] = []
    sits: dict[str, list] = {}
    for ch in changes:
        t = T.get(ch.target)
        if t is None:
            continue
        if t.code.startswith("s") and "." in t.code:
            sits.setdefault(t.code.split(".")[0], []).append(ch)
            continue
        before = len(told)
        if t.kind == "part":
            e = store.load_entity(t.ref)
            word = feature_state(ch)
            said = features.change(ws, e, word, degree) if e is not None and word else ""
            if said:
                told.append(said)
        elif t.kind == "object":
            e = store.load_entity(t.ref)
            if e is None:
                continue
            if ch.becomes == "moved":
                to = T.get(ch.to)
                objects.displace(store, e)
                e.data["part"], e.data["touched"] = to.ref, int(ws.minutes)
                store.save_entity(e)
                told.append(f"{e.name} is at {to.line.split(':')[0]} now.")
            else:
                to = {"broken": "broken", "mended": "here", "found": "here", "hidden_here": "hidden", "destroyed": "destroyed"}[ch.becomes]
                if to != e.state and to in (entities.L["object"].get("moves") or {}).get(e.state, []):
                    proof = objects.change(store, e, to, ws.minutes, "an act", actor_id=actor_id, effect=ch.becomes)
                    if proof and effects is not None:
                        effects.append(proof)
                    told.append(f"{e.name} is {'hidden away' if ch.becomes == 'hidden_here' else ch.becomes} now.")
        elif t.kind == "person":
            told += _person(ws, actor_id, t, ch)
        if applied is not None and len(told) > before:
            applied.append(ch)
    for scode, chs in sits.items():
        told += _situation(ws, actor_id, T, scode, chs, degree, seq, check)
    return [x for x in told if x]


def _person(ws, actor_id: str, t, ch) -> list[str]:
    """One outside a situation moved in what they believe, feel or will do toward the one who acted (as a situation's person is)."""
    from engine import circumstance, regard, situation_parts
    RU = situation_parts.S["rulings"]
    n = ws.npc_by_id(t.ref)                          # the scene's own copy, which it saves: never one it would save over
    if n is None:
        return []
    w, now, key = ch.becomes, int(ws.minutes), f"act:{t.ref}:{ws.minutes}:{ch.n}"
    if w in ("believes", "doubts"):
        situation_parts.keep_belief(n, actor_id, w, key, f"act:{t.ref}", now)
    elif w in ("afraid", "angry", "grateful"):
        circumstance.set_mood(n, situation_parts._pick(RU["moods"][w], key), now, f"act:{actor_id}")
    else:
        regard.step(n, actor_id, int(RU["trust"]) * (1 if w == "warmer" else -1), "an act", about=f"act:{w}", minute=now)
    ws.store.save_npc(n)
    from engine import operation
    operation.touched(n.id, w)                       # (f824) the step's record of who its ruling changed, for the law
    return [f"{n.label(actor_id)} is {w} now."]


def _situation(ws, actor_id: str, T, scode: str, chs, degree: str = "success", seq: int = 0, check: str = "") -> list[str]:
    """A situation's parts changed through its own writer (engine/situation_parts.py keep_changes)."""
    from engine import situation_parts
    state = ws.store.load_world_state() or {}
    th = next((x for x in state.get("threads", []) if x["id"] == T.get(scode).ref), None)
    if th is None:
        return []
    rows, act_ = part_rows(scode, chs, check), acted(ws, actor_id, degree, seq)
    situation_parts.keep_changes(ws, state, th, act_, rows)
    after = situation_parts.follow(ws.store, state, th, ws.minutes)   # (f619) what follows from it, the narrator told with the rest
    from engine import events
    events.read_end(ws, state, th, "by what was done")      # (f598) whether it is over is the world's to say
    ws.store.save_world_state(state)
    out = []
    for part, word in [(r_["part"], r_["becomes"]) for r_ in rows] + [(i + 1, w) for i, w in after if w]:
        t = T.get(f"{scode}.{part}")
        if t is not None:
            out.append(f"{t.line.split(' (p')[0]} ({word})")
    return out


def part_rows(scode: str, chs, check: str = "") -> list[dict]:
    """An act's changes to one situation as its own writer takes them (situation_parts.keep_changes), each part by its number."""
    idx = lambda code: int(code.split(".")[1]) if code.startswith(scode + ".") else 0
    return [{"n": ch.n, "part": idx(ch.target), "who": idx(ch.who), "becomes": ch.becomes,
             "because": _because(ch, check), "hand": check in A["hand_checks"], "about": idx(ch.about),
             "needs": list(ch.needs)} for ch in chs]          # (f823) every need, outside the situation too: its rule is told which held


def acted(ws, actor_id: str, degree: str = "success", seq: int = 0) -> dict:
    """The act an attempt was, to a situation's rules."""
    return {"kind": "acted", "by": actor_id, "npc": "", "witnesses": sorted(n.id for n in ws.present), "place": ws.player_of(actor_id).location,
            "coin": 0, "item": "", "count": 1, "degree": degree, "words_only": False, "seq": seq or None, "force_by_change": True}


# ---------- (f1002) protocol 3: the act, what it leaves standing and what it ends

def act3(ws, actor_id: str, S: Scene, words: str, text: str, nth: int) -> str:
    """act() where standing facts are in play: the kept ruling or the model's, then decide3."""
    key, step = _key3(ws, actor_id, text, nth), step_of(words, nth)
    r = kept(ws, actor_id, S, text, key=key, step=step)
    fresh = r is None
    if fresh:
        r = ask3(ws, actor_id, S, words, text)
    if r is None:
        wait(ws, actor_id, words, text, nth=nth)
        return ""
    return decide3(ws, actor_id, S, r, fresh, words, text, nth=nth)


def only_asked(r) -> bool:
    """(f1002) The line only asks, so nothing is done. Never so for a no: that is a refusal whatever the ruling called the line (f1008),
    unless the engine's own reading of a power overturns it (f618)."""
    return r.doing == ASKS and r.sense != "no"


def _key3(ws, actor_id: str, text: str, nth: int) -> str:
    # Never handed a ruling made in another protocol's form, or under another name of theirs (f1008): the ruling may have written it.
    return f"{ruled_key(ws, actor_id, text, nth=nth)}|as {_goes_by(ws, actor_id)}|p3.2"      # (f1018) nor one in an older shape or words


def decide3(ws, actor_id: str, S: Scene, r, fresh: bool, words: str, text: str, continuing: str = "", *, nth=0) -> str:
    """A ruling in hand: a line that only asks is answered and nothing else; else it is checked, kept, and refused or made real. No word
    of the player's is judged here. Returns the roll's degree, "" when nothing was made."""
    from engine import act_outcome, body, lasting, ruling
    v = validate(ws, actor_id, S, r, body.reading(ws, actor_id, text or words))
    if only_asked(r):
        if ws.step is not None:
            ws.step._improv_unsettled = True               # no time, no mark and nothing after it: nothing was done
        act_outcome.tell(ws, "THE PLAYER ONLY ASKS OR CONSIDERS: nothing is done and nothing changes. Let them see what bears on it: "
                         + (r.works or r.answer))
        return ""
    key, step = _key3(ws, actor_id, text, nth), step_of(words, nth)
    if fresh:
        keep(ws, actor_id, S, text, r, key=key, step=step)
    else:
        use(ws, actor_id, text, key=key, step=step)
    asked = r.doing == ASKS and not v.ok                       # (f1008) told as the refusal it is, and free as a question is
    if asked and ws.step is not None:
        ws.step._improv_unsettled = True
    if stopped(ws, actor_id, v, f"{continuing} {words or text}" if continuing else words, text, minutes=0 if asked else 1):
        return ""
    if v.ok and (lost := _not_to_hand(ws, actor_id, S, v.ruling)):
        ruling.refuse(ws, actor_id, {"answer": A["leaves"]["not_to_hand"].format(thing=lost.name), "instead": [], "why": lasting.REASONS["not_held"]},
                      words, text)
        return ""
    made = make_needs(ws, actor_id, v.ruling, bare=True)
    return resolve3(ws, actor_id, S, v, text, made, continuing)


def _needed(ws, S: Scene, needs) -> list:
    """The needs that name something the world does not hold yet: never a code, a word for nothing, a thing already listed, in the
    character's own keeping or in a standing fact's (a second purse beside the one on the belt), or one the game counts (it
    comes from the game's own sources; a kit good not carried refuses the act: good_lacking)."""
    from engine import holding, lasting, objects
    own = [x.name for x in S.things] + [x.name for _, f, _ in S.facts for x in lasting.refs(ws.store, f)]
    own += [PURSE for _, f, _ in S.facts if f.data["coin"]]
    there = [_bare_name(t.line) for t in S.rows] + own + [objects._head(name) for name in own]

    def new(n) -> bool:
        name = " ".join(re.sub(r"\(.*?\)", " ", n.name).split()).strip(" .").lower()
        return not (name in A["leaves"]["nothing"] or _CODE.fullmatch(name) or any(objects.same_thing(name, x) for x in there)
                    or (n.kind == "thing" and holding.counted(name) and not _good_of(name)))
    return [n for n in needs if new(n)]


def _not_to_hand(ws, actor_id: str, S: Scene, r):
    """The first thing the ruling leaves somewhere that the character has no longer, or None: read before the die, so nothing is written."""
    from engine import holding
    for own in (S.thing(c) for x in r.leaves for c in x.which):
        if ws.player_of(actor_id).character.coins < own.coin if own.ref is None else holding.holds(ws, actor_id, own.ref) is None:
            return own
    return None


def resolve3(ws, actor_id: str, S: Scene, v: Checked, text: str, made: list[str], continuing: str = "") -> str:
    """The die where there is a risk, what the act ends and leaves, and the telling: what was done, what is true from now on and what
    the game moved, and nothing else. Returns the degree."""
    from engine import act_outcome, checks, lasting, operation, presence, ruling, world_improv
    from engine.domain_events import Acted
    from ui import console
    r, degree, rolled = v.ruling, "success", v.ruling.sense == "cost"
    if rolled:
        odds = ruling.odds(ws, actor_id, "attempt", {"check": r.stakes.check, "hard": r.stakes.hard})
        degree, _ = checks.roll(odds, ws.rng, c=ws.player_of(actor_id).character)
        degree = "success" if degree == "strong success" and not v.enabled else degree
        console.ledger(f"Attempt: {degree}")
    worked, falls = degree in ("success", "strong success", "partial"), v.body is not None and v.body.how == "fall"
    drop = fell(ws, actor_id, v.body, degree) if falls else ""
    F = _failure(ws, S, r)
    changes, refused = (list(r.changes), list(v.dropped)) if worked else ([], [])
    if degree == "partial":
        changes, half_done = _halved(changes)
        refused += half_done
    first = len(operation.current().rows)
    came = _come_to(ws, actor_id, S, r, degree, text) if worked else Came()
    left, ended = came.left, came.ended
    receipts = _receipts(operation.current().rows[first:], left + came.lapsed)
    if rolled or left or ended or changes or made or drop:
        public = [f.data["what"] for f in left if not f.data["secret"]] + [_said(S, ch) for ch in changes] + made
        what = " ".join(public) or ("an attempt" if worked else world_improv.what_of(text))
        ws.notice(Acted(minute=ws.minutes, place=ws.player_of(actor_id).location, what=what, degree=degree, by=actor_id,
                        witnesses=tuple(sorted(n.id for n in presence.people_for(ws, actor_id))), changes=tuple(ch.becomes for ch in changes),
                        heat=0.0 if worked else float(F.get("heat", 0) or 0), considered=tuple(t.ref for t in S.rows if t.kind == "situation"),
                        left=tuple(f.ref for f in left), ended=tuple(ended)))
    seq = int((ws.store.load_world_state() or {}).get("seq") or 0) if changes else 0
    told = apply(ws, actor_id, S, changes, degree, seq, r.stakes.check) if changes else []
    room = (" THE WORLD NOW HOLDS (made for this, and real from now on; show it): " + "; ".join(made) + ".") if made else ""
    if not worked:
        passed = _time(ws, r, int(F.get("minutes", 0) or 0))               # (f1016) spent in the trying
        _tell_failure(ws, actor_id, S, r, {**F, "minutes": 0}, text, room + passed + _still_here(ws, actor_id), drop, falls)
        return degree
    passed = _time(ws, r, int(A["partial"]["minutes"] if degree == "partial" else A["success_minutes"]))
    if told or made:
        if not rolled:
            console.note(" ".join(told + made))
    elif ws.step is not None and not (left or ended or falls or v.without):
        ws.step._improv_personal = True                    # (c201) nothing was changed on a road stop either
    so = [f.data["what"] for f in left] + told
    W3 = A["leaves"]["telling"]
    event = f"THE GAME HAS DECIDED: {continuing + ' ' if continuing else ''}{W3['partial'] if degree == 'partial' else 'it works'}."
    if r.works:
        event += " " + W3["how_it_went"].format(works=r.works)
    if v.without:                                          # (f618) how it is done by one who lacks the power it would take
        W = ruling.C[v.without]
        event += f" THEY DO NOT HAVE THIS POWER: {W['about']}. They do it {W['without']['told']}. Tell it that way, never as that power."
    event += room + (" WHAT IS TRUE FROM NOW ON (real; show it): " + " ".join(so) if so else "") + (" " + " ".join(receipts) if receipts else "") + drop
    event += came.told() + passed + ("" if came.walked else _still_here(ws, actor_id))
    if refused:
        event += " WHAT DID NOT HAPPEN (the game refused it; never show it happening): " + "; ".join(_said(S, ch) for ch, _ in refused) + "."
    event += "" if so or receipts or made or drop else " Nothing lasting is different."
    act_outcome.tell(ws, event + " Nothing else is gained, opened, moved or learned.")
    return degree


def _receipts(rows, left) -> list[str]:
    """What the game moved and ended, as its own rows say it; a fact just left is told by its sentence, so its row is not said twice."""
    just_left = {f.ref for f in left}
    return [row["say"] for row in rows if row.get("say") and not (row["kind"] == "changed" and row.get("ref") in just_left)]


def _still_here(ws, actor_id: str) -> str:
    """(f1010) A ruled walk moved no one, and its telling says so; "" for any other step."""
    if getattr(ws.step, "kind", "") != "move":
        return ""
    return " " + A["leaves"]["telling"]["still_here"].format(place=ws.world.places[ws.player_of(actor_id).location].name)


@dataclass
class Came:
    """(f1016) What an act came to by the game's own hand: the facts it left, the refs of those it ended, the codes of the character's
    things that went, and what the ruling said that the game did not do, by the line of act.yaml that tells the narrator so."""
    left: list = field(default_factory=list)
    ended: list = field(default_factory=list)
    went: set = field(default_factory=set)
    undone: dict = field(default_factory=dict)
    lapsed: list = field(default_factory=list)     # (f1017) facts it left on a thing it then took along
    walked: bool = False

    def did_not(self, line: str, *names) -> None:
        self.undone.setdefault(line, []).extend(n for n in names if n not in self.undone.get(line, ()))

    def told(self) -> str:
        return "".join(" " + A["leaves"]["telling"][line].format(names=", ".join(names)) for line, names in self.undone.items() if names)


def _come_to(ws, actor_id: str, S: Scene, r, degree: str, text: str) -> Came:
    """The act done: what it ends and leaves, then each field of BESIDE, then which of their things the ruling names and still are theirs."""
    from engine import lasting
    came = Came()
    _stand(ws, actor_id, S, r, degree, text, came)
    for name, do in BESIDE.items():
        if getattr(r, name):
            do(ws, actor_id, S, r, came)
    came.lapsed = [f for f in came.left if lasting.standing(ws.store, f) is None]
    came.left = [f for f in came.left if f not in came.lapsed]
    came.did_not("still_with_them", *(x.name for x in _still_theirs(ws, actor_id, S, r, came)))
    return came


def _use_up(ws, actor_id: str, S: Scene, r, came: Came) -> None:
    """(f1016) Each thing the ruling says is used up and names in its words, as many as they count: gone by the mover."""
    from engine import holding
    for own in (S.thing(c) for c in r.spends):
        if own.named_in(r.works) and holding.move(ws, actor_id, lot := own.lot(r.works), "spent", lot.n, reach_to="none").delivered:
            came.went.add(own.code)


def _take_up(ws, actor_id: str, S: Scene, r, came: Came) -> None:
    """(f1017) Each loose thing the ruling says they carry off comes to them by the mover, as a pick-up would bring it: one of the game's
    goods to the pack, any other to the hand. A name (f1019) means what came to them in this act already, else _by_name's thing. What a
    pick-up would not give and what is someone's stays where it is, and the narrator is told so."""
    from engine import holding, inventory, objects, operation

    def arrived(name: str) -> bool:
        return any(objects.same_thing(name, x.name) for t in operation.current().moved if any(c.owner == actor_id for c in t.credits) for x in t.things)
    for x in sorted(r.takes, key=lambda x: x not in S.of("object")):               # by code first: a name may mean one of those
        code = x in S.of("object")
        if not code and arrived(x):
            continue
        lot = holding.unowned(ws, actor_id, S.anchors()[x]) if code else _by_name(ws, actor_id, S, x)
        pack = lot is not None and (not holding.is_loose(lot) or inventory.is_good(lot.name) in inventory.GOODS)
        if lot is None or not holding.move(ws, actor_id, lot, "pack" if pack else "hand", lot.n, room=ws.pack_slots() if pack else None).delivered:
            came.did_not("not_taken", _bare_name(S.get(x).line) if code else x)


def _by_name(ws, actor_id: str, S: Scene, name: str):
    """(f1019) What a name means, as a lot to be moved: the thing or the item lying here, else a small thing the place supplies, made here. None
    for someone's own, what no hand could lift, a person or theirs, a name of nothing, what the game counts (coin, a good, gear), what it
    knows already (a second one is never made) and what this line was refused."""
    from engine import holding, ledger, objects, presence, ruling
    from llm.contracts import Need
    if there := next((e for e in objects.within_reach(ws, actor_id) if objects.same_thing(e.name, name)), None):
        return holding.unowned(ws, actor_id, there.ref)
    if lot := holding.on_ground(ws, actor_id, name):
        return lot
    need = Need(kind="thing", name=name)
    if (objects.nothing_named(name) or "heavy" in objects.tags_for(name) or presence.names_someone(ws, actor_id, name) or _names_coin(name)
            or holding.counted(name) or denied(ws, actor_id, need) or not _needed(ws, S, [need])):
        return None
    thing = ruling.make_thing(ws, actor_id, name, marked=False)
    ledger.add("made", ref=thing.ref, name=thing.name, how="ruled", say=f"{thing.name} is here.")
    return holding.unowned(ws, actor_id, thing.ref)


def _end_at(ws, actor_id: str, S: Scene, r, came: Came) -> None:
    """(f1017) They now stand at the part the ruling says the act ends at, never past it: unless its way is shut, by this act too, or the
    place's walks have rules of their own (features.walked_to)."""
    from engine import features, ledger
    mine = ws.player_of(actor_id)
    if r.ends_at == STAYS or S.anchors()[r.ends_at] == mine.spot:
        return
    part, why, eyes = ws.store.load_entity(S.anchors()[r.ends_at]), "", {}
    clear = part.state != "gone" and features.walked_to(ws.world.places.get(mine.location))
    if clear:
        clear, why, eyes = features.try_way(ws, actor_id, part)
    if clear:
        ws.end_conversation()
        features.stand_at(ws, actor_id, part)
        came.walked = True
        return
    if why:
        ledger.add("closed", of=actor_id, ref=part.ref, say=why, **eyes)
    came.did_not("not_reached", part.name)


# (f1016) A done act's fields beside its leaves, and the game's doing of each; `took` is spent even on a failure (_time).
BESIDE = {"spends": _use_up, "takes": _take_up, "ends_at": _end_at}


def _time(ws, r, minutes: int) -> str:
    """(f1016) An act's time passes, hour by hour as a wait's does: `minutes`, or what the ruling's word for it says instead. Returns
    what the narrator is told of a long one."""
    from engine import clock
    long = A["leaves"]["took"].get(r.took)
    for spent in range(0, long or minutes, 60):
        ws.advance(min(60, (long or minutes) - spent))
    return " " + A["leaves"]["telling"]["time_passed"].format(time=clock.describe_duration(long)) if long else ""


def _still_theirs(ws, actor_id: str, S: Scene, r, came: Came) -> list:
    """Their things that the game did not move and the ruling's fields say went, always; and those its own sentences name: a tool kept, or
    one the model only said was left. Of the latter, one of the same name as a thing that went is not said, since the sentence means that."""
    from engine import holding
    words = lambda own: holding.words(own.ref.name if own.ref else own.name)
    went = [words(S.thing(c)) for c in came.went]
    unpaid = any(x.coin.count and not S.counted(x) for x in r.leaves)
    listed = {*r.spends, *r.unmoved, *(c for x in r.leaves for c in x.which), *(x.code for x in S.things if x.ref is None and unpaid)} - came.went
    named = lambda own: any(own.named_in(said) for said in [r.works, *(x.what for x in r.leaves)]) and not any(words(own) <= w for w in went)
    here = lambda own: holding.holds(ws, actor_id, own.ref) if own.ref else ws.player_of(actor_id).character.coins
    return [own for own in S.things if (own.code in listed or named(own)) and here(own)]


def _stand(ws, actor_id: str, S: Scene, r, degree: str, text: str, came: Came) -> None:
    """What the act leaves, each a standing fact with what stays there in its keeping (their things, a count of their coin, a loose thing
    of the place), and the facts it ends."""
    from engine import holding, lasting
    on, seen = S.anchors(), degree == "partial"
    for f in (S.fact(c) for c, how in r.standing.items() if how == "gone"):
        # What it held comes back to the one who left it (or takes up what is nobody's); for anyone else it lies there to be picked up.
        lasting.end(ws, actor_id, f.ref, things="taken" if f.owner in ("", actor_id) else "left", why="undone by an act")
        if lasting.standing(ws.store, f.ref) is None:          # what lies loose stands on while any of it is left lying
            came.ended.append(f.ref)
    unpaid = S.unpaid(r.leaves, ws.player_of(actor_id).character.coins)
    came.did_not("not_left", *(x.what.rstrip(". ") for x in unpaid))        # (f1016) no fact says that coin lies where none does
    leaves = [x for x in r.leaves if x not in unpaid]
    # (f1016) A loose thing goes into the keeping of the leave that puts it there; one too heavy, or someone's own, stays in sight.
    puts = {on[x.puts_there]: x for x in leaves if x.puts_there != "none"}
    lots = {ref: lot for ref in puts if (lot := holding.unowned(ws, actor_id, ref))}
    hidden, moved = {ref for ref in lots if puts[ref].secret and not seen}, set()
    for x in sorted(leaves, key=lambda x: x.puts_there != "none"):          # what else is said of such a thing first, while it lies here
        own, ref, put = [S.thing(c) for c in x.which], on[x.on], on.get(x.puts_there)
        stays = put is not None and put not in lots
        shuts = x.blocks and ref.startswith("feature:")        # (f1003) no reader of a shut way asks but of a part
        # (f1008) What shuts a way is met by whoever tries it; all that is said of a hidden thing is as hidden as it is.
        secret = ref in hidden or x.secret and not (seen or shuts or stays)
        if x.secret and (stays or put is None and not own and ref.startswith("object:") and ref not in hidden):
            came.did_not("in_plain_sight", ws.store.load_entity(put or ref).name)
        things = [o.lot(x.what) for o in own if o.ref] + ([lots[put]] if put in lots else [])
        if put in lots:
            moved.add(put)
        came.left.append(lasting.leave(ws, actor_id, on=on["here"] if ref in moved else ref, at=x.at, what=x.what, things=things,
                                       coin=sum(o.coin for o in own) or S.counted(x), shuts=shuts, secret=secret, called=x.called, rough=seen,
                                       source={"reads": r.reads, "line": text, **({"seen": []} if secret else {})}))
        came.went.update(x.which)


def _failure(ws, S: Scene, r) -> dict:
    """What a failure costs; a thing breaks only where the act rested on one that can."""
    F = A["fails"].get(r.fail) or {}
    there = [ws.store.load_entity(t.ref) for u in r.uses if (t := S.get(u)) and t.kind == "object"]
    return F if F and not (F.get("breaks") and not any(e is not None and e.state == "here" for e in there)) else A["fails"][next(iter(A["fails"]))]
