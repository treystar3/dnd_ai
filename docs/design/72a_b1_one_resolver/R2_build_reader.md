# R2: the second fresh build reader of doc 72a

An Opus reader who had seen nothing of the project. It was given the document as it stood after `FC_B1d` (sha256
`57bea15a...`), `FACTS.md`, and the code; it was told not to read `CHECKS.md`, the fact checks or the first reader's
report. It was asked: could you build this as written, and if not, why not. Its report, as it gave it:

---

**Verdict:** Buildable with small fixes.

**Must-fix**

None. Nothing below would stop a competent builder or lead them to build the wrong thing. Each part (`SMALL`, `stem`,
`words`, `Ref`, `Found`, `reach`, `item_ref`, `same_lot`, `resolve`) can be written from section 3 together with the
rehearsal in FACTS.md (lines 308-364), and the two agree line for line. Every function and field the spec names exists
as described: `inventory._stem` at engine/inventory.py:76, `ground_items` at :413, `interchangeable_lots` at :239,
`alike` at :279, `objects.here` and `objects.carried` at engine/objects.py:208 and :221, `player_of` at
scenes/world.py:230, `Character.inventory/equipment/key_items` at core/models.py:299-301, `PlayerState.location` at
storage/campaign.py:89, and `simlib.stood_beside` at simlib.py:1128. Section 7's rule is the script at
FACTS.md:420-448.

**Should-fix**

1. **Test file names (section 2, line 81, against section 7, line 376).** The rule says "a name, the feature's
   number, `_test.py`", but no number is given, and the fence is called `finder_census_test` with no number. The
   builder has to invent one (the tree goes up to 865). Fix: give the fNNN number and both file names.
2. **Plural rule in section 6 (line 339).** The text says "a name that already ends in s is left out". The script
   (FACTS.md:529) leaves a name out when the part before " of " ends in s. These can differ, and the 173 depends on
   the script's version. Fix: "a name whose part before ' of ' already ends in s".
3. **The second-character test (section 6, "reach for a second character").** `stood_beside` deep-copies the player
   (simlib.py:1132), so the copy carries the first character's equipment and key items with the same uids and ids.
   Unless the test clears them, the claim "none of the first's" fails for `worn` and `key`, or the builder quietly
   leaves those stores out. The spec also doesn't say how to put a ground item or a lying object at the other place.
   Fix: say to empty `other.character.equipment` and `key_items`, give them their own things, and set up "elsewhere"
   inside `ws.operation` with `inventory.leave_on_ground` plus `store.save_place`, and with `objects.make` (as
   acting_character_630_test.py:56 does).
4. **"reach changes nothing" can pass without testing anything (section 6).** The fault it names is "a list that
   tidies as it reads", but nothing requires stale data to be present. Fix: require a ground item older than
   `ground_days` and a faded object at the place before the digest is taken.
5. **`Ref` as a "frozen record" (section 3, line 136).** A frozen dataclass hashes and compares every field. `thing`
   is a pydantic model, which can't be hashed and compares by content, so `hash(ref)` raises and two Refs compare
   equal on content. Later builds that keep Refs in sets or dicts will hit this. Fix: say "frozen dataclass; `thing`
   excluded from compare and hash", and make `also` a tuple.
6. **Misleading description of `objects.find` (section 1 table; section 8, line 405).** It doesn't read a
   "description". It reads `e.data["what"]` (engine/objects.py:233); Entity has no description field. Fix: name the
   field.

**Design concerns**

- **A Ref doesn't say whose store it is or where.** Section 3.1 says later moves act "on the store and the id". But
  "pack" plus a uid doesn't name the character, and "ground" plus a uid doesn't name the place. Once several players
  are in one game, a Ref is ambiguous unless the caller passes the actor again. A compound turn that moves between
  `reach` and the act would also point "ground" at the wrong place. `same_lot` compares only `store`, so two
  characters' identical torches would count as one lot. Adding `owner` (actor_id) and `place` to Ref now costs one
  line each and avoids reshaping every caller later.
- **`ws.minutes` is the scene's clock** (scenes/world.py:266, `actor.actor_of(self).clock`), not the named
  character's. That is fine today, but it is the one read in `reach` that isn't through `actor_id`.
- **`reach` reads ground from the database** (`load_place`). This is right only while handlers load, change and save
  a place in one go, as they do today (scenes/inventory_actions.py:466-470). If a later build holds a changed
  PlaceState across steps, `reach` won't see it.
- **Things `resolve` can't do that handlers do today.** `equipment.find` accepts a number for the pack
  (engine/equipment.py:86-89), and `resolve` drops digits entirely. `find(unambiguous=True)` refuses identical gear as
  a tie and `resolve` doesn't (spec section 8 notes this). Both will need a decision when those handlers move. They
  need no change now, but the equip move is not a straight swap.
- **The "-ve" rule creates new keys from common verbs in a whole line** ("give" becomes "gif", "have" becomes "haf",
  "move" becomes "mof"). None of these matches a current item name (I grepped goods, items and materials). But "give"
  is the most common kind in the kept cases, and the guard is only `SMALL`. A test asserting that no stem of
  `SMALL`-like verbs falls inside a name word would catch a future clash.
- **`stem` depends on the private `inventory._stem`**, which `is_good` and others also use. A change made for them
  changes the resolver. The plural test would catch it, so this is acceptable.

**Questions for the owner**

1. What feature number(s) should the two test files use?
2. Should Ref carry the owner and the place now (see above), or is adding them later accepted?
3. Ref equality: by (store, id), or by every field?

**What I did not check**

I ran nothing, so I did not confirm the count of 57, the 188/190 and 165/173 figures, or any FACTS 8 row. I did not
read `on_drop` in full, `ware_asked`, the interp cases, or `stack_size` for torches (which the two-stacks test relies
on). I read only the headers of most of the 48 fence tests and did not confirm that each one passes a new file under
engine/.
