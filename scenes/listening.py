"""(f395) Listening: whether a line names a thing (`said`), the gesture words (`Listening.GESTURE`), and everyone here a line can speak
to (`addressees_here`). It holds no plan repair (f887): what the reader read is what runs."""
from __future__ import annotations

import re

GENERIC = {"item", "thing", "things", "stuff", "some", "small", "crude", "common", "fine", "good", "worn", "old", "used"}


def said(name: str, low: str) -> bool:
    """Whether the line names this thing: a word of its name (four letters or more) in the line, whole, or one ending in the line's word."""
    words = [w for w in re.findall(r"[a-z]+", (name or "").lower()) if len(w) >= 4 and w not in GENERIC]
    line = {l for l in re.findall(r"[a-z]+", low) if len(l) >= 4 and l not in GENERIC}
    return any(w in line or any(w.endswith(l) for l in line) for w in words)        # 'sword' names a longsword; 'silver' is no silverleaf


class Listening:
    GESTURE = re.compile(r"\b(nod|nods|nodded|nodding|shrug|shrugs|shrugged|wave|waves|waved|bow|bows|bowed|smile|smiles|smiled|wink|winks|"
                         r"winked|grin|grins|grinned|frown|frowns|salute|salutes|tip my hat|raise my hand|thumbs up)\b", re.I)

    def addressees_here(self, who: str = "") -> dict:
        """(f650) Everyone here the line can speak to, with the forms of their name: a person by their trade, and by name once the
        character `who` (the acting one when none is named, f840) knows it; a companion by name, and as "my companion" when there is one."""
        from engine import regard
        who = who or self.acting
        out = {}
        for n in self.present:
            role = n.role.replace("_", " ")
            known = regard.of(n, who).name_known and n.name
            out[n.id] = [f"the {role}", f"~{role}"] + ([n.name.lower(), n.name.split()[0].lower()] if known else [])   # "~": only when called
        hires = [m for m in self.player_of(who).party if m.get("permanent") and m.get("name")]
        for m in hires:
            out[f"hire:{m['id']}"] = [m["name"].lower(), m["name"].split()[0].lower()] + (["my companion", "my friend"] if len(hires) == 1 else [])
        return out
