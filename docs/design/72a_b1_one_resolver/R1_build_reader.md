# R1: the first fresh build reader of doc 72a

An Opus reader who had seen nothing of the project. It was given the document as frozen after `FC_B1c` (sha256
`086546c8...`), `FACTS.md`, and the code; it was told not to read `CHECKS.md` or the fact checks. It was asked: could
you build this as written, and if not, why not. Its report, as it gave it:

---

Verdict: Buildable with small fixes. The module, the tests and the fence can be built from the text. The comparison
tool cannot (must-fix 1).

MUST-FIX

1. Section 5, the comparison tool, is not specified well enough to build.
   - "Each kept recording" is not named. The tree has three: data/replay/sessions/stub_short, stub_party and
     stub_fight (tools/rerun.py:37, 51). The only way to "build the character as it stood" at each turn is to replay
     the game (rerun.replay, tools/rerun.py:367). That writes a scratch save, which sits badly with "read-only", and
     the text names no hook point.
   - "In the order the step's own handler asks them" and "the stores that handler reads" need a table from each
     intent kind to its finder order and its stores. The 57 call sites are spread over 13 files (FACTS 2). Only
     on_drop's order is given (FACTS 8; scenes/inventory_actions.py:451-473).
   - "Each save handed to it" (what form?) and "each name the character held" (is every held name also typed as a
     phrase?) are undefined.
   - Smallest fix: take the tool out of B1 and into the first move build. Or name the recordings, say "replay with
     rerun.replay and a hook before on_<kind>", and give the kind-to-stores-and-order table.

SHOULD-FIX

1. Section 2, lines 96-98, and section 3, `reach(ws, actor, among)`. The 630 fence only inspects functions with a
   parameter named actor_id, char_id or character_id (tools/sim/acting_character_630_test.py:137). A parameter called
   `actor` puts reach outside the fence the text says guards it. Fix: name it `actor_id`.
2. Section 6 says a test with a second character must wait. It need not: simlib.stood_beside (simlib.py:1128) stands
   a second record behind player_of, and the 630 test uses it (lines 55-76). Add a row: reach(ws, "another",
   ["pack","hand","ground","lying"]) lists that character's things and place. That row would also expose design
   concern 1.
3. Section 7, `assert count <= CENSUS`. The project's ratchets also fail when a count falls and the constant is not
   lowered ("a count that fell is lowered here", 630 test:152-153, 206-209). With <= alone, a move that lowers the
   count without lowering CENSUS leaves room for a new finder call to slip back in. Fix: assert equality, or add the
   second check.
4. Section 6, row 2. "By quests.plural" on a whole name gives "potion of healings" (engine/quests.py:134-144). The
   173 count comes from the script's plural_name: pluralise the head before " of ", and skip names already ending in
   "s" (FACTS, script lines 519-521). Name that helper.
5. Section 3, `words`. SMALL is checked against the raw word, before stem. So inflected verbs and pronouns survive:
   "picks" becomes key "pick", which is inside "pickaxe". "He picks up the stone" with a pickaxe in hand picks the
   pickaxe in loose mode. The row "pick up the stone does not match a pickaxe" passes only because the line uses the
   bare "pick". Add a test row and decide: also drop words whose stem is in SMALL, or accept it.
6. Section 6, the "reach saves nothing" row. digest(store) reads only saved rows (storage/statehash.py:73). reach
   never saves, so the row cannot fail. The fault it should catch is tidying in memory that a handler later saves.
   Also compare ws.player.model_dump() before and after (with no box run out).
7. Unstated details a builder will guess: the exception reach raises for an unknown store (I would use ValueError,
   as player_of does); whether Ref and Found are frozen dataclasses; the fence test's file name (the project uses
   <name>_<fnum>_test.py).

DESIGN CONCERNS

1. reach("box") calls ws.can_store(). That reads the scene's one player: self.place comes from self.player.location
   (scenes/inventory_actions.py:97-99), guild_perks reads self.player.guild_rank (scenes/guild_actions.py:22-26), and
   box_open reads self.player.field (scenes/field_actions.py:268, 923-928). It also pops a run-out box from memory.
   Once several players share a scene, reach(ws, other, ["box"]) answers for the wrong character, and the 630 fence
   will not see it, because it is a method call, not a ws.player read. This branch will have to be rewritten.
   Building it now from player (player.location's place storage, player.guild_rank, player.field["box"], read without
   popping) costs about the same and removes both faults.
2. Ref.thing is sometimes the live record and sometimes a detached copy: live for pack, worn and box items and key
   items; copies for ground Items rebuilt from a PlaceState that reach throws away (engine/inventory.py:413-417), and
   fresh Entity loads for hand and lying things. A rollback also replaces ws.player (630 test:50), which leaves held
   Refs stale. Later moves should act on (store, id) and re-find. The spec should say that now, so that handlers do
   not mutate Ref.thing.
3. "worn" Refs carry the uid but not the slot. Unequip and swap moves will need the slot from c.equipment (a dict
   keyed by slot, core/models.py:299), so they will have to scan for it.
4. same_lot uses only interchangeable_lots, which needs stack_size > 1 (engine/inventory.py:242). Two identical
   pieces of gear that do not stack, such as two plain longswords (inventory.alike, line 279), will tie and appear in
   `also`. A later "which one did you mean?" prompt would then offer two things nobody can tell apart.
5. When the five unambiguous=True places (all confirmed: compound_turn.py:118, custody_give.py:123,
   custody_return.py:294, inventory_actions.py:991 and 1052) move onto resolve, it will break ties that today refuse:
   the "said in full" and "longer name" steps of the rank decide them. That is a change in behaviour the owner should
   rule on. Section 4 does not list it.

Otherwise resolve is pure and deterministic: set order never affects its result. It is a sound base to move handlers
onto one at a time.

ON QUESTION 4 (is the text false about the code?)

Section 1's table, the 17 words of _STOP (objects.py:25), player_of raising for any other id (world.py:233),
ground_items dropping old things from the loaded copy only, take_object reading objects.here
(inventory_actions.py:402), and the five unambiguous places are all accurate. The only misleading claims are
should-fix 1 (the fence's coverage) and should-fix 2 (that a second-character test must wait).

QUESTIONS FOR THE OWNER

1. Is the comparison tool part of B1? If it is: which recordings, by replay, and with what table of kind to stores
   and finder order?
2. What should reach("box") do for a character other than the scene's own: read that character's own box state, or
   raise? And may it pop a run-out box from memory?
3. Are two identical pieces of gear that do not stack a tie?
4. Should the fence count be pinned exactly, or only capped?

WHAT I DID NOT CHECK

- I ran nothing, so the FACTS counts and the worked cases are unverified.
- I did not read engine/equipment.find, ware_asked, line_census's tracing past its header, or the three tests that
  read tools (audit_log, updates, turn_context_631). Their rules for a new tool file are unknown.
- I did not read built_check_775 or determinism_439 beyond their headers.
- I did not check that items.CATALOG's names for the goods and raw_material bases add no shared word that causes
  wide ties.
