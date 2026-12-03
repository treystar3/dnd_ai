# S2: how one typed line is told today (THE TREE = C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai, branch codex/trial-62)

All paths relative to THE TREE unless marked MAIN. Line numbers are those of THE TREE. Searches used: `grep -n` for
`console\.(ledger|action_result|note)`, `self\.narrate(`, `self\.refuse`, `self\.failed(`, `ledger\.add(`, `operation\.transfer(`,
`mark_passage` over scenes/, engine/, services/; a read-only Python scan of every `return` inside `on_*` handlers of
scenes/inventory_actions.py, shop_actions.py, world.py, pastime_actions.py; then reading the hits in context.

## 0. The 2026-11-23 plan (MAIN docs/design/42_the_playable_hour.md lines 110-150 and 371-440) checked against THE TREE

Holds or differs, claim by claim:

- "A sale can change buyer silently" (MAIN inventory_actions.py:1124-1126): DIFFERS. Sale logic is now `settle_sale` in
  scenes/shop_actions.py:437-520. A buyer the player NAMES who does not trade in that kind is refused with `told.say("sale_not_buyer")`
  (shop_actions.py:470-475). Only with no one named does the code take the best payer among those who buy (choices picked by
  `sell_total`, shop_actions.py:447-452); with several buyers it asks "who" (`ask_next("sale_buyer")`, shop_actions.py:496-500).
- "A question sells": HOLDS. The reading `SELLING` is defined at scenes/plan_repairs.py:107 and applied at plan_repairs.py:303
  (not line 107 as the plan says for the application). `on_sell` (scenes/inventory_actions.py:1416-1424) has no question guard.
  `only_asks` (scenes/pastime_actions.py:136) is called only from `on_haggle` (pastime_actions.py:151).
- "A haggle buys at once": HOLDS. `on_haggle` scenes/pastime_actions.py:145; discounts data/rules/pastimes.yaml:18; the factor is held in
  `self.haggle_factor` for the one `on_buy` call and reset in `finally` (pastime_actions.py:~180-186). A failed haggle only narrates (pastime_actions.py:172).
- "No quote exists": the seller prompt still says "quote them exactly" at npc/prompts.py:389 and :492 (MAIN said :328). Not re-checked that buying prices are not given.
- "Nothing checks a price or coin in speech": HOLDS for the narrator-only coin check: `purse.found` returns "" for any task not in
  `hygiene.NARRATOR` (engine/purse.py:89-92). `truth.check_speech` is engine/truth.py:698 (called gateway.py:~376).
- "The coin check asks only whether any coin moved": HOLDS. engine/purse.py:93 `if moved is None or any(moved): return ""`.
- "A sale writes no row for the goods": HOLDS for the ledger. `finish_sale` (shop_actions.py:525-546) calls
  `operation.transfer(self.acting, "out", inv.label(sold))` at :528, which appends a tuple to `op.transfers` (engine/operation.py:188-191, field at
  operation.py:~58, comment "for its turn's narration only"); that is in memory, not a ledger row, not saved. The coin has a row (`received`, via `purse.move(... "sale" ...)`, :534).
- "The result comes first only where the handler happens to print it first": HOLDS. `release` is world.py:1934. "Paid" is printed at shop_actions.py:314
  before the narrate at :329-336; "Sold" at :541 before the narrate at ~:543; "Gave", "Harvested", "Gathered", "Found" see section 3. I did not find a test listing handlers that print after (not searched in tools/sim).
- "A purchase the purse cannot cover does not go through `self.refuse`": PARTLY DIFFERS. shop_actions.py:283-295 (and the twin for gear, :381-394) now call
  `self.refuse_for(self.acting, reason, needed_by_rest=False, shown=False, private=True)` first. That WRITES a `refused` ledger row (kept private to the actor) but prints nothing
  (`shown=False` skips `console.note`, world.py:2870). Then `quiet`: `console.action_result(reason)`; else (flags `bind_typed_trades`/`verify_purchase_authority` are both false in
  data/rules/inventory.yaml:12,14) `self.narrate("... Show the awkward moment.")` and `self.halted = True`. So the row exists; the player-visible line is prose only (unless `quiet`).
- "The only ending without a passage is the stand-in": DIFFERS. See sections 5 and 6: `show_conflict` (world.py:4587) and the ActionOutcome receipt fallback (world.py:4638-4640) also end a telling with engine lines and no passage.
- "on_attack (world.py:4566) starts a fight only for a creature in view, a prisoner, or a roster creature": HOLDS at world.py:6642-6663 (`wildlife`, `prisoner_here`, `hunt_named`); the rest ends in `console.note` with no row (section 4). The "ochre jelly / ruling told a kill" story I did not verify (dropped).
- "Fact checks ... first reason only, gateway.py:254-256": DIFFERS in lines and in content; see section 5 (gateway.py:362-443; adds `passage_checks`, a once-only retry shared by evidence checks, llm/passage_checks.py:6-41, with a `second_stands` decision at :22).
- "`contradicts_nothing` and ATTEMPT_ONLY still stand (voice_rules.py:184, 193)": HOLDS: ATTEMPT_ONLY at engine/voice_rules.py:184, `contradicts_nothing` at :193.
- Rows 4b to 4d are proposals; state in THE TREE: `result_stands`, `result_alone`, `second_stands` as data fields do NOT exist. `second_stands` exists only as a decision string in llm/passage_checks.py:22; `result_alone` appears only as `None` in tools/hour_run.py:827 ("not built"). No one-pass fact check exists. A fight's falls/flights have no ledger rows (section 8). An item that left the pack has no ledger row (section 8). `room_for_passage` is used at gateway.py:~417 (stiff speech) and passage_checks.py:25.
- `fresh()` rewrite checked by the same pass (4d): DIFFERS. The rewrite is checked only by the caller's `outcome_feedback` (scenes/voice.py:130-136), not by the gateway's checks (it runs through `generate`, so the gateway checks do run on it, but with `_quiet=True`; see section 5).

Claims I could not confirm and dropped: 3 (the ochre jelly sequence; "no test lists the handlers that print after"; "doc 40 one fact pass not built" as a statement about doc 40 itself, which I did not read).

## 1. The path of one typed line

Functions on the way, in order:

1. `play(text)` scenes/world.py:1525. A pane command or a typed line; for a plain line calls `self.turn(line)` at :1574 (`turn(line, selected=...)` at :1566 for a pane ability). Wrapped by `received_input` (:1491) and `customer_rows`.
2. `turn(text, *, selected=None)` world.py:2645. Opens `with self.input(text, "line")` (`input` at :1443; `new_input` :1689 opens the turn's budget `budget.open()` at :1703; `begin_line` :1713). Calls `ledger.begin()` (:2657), `take_up_acts` (:732).
3. Reading the line: first `asked_operation("line", text, _line)` (:2701-ish) whose body `_line` calls `take_line(text)` (world.py:3322: an answer to a standing question, a fight's round, or an intercept). If nothing took it: `understood(text)` (:2516) -> `understand(text)` (:3394), which asks the interpreter model, repairs (`self.repair`, REPAIRS table :~2420-2433), `audit_plan`, and sets `self.buffering = len(plan) > 1` (world.py:3652, 3668, 3687). The result is `plan`, a list of steps (ActionIntent).
4. Each step: `execute_deed(i, plan, text)` (:2155) -> `prepare_step` (:2198) -> `asked_operation(f"action:{kind}", text, resolve, keep=plan)` (:2190) -> `operation(...)` (:1726; one all-or-nothing transaction, holds what the body would show) -> `resolve(op)` -> `run_step(i, plan, text)` (:3705) -> the handler `getattr(self, f"on_{intent.kind}")(intent, text)` (:3861). Step 0 is run before `run_passages()` (:2754); steps 1..n in the loop at :2756-2764.
5. The handler prints its result lines (`console.ledger/note/action_result`) and calls `self.narrate(event, text)` (:4488).
6. `operation()` on success: `commit_operation`, then `release(op, own=...)` (:1934, quoted below), then `_op.present(op.id, "shown")` (:1854).
7. `run_passages()` (:2030): each queued passage is an operation of its own: `asked_operation(kind, ..., tell)` where `tell` runs `fn()`; for narrate this is `self._narrate_now(event, player_text)` (:4608).
8. The model call: `_narrate_now` builds the request (`place_passage_request` :4528 -> `wp.narration_request` scenes/world_prompts.py:187) and calls `fresh("narrate", ...)` (scenes/voice.py:90) -> `generate` (llm/gateway.py:184) -> `_generate` (:245).
9. Checks on the passage: gateway checks inside `_generate` (section 5); `fresh`'s stale/worn/invented-speech/outcome_feedback rewrite (voice.py:90-150); then `show_conflict` (:4587), the `contradicts_nothing` guard (:4667-4679).
10. Showing it: `console.narrate(shown)` (world.py:4685) then `note_shown`, `remember_narration`, `adopt_from_passage`. Lines that waited behind the passage: `show_after(entry)` (:1989) at the end of each `run_passages` loop turn (:2054); for a multi-step line `show_waiting()` (:1999).
11. After steps: `self.after_steps(text)` (:3884), then world/arrival/law operations (:2783-2795), `_tail` (:2800), `say_remarks`, `ledger.end()`, `line_outcome()`. `close_input` (:1630) writes the turn-log row.

ANSWER: does each step ask for its own passage, or one for the whole line? BOTH, depending on the plan length.
- Single-step line (`len(plan) == 1`, `self.buffering` False): each `narrate` call inside a handler becomes its own passage, queued by `mark_passage` (world.py:4516-4522; :2013-2028) and run after that step's operation commits. A handler that calls `narrate` twice gets two passages.
- Multi-step line (`len(plan) > 1`, `self.buffering` True): `narrate` does NOT queue a passage. It appends the event to `self.pending` (world.py:4504-4511) and `owe_place` puts a "line" marker in what the operation holds (:1921-1926). After the last step, `self.pending` is told as ONE passage by an operation of kind "passage" (world.py:2762-2780 -> `passage` :3916 -> `flush` :4184). `flush` joins the events with "The player does several things in order. Narrate them as one flowing passage, in that order, giving each its due but no more: (1) ... THEN: (2) ..." (:4207-4210). ActionOutcome events (trade trial) are grouped by `ActionOutcome.together` instead (:4204).
- If that line passage operation does not commit: `show_standin(op, self.line_standin(self.rng))` (:2775) and `_op.present(op.id, "stand_in")` (:2778).

What is a "marker"? A tuple `("marker", (entry,), {})` appended to `op.held` (the list of story calls an open operation holds until commit). `entry = [kind, fn, standin, after, op_id(, observation)]` (mark_passage, world.py:2024-2027), or the line marker `["line", None, None, [], op.id, None]` (owe_place, :1926). It marks "the passage goes here" in the order of what the operation says. `entry[3]` (`after`) collects the calls the operation says after the marker. Not to be confused with engine/markers (inspection markers).

`release` (world.py:1934-1962), quoted:
```python
def release(self, op, own: bool = False) -> int:
    segments, current, kind = 0, None, ""
    behind = [c for e in self.waiting for c in e[3]] + [c for e in self.passages for c in e[3]]
    closed = any(n in self.FIRST for n, aa, kk in behind)          # a pane still to show waits, and those after it with it
    for name, a, k in op.held:
        if name == "marker":
            current, kind = a[0][3], a[0][0]
            segments += 1
            if a[0][0] == "line":
                self.waiting.append(a[0])              # behind the line's one passage, shown once it is told (flush, show_waiting)
        elif current is not None and name in self.FIRST and not closed and kind not in self.REVEAL and a and a[0] is not None:
            turnlog.result_shown(name, a, own)
            self.show([(name, a, k)], op.id)
        elif current is not None:
            closed = closed or name in self.FIRST
            current.append((name, a, k))
        else:
            turnlog.result_shown(name, a, own)
            self.show([(name, a, k)], op.id)
    op.held = []
    hygiene.book(op.repairs); op.repairs.clear()
    return segments
```
What it shows at once: every held call (note, ledger, say, narrate, ...) that came BEFORE the operation's first marker, through the real console (`self.show`), in the order said. After a marker, the only thing shown at once is the window's pane state `combat_state` (`FIRST = ("combat_state",)` world.py:1709), unless the marker kind is "opening" (`REVEAL = ("opening",)` :1710) or an earlier pane is already waiting (`closed`), and never the pane's close (a `None` argument). Everything else after a marker (notes, ledger lines, speech, narrate) is appended to that marker's `after` list and shown only when the passage has run (`show_after` :1989, via `run_passages` :2054 or `show_waiting` :1999). Returns the number of markers (segments) still waiting. The "line" marker also goes onto `self.waiting`.
Surprise: a "Victory. +N XP" ledger line is printed AFTER `mark_passage("aftermath", ...)` in `victory()` (combat_scene.py:1656-1658), so it is held behind the aftermath passage (section 9).

## 2. `narrate`

World.py:4488-4526:
```python
def narrate(self, event: str, player_text: str = "") -> None:
    from engine import observation_answers, operation as _op
    beat = observation_answers.for_step(self, "world")
    if sight := getattr(getattr(self, "step", None), "_placement_sight", ""):
        event = passage_facts.bind(event); event.sight_words = sight
    observation = getattr(event, "observation", None)
    receipt = None
    if observation:
        receipt = observation["observed"]
    elif isinstance(event, trade_narration.ActionOutcome):
        receipt = trade_narration.recovery_receipt(event)
    if self.buffering:
        self.pending.append(beat or event)
        if self.collecting:
            op = _op.current(); self.owe_place(op)
            if op is not None and receipt:
                op.held[self.line_mark(op)][2].setdefault("receipts", []).append(receipt)
        return
    tell = (lambda: observation_answers.publish(self, beat)) if beat else (lambda: self._narrate_now(event, player_text))
    if self.collecting and _op.current() is not None:
        standin = self.line_standin if self.own_steps else self.stood_standin
        if observation:
            def standin(rng): return [receipt]
        self.mark_passage("passage", tell, standin, observation=receipt if observation else "")
        if receipt:
            _op.current().held[-1][2]["receipts"] = [receipt]
        return
    tell()
```
The request: `_narrate_now` (world.py:4608) for a plain-string event: `site = load_place(...)`, `observed = outcome_prose.read(self, self.acting, site)` (:4647-4648), possibly adds `observed.encounter.for_narrator()` to the event, then `request = self.place_passage_request(event, player_text, self.exemplars("narration"), when, ...)` (:4657) which calls `wp.narration_request(...)` (world_prompts.py:187-230). Its sections, in order: GAME STATE (time, the player's gear, place, town character, VISIBLE, PEOPLE HERE), ALREADY SHOWN THIS VISIT, companions, habits, who is who, who fell, parts of this place, worn-out words, lasting marks, things on the ground, happenings, news, the creature in view, then `WHAT THE GAME DID THIS TURN (true; tell it, and nothing that contradicts it): ` + the `say` of each untold ledger row (world_prompts.py:226, from `told=ledger.told()` passed at world.py:4566), then `GAME EVENT: {event}` + the player's own words, then `RECENT NARRATION:` the last three passages (`list(recent)[-3:]`, world_prompts.py:228) and optional exemplars. System text: `wp.NARRATOR_SYSTEM`. The event text a handler passes is the "GAME EVENT" line (e.g. "The player picks up X.").
For an `ActionOutcome` event (trade trial; flags off by default) a different request: `trade_narration.outcome_request(event, facts)` where facts are the `say` of untold rows (world.py:4623-4630), system `OUTCOME_SYSTEM`, contract `TradePassage` (scenes/trade_narration.py:75-77, 227).
How rows are marked told: `ledger.told(but=())` (engine/ledger.py:132-143) returns every row's `say` with no `told` yet and sets `r["told"] = True` (:141) at the moment the request is built. If the passage operation then does not stand, `ledger.untell(found)` (ledger.py:150) un-tells the rows it took (part of the session rollback, f720). `ledger.untold()` (:158) reads without marking. Stand-in code marks rows too: `stood_standin` sets `r["told"] = True` (world.py:2066-2072). The ActionOutcome path marks via `ledger.told()` at world.py:4637 when accepted, and `receipt_with_rows` sets `row["told"]` (trade_narration.py:383-399) when the receipt is shown.
Console line kinds (`console.ledger`, `console.note`, `console.action_result`) are NOT ledger rows; only `ledger.add` makes rows (engine/ledger.py:84).

## 3. Result lines today (handler prints the engine's words)

How searched: the greps listed at the top, over scenes/, engine/, npc/, ui/. Lines marked B = printed BEFORE the handler's `narrate`, A = after, N = no narrate in that code path (the line stands as its own output). "you/your" = the text contains it. `console.ledger` prints `  · {message}` (ui/console.py:496-500); `console.note` and `console.action_result(message)` print `[message]` (ui/console.py:475-486; action_result also stores `op.result_note`).

scenes/shop_actions.py
- :313-314 `Paid {money.fmt(price)} for {ware.name}. Purse: {fmt(coins)}` via `console.ledger` (buy_ware). B (narrate :329-336). No you/your. (`rule.page` only when verify flag on.)
- :317 `console.action_result(facts={"bought":...})` no text.
- :419 `Bought {quality_name(item)} (lv N) for {price}. Purse: ...` `console.action_result`, buy_stock_item. B (narrate :425-431). No you/your.
- :541 `Sold {what} to {buyer.label} for {price}. Purse: ...` `console.action_result` (finish_sale). B (narrate ~:543, only when not `quiet`). No you/your.
- :248 / :246 `You already have a room here ... No charge.` action_result; N (returns True, no narrate).
- :284-293 `You can't afford {ware} ({price}). Purse: ...` is the row's `why` (private refused row), printed only if `quiet` (:287); else prose. Contains "You".
- :269-271 refuse lines: see section 4.
- :573-613 shop pane texts (`price_text`, `afford`) are views, not results.

scenes/inventory_actions.py
- :75-77 (to_pack) ledger row `gained` with say "X is in the player's pack now." and NO console line (the player learns it only from a narrate or the stand-in). :82 `console.note("No room in your pack, so you leave X on the ground here.")` (you/your) printed inside `to_pack`, before the caller's narrate; plus row `left` :83.
- :472 `Left here: {label}. Items left behind vanish after N days.` ledger, on_drop. B (narrate :473). No you/your.
- :271 `Discarded: {key.name}.` ledger, B (narrate :272).
- :595 `Gave {amount} to {who}. Purse: ...` ledger (coin gift). B: followed by `self.on_talk(...)` at :597 (the talk's own passage), no narrate of its own.
- :718 `Gave {amount} to {npc}. Purse: ...` ledger (bribe), before the effect text and notice; narrate/talk follows (not read to the end).
- :761 `You leave {amount} in the tithe box. Purse: ...` `console.note`, B (narrate :762). You/your.
- :782 `Gave {first} {amount}. Purse: ...` (to a hire) ledger; :808 `Gave {first} {item}.` ledger; B (narrate :817).
- :949 `Delivered: {key.name}.` ledger, B (on_talk :959 follows).
- :1080 `Gave {item} to {npc}.` ledger (give_goods), B (on_talk :1083).
- :1100 `Stored: {item}. Item box n/m.`; :1116 `Took from the item box: {item}.` ledger, N (no narrate).
- :1179 `Among the stones: raw {x}.`; :1183 `Gathered: {got}.` ledger (forage), B (narrate :1184). :1216 `A little extra: one more X.` :1223 `Made: {made}.` ledger, B (narrate :1224). :1279 `Crafted: ...` ledger, B (narrate :1281). :1324 `Commissioned ...` ledger (contains "(your materials)"), B (narrate :1327).
- :1338 `{npc} hands over your commission: ...` note (you/your).
- :128 `The {item}'s strength is in you until you sleep: ...` note, :180 `key_item_receipt(key)` note (key item picked up), N.

Other handlers (all B unless noted)
- scenes/work_actions.py:378 `Harvested: {got}. (Clean: ...)` ledger, B (narrate :379-382).
- scenes/pastime_actions.py:125 `Won/Lost {amount} at {stake} a throw. Purse: ...` ledger, B (narrate :135-139; contract mode returns without narrate).
- scenes/part_actions.py:896 `Found at {e.name}: {clue}`, B (narrate :898-903); :924 `Found at {e.name}: {coins}` B (narrate :925); :935 `Gathered: {item}.` B (narrate :937); :1032 `Found at {name}: {account}` N (private account, no narrate); :817/:821 hazard lines ledger.
- scenes/dungeon_actions.py:185 `Found: {items}.` ledger, B (narrate :186); :314 `Found: {coins words}.` B (narrate :315); :236 `Floor N cleared...`.
- scenes/combat_scene.py:1658 `Victory. +N XP[, coins]` ledger, printed AFTER `mark_passage("aftermath")` (:1656) so shown behind the aftermath passage (A). :1748 `Found: {item} ({rarity}) - {summary}` ledger inside `name_finds`, run as the "naming" passage (A: after a model call). `console.legendary_reveal` for legendary.
- scenes/guild_actions.py:754 `Completed: [L] title. {payer} pays {coins}. +N XP.`, :763 `The guild adds a {codex} to the payment.`, :847 `Request taken: ...`, :540 `Abandoned: ...` ledger; hand-in handlers return `handed` and the turn narrates afterwards (not read to the end). :418 `You join the adventurers' guild at rank F. Paid {fee}. ...` action_result (you/your).
- scenes/field_actions.py:1187 `You break down the {item}: ...` ledger (you), the handler returns text for the ability's narration (B).
- scenes/passive_hooks.py:291 `Salvaged: 1 {material}.`; scenes/law_actions.py:201 `Key item taken: ...`, :618 `The coins vanish. Purse: ...`; scenes/check_actions.py:261 `Tips: {amount}`; scenes/party_actions.py:369-372 `{m} wants {fee} and you cannot cover it.` / `{m} takes the coin ({fee}) and signs on with you.` (action_result; you/your).
- scenes/spell_actions.py:179 `Paid {fee}.` note.
- scenes/world.py:331 `Lost: ... ` (death); :4226 `Remembered here: {mark}`; :5880 `Noted: {clue}`.
- scenes/road_actions.py:643 `Lying here: {prize}.`, :866 `You're paid for your trouble, ...`.
You/your count: result texts of the trade family ("Paid", "Sold", "Bought", "Gave", "Left here", "Found", "Harvested", "Gathered", "Made", "Crafted") use NO "you/your" and name no actor; the notes and receipts (No room in your pack, You leave, trade_narration receipts "You pay {seller} ...", data/rules/inventory.yaml:17-29) do.
Not exhaustive: handlers in scenes/ I did not open beyond the grep hit (camp_actions, orenna_actions, road_actions other lines, exit_actions, mount_actions, party_actions, standing_actions, spell_actions beyond :179).

## 4. Refusals

Quoted (scenes/world.py:2851-2901):
```python
def refuse(self, say, needed_by_rest=None):
    self.refuse_for(self.acting, say, needed_by_rest)

def refuse_for(self, actor_id, say, needed_by_rest=None, shown=True, *, private=False):
    st = self.step
    kind = getattr(st, "kind", "") if st is not None else ""
    what = (getattr(st, "summary", "") or "").strip() if st is not None else ""
    reason = hygiene.undash(" ".join(say.split())).rstrip(".")
    ledger.add("refused", step=kind, what=what, why=reason, after=self.after_of(st), of=actor_id,
               **({"visible_to": [f"character:{actor_id}"]} if private or getattr(st, "_compound", None) else {}),
               say=(f"NOT DONE, never show it done: {what} ({reason})." if what else f"NOT DONE, never show it done: {reason}."))
    if shown:
        console.note(say)
        refusals.note("refused", self.last_text or "", f"{kind or 'outside a plan'}: {reason}", self.player_of(actor_id).location, self.store.meta.turn)
    if needed_by_rest is None:
        needed_by_rest = False if getattr(st, "_compound", None) else (actions.BY_KIND[kind].needed_by_rest if kind in actions.BY_KIND else True)
    plan = list(self.plan_now or ())
    after = plan[plan.index(st) + 1:] if st is not None and any(p is st for p in plan) else []
    if needed_by_rest and kind == "pick_up" and after and all(a.kind in self.WALKS for a in after):
        needed_by_rest = False
    if needed_by_rest:
        self.halted = True

def failed(self, actor_id, step=None, after=None, why=""):
    st = step if step is not None else self.step
    ledger.add("failed", step=getattr(st, "kind", "") if st is not None else "",
               what=(getattr(st, "summary", "") or "").strip() if st is not None else "", why=why,
               after=after if after is not None else self.after_of(st), of=actor_id)
```
(`failed` has no `say`: "No telling of its own: the handler that ran it has told it", world.py:2893-2896.) Effect of the `refused` row: `operation.stood(op)` is False when an op row is `refused` (engine/operation.py:223-226); the `say` goes to the narrator under "WHAT THE GAME DID THIS TURN"; `outcome_prose.read` turns `failed`/`refused` rows of the actor into "transfers the passage may not claim" (engine/outcome_prose.py:128-141).

Handlers where the step does NOT happen and neither `refuse`, `refuse_for` nor `failed` is called (player learns from prose, or from a note with no row):
1. `on_pick_up` last branch, scenes/inventory_actions.py:490-494: `if not item: self.narrate(wp.SCENERY_PICKUP.format(...))`; return. No row, no line. (Known one.)
2. Purchase the purse cannot cover: scenes/shop_actions.py:283-295 and :381-394: row WRITTEN (refuse_for shown=False, private) but no line printed unless `quiet`; the telling is `narrate("... Show the awkward moment.")` + `halted`. (Known one; differs from plan, see section 0.)
3. `on_attack`, scenes/world.py:6659-6662: `console.note("You can't pick a fight with the people here.")` / `console.note("There's nothing here to fight.")`. Line printed, no `refused` row, no `halted`.
4. `on_haggle` failed roll, scenes/pastime_actions.py:169-174: narrate "gets nowhere ... nothing is bought" only; no row, no line (the trust change is in `regard.step`).
5. `on_forage`, scenes/inventory_actions.py:1136-1139 (plant does not grow here), :1142-1144 (nothing grows), :1172-1175 (finds nothing): narrate only, no row, no line. (:1136 and :1172 spend half an hour via `advance`.)
6. Dungeon search finds nothing, scenes/dungeon_actions.py:316-317: narrate only.
7. `settle_sale` asking "who buys" (shop_actions.py:496-500): `ask_next` prints the question and sets `halted` (world.py:3254-3267); no row. The step is not done; the question is saved (`save_question`).
8. `on_use` unusable item, inventory_actions.py:308-309: `console.action_result(facts=...)` then `refuse` (has a row; listed for completeness: fine).
9. Heavy/full hands pick-up (`take_object`, inventory_actions.py:418-424): `self.failed(...)` is called (a row), then narrate only; no line.
10. Early returns that call a helper which may or may not refuse (`on_give` :883, :894, :906 into `give_goods`, `give_to_hire`, `quest_handover.propose_give`; `on_drop` into `drop_object`; `on_use` into `use_on`, `read_spell_book`): not followed into the helpers.
Files read fully? None of the three in full. Read: scenes/shop_actions.py 231-560 (buy_ware, buy_stock_item, settle_sale, finish_sale); scenes/inventory_actions.py 55-90, 388-500, 584-602, 712-726, 776-786, 866-962, 1070-1084, 1131-1226, 1275-1330, 1416-1469; scenes/world.py 6253-6280, 6642-6730; scenes/pastime_actions.py 108-200. Plus the return-scan of every `on_*` in the three files and pastime_actions. Not read: shop_actions 560-768 (pane, buy_selection), the rest of world.py on_* (on_move, on_look, on_search, on_talk, on_wait, on_ability, on_other, on_explore, goto): only scanned.

## 5. The checks on a passage

Gateway entry `generate` (llm/gateway.py:184-243): `retries: int = 2` (so up to 3 tries). First `asked.wanted(task)` (:204) for calls an operation needs asked outside its transaction; then `budget.allow(task, chars)` (:212); `operation.note_legacy(task)` (:213, the f470 ratchet); `_generate`; on LLMError, an optional relaxed second pass (:218-226); else `FALLBACKS.append(task)`, a `refusals.note(...)` row of kind `request_refused`, `model_down` or `bad_answer` (:229-239), and the error is re-raised.

The loop, `_generate` (gateway.py:245-483), per attempt (`for attempt in range(retries + 1)` :274), after the model answered and was not cut off (:331-345 length handling):
```python
result = ... schema.model_validate_json(raw, context=validation_context) / _plain.wrap(...)      # :353-358
if any("\\" in s ...): result = _mended(task, result, "escapes", ...)                              # :359-360
reason = ""
if hasattr(result, "spoken"):                                                                      # :362-381 speech only
    for who, text in result.spoken():
        bracketed -> reason (count "bracketed"); copied from the instructions -> reason; truth.check_speech(...) -> reason
if not reason:                                                                                     # :382-408 the content guard
    if guard.guarded(task):
        alien = guard.foreign(...)  /  cat, hit = guard.check(...)                                 # another alphabet / the machinery in the prose
        if not cat:
            kind, found = hygiene.problem(task, result)                                            # JSON, codes, 'the player'
            if kind: reason = ...
            elif not phantom_sent and attempt < retries:                                           # :392-401
                if task in hygiene.NARRATOR: _count("told", counted)
                ghost = phantoms.found(task, " ".join(hygiene.prose_of(result)), str(messages[1]["content"]))
                if ghost: reason, phantom_sent = phantoms.reason(ghost), True; _count("phantom", counted)
        if cat: reason = ...                                                                       # + refusals.note("guarded", ...)
if not reason and not purse_sent and attempt < retries:                                            # :407-412
    miss = purse.found(task, " ".join(hygiene.prose_of(result)))
    if miss: reason, purse_sent = miss, True; _count("purse", counted)
# stiff speech :416-423 (speaking replies only, not on the relaxed try, `if budget.room_for_passage()`)
# name asked of the speaker :424-426 (once)
checks = (validation_context or {}).get("passage_check")                                           # :429-433
if checks: passage_rows, correction = passage_checks.inspect(result, checks, attempt < retries, passage_sent, reason)
if not reason:  -> log, mend dashes (f396) and names (f412), _tally(task, True, attempt + 1), return result    # :434-455
last_error = LLMError(reason)
...
if said and said[-1] == reason: break                                                              # :469 same complaint twice: stop
said.append(reason)
messages = messages[:2] + [{"role": "assistant", "content": raw},
    {"role": "user", "content": f"That answer was rejected: {reason}\n{AGAIN or 'Fix this and respond again with the complete JSON.'}"}]   # :472-475
```
Order inside one attempt: (1) escapes mended; (2) speech checks (bracket, instruction-lift, `truth.check_speech`) if the schema has `spoken`; (3) content guard: alien script, machinery words (`hygiene.problem`), then creatures not here (`phantoms.found`, engine/phantoms.py, narrator tasks only because `hygiene.NARRATOR` = narrate, combat_opening, combat_narrate, combat_aftermath, dialogue_frame, moment, road_event, data/rules/hygiene.yaml:13); (4) coin (`purse.found`); (5) stiff speech; (6) the speaker's name; (7) `passage_checks.inspect` (evidence checks given by the caller in `validation_context["passage_check"]`, used by combat position and arrival people; one shared retry; decisions clear / counted / retry / second_stands / no_retry / rejected_elsewhere, passage_checks.py:6-41). The first reason found wins ("first reason only"); `if not reason` guards each later check. `engine/voice_rules.py` and `engine/outcome_prose.py` are NOT in the gateway: they run in `_narrate_now`/`fresh` (below).
Send-backs: each of phantom, coin, stiff speech, name, passage checks is sent back at most once per call (flags `phantom_sent`, `purse_sent`, `stiff_sent`, `name_sent`, `passage_sent`, gateway.py:262-267) and only when `attempt < retries`; on the second answer that check is skipped, so that answer stands ("a second ... is taken, so the telling is never lost", engine/phantoms.py docstring). Guard, hygiene, speech-bracket/lift/check_speech and schema failures have no once-flag: up to 3 tries, and the loop stops early if the same reason comes twice (:469).
If every try fails: `_tally(task, False, ...)`, `LLMError("{task}: no valid response after N attempts")` raised (:477-483). In `generate` this triggers the relaxed retry (if given) and `refusals.note(...)`; the exception rolls back the passage operation (world.py `operation()` `except LLMError` -> `abandon`), `run_passages` shows the stand-in (`show_standin`, world.py:2056) and `line_untold`/`_op.present(op.id, "stand_in")` (:2049-2053).
Logged or counted: `CHECKED` counts told/phantom/spoken/stiff/purse/bracketed once per call (gateway.py:76, `_count` :156-163); `_tally` per task (calls, failed, attempts), `OUTCOMES` (:172-181); `_log` every attempt with its reason and `audit.record`; `FALLBACKS`; `refusals.note("guarded"|"request_refused"|"model_down"|"bad_answer")`; `budget.charge` for every attempt, a rejected draft too (:307); turn log `rewrites` via `turnlog.rewrite` (engine/turnlog.py:239).

`fresh` (scenes/voice.py:90-152), the rest of the story, quoted in outline:
```python
result = generate(task, system, request, schema, temperature=..., max_tokens=..., validation_context=context)
parts = []
hits = stale_phrases(text, recent)           # 5-word shingles from the last 4 passages, plus STALE phrases
lean = _worn.leaned_on(text, worn or [])     # two or more worn-out words
spoken = invented_speech(text, said)         # a quoted line that is not the player's
conflict = outcome_feedback(text) if outcome_feedback else ""   # "CONTRADICTED THE GAME RESULT: ..."
if not parts: return result
... redo = generate(..., request + nudge, ..., temperature=min(1.1, temperature + 0.1), _quiet=True)   # ONE rewrite
except LLMError: turnlog.rewrite(task, why, "stand_in" if conflict else "draft", "failed"); return result
if outcome_feedback and outcome_feedback(now):
    turnlog.rewrite(task, why, "stand_in" if conflict else "draft", "rewrite contradicts the outcome")
    return redo if conflict else result
(rn, rs), (dn, ds) = _marked(now), _marked(text)
if rn < dn or rs < ds: turnlog.rewrite(task, why, "draft"); return result
turnlog.rewrite(task, why, "rewrite"); return redo
```
`outcome_feedback` as built in `_narrate_now` (world.py:4653-4654): `observed.feedback(draft) or (voice_rules.NOTHING if scoped_strict and voice_rules.contradicts_nothing(draft) else "")`.
After `fresh`, in `_narrate_now`: `shown = self.unnamed(result.text)`; `if self.show_conflict(observed, shown): return` (:4665-4666): when `observed.conflict(shown)` still holds (the rewrite failed to mend it), the passage is NOT shown; instead `show_conflict` (:4587-4606) prints: for an encounter conflict the observation line; for a lock conflict a note "{Lock} is locked."; for a transfer conflict `console.narrate(voice_rules.ATTEMPT_ONLY)` only when `not facts.untold`; then `failures.stood_lines(facts.untold, rng)` as narrated lines. Then the `NOTHING` guard (:4667-4679), see below.

`scenes/voice.py fresh` signature quoted above (voice.py:90-92):
`def fresh(task, system, request, schema, recent, fields=("text",), temperature=0.9, max_tokens=None, context=None, worn=None, said=None, outcome_feedback=None)`.

`engine/voice_rules.py` (lines 182-195):
```python
NOTHING = ("RESULT: nothing was gained, found, changed or finished - the purse, pack and skills are exactly as they were. "
           "Narrate only the attempt, and mention no object, amount or outcome beyond what is stated here.")
ATTEMPT_ONLY = "You make the attempt, but nothing comes of it."
_MONEY = re.compile(r"\b(coins?|gold|silver|copper|purse|pouch|fortune|riches|wealth)\b", re.I)
_GAIN = re.compile(r"\b(heav\w*|weigh\w*|fill\w*|swell\w*|clink\w*|jingl\w*|bulg\w*|spill\w*|pour\w*|appear\w*|materiali[sz]\w*|conjur\w*|"
                   r"blessing|settles? (?:into|in)|lands? in)\b", re.I)
_DONE = re.compile(r"\b(finished|completed|all done|in a blur|in a single (?:heartbeat|instant|moment|breath)|vanished|"
                   r"hundred (?:tasks|jobs)|every (?:task|job))\b", re.I)
_MADE = re.compile(r"\b(torch(?:es)? (?:burn|flare|appear|spring|blaze)|twist\w* (?:\w+ ){0,3}into|conjur\w*|summon\w*)\b", re.I)
def contradicts_nothing(text: str) -> bool:
    return bool((_MONEY.search(text) and _GAIN.search(text)) or _DONE.search(text) or _MADE.search(text))
```
Used at world.py:4622 (`strict = voice_rules.NOTHING in event`; only scenes/law_actions.py:216 and :224 put NOTHING in an event), 4653-4654 and 4667-4679: when not an outcome and strict and the draft contradicts nothing: unless `scoped_strict` (there are failed locks or transfers on record) one rewrite via `generate(... "YOUR DRAFT CLAIMED SOMETHING WAS GAINED, MADE OR FINISHED. Nothing was. Rewrite it so the player only tries ...", temperature=0.2)`; if the result still contradicts, `shown = voice_rules.ATTEMPT_ONLY`.

`engine/purse.py found` (:89-97):
```python
def found(task: str, text: str) -> str:
    """The reason a narrator's passage is sent back for coin told moving in a line in which none moved, or ''."""
    from engine import hygiene
    if task not in hygiene.NARRATOR:
        return ""
    moved = reading()
    if moved is None or any(moved):                # coin that moved either way, read from the rows: the engine's to tell
        return ""
    kind = claimed(text)
    return P["reasons"][kind] if kind else ""
```
`reading()` (:35) = what came and what left in the input so far (copper), from `ledger.this_turn()` via `flows` (:68-77; rows of kinds named in data/rules/purse.yaml `whys`). `claimed` (:80) reads a sentence for coin coming to ("gain") or leaving ("spend") the player with patterns from data/rules/purse.yaml.

`engine/outcome_prose.py` (176 lines, whole):
- Purpose (docstring, c102): claims in a passage about a particular lock or a failed item transfer, checked against this character's outcomes. Also carries an encounter observation (engine/encounter_prose.py).
- `read(ws, actor_id, site) -> Facts` (outcome_prose.py:121-176). Reads: the place's locks (closed ones); `ledger.this_turn()` rows of kind `failed`/`refused` with `of == actor_id` (their `after` has lock_id, item or ware, and `step` in pick_up/steal/buy = "in", give/drop/sell = "out" -> `transfers` the passage may not claim); rows with `passage_only` and `facts` and not told (-> `untold`); `op.transfers` of `ws.line_ops` and the open operation (`flow == "left"` makes an "in" denial; other flows are `succeeded` and cancel a matching denial; a succeeded row not yet told is added to `untold`); the character's held items; `encounter_prose.read(...)`.
- `Facts` (dataclass :27-39) holds closed, failed_locks, transfers, held, untold, aliases, encounter, encounter_rows, arrived.
- Patterns: `_TRANSFER` (you + take/give/hand/pass/drop/sell/slip/put/stow + object), `_POSSESSION` ("X is in your pack"), `_CONTENTS`, `_OPEN` (opens, unlocks, springs open), `_OPEN_CONTAINER`, `_UNSETTLED` (if/unless/could/not/try to ... skip a clause), sentences split on `.!?;`, clauses on but/as/while.
- Returns: `Facts.conflict(text)` -> (direction, name) or None; `Facts.feedback(text)` -> a sentence for the rewrite ("X is still locked. Do not open it or reveal its contents." / "The player did not obtain X. Keep it out of this transfer." / "The player did not give up X. Do not describe it changing hands." or an encounter reason); `contradicts(text)`; `visible_passage`; `mark_encounter_told`.
- Called at: scenes/world.py:493 (combat opening, `observed`), :4648 (`_narrate_now`); consumed by `fresh` through `outcome_feedback` (world.py:532, 4653) and by `show_conflict` (:4587).

## 6. Endings

Marks. `shown` and `stand_in` are the `how` of `engine.operation.present(op_id, how)` (operation.py:148-152): a list `{"op": id, "how": shown | stand_in | recovered}` taken by the recorder; there is no `result_alone`.
- `shown`: world.py:1854 `_op.present(op.id, "shown")` right after `release` at an operation's commit.
- `stand_in`: world.py:2053 (a queued passage that did not commit) and :2778 (the line's own passage); `recovered`: :1263.
Stand-in code, world.py:2043-2054 (passage queued by `mark_passage`):
```python
op, _ = self.asked_operation(kind, self.last_text, tell)
self.halted = halted
if op.state != "committed":
    if op in self.line_failed:
        self.line_failed.remove(op)
    self.line_untold.append(op)                        # the rows it took to tell are untold again: the rollback's
    lines = standin(self.rng) if standin else []
    lines = [lines] if isinstance(lines, str) else lines
    self.show_standin(op, lines, observation=...)
    _op.present(op.id, "stand_in")
self.show_after(entry)
```
and the line's passage, world.py:2772-2780:
```python
if op.state != "committed":
    self.line_failed.remove(op)
    self.line_untold.append(op)
    self.show_standin(op, self.line_standin(self.rng))
    self.pending = []
    _op.present(op.id, "stand_in")
```
What the stand-in prints: `stood_standin` (world.py:2066-2072): one plain line per untold ledger row that has `facts` (`failures.stood_lines`, engine/failures.py:84-95, lists in data/rules/failures.yaml `stood:` by row kind, e.g. gained: "You now have {what} in your pack."), marking those rows told; if none, `failures.stood_any`. For the line's own passage `line_standin` (:2545-2550) returns [] when a step also failed and nothing is untold (the "part" line then speaks). Round: `failures.round_stood`; aftermath: `failures.victory_stood`; goddess: `failures.goddess_silent`.
Other endings with no passage: `show_conflict` (section 5) and the ActionOutcome fallback: `trade_narration.read_candidates` (scenes/trade_narration.py:359-380; checks amounts, parties, custody by `checkable` :318-356, then a second model call `read_trade_passage` with `retries=0`) -> if not accepted, `shown = gesture + trade_narration.receipt_with_rows(event, rows, rng)` (world.py:4638-4640), i.e. the engine's receipt (`event.public`, second person, data/rules/inventory.yaml:17-29) plus plain lines for untold rows, shown with `console.narrate`. Only reachable when `bind_typed_trades` / `verify_purchase_authority` are on (both false, data/rules/inventory.yaml:12,14).
Turn log row (engine/turnlog.py): `record()` (:61-72) makes the row `{time, actor, turn, handled_by, text, place, ...fields}` (an interpreted line adds raw/final plan, audit, repairs, interpreter calls, agreements, `handled` world.py:3242); `end()` (:109-173) updates the LAST row with: `started`, `turn_seconds`, `shown` (list of `{kind, text}`: narration, speech, note, wait, ledger, numbers, inventory; SHOWN_KINDS :36), `deeds`, `rewrites` (`{task, why, shown: draft|rewrite|stand_in, cause?}`), `observations`, `stood` ("all" | "part" | "none"), `stand_in` (True when `line_untold` is not empty, world.py:1638), `world_failed`, `ops` (`line_record`, world.py:2536: `{id, kind, index, state: stood | rolled_back | stand_in}`), `recovered`, `budget_seconds`, `required_seconds`, `deferred`, `dropped`, `stand_ins` (kinds of ops told by stand-in), `rolled_back`, `model_failed`, `crashed`, `let_go`, `kept`. Also fields `failure`/`crash` (close_input :1630-1660). File path: config.TURN_LOG_PATH "logs/turns.jsonl" (config.py:80).
`first_result` and `first_result_by` EXIST in THE TREE but are NOT in turns.jsonl: they are the night harness's row fields, filled by `turnlog.result_fields(since, actor)` (engine/turnlog.py:221-231) at tools/nightrun.py:230; the stamp itself is `result_shown` (turnlog.py:188-202, called from `release` world.py:1951,1957 for the player's own operations): the first of note/ledger/combat_numbers/combat_panel/legendary_reveal/combat_state (`RESULTS` :42-43) shown before any prose; `first_result_by` is that name, or `pane_drawn`/`pane_handed` for the pane.

## 7. `budget.room_for_passage()`

engine/budget.py:271-277:
```python
def room_for_passage() -> bool:
    b = actor.registers().budget
    if b is None or not b.mine():
        return True
    return b.remaining() >= b.floor + b.reserve
```
`remaining()` = `limit - margin - spent` (budget.py:136-137); data/rules/budget.yaml:11-14: limit 60 s, margin 5, floor 8, reserve 20 (so room needs at least 28 s left after the 5 s margin... i.e. `60 - 5 - spent >= 28`). `spent` accumulates estimated seconds charged per attempt by `charge` (budget.py:161-173, from prompt chars and answer chars, the card's profile); the budget opens at `new_input` (world.py:1703) and closes at the end of `input` (world.py:1472 `budget.close(stand_ins=...)`); `passage_shown()` (budget.py:280) drops the reserve for optional calls after the required passage. Used at gateway.py:418 (stiff speech) and llm/passage_checks.py:25. `allow` (budget.py:139-158) refuses a required call below the floor (BudgetSpent, an LLMError) and defers/drops optional ones.

## 8. Rows that record a result (ledger kinds, engine/ledger.py:23-48, and `operation.transfer`)

Fields common to a row: `kind`, optional `facts` (string labels for stand-in lines), `op` (operation id, set by `ledger.add` ledger.py:84-100), `told` (set when handed to the narrator or a stand-in), `say` (the engine's sentence for the narrator, not shown to the player). Writers (grep `ledger.add(`):
- `gained` "a thing now in the player's pack": scenes/inventory_actions.py:75 `ledger.add("gained", item=uid, [lots, quantities], say="{label} is in the player's pack now.")`. No `of`, no console line.
- `left` "a thing left lying here": inventory_actions.py:83 (no room; say "... is LEFT LYING here: there was no room in the player's pack. Never show it taken, pocketed or carried."), :447 (a carried object set down). No `of`.
- `carried` "a thing in the world the player carries in hand": inventory_actions.py:426, engine/physical_placement.py:383 (say "The player carries X now, in hand.").
- `paid` / `received` / `given` (coin): ONLY through `purse.move` (engine/purse.py:123-165): `ledger.add(kind, facts, amount=abs(amount), why=why, of=character.id, say=...)`; kind from data/rules/purse.yaml `whys` (price/bribe/fee/fine/bail/upkeep/loss -> paid; gift -> given; sale/wage/loot/reward/tips/find/theft -> received; wager both). Default say "The player has received/paid {amount}{who}: {why}. It is settled.", callers give their own (buy: "The player has paid {seller} for {ware}; it is settled." with facts who/amount/what, shop_actions.py:~300; sale: "{buyer} has bought {what} from the player and paid for {them}; it is settled.", shop_actions.py:534).
- `given` (goods): inventory_actions.py:816 (to a hire; `receipt` fields, say "The player has handed {first} {what}..."), :1078 (to a person, `of=who`, `to`, `item`, `count`, `lots`, say "The player gave X to Y.", `told=True` already when `_compound`), guild_actions.py:733.
- `refused`: world.py:2866 (fields `step, what, why, after, of, visible_to?`, say "NOT DONE, never show it done: ..."). `failed`: world.py:2893 (`step, what, why, after, of`; no say). `not_done`: world.py:3698 (`steps`, say "NOT DONE this turn, never show them done: ...").
- `made`: engine/features.py:335, engine/ruling.py:311, :344 (say "X is real now"/"X is here: ..."). `changed`: engine/features.py:240, engine/object_work.py:78, engine/world_improv.py:331, scenes/physical_request.py:326. `moved`: scenes/field_actions.py:146, scenes/part_actions.py:787. `found`: part_actions.py:895, :936, :1030; road_actions.py:644; camp_actions.py:524; encounter_watch.py:78,195,252; hunt_actions.py:25; world.py:6592. `hurt`: engine/act.py:560, part_actions.py:822. `closed`: part_actions.py:769. `took`: guild_actions.py:510 (`passage_only=True`), :846. `arrived`: engine/court.py:137, engine/matters.py:370. `happened`: matters.py:303, observation_answers.py:357, check_actions.py:135, world.py:5539, 6858 and others. `departed`: road_actions.py:760. `tended`: party_actions.py:1192, :1230. `worked`, `gathered`, `ended`, `end`: declared; no `ledger.add("<kind>"` found by grep.
- `passage_only` rows: a field, not a kind; `untold_deeds()` (ledger.py:163) returns their says; `outcome_prose.read` collects them.
`operation.transfer(actor_id, flow, name, row=None)` (engine/operation.py:188-191): appends `(actor_id, flow, name, row)` to `op.transfers` (in memory, "for its turn's narration only", not saved). Flows: "in", "out", "left". Writers: inventory_actions.py:77 (in, with the `gained` row), :85 (left), :427 (in, `carried` row), :446 (out, object set down), :468 (out, drop), :814 (out, give to a hire), :945 (out, key item delivered), :1074 (out, give goods); shop_actions.py:528 (out, sale); engine/deed_marks.py:180 (out); engine/physical_placement.py:384 (in, row), :392 (out); scenes/law_actions.py:200 (in). Only "in"/"left" carry a row, and only some. Consumed by `outcome_prose.read` (above).
Does a sale write a row for the goods that left? No ledger row; an in-memory `op.transfers` entry ("out", label, row None) at shop_actions.py:528; the coin has a `received` row.
Does a kill in a fight write a row that names the fighter? No. scenes/combat_scene.py, services/fight.py and engine/combat.py contain no `ledger.add(`. Kills are: `combat.tell(fight, text)` appended to `fight.story` (engine/combat.py:615-626, the events the round's narrator is given), the `CreatureKilled` deed event (engine/domain_events.py:233-244, `ledger_row()` is for engine/deeds.py not engine/ledger), `FightEnded(dead=..)` published at services/fight.py:989, and `console.ledger("Victory. +XP")` text (combat_scene.py:1658). The aftermath prompt takes the dead as arguments (`aftermath_now(dead, ...)`, combat_scene.py:1763).

## 9. A fight round (combat_scene.py)

1. A typed line in a fight reaches `CombatScene.turn(text, forced=None, who="")` (combat_scene.py:858) via `take_fight_line`; it reads the intent, then `outcome = self.service.round(f, action)` (:1102; the engine decides every number; services/fight.py).
2. Notes of the round: `for note in outcome.notes: console.note(note)` (:1105-1106); a refused move returns (`outcome.kind == "refused"`, :1108); words are a free action (`talked`, :1160).
3. `self.narrate_round(text, *view)` (:1116, def :1291) queues the telling: `ws.mark_passage("round", lambda: self.narrate_round_now(...), failures.round_stood)` (:1304-1306). The round's committed events are `f.story` (the narrator's "events", each with a `[hN]` blow tag, engine/combat.py:615-626), blows are `f.hits` (each with `tag`, `figure`).
4. After the marker, in the same operation: `self.sync_player()`, party reactions (:1117-1122), and then `self.show()` (:1129, def :561): `console.combat_state(data)` (the window's pane; terminal fallback `console.combat_panel(lines)` :602), or `finish()` (:1496) if the fight is over; `finish` calls `console.combat_state(self.pane_data())` then `console.combat_state(None)` (:1509-1510).
5. Order shown (release, world.py:1934-1962, FIRST/REVEAL at :1709-1710): the round's notes (before the marker) at once; the pane state (`combat_state`) at once even though it came after the marker, so the pane shows the committed round before the passage is told; the terminal's `combat_panel` lines and anything else after the marker wait behind the passage; a fight's opening ("opening" marker) is told before its pane shows (REVEAL); the close of the pane (None) keeps its place after the last blow's telling.
6. The passage: `narrate_round_now` (:1308-1337): returns without asking when `f.story` is empty (:1313); else `fresh("combat_narrate", cp.NARRATE_SYSTEM, cp.narrate_request(..., events, ...), Narration, recent, ..., said=text, context={"passage_check": evidence.check} if evidence)`; then `place_figures(result.text, untold hits, windowed, events)` replaces each `[hN]` tag with the figure, puts back a missing tag on its sentence and appends any left over (:103-125, 1330); `console.narrate(text_out)`; then, in a terminal with numbers on, `console.combat_numbers(f.log)` (:1333-1334). So: pane, passage with figures inside it, list of hits last (terminal).
7. A passage that cannot be written: `failures.round_stood` stands in, "the numbers carrying the blows".
8. A won fight: `victory()` (:1598): coins and loot are committed with the round; `mark_passage("naming", ...)` (:1655) for named finds ("Found: ..." ledger at :1748 inside it) and `mark_passage("aftermath", aftermath_now, failures.victory_stood)` (:1656), then `console.ledger("Victory. +N XP...")` (:1658), which therefore waits behind the aftermath passage.

## 10. Whose is it

By character id: `self.acting` (world.py:196-200, `actor.actor_of(self).character_id`); `self.player_of(id)`. By id in the path: `turn` (`self.acting` throughout), `take_up_acts`, `execute_deed` (`self.acting`), `run_step`, `refuse` -> `refuse_for(actor_id)` (rows carry `of=actor_id`), `failed(actor_id, ...)`, `_narrate_now` (`outcome_prose.read(self, self.acting, site)`, `self.player_of(self.acting).location`), `outcome_prose.read(ws, actor_id, site)` (filters rows by `of == actor_id`, `op.transfers` by `who == actor_id`), `operation.transfer(actor_id, ...)`, `purse.move(character, ...)` (`of=character.id`), `finish_sale` (coin through `self.player_of(self.acting).character`), `settle_sale(seller_id, ...)`, `give_goods(... who ...)` (`of=who`), `take_object`/`drop_object` (`self.acting`), `ask_next` (`self.acting`), `typed_market.handle(self, self.acting, ...)`, `turnlog._head` (`actor.who()`), registers (`ledger`, budget, turn log rows, first_result) are per actor (`actor.registers()`, engine/actor.py:419-422).
Still reads `self.player`: it is a property that returns `actor.actor_of(self).player` (world.py:202-206), i.e. the acting character's record, not a fixed first player; but code that says `self.player` is not explicit about it. Counts of the literal `self.player` vs `self.acting`: world.py 176 vs 290, inventory_actions.py 48 vs 64, shop_actions.py 14 vs 44, combat_scene.py 0 vs 3 (it uses `self.ws.acting`). Examples that still say `self.player`: `buy_ware` (shop_actions.py:233 `c = self.player.character`, :344), `buy_stock_item` (:380), `on_pick_up` (inventory_actions.py:482, 496-498), `to_pack` (`self.pack` -> `self.player.character.inventory`, :57-58; `self.player.location` :79), `place_passage_request` (world.py:4529 `self.player.location`, 4538), `turn_ticks` `self.store.save_player(self.player)` (:2832), `finish_sale` (`self.player.location`, :537; `self.store.save_player(self.player)` :539), `console.ledger("Gave ... Purse: ...")` handlers via `c = self.player.character`.
Rows with no `of` field: `gained`, `left`, `carried`, `made`, `found` (most), `changed`: so they belong to the actor only through the actor's own registers and `op.actor` (operation.py:~47 `actor` field), not through a field on the row. `refused`/`failed`/`paid`/`received`/`given` (coin) carry `of`.
Turn-level state that is not per character: `self.pending`, `self.buffering`, `self.passages`, `self.waiting`, `self.halted`, `self.step`, `self.line_ops` are scene attributes (world.py:128-148), shared by whoever acts.

## Not read or not verified

- Whole files not read end to end: scenes/world.py (7052 lines; read 1395-1660, 1726-2150, 2516-2545, 2645-2925, 3242-3345, 3636-3915, 4184-4260, 4488-4700, 6253-6282, 6642-6730), scenes/inventory_actions.py, scenes/shop_actions.py (pane and `buy_selection` 560-768 not read), llm/gateway.py (read 184-483; not 1-183 beyond the helper heads, nor 486-610), scenes/combat_scene.py (read only 555-606, 858-870, 1085-1180, 1291-1345, 1496-1515, 1598-1660, 1735-1790 partly).
- Not read: `understand()` body (world.py:3394-3700) beyond its tail; `audit_plan`; `engine/hygiene.py` (`problem`, `stiff_speech`), `engine/guard.py`, `engine/phantoms.py` past line 80 (found/reason), `engine/truth.py check_speech`, `engine/encounter_prose.py`, `llm/backend.py`, `engine/asked.py`, `services/fight.py`.
- The bribe branch (inventory_actions.py:718) tail and whether it narrates; hand-in narration after `guild_actions.py` :754; `on_talk` as the telling of gifts (:597, :959, :1083).
- That `refuse`-less on_attack/on_haggle/on_forage cases are complete: other `on_*` in world.py (move, look, search, wait, ability, other, explore) were only return-scanned.
- Test coverage claims (guard tests for refusals, a test listing handlers that print after the passage) not searched in tools/sim.
- The plan's "ruling told a kill" path (engine/act.py, engine/ruling.py) not read.
- 3 claims of the old plan dropped as unconfirmed (see section 0).
- Surprises noted inline: (a) "Victory" ledger line waits behind the aftermath passage; (b) the unaffordable purchase now writes a private `refused` row but still prints nothing; (c) single-step lines get one passage per `narrate` call, multi-step lines one passage for the line, so "one passage per step" is false for plans longer than 1; (d) `show_conflict` already withholds a passage and prints stand-in lines in one case (transfer/lock/encounter conflict).
