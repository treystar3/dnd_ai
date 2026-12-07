"""Public effect vocabulary, frozen source bindings and native result checks (c208)."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import json


@dataclass(frozen=True)
class EffectDeclaration:
    effect: str
    method: str
    recipient_role: str
    operand: str
    units: str
    description: str
    version: int = 1
    provenance: str = "native occurrence"
    when: str = "this action"

    def public(self):
        return asdict(self)

    def check_result(self, goal, effect, actor, target, *, words="", stake=0):
        wanted = (self.effect, self.version, goal.actor, goal.target, goal.words, goal.stake)
        actual = (effect, goal.version, actor, target, words, stake)
        if type(stake) is not int or actual != wanted:
            raise ValueError("Native effect does not match the frozen actor, roles or terms.")


SAY = EffectDeclaration("Said", "Speak", "listener", "words", "source text",
                        "Speak these words to one visible person in ordinary hearing.")
ASK = EffectDeclaration("Asked", "AskPerson", "listener", "words", "source text",
                        "Ask one visible person this question or about this topic in ordinary hearing.")
WAGER = EffectDeclaration("Wagered", "Wager", "opponent", "stake", "smallest coin",
                          "Play a wager with this person for this exact stake, risking the normal loss.")
EFFECTS = {declaration.effect: declaration for declaration in (SAY, ASK, WAGER)}


def deed_kind(method_or_effect):
    declaration = EFFECTS.get(method_or_effect)
    method = declaration.method if declaration else method_or_effect
    return {"Speak": "talk", "AskPerson": "talk", "Wager": "gamble"}.get(method, method.lower() or "unresolved")


@dataclass(frozen=True)
class BoundGoal:
    effect: str
    actor: str
    target: str
    source: str
    words: str = ""
    stake: int = 0
    version: int = 1
    target_words: str = ""
    stake_words: str = ""
    basis: tuple[tuple[str, str], ...] = ()

    def __post_init__(self):
        declaration = EFFECTS.get(self.effect)
        if (not declaration or type(self.version) is not int or self.version != declaration.version
                or any(not isinstance(x, str) or not x.strip() for x in (self.actor, self.target, self.source))):
            raise ValueError("Unknown effect, version or identity.")
        if type(self.stake) is not int or any(not isinstance(x, str) for x in (self.words, self.target_words, self.stake_words)):
            raise ValueError("Invalid role binding.")
        if declaration.operand == "stake":
            if self.stake <= 0 or self.words or not self.stake_words:
                raise ValueError("A wager requires an exact sourced stake.")
        elif not self.words.strip() or self.stake != 0 or self.stake_words:
            raise ValueError("Speech requires source-backed words.")
        for part in (self.target_words, self.words, self.stake_words):
            if part and self.source.count(part) != 1:
                raise ValueError("A source binding has no unique interval.")

    def record(self):
        data = asdict(self)
        data["method"] = self.method
        data["basis"] = [list(part) for part in self.basis]
        data["ranges"] = {"occurrence": [0, len(self.source)]}
        for role in ("target_words", "words", "stake_words"):
            if part := getattr(self, role):
                start = self.source.index(part)
                data["ranges"][role] = [start, start + len(part)]
        offset = 0
        for role, words in self.basis:
            start = self.source.index(words, offset)
            offset = start + len(words)
            data["ranges"].setdefault("basis", []).append([role, start, offset])
        return data

    @classmethod
    def restore(cls, record):
        data = dict(record)
        ranges = data.pop("ranges")
        method = data.pop("method")
        data["basis"] = tuple(tuple(part) for part in data.get("basis", ()))
        goal = cls(**data)
        if ranges != goal.record()["ranges"] or method != EFFECTS[goal.effect].method:
            raise ValueError("Stored source intervals do not match the original submission.")
        return goal

    def check_result(self, effect, actor, target, *, words="", stake=0):
        EFFECTS[self.effect].check_result(self, effect, actor, target, words=words, stake=stake)

    @property
    def method(self):
        return EFFECTS[self.effect].method


def verify_player_writes(ws, op, decision, writes, start_minute):
    """Check the protected material fields in the actual SQLite writes, after native automatic saves."""
    from engine.actions import TIME_COST
    from storage import action_programs, playerstable

    if writes is None or writes.overflow:
        raise ValueError("Action contract exceeded its observed write window")
    receipt = op.result_facts["action_contract"]
    action_programs.verify(op, receipt, writes)
    performed = receipt["status"] == "committed"
    wagered = performed and decision.goal is not None and decision.goal.effect == WAGER.effect
    elapsed = 0
    if performed:
        elapsed = decision.terms["minutes"] if wagered or decision.physical else TIME_COST["talk"]
    if decision.physical:
        if decision.terms["method"] == "Ruling":
            from scenes import contract_ruling as native
        else:
            from scenes import contract_physical as native
        native.verify_writes(ws, decision.terms, receipt["evidence"] or {"status": "stale", "facts": []}, writes)
    if ws.minutes - start_minute != elapsed:
        raise ValueError("Action contract changed an unauthorized amount of time")
    expected_delta = receipt["evidence"]["payout"] if wagered else 0
    actual_delta = 0
    expected_pages = getattr(op, "contract_witness_pages", {})
    saved_pages = {}
    for key, before, after in writes.changes():
        if key[0] == "contract_pages":
            if before or not after or key != ("contract_pages", after["viewer"], op.revision_seen + 1) or after["op_id"] != op.id:
                raise ValueError("Action contract overwrote another page")
            saved_pages[after["viewer"]] = json.loads(after["lines"])
        if key[0] != playerstable.TABLE:
            continue
        if not before or not after:
            raise ValueError("Action contract added or removed a character")
        old, new = json.loads(before["json"]), json.loads(after["json"])
        if old["character"]["id"] != op.actor or new["character"]["id"] != op.actor:
            raise ValueError("Action contract changed another character's sheet")
        actual_delta = new["character"]["coins"] - old["character"]["coins"]
        for field in ("location", "spot", "stash", "quests", "commissions", "homes", "prisoners"):
            if old.get(field) != new.get(field):
                raise ValueError(f"Action contract changed protected character field {field}")
        for field in ("inventory", "equipment", "xp"):
            if old["character"].get(field) != new["character"].get(field):
                raise ValueError(f"Action contract changed protected character field {field}")
    if actual_delta != expected_delta or expected_pages != saved_pages:
        raise ValueError("Saved purse or witnessed pages differ from the native contract")
