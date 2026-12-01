"""Replay a comparative inquiry against one character's saved map or shop panel.

python tools/evidence_comparison.py snapshot.json "player declaration" [--reading reply.json]

The snapshot contains source, actor, place and the ordinary panel payload in data.
Without a reading, emit the model request. With one, print the resulting evidence.
Use --reader preference to reproduce the experiment that also asked the model to
interpret which direction the player preferred. Neither reader invokes game actions.
"""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class Reading(BaseModel):
    model_config = ConfigDict(extra="forbid")
    intent: Literal["comparison", "other"]
    measure: Literal["posted_price", "map_duration", "unavailable"]
    order: Literal["lower", "higher", "compare"]
    left: int
    right: int


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Read(Strict):
    kind: Literal["read_displayed_values"]
    measure: Literal["posted_price", "map_duration"]
    left: int
    right: int


class Unknown(Strict):
    kind: Literal["needs_other_evidence"]


class Deed(Strict):
    kind: Literal["ordinary_deed"]


class EvidenceReading(Strict):
    model_config = ConfigDict(title="Reading")
    decision: Annotated[Read | Unknown | Deed, Field(discriminator="kind")]


@dataclass(frozen=True)
class Row:
    name: str
    qualifier: str
    value: int
    display: str


@dataclass(frozen=True)
class Page:
    actor: str
    place: str
    source: str
    measure: str
    unit: str
    rows: tuple[Row, ...]

    def menu(self):
        return [dict(id=i, label=row.name, qualifier=row.qualifier) for i, row in enumerate(self.rows, 1)]


def snapshot(source, data, actor, place):
    """Project only what the ordinary panel emitted. Reading a shop again can change its stock."""
    rows = []
    if source == "shop":
        for seller in data["sellers"]:
            for offer in seller["wares"]:
                if type(offer.get("price")) is int and offer["price"] >= 0:
                    qualifier = seller["name"]
                    if offer.get("quote_ref") or offer.get("quantity", 1) != 1:
                        qualifier += f", quoted lot of {offer.get('quantity', 1)}"
                    rows.append(Row(offer["name"], qualifier, offer["price"], offer["price_text"]))
        return Page(actor, place, source, "posted_price", "copper", tuple(rows))
    if source == "map":
        if not data.get("on_road"):
            for node in data["nodes"]:
                if node["state"] != "here" and node.get("away") and type(node.get("minutes")) is int:
                    rows.append(Row(node["name"], node["state"], node["minutes"], node["away"]))
        return Page(actor, place, source, "map_duration", "minutes", tuple(rows))
    raise ValueError(f"Unsupported displayed panel {source!r}")


INSTRUCTION = """Read the player's whole declaration about the displayed records. A comparison uses two
records as evidence for a question. Select the two named entries in the order mentioned.
Select posted_price for the displayed cost of one listing, or map_duration for the ordinary travel time
listed from here. Distinguish a map estimate from actual arrival, conditions or safety. A listed purchase
price does not establish profit, quality, or value for the money. For a question that requires evidence
beyond the listed measure, choose comparison and unavailable. In order use lower or higher for which
quantity the player seeks, or compare if they want the relationship with no preference. A method of
consulting the records is part of the question. A request also authorizing a separate deed, accepting an
offer, travel, or a question merely quoted as speech is other. For other or unresolved entries use zero
for any absent id. Never select a substitute for a missing entry."""


def messages(page, words):
    return [
        {"role": "system", "content": INSTRUCTION},
        {"role": "user", "content": json.dumps(dict(declaration=words, displayed_panel=page.source,
                                                    records=page.menu()), ensure_ascii=False)},
    ]


def evidence_messages(page, words):
    instruction = """Select one decision for the player's entire declaration. ordinary_deed preserves a chosen
action such as going somewhere, executing a purchase, or telling someone to do something. Looking at
two entries to make a decision is a consultation. For a consultation use read_displayed_values only if
the displayed quantity provides evidence for the property asked about. posted_price means the listed
purchase total; map_duration means the estimated walking time on the map. Different quantities
require needs_other_evidence. For a consultation the game compares both observed values; you do not choose
for the player. The ids are from the displayed entries. Use the following response schema."""
    return [
        {"role": "system", "content": instruction + "\n" + json.dumps(EvidenceReading.model_json_schema())},
        {"role": "user", "content": json.dumps(dict(words=words, source=page.source, entries=page.menu()),
                                               ensure_ascii=False)},
    ]


def _name_words(name):
    return " ".join(re.findall(r"[^\W_]+", name.casefold()))


def resolve(page, actor, place, words, reading):
    if page.actor != actor or page.place != place:
        return {"status": "unavailable"}
    if reading.intent == "other":
        return {"status": "pass"}
    result = _compare(page, words, reading.measure, (reading.left, reading.right))
    if result["status"] == "answered":
        result["preferred"] = {"lower": result["lower"], "higher": result["higher"], "compare": None}[reading.order]
    return result


def evidence(page, actor, place, words, reading):
    if page.actor != actor or page.place != place:
        return {"status": "unavailable"}
    decision = reading.decision
    if isinstance(decision, Deed):
        return {"status": "pass"}
    if isinstance(decision, Unknown):
        return {"status": "unavailable"}
    return _compare(page, words, decision.measure, (decision.left, decision.right))


def _compare(page, words, measure, ids):
    if measure != page.measure:
        return {"status": "unavailable"}
    if len(set(ids)) != 2 or any(i < 1 or i > len(page.rows) for i in ids):
        return {"status": "unbound"}
    normalized = _name_words(words)
    labels = [_name_words(row.name).removeprefix("the ").removeprefix("an ").removeprefix("a ")
              for row in page.rows]
    spans = [(match.start(), match.end(), label) for label in set(labels) if label
             for match in re.finditer(r"(?<!\w)" + re.escape(label) + r"(?!\w)", normalized)]
    # (c203) Mentioning the longer name cannot also identify the shorter listing inside it.
    named = {label for start, end, label in spans
             if not any(a <= start and end <= b and (a, b) != (start, end) for a, b, _ in spans)}
    for i in ids:
        label = labels[i - 1]
        if label not in named or labels.count(label) != 1:
            return {"status": "unbound"}
    one, two = (page.rows[i - 1] for i in ids)
    lower = higher = None
    if one.value != two.value:
        lower, higher = sorted(ids, key=lambda i: page.rows[i - 1].value)
    facts = [dict(id=i, name=row.name, qualifier=row.qualifier, value=row.value, displayed=row.display)
             for i, row in zip(ids, (one, two))]
    return dict(status="answered", source=page.source, measure=page.measure, unit=page.unit,
                observations=facts, lower=lower, higher=higher, equal=lower is None,
                difference=abs(one.value - two.value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("words")
    parser.add_argument("--reading", type=Path)
    parser.add_argument("--reader", choices=["evidence", "preference"], default="evidence")
    args = parser.parse_args()
    saved = json.loads(args.snapshot.read_text(encoding="utf-8-sig"))
    page = snapshot(saved["source"], saved["data"], saved["actor"], saved["place"])
    model, make_messages, apply_reading = (EvidenceReading, evidence_messages, evidence) if args.reader == "evidence" else (
        Reading, messages, resolve)
    if args.reading:
        reading = model.model_validate_json(args.reading.read_bytes())
        output = apply_reading(page, saved["actor"], saved["place"], args.words, reading)
    else:
        output = {"messages": make_messages(page, args.words), "format": model.model_json_schema()}
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
