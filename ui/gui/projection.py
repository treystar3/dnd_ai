"""(c139) Retain what the game presented to one character without running a view command again."""

from collections import deque
from copy import deepcopy

from core.typed import CHARACTER_ACTIONS, disguise_choice, gameplay, is_pane_action


def game_command(text: str) -> bool:
    return gameplay(text, phone=True)


def public_receipts(receipts: list, character_id: str) -> list:
    visible = []
    for row in receipts:
        if row["character_id"] != character_id or row.get("local_only", False):
            continue
        if any(op["kind"].startswith("command:") and op["kind"][8:] not in CHARACTER_ACTIONS
               and not gameplay("#" + op["kind"][8:]) for op in row["operations"]):
            continue
        # (c139) Background world upkeep shares a receipt transaction and may involve other characters.
        operations = []
        for op in row["operations"]:
            if op["world"]:
                continue
            if contract := op.get("result_facts", {}).get("action_contract"):
                # (c208) The witness roster and rejected drafts belong to the host. Each seat receives its own page.
                result = {key: contract[key] for key in ("source", "effect", "status")}
                if "ordinal" in contract:
                    result.update(ordinal=contract["ordinal"], clause=contract["occurrence"]["source"])
                evidence = contract.get("evidence", {})
                result["evidence"] = {key: evidence[key] for key in ("reply", "words", "elapsed", "stake",
                                      "change", "payout", "minutes", "page", "source_status", "selected_alternative") if key in evidence}
                op = {**op, "result_facts": {"action_contract": result}, "rows": [], "did": []}
            elif rows := op.get("result_facts", {}).get("declaration"):
                # (c200) Screens receive the actor's result and costs; bound objects, lot IDs and rule witnesses stay on the host.
                facts = {"declaration": [dict(status=item["status"], minutes=item["minutes"],
                                              spent=[{"name": lot["name"], "quantity": lot["quantity"]}
                                                     for lot in item.get("spent", [])]) for item in rows]}
                if all(item["status"] in {"refused", "unresolved"} for item in rows):
                    facts["refused"] = True
                op = {**op, "result_facts": facts, "rows": [], "did": []}
            operations.append(op)
        visible.append({**row, "operations": operations})
    return visible


class CharacterView:
    def __init__(self, limits):
        self.groups = deque()
        self.event_limit = limits["replay_events"]
        self.event_count = 0
        self.passages = deque(maxlen=limits["story_groups"])
        self.hit_limit = limits["fight_hits"]
        self.cursor = 0
        self.panes = {}
        self.fresh_panes = {}
        self._drawn_panes = {}
        self.status = None
        self.fight = None
        self.hits = {}
        self.hit_watermarks = {}
        self.ended = False
        self.omitted_hits = 0
        self.outcomes = []

    def _publish(self, events):
        rows = []
        for event in events:
            self.cursor += 1
            rows.append({"id": self.cursor, "event": deepcopy(event)})
        while self.groups and self.event_count + len(rows) > self.event_limit:
            self.event_count -= len(self.groups.popleft())
        if len(rows) <= self.event_limit:
            self.groups.append(rows)
            self.event_count += len(rows)
        return rows

    def passage(self, events):
        if events:
            rows = self._publish(events)
            for row in rows:
                row["passage"] = rows[0]["id"]  # (c141) A phone enters a long telling at its first paragraph.
            self.passages.append(rows)

    def pane(self, cmd, events):
        # (c141) A cached drawing stays readable after the prompt that could act on it.
        version = self.cursor + 1
        self.panes.pop(cmd, None)
        self.panes[cmd] = [row["event"] for row in self._publish([{**events[0], "version": version}, *events[1:]])]
        self._drawn_panes[cmd] = version
        self.fresh_panes.pop(cmd, None)

    def current_pane(self, source, action):
        if not isinstance(source, dict):
            return False
        cmd, version = source.get("cmd"), source.get("version")
        if not isinstance(cmd, str) or type(version) is not int or self.fresh_panes.get(cmd) != version:
            return False
        if isinstance(action, str):
            if not action.lower().startswith("#disguise "):
                return True
            choice = disguise_choice(action)
            return bool(choice and choice[2] and any(
                row.get("can_disguise") and row["slot"] == choice[1] and row["item"]["uid"] == choice[2]
                for event in self.panes[cmd] if event.get("name") == "gear" for row in event["data"]["slots"]))
        if not is_pane_action(action):
            return False
        for event in self.panes[cmd]:
            if event["k"] == "panel" and event.get("name") == "character":
                data = event["data"]
                choices = (data.get("quarry") or {}).get("choices", []) if action["action"] == "mark_quarry" else data.get("actions", [])
                return any(choice["token"] == action["choice"] for choice in choices)
        return False

    def _blows(self, batch):
        for hit in batch:
            key = hit["id"]
            # (c139) The engine republishes the current round, including blows and heals already evicted.
            suffix = key.rsplit("-", 1)[-1]
            heal = suffix.startswith("i")
            number = suffix.removeprefix("i")
            if number.isdecimal() and type(hit.get("round")) is int:
                order = (hit["round"], int(number))
                previous = self.hit_watermarks.get(heal, (-1, 0))
                if key not in self.hits and order <= previous:
                    continue
                self.hit_watermarks[heal] = max(previous, order)
            self.hits[key] = deepcopy(hit)
            if len(self.hits) > self.hit_limit:
                keys = iter(self.hits)
                next(keys)
                del self.hits[next(keys)]
                self.omitted_hits += 1
        return [hit for hit in batch if hit["id"] in self.hits]

    def record(self, event):
        kind = event["k"]
        if kind == "prompt":
            self.fresh_panes = self._drawn_panes if event.get("main") else {}
            self._drawn_panes = {}
        if kind == "status":
            self.status = deepcopy({key: value for key, value in event.items() if key != "debug"})
            event = self.status
        elif kind == "combat":
            data = event["data"]
            if self.ended:
                self.hits.clear()
                self.hit_watermarks.clear()
                self.omitted_hits = 0
            self.ended = False
            self.fight = deepcopy({key: value for key, value in data.items() if key != "hits"})
            recent = self._blows(data.get("hits", []))
            event = {"k": kind, "data": {**self.fight, "hits": recent}, "omitted_hits": self.omitted_hits}
        elif kind == "combat_end":
            self.ended = self.fight is not None
            event = {**event, "omitted_hits": self.omitted_hits}
        self._publish([event])

    def receipts(self, outcomes):
        if self.outcomes != outcomes:
            self.outcomes = outcomes
            self._publish([{"k": "outcomes", "data": outcomes}])

    @property
    def oldest(self):
        return self.groups[0][0]["id"] - 1 if self.groups else self.cursor

    def read(self, after):
        snap = None
        rows = []
        if type(after) is int and (after == self.oldest or any(group[-1]["id"] == after for group in self.groups)):
            rows = [row for group in self.groups if group[0]["id"] > after for row in group]
        else:
            fight = None
            if self.fight is not None:
                fight = {"data": {**self.fight, "hits": list(self.hits.values())}, "ended": self.ended,
                         "omitted_hits": self.omitted_hits}
            snap = {"story": [row for group in self.passages for row in group], "panes": self.panes,
                    "status": self.status, "fight": fight, "outcomes": self.outcomes}
        return deepcopy({"cursor": self.cursor, "oldest": self.oldest, "snapshot": snap, "events": rows, "fresh_panes": self.fresh_panes})
