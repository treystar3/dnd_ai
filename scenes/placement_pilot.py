"""Enroll the opt-in writing table when a new campaign begins."""
from typing import Literal

from pydantic import BaseModel

from core import paths, yamlio
from engine import features, physical_placement


class WritingTable(BaseModel):
    place: str
    closure_name: str
    motion: Literal["slide", "lift", "swing"]
    moving_name: str
    frame_name: str
    support_name: str
    item_name: str


TABLE = paths.BUNDLE / "data" / "rules" / "placement_pilot.yaml"


def load():
    return yamlio.row(WritingTable, yamlio.safe_load(TABLE.read_text(encoding="utf-8")), TABLE.name)


def problems(places):
    try:
        table = load()
    except ValueError as err:
        return [str(err)]
    names = [table.closure_name, table.moving_name, table.frame_name, table.support_name, table.item_name]
    if table.place not in places or len({name.strip().casefold() for name in names if name.strip()}) != len(names):
        return [f"{TABLE.name} requires a known place and distinct nonempty names"]
    return []


def enroll(ws):
    table = load()
    here = table.place
    # (c201) A distant starting character leaves the paper at the table for someone to find.
    player = ws.player_of(ws.acting)
    holder = ws.acting if player.location == here and not player.spot else ""
    physical_placement.enroll_fixture(ws.store, here,
        closure_ref=features.ref_of(here, features.slug(table.closure_name)),
        support_ref=features.ref_of(here, features.slug(table.support_name)),
        item_ref=f"object:{here}:{features.slug(table.item_name)}",
        holder=holder, **table.model_dump(exclude={"place"}))

