"""What lies on the table where the player can see it: the same world the model is shown, less what their character does not know."""
from __future__ import annotations

from fireside import rules
from fireside.scene import mark, when
from fireside.world import YOU, Thing, World


def card(w: World, t: Thing, **more) -> dict:
    return {"id": t.id, "name": t.name, "look": t.look, "facts": [{"id": f.id, "text": f.text} for f in w.shown(t.id) if not f.hidden],
            "tough": t.tough, "worn": t.worn, "has": [card(w, i) for i in w.at(t.id, "item") if not i.hidden], **more}


def view(w: World) -> dict:
    """How things stand."""
    if not w.turns:
        return {}
    you, here = w.you, w.here
    return {"when": when(w.minutes), "here": {**card(w, here), "has": []}, "things": [card(w, i) for i in w.at(here.id, "item")],
            "you": card(w, you, grit=you.grit, most=rules.GRIT, coins=you.coins, offers=you.offers,
                        traits=[{"name": t.name, "rank": t.rank} for t in w.at(YOU, "trait")]),
            "people": [card(w, p, mark=mark(w, p)) for p in w.people()],
            "ways": [{"name": w.things[x].name, "seen": w.been(x)} for x in here.ways],
            "further": [{"name": t.name, "seen": True} for t in w.further() if w.been(t.id)],
            "matters": [card(w, m, run=m.run, size=m.size) for m in w.matters() if not m.hidden]}


def told(w: World) -> list[dict]:
    """The story as the player has it."""
    return [{"line": t["line"], "tries": t.get("ruling", {}).get("tries"), "roll": t.get("roll"), "passage": t["passage"], "notes": t["notes"]}
            for t in w.turns]
