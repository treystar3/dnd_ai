# f1001 as built: what the sister features code against (read after your brief; where they differ, THIS page is the code's truth)

Module `engine/lasting.py`, data `data/rules/lasting.yaml` (loaded once as `lasting.L`), lifecycle kind `fact` (`standing` to `ended`).

```
enabled() -> bool                                   # lasting.L["enabled"], false as shipped
leave(ws, actor_id, *, on, at, what, things=(), coin=0, shuts=False, secret=False, called="", rough=False, source=None) -> Entity
end(ws, actor_id, fact, *, things="taken", why="") -> list[dict]      # "taken": to this character; "left": lies where it was
take(ws, actor_id, fact, ref) -> holding.Transfer                     # one held thing out; a fact that then holds nothing ends
fade(ws, actor_id, place, *, keep="") -> list[dict]                   # caps, the 60 days, facts on things or people that are gone
here(store, place, viewer_id, minute=None, people=None) -> list       # standing facts this viewer perceives, oldest first
on(store, ref) -> list ; shuts(store, part_ref) -> Entity | None      # shuts() ignores secrecy: a shut way is shut to everyone
held(store, place, viewer_id, people=None) -> list[holding.Ref]       # things (never coin) facts here hold, store "kept"
refs(store, fact) -> list[holding.Ref] ; standing(store, fact_or_ref) -> Entity | None ; place_of(store, fact) -> str
lines(ws, viewer_id, to) -> list[(code, fact_ref, line)]              # to in ("ruling", "narrator", "speaker"); code "k1"...
Refused(ValueError) with .reason, a key of lasting.REASONS            # not_held, coin, not_here, empty, too_long, dash, machinery, gone, unknown
```

The row (`core.models.Entity`): `kind "fact"`, `state`, `place` (the place id, or `npc:<id>` for a fact on a person: it goes where they
go, so ask `place_of`), `owner` (the character who left it), `since`, `name` (what it is on, in words), `links {"on": ref}`, `data`
{`what`, `at`, `shuts`, `secret`, `called`, `rough`, `items`, `things`, `coin`, `known` [character ids], `seen` [npc ids present when it
was made], `made_at`, `source` {op, and whatever the caller passed: reads, line}}.

What the builder of f1001 learned, in their words:
- `on` must be where the acting character is: `feature:...` or `object:...` at their place, `npc:<id>` present, or `place:<their place>`.
  Anything else is `Refused("not_here")`.
- Every writer (`leave`, `end`, `take`, `fade`) needs the acting character's bound operation (`holding.require_operation`). Catch
  `Refused` INSIDE the operation and tell it in the world's voice, or the whole operation rolls back.
- A `holding.Ref`'s `n` is how many of a stack stay; it defaults to all of the lot, so pass `dataclasses.replace(ref, n=1)` for one.
- The store `hand` is loose things carried; an equipped weapon is `worn`. A held ITEM comes back to the pack, never to its slot; a
  loose THING comes back to the hand. What does not fit is left lying where the fact was.
- `held()` never lists coin; coin comes back only through `end(..., things="taken")`. Coin a fact lets go of (`things="left"`, a cap)
  becomes one "Loose coin lies here." fact at the place (`data.loose`), which anyone there can end and take.
- `shuts()` ignores secrecy, so refusing with a secret fact's sentence would leak it: whoever is stopped by it must learn of it
  (their id into `known`) in the same operation, and `lasting.py` is the one module that writes a fact.
- Moving a loose thing a fact is ON does not end the fact until `fade` runs: `objects.displace` needs a hook (f1003).
- `leave` declares a `changed` result whose `say` is the fact's sentence (the narrator's list of what the game did this turn gets
  it), with a player line only when a thing or coin moved (the mover's and the purse's receipts). `_finish` declares "No longer so:
  <sentence>" when a fact ends and the actor is told.
- `lines(..., "speaker")` leaves out secrets and who left what. `lines(..., "narrator")` gives them marked. The line is
  "<where>: <sentence> [holds X; shuts the way; secret, known to you; left by you]".
- Let-go items (a cap, `things="left"`) lie on the ground as set-down things and vanish after 3 days like any other.
- Not looked at: leaving a worn weapon during a fight.

Receipts a player reads (data; the owner has not read them yet): `moves.yaml` routes for `kept` ("Left at {where}: {what}.", "Back in
the pack: {what}.", "Back in hand: {what}.", "Left lying here: {what}.", "Left lying at {where}: {what}."); `lasting.yaml receipts`
("Put by: {amount}.", "Back in your purse: {amount}.", "Left lying here: {amount}.", "Left lying at {where}: {amount}.").

The kept recordings were re-stamped for f1001's data edits (data key only). ANY further edit under `data/` moves the key again:
do not re-stamp in your worktree; the main session does it once after merging.

---

## After the review fix (commit 915c09b, and the integration branch `integ-leaves`): what changed, signatures unchanged

- THE RULE: a fact that holds something or shuts a way never ends by age, and no count unbars a way, tells a secret or loses a thing.
  Past a count the oldest facts that hold and shut nothing end (secrets last); then the oldest that hold something are FOLDED: their
  sentence ends and their things stay in that place's HEAP until someone takes them.
- THE HEAP: what a fact lets go of (`end(..., things="left")`, a fold by count, what does not fit a taker's pack, what stood on a person
  who left the world) is never put on the ground's 3-day clock. It lies at the place in a standing fact marked `data.loose` (name "the
  loose things"), one open heap a place, and one hidden heap for each set of characters who share a secret. A heap holds items, loose
  things and coin; `held(store, place, viewer_id)` lists its things beside every other fact's, `take` takes one out, `end(...,
  things="taken")` takes all of it (coin too). A heap that holds nothing ends. `end(..., things="left")` on the open heap does nothing.
- The mover's routes `kept` to `ground` and `kept` to `lying` are GONE: a thing leaves a fact only to a character (`take`, `end` taken)
  or to a heap. Use `take` or `end`, never `holding.move` out of `kept` yourself.
- A person leaving the world: `person_gone(store, npc_id, last_place)`, called from the one writer of a person's row
  (`storage/campaign.py save_npc`).
- `lasting.sentence(text, need=True)` is public (was `_sentence`): the words a fact may keep, or `Refused`.
- Lines a player reads now: `moves.yaml` "Left at {where}: {what}.", "Back in the pack: {what}.", "Back in hand: {what}."; `lasting.yaml
  receipts` "Put by: {amount}.", "Back in your purse: {amount}.", "Left lying here: {what}.", "Now lying loose here: {what}.", "Still
  hidden here: {what}."
- f1004 (merged on `integ-leaves`) added readers at the end of the readers section: `told(ws, viewer_id, to)` for the narrator and the
  reader, `told_person(ws, npc, facing)` for a person speaking, `knowledge(fact)`, `memory_key(ref)`; and the `told:` block of
  `lasting.yaml`. f1002 (merged) calls `leave` and `end` from `engine/act.py` (`_stand`).
