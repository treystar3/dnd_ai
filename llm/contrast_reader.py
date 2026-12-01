"""Read a player's policy before exposing which of its hypothetical branches holds (c186)."""
import json
import re
from types import SimpleNamespace
from typing import Literal

from pydantic import BaseModel, Field, PrivateAttr

from engine import typed_trade
from llm import outcome_reader, preview_reader
from llm.gateway import generate
from scenes import journey_motion, purchase_declaration, purchase_terms, trade_narration


class PolicyRow(BaseModel):
    through: int = Field(ge=1)
    test: Literal["always", "total_at_most", "total_exactly", "external"]
    when_true: str
    when_false: str
    actor: Literal["self_now", "other_now", "reported", "later", "declined", "unclear"]
    payer: Literal["self", "seller", "other", "none", "unknown"]
    guard: int = Field(ge=0)
    money: int = Field(ge=0)
    units: int = Field(ge=0)


class ContrastReading(BaseModel):
    rows: list[PolicyRow] = Field(min_length=1, max_length=12)


class CheckedPolicy(outcome_reader.OutcomeReading):
    _decision_table: list[dict] = PrivateAttr()


class ContrastUnavailable(ValueError):
    def __init__(self, message, table, reading=None):
        super().__init__(message)
        self.decision_table, self.reading = table, reading


def contract(choices, sections, money):
    class Shaped(ContrastReading):
        @classmethod
        def model_json_schema(cls, *args, **kwargs):
            schema = super().model_json_schema(*args, **kwargs)
            fields = schema["$defs"]["PolicyRow"]["properties"]
            for field in ("when_true", "when_false"):
                fields[field]["enum"] = list(choices)
            for field, maximum in (("through", sections), ("guard", sections), ("money", money)):
                fields[field]["maximum"] = maximum
            return schema

    Shaped.__name__ = Shaped.__qualname__ = "ContrastReading"
    return Shaped


SYSTEM = """Extract the PLAYER'S decision table. The merchant's real price and the state of the world are hidden.
For each independent request select a consequence in each of two hypothetical worlds: if the player's own test is
true, and if it is false. Options are possibilities and give no authority. acquire = pay this seller and receive
their lot; bid = propose a price for the seller to decide; price = ask what the lot costs; service = ask this person for
work on something. Buyer approval of a known price differs from an offer needing seller acceptance. directions = ask the
way and stay here; walk = move the player; address = talk; hold = take no action; other = no fitting option.
Cover ALL numbered sections consecutively. through is the final section of this row, including any explicit alternative.
Keep a payment, its purpose and its negative branch with the purchase they qualify. Give a separate row to an independent
question or action. Mark who acts and who pays, separately. Reports, instructions to others and wishes are not self_now buys.
For an unconditional act use always, identical choices and guard 0. For a maximum TOTAL choose total_at_most, for an
exact TOTAL choose total_exactly. Other conditions (permission, direction from an answer, another person's action)
are external. guard is the section number containing the test. money indexes quoted player money, zero if absent.
units is the expressed lot count, zero if unspecified. Never supply a market price from your own knowledge."""


def market_rows(frame, refs):
    return [typed_trade.Listing(frame.get("actor", ""), frame["place"].get("id", ""), item["seller"], item["ware_kind"],
                                item["id"], item["unit_copper"], item.get("available"),
                                typed_trade.item_names(item["id"], item["name"]))
            for item in refs.values() if item["kind"] == "goods"]


def price_relation(kind, guard, literal, copper, quote, lot):
    relation = "maximum" if kind == "total_at_most" else "exact"
    restriction = purchase_declaration.Restriction(kind=relation, source=guard, amount=literal)
    # (c186) Check meaning at the declared boundary before comparing the real total, including when it fails.
    if purchase_declaration.price_satisfied(restriction, SimpleNamespace(total=copper, count=quote.count), lot):
        return True
    target = r"(?:it|the (?:lot|order|total))"
    if quote.count == 2:
        target = r"(?:" + target + r"|both|the pair)"
    return kind == "total_at_most" and bool(re.fullmatch(
        rf"(?:if|provided that) {re.escape(literal)} (?:covers|is enough for) {target}", guard.strip(" ,.!"), re.I))


def checked_row(row, words, guard, tender, meanings, refs, rows, table):
    choices = [meanings.get(key) for key in (row.when_true, row.when_false)]
    if None in choices or row.actor != "self_now":
        raise ValueError("unknown outcome or no present choice by this character")
    cash = tender[0] if tender else ""
    goods = {ref for _, ref in choices if ref and refs[ref]["kind"] == "goods"}
    if len(goods) > 1:
        raise ValueError("the two branches refer to different merchandise")
    q, lot = None, ""
    if goods:
        item = refs[next(iter(goods))]
        q, lot = purchase_declaration.listed_lot(words, rows, item["seller"])
        if not q or q.key != item["id"] or q.kind != item["ware_kind"] or (row.units or 1) != q.count:
            raise ValueError("selected seller, lot or number differs from the source")
        table.update(lot_words=lot, units=q.count, total_copper=q.total)
    if row.test == "always":
        if row.when_false not in {row.when_true, "hold"} or guard:
            raise ValueError("an unconditional row has conflicting branches or a qualification")
        holds = True
    elif row.test == "external":
        raise ValueError("the prerequisite has no independent fact owner in this experiment")
    else:
        if q is None or not guard or not cash or cash not in guard or not price_relation(
                row.test, guard, cash, tender[1], q, lot):
            raise ValueError("the cited words do not establish this total-price comparison")
        if choices[0][0] != "acquire" or row.when_false != "hold":
            raise ValueError("no source-bound alternative to the purchase under its stated price condition")
        holds = q.total <= tender[1] if row.test == "total_at_most" else q.total == tender[1]
    chosen, inactive = (row.when_true, row.when_false) if holds else (row.when_false, row.when_true)
    table.update(holds=holds, selected=chosen, inactive=inactive if row.test != "always" else None)
    effect, ref = meanings[chosen]
    if effect in {"hold", "other"}:
        raise ValueError("no ordinary action represents the selected outcome")
    if effect in {"acquire", "bid"}:
        if row.payer != "self" or "?" in words and effect == "acquire":
            raise ValueError("the shopper's present payment is not grounded")
        order = words
        if guard:
            before, _, after = words.partition(guard)
            # (c186) Only a complete declined alternative may follow a qualified order.
            declined = re.fullmatch(r"(?:if (?:not|it doesn't|they don't)|otherwise),?\s*(?:keep|leave) (?:it|them|both)[.!]?",
                                    after.strip(), re.I)
            if after.strip() and before.strip(" ,.") and not (declined and row.when_false == "hold"):
                raise ValueError("unverified clause outside the grounded terms")
            order = (before if before.strip(" ,.") else after).strip(" ,")
        probe = typed_trade.read_trade(order, rows, speaker=q.seller)
        if effect == "acquire" and (probe.kind != "buy" or probe.quote != q):
            raise ValueError("cannot bind the complete ownership order to this shopper and lot")
        if effect == "bid" and (probe.kind != "offer" or not tender or probe.proposal.offered_total != tender[1]):
            raise ValueError("the proposed offer has no matching bid from the buyer")
    elif effect == "walk":
        places = {k: v["name"] for k,v in refs.items() if v["kind"] == "place"}
        if guard or journey_motion.chosen_destination(words, places) != ref:
            raise ValueError("the player did not choose this unqualified route")
    elif guard:
        raise ValueError("unsupported conditional speech or travel")
    listener = ref if refs[ref]["kind"] == "person" else ""
    return outcome_reader.OutcomeDeed(words=words, effect=effect, who="self", timing="conditional" if guard else "now",
        target=ref, listener=listener, amount=q.count if q else 0, condition=guard, price_words=cash)


def read(text, frame):
    view, refs = outcome_reader.menu(frame)
    _, effects = preview_reader.previews(refs, view["options"])
    meanings = {k:v for k,v in effects.items() if v[0] in {"acquire","bid","price","service","walk","directions","address"} and v[1]}
    meanings.update(hold=("hold",""), other=("other",""))
    options = {key: {"target": refs[ref]["name"], **({"seller": view["options"][ref]["seller"]} if effect in
               {"acquire","bid","price"} else {})} if ref else {} for key,(effect,ref) in meanings.items()}
    people = {k:v["name"] for k,v in refs.items() if v["kind"] == "person"}
    pieces = preview_reader.sections(text)
    cash = [(m[0], trade_narration.quoted_amount(m[0]), m.start(), m.end()) for m in purchase_terms.COSTS.finditer(text)]
    if not pieces:
        raise ContrastUnavailable("empty declaration", [])
    request = dict(player=text, sections={i:p[2] for i,p in enumerate(pieces,1)}, quoted_money={i:m[0] for i,m in enumerate(cash,1)},
                   people=people, options=options)
    native = generate("interpret_action", SYSTEM, json.dumps(request, ensure_ascii=False),
                      contract(options, len(pieces), len(cash)), temperature=0, retries=0, max_tokens=1450)
    first, table, deeds = 1, [], []
    rows = market_rows(frame, refs)
    for row in native.rows:
        item = dict(policy=row.model_dump(), status="withheld")
        table.append(item)
        try:
            if not first <= row.through <= len(pieces):
                raise ValueError("section range overlaps, is empty, or exceeds the input")
            start, end = pieces[first - 1][0], pieces[row.through - 1][1]
            valid_guard = not row.guard or first <= row.guard <= row.through
            first, words = row.through + 1, text[start:end].strip()
            if not valid_guard or row.money > len(cash):
                raise ValueError("condition or money does not belong to this deed")
            guard = pieces[row.guard - 1][2] if row.guard else ""
            tender = cash[row.money - 1] if row.money else None
            if tender and not (tender[1] is not None and start <= tender[2] < tender[3] <= end):
                raise ValueError("price occurrence lies outside this deed")
            if row.test in {"total_at_most", "total_exactly"} and tender and row.guard:
                gstart, gend, _ = pieces[row.guard - 1]
                if not gstart <= tender[2] < tender[3] <= gend:
                    raise ValueError("the chosen monetary occurrence is outside the governing condition")
            item.update(words=words, guard=guard, price_words=tender[0] if tender else "")
            deeds.append(checked_row(row, words, guard, tender, meanings, refs, rows, item))
            item["status"] = "proposal"
        except ValueError as err:
            item["reason"] = str(err)
    if first <= len(pieces):
        table.append(dict(status="withheld", reason="unrepresented final section"))
    if len(deeds) != len(table):
        raise ContrastUnavailable("incomplete or unrepresentable decision table", table, native)
    reading = CheckedPolicy(deeds=deeds)
    reading._decision_table = table
    return reading, refs
