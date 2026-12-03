FC_Q3: fact check of docs/design/72_engine_plan.md sections 3.2 to 3.5 (worktree meravia-trial-62, branch codex/trial-62)
SUMMARY (numbered items below, 87 marks): 62 RIGHT, 20 CLOSE, 3 WRONG, 2 NOT CHECKABLE. Four more CLOSE notes sit unnumbered
    in C3 and C7.
Worst first: D6 (3.4 shows its line for ground->pack and box->pack even when the pack was full: a false 'Now in the pack');
    C9 (3.4
says the caller refuses a failed take, today writes a `failed` row and narrates); B20/A26 (fence names `inv.` only: 8
    `inventory.`
callers and inv.remove_goods escape); B16 (`stored` needs 6 stand-in lines, startup check demands them); C11, D7, A24, D8c,
    A9, A20.
All paths below are relative to C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai. Dashes in this file are hyphens
    only.

================================================================================================
A. CALLS OF EXISTING FUNCTIONS
================================================================================================
Which modules: `inv` = engine/inventory.py, imported `from engine import inventory as inv` (scenes/inventory_actions.py:12,
scenes/world.py:73, scenes/guild_actions.py:10, scenes/field_actions.py:12, scenes/law_actions.py:11). `objects` =
    engine/objects.py,
imported inside functions: `from engine import objects` (scenes/inventory_actions.py:401, 433, 439; scenes/world.py:192).
Eight non-scene callers spell it `inventory.` (see B20).

A1  RIGHT   inventory._stem: engine/inventory.py:76-82. "torches"->"torch" (ches rule, 81), "leaves"->"leaf" (ves rule,
            78-79),
            "sacks"->"sack" (82). Run by me: glove->"glove", gloves->"glof", knife->"knife", knives->"knif" under _stem
                alone.
A2  RIGHT   inv.add(bag, item, capacity, *, credited=None) -> leftover Item or None: inventory.py:209-228. Pseudocode
            argument order
            (pack, item, ws.pack_slots(), credited=credited) and (stash, item, ws.stash_cap()) match.
A3  RIGHT   inv.take_item(bag, first, count=1, *, exact=False) -> Item or None: inventory.py:347-364. Used as take_item(bag,
            thing, n).
            Note a stack of one ignores count (352-354); same as today because on_drop/on_store call inv.take which ends
                here (270-271).
A4  RIGHT   inv.leave_on_ground(state, item, now) inventory.py:420; inv.ground_items(state, now) inventory.py:413 (returns
            list of Item,
            prunes state.ground in memory). Both argument orders match the pseudocode.
A5  RIGHT   inv.label(item) :188 (name plus " xN" when quantity > 1); inv.is_good(name) -> good id, "" or "material:<id>"
            :119-145;
            inv.GOODS :68 dict; inv.make_good(good_id, quantity=1) :171; inv.RULES["ground_days"] = 3
                (data/rules/inventory.yaml:5).
A6  RIGHT   inv.pick_up(state, name, now) -> Item or None: inventory.py:425-435 (finds by name via find, removes the entry
            by uid).
A7  RIGHT   inv.take_ground does not exist (NEW as marked). inv.take :268, inv.move_lots :320 exist.
A8  RIGHT   objects.carried(store, cid) engine/objects.py:221 (find_entities kind object, state carried, owner cid). Call
            matches.
A9  CLOSE   objects.within_reach(ws, actor_id) engine/objects.py:214-218 exists and the call matches, but it is not the list
            today's
            take_object reads: take_object uses objects.here(store, location, minutes) (inventory_actions.py:402),
                within_reach drops
            any "physical_item" object the actor cannot reach (c201). Today such a thing is found and refused with
            physical_placement.refusal() (inventory_actions.py:406-409); through reach("lying") it is not found at all.
            Correction: in `reach`, "lying" comment: "within_reach, which hides a physical_item the actor cannot reach;
                today's
            take_object reads objects.here and refuses such a thing in words; the handler must keep that refusal or reach
                must not hide it".
A10 RIGHT   objects.take(store, e, cid, minute) -> "" | "heavy" | "full": objects.py:240-256 ("full" is carried_most = 4,
            data/rules/objects.yaml:19). objects.drop(store, e, place, minute) :259. objects.change(store, e, to, minute,
                why="") :275
            (raises ValueError when the lifecycle does not allow "gone" from the state). Pseudocode arguments match all
                three.
A11 RIGHT   objects._STOP engine/objects.py:25 (appendix says 26: off by one). See B1.
A12 RIGHT   items.display_name(item) engine/items.py:178; items.base_of(item) :182 returns CATALOG[item.base] (has .name).
A13 RIGHT   ledger.add(kind, facts=None, **fields) engine/ledger.py:87-104. Second positional is facts (a dict), so
            ledger.add(kind, facts, of=of, **fields) in `result` is a valid call; it stamps row["op"] and op.rows when an op
                is open (96-100).
            It raises ValueError for an undeclared kind (91-92): `stored` is not declared today (KINDS, 21-46, has 24 kinds;
                stored is not one).
A14 RIGHT   console.ledger(message) ui/console.py:496 (decorator 495; appendix says 494). console.note(message) :475.
            Both go through _door (console.py:302) and a held channel when an operation is open.
A15 RIGHT   operation.current() engine/operation.py:229 returns the open Operation or None (thread-bound).
            operation.transfer(actor_id, flow, name, row=None) :188. Pseudocode calls with and without a row: both fit.
A16 RIGHT   told.say(kind, n=0, **facts) engine/told.py:12: T[kind][n % len].format(**facts), first letter capitalised.
            `told.say(rule.line, 0,
            **facts)` fits. Extra keyword facts are harmless (format ignores them).
A17 CLOSE   The keys result_dropped, result_stored, result_retrieved (and result_left, result_carried, result_gained) do not
            exist in
            data/rules/told.yaml (grep "result_" gives nothing; file is 116 lines). They are all NEW. Placeholders the
                pseudocode passes:
            dropped what+days, stored what+used+cap, retrieved what, left/carried/gained what; the doc's Appendix texts use
                exactly those
            names, so they fit. Off: Appendix A says only three lines are new and three are "kept"; all six keys are new
                keys.
            The file header (told.yaml:1-3) says "several lines a kind (pillar 3)"; each new key holds one line.
            Correction (11.A Appendix A text): "These six keys are new; three carry new words, three carry today's words."
A18 RIGHT   ws.player_of(actor_id) scenes/world.py:230-235: returns self.player when actor_id == self.acting, else raises
            ValueError.
            (Doc 3.2 says it "answers only for the scene's own character today": right.)
A19 RIGHT   ws.can_store() scenes/inventory_actions.py:97; ws.stash_cap() :94 (R["stash_slots"] + stash bonus);
            ws.pack_slots()
            scenes/passive_hooks.py:186; ws.minutes is a property, not a method (scenes/world.py:265-267), the pseudocode
                uses it as a
            value everywhere: right. All four read the acting player through self (not through an actor id): a
                second-character call
            would still read the first character's perks (pack_slots uses self.mech). Not a doc claim; noted.
A20 CLOSE   store.load_place(place_id) campaign.py:1125 (returns a new PlaceState each call, so reach's ground_items prune
            does not
            touch the stored row: right). store.save_place(state) :1130. store.save_player(player, who=None) :737 writes to
                the
            ACTIVE slot when `who` is not given (738-740): the pseudocode's store.save_player(player) never passes `who`,
                which is
            fine for the scene's own character and wrong for a second one. Correction: "save_player(player, who=actor)" in
                move and put_in_pack.
A21 RIGHT   player.stash storage/campaign.py:95 (list[Item]); player.location (core/models.py:316 for PlayerState via
            Character; used the
            same way in today's code); c = player.character: c.inventory list[Item], c.equipment dict[str, Item] (.values()
                is right),
            c.key_items list[KeyItem] (core/models.py:299-301).
            Fields: Item.uid :187, Item.name, Item.material :193 (default ""), Item.good :202 (default ""), Item.quantity
                :204;
            KeyItem.id :216, KeyItem.name :217 (and .kind, used in 3.6); Entity.ref :326, Entity.name :328. All exist.
A22 RIGHT   op.held (engine/operation.py:40, list of (name, args, kwargs)) and op.lines (:38, list). refuse :2851,
            refuse_for :2858
            (signature refuse_for(actor_id, say, needed_by_rest=None, shown=True, *, private=False)), narrate(event,
                player_text="")
            scenes/world.py:4488, prepare_step :2198, self.acting, self.salvage(item) scenes/passive_hooks.py:285. Calls
                match.
A23 RIGHT   equipment.equip(c, item) engine/equipment.py:57, equipment.unequip(c, slot) :75, objects.make :101 exist (fence
            list).
A24 CLOSE   Missed by the doc's list: (a) `Stowed` (frozen dataclass, scenes/inventory_actions.py:26-45) is returned by
            put_in_pack, which
            is to live in engine/holding.py; the doc does not say where Stowed comes from (engine already imports scenes in
                places, e.g.
            engine/act.py:1237, so it can be done, but it is a gap). (b) self.failed(actor_id, step=None, after=None, why="")
            scenes/world.py:2892 is called by today's take_object (inventory_actions.py:419) and by nothing in the
                pseudocode.
            Correction: add "Stowed (scenes/inventory_actions.py:26), or move it to engine/holding.py" to B2's text.
A25 RIGHT   Items the doc names that are not called in pseudocode but are in the fence list: inv.move_lots, inv.take,
            objects.make exist.
A26 WRONG   (see B20) THING_WRITES omits inv.remove_goods (inventory.py:378, 2 callers) and whole-list assignments
            (engine/equipment.py:69,
            engine/folio_seal.py:96/100, engine/shared_support.py:176/180). Only matters if the fence is meant to be
                complete.

================================================================================================
B. CLAIMS IN PROSE AND COMMENTS
================================================================================================
B1  RIGHT   SMALL = objects._STOP plus "leave": _STOP (objects.py:25) is
            {the,a,an,of,some,my,that,this,it,up,pick,take,grab,lift,and,
            to,from}, 17 words; SMALL lists the same 17 plus "leave". Checked word for word.
B2  RIGHT   _stem outputs: "torches"->"torch", "leaves"->"leaf", "sacks"->"sack" (run).
B3  CLOSE   "today's inventory._stem, with one rule added": the pseudocode adds two (a "ve" rule and a "fe" rule, one
            if/else-if).
            Result checked below (D3). Correction: "with two rules added".
B4  RIGHT   "the same four texts inventory.find reads today": inventory.py:252 builds f"{display_name} {good} {material}
            {base.name}"
            lower-cased with "_" turned to spaces. item_ref gives name = display_name, extra = good + material + base name.
                Same four.
            (find also tests word-in-text; the pseudocode does that through `shared`.)
B5  RIGHT   "inventory.find counts any asked word found inside the item's text": inventory.py:253 `score = sum(1 for w in
            words if w and w in
            text)`, a substring test; "axe" is inside "battleaxe".
B6  RIGHT   "today a stray i counts as inside iron": same line; w="i" is a substring of "iron sword ..." and nothing floors
            the length.
            (Words are also .rstrip("s") first, :248; that removes every trailing s.)
B7  RIGHT   "An operation holds what it says and shows it when it commits (hold, release)": scenes/world.py:1898-1914
            (held() appends
            (name, args, kwargs) to op.held and, unless the name is in PANE, one text to op.lines) and :1934-1962 (release
                shows what stands
            before the first marker at once through self.show; entries after a marker go into that marker's list and wait).
B8  RIGHT   "A later step of a line begins with a marker (owe_place)": hold() calls owe_place(op) when self.collecting and
            self.pending
            (world.py:1912-1913); owe_place appends ("marker", ["line", ...]) at the end of an empty held list (:1921-1926).
B9  RIGHT   "a marker and a waited entry are added to op.held directly and put no line in op.lines": markers world.py:1926,
            2027;
            waited :2008. The only other direct writes to op.held are slices re-added in flush (4196, 4217). Nothing else
                appends.
B10 RIGHT   "combat_state and combat_panel entries put no line in op.lines": PANE = ("combat_state", "combat_panel")
            world.py:1707,
            and held() returns before op.lines.append for names in PANE (1908-1909). So the skip set {waited, combat_state,
            combat_panel} is exactly right (a marker cannot stand before the first marker).
B11 RIGHT   "the code that tells a line's passage already leaves the two lists in different orders in one case": flush(),
            world.py:
            4184-4219. It cuts held at the line's marker (4195-4196), narrates (the new narration is appended to BOTH lists
                at the end),
            appends "waited" (show_waiting, 2008) and then re-extends op.held with the cut tail (4217). Held order: ...,
                narration,
            waited, tail. op.lines order: ..., tail lines, narration. They differ. It is the only place that reorders.
B12 RIGHT   "op.lines ... saved in the page's own record beside the calls": storage/campaign.py:947 pres[op.id] = {"lines":
            list(op.lines),
            ..., "calls": calls}.
B13 RIGHT   "45 of the 62 calls that write a row give it none": counted with an ast script (scratchpad cnt.py): ledger.add
            calls in all
            .py files outside tools/sim = 62; those with no second positional argument and no facts= keyword = 45. Plain grep
            `grep -rn "ledger\.add(" --include=*.py . | grep -v tools/sim | wc -l` also gives 62.
B14 RIGHT   "28 call sites of to_pack": `grep -rn "to_pack(" --include=*.py . | grep -v tools/sim | grep -v "def to_pack"` =
            29 lines:
            28 in engine/ and scenes/ (counted by file: events 1, combat_scene 1, dungeon 1, field 2, guild 1,
                inventory_actions 9,
            law 2, mentor 3, part 1, passive_hooks 2, property 1, shop 3, work 1) plus tools/acceptance.py:99. Right if
                tools/ is left out.
B15 RIGHT   "24 kinds under stood in failures.yaml": yaml load of data/rules/failures.yaml gives 24 keys under `stood`, the
            same
            24 as ledger.KINDS (ledger.py:21-46).
B16 CLOSE   "The startup check may require it in other tables as well": it does require it. engine/failures.py:298-301 loops
            over
            ledger.KINDS and demands for each stood.<kind> a list of at least 6 distinct lines using only
                {what},{who},{amount}, and
            fails on any stood key that is not a kind; tools/sim/budget_data_459_test.py:49 asserts set(F["stood"]) ==
                set(ledger.KINDS).
            So adding `stored` needs six new lines in data/rules/failures.yaml, which are new player-visible words (owner
                reads
            new lines first). Correction: "failures.yaml needs six lines under stood.stored (engine/failures.py:298); the
                doc 11
            Appendix lists them as new."
B17 CLOSE   "about 50 direct calls" of handlers that skip prepare_step: `grep -rnE "\b(self|ws|scene|game)\.on_[a-z_]+\("
            --include=*.py .
            | grep -v tools/sim | grep -v "def on_"` = 59 (16 on_talk, 6 on_wait, 5 on_buy ...). Of the four kinds in this
                plan the only
            direct call is on_discard -> self.on_drop(intent, text) at scenes/inventory_actions.py:245. Correction: "59
                direct calls of
            on_<kind> in engine and scenes, one of them of on_drop (inventory_actions.py:245), and the tests".
B18 RIGHT   prepare_step (world.py:2198-2253): runs `fn(plan[i], text)` "reads only, outside any operation: the write fence
            is armed" (2245),
            returns False on an exception, else `len(self.line_failed) == failed and not self.halted` (2253). A refuse()
                sets halted only
            when needed_by_rest (2874-2881). So "returns true unless the refusal also halts the line" is right. A refusal
                made outside
            an operation: ledger.add stamps op only if one is open (ledger.py:98), so its row has no op id: right.
B19 RIGHT   tools/purity.py: EFFECT_ALLOWED_FILES = ("engine/effects.py",) at line 42; effect_writes_in (469-500) returns
            nothing for the
            allowed file and flags every attribute-name write elsewhere; effect_writes (503) scans engine, scenes, npc,
                services
            (WRITE_SCAN_DIRS, non-recursive glob); tools/sim/status_507_test.py runs it.
B20 CLOSE   THING_WRITES "calls of inv.add, inv.take ...": the scan in purity.py works on attribute names in the syntax
            tree. As written
            ("inv.") it misses the eight calls spelled `inventory.` outside scenes: engine/folio_seal.py:259,
                engine/pulse.py:896,
            engine/purchase_writes.py:213 and 224, engine/shared_support.py:168 and 328, scenes/custody_return.py:337,
            services/fight.py:904 (`grep -rnE "\binventory\.(add|take|take_item|move_lots|leave_on_ground|pick_up)\(" engine
                scenes npc
            services`). Twenty calls spell it `inv.`. It also omits inv.remove_goods (2 callers) and direct list writes
            (engine/equipment.py:79 c.inventory.append, equipment.py:69 reassignment). Correction: "calls of these functions
                by
            whatever name the module is imported under, plus inv.remove_goods".
B21 CLOSE   "every handler does this today: `intent.item or text`": on_drop 452/460, on_pick_up 480, on_store 1086/1091,
            on_retrieve
            1110 do that without strip. bind() strips first, so a whitespace-only item is read as "none named" in the new
                code and as
            a whitespace phrase today (which finds nothing and refuses). Trivial. Correction: "as every handler does today,
                except
            that a blank item now falls to the typed line".
B22 CLOSE   "307 readings" in data/replay/interp_cases.yaml: the file loads as 307 cases. Only 67 cases carry a plan step
            with an `item`
            (72 steps) (scratchpad cnt2.py). Correction: "307 cases, of which 72 steps name an item".
B23 RIGHT   Table 3.2 "Today" column, row 2, "carried_named accepts any thing in hand whose name holds the words said":
            inventory_actions.py
            431-435 (objects.find picks best, then `_words(words) <= _words(obj.name)`), and on_drop calls it first (457).
B24 NOT CHECKABLE  "The owner decided on 2026-12-02 that an engine line naming a protected row comes before that passage": a
                   decision,
            not code. doc 69 (docs/design/69_step2_result_first.md:542, 588) discusses the order but I did not find the
                decision's text.
B25 NOT CHECKABLE  "Round 4's readers found the first design left it in the old order"; "as the existing two-character tests
                   build
            one": history and test practice. (There are tests with a second character, e.g.
                tools/sim/act_ruling_594_test.py:193,
            but I did not confirm they build "a scene of their own over the same save".)
B26 RIGHT   "Two moves leave a row where today they leave none: a pack item dropped, and a thing stored": on_drop (451-473)
            has no
            ledger.add; on_store (1085-1100) has none. The other five paths write a row today (take_object 426, drop_object
                447,
            to_pack 75 and 83).
B27 CLOSE   Appendix A claim (outside the four sections but they rely on it): "Every other line in section 3 is one the game
            prints
            today". The six stood.stored lines (B16) and the six result_* keys' placement are new text. See A17/B16.
B28 RIGHT   "A reduced word is a key. It is never shown": the pseudocode only uses it as a set member; nothing prints a stem.
B29 RIGHT   "`stored` is a new kind of row. A kind is declared in engine/ledger.py": ledger.py:21 KINDS, add() raises on
            others (91).
B30 RIGHT   3.3 "credited = {} if the open operation has a purchase_rule else none (c182)": inventory_actions.py:65-66.

================================================================================================
C. FAITHFULNESS TO TODAY'S HANDLERS
================================================================================================
C1  put_in_pack against to_pack (scenes/inventory_actions.py:61-86). Compared line by line.
    Same: credited rule (66); leftover = inv.add(pack, item, pack_slots, credited=credited) (67); the kept expression incl.
        precedence
    (68-69); credited override of kept and fields (71-73); the gained row's say text (76); transfer(.., "in", label, row)
        (77);
    the leftover block order: load_place, leave_on_ground, save_place, console.note with the same words, left row,
        transfer(.., "left")
    (78-85); Stowed(kept, leftover, tuple(credited or ())) (86); `why` unused in both.
    Differences other than the three admitted (facts, of, rows returned):
    C1a RIGHT   `self.pack`/`self.player`/`self.acting`/`self.minutes`/`self.pack_slots()` become
                player_of(actor)/actor/ws.minutes/
                ws.pack_slots(): same objects for the scene's own character.
    C1b CLOSE   result() adds a call to show_first(line="") on both rows: a no-op. But adding `of` to gained rows makes them
                match
                readers keyed on `of`: scenes/compound_turn.py:57 counts gained rows with of == op.actor for "return" lots
                    (only rows
                with `lots`, which exist only under a purchase_rule); engine/act.py:107 and others read refused/failed rows
                    only.
                Likely harmless; a builder should read compound_turn.py:57 before adding `of`.
    C1c RIGHT   Left row: today's say text is identical in the pseudocode (line-wrapped string, same words).
    No other difference found. put_in_pack is faithful; the three admitted differences are the only ones that change the
        record.

C2  move, branch (hand, lying) against drop_object (inventory_actions.py:437-449).
    RIGHT in the main: objects.drop(store, obj, location, minutes) (445), transfer("out", name) with no row (446), left row
          with
    {"what": name}, ref=obj.ref, same say (447). Order: drop, transfer, row. Same.
    Differences: adds `of` (admitted in 3.6 row 5); adds the engine line (admitted, Appendix A). Narration stays in the
        handler.
    Left out: nothing the code does (drop_object writes no save).
C3  move, branch (pack, ground) against on_drop lines 460-473.
    RIGHT: take_item with max(1, count) (460), load_place, leave_on_ground(state, item, minutes) (466-467), transfer("out",
         label) (468).
    Differences: (a) order: the pseudocode saves place and player BEFORE transfer and before the perk hook; today it saves
        after the
    hook (470-471). 3.6 row 3 and row 6 admit the line order and the lost-ground fault, and 3.6's on_drop re-saves the
        player after
    the hook. (b) adds a `left` row (admitted, "Two moves ..."). (c) the engine line now comes from told.yaml through
        show_first,
    so it is placed before the first marker (admitted). Nothing else left out.
    CLOSE on one point: the doc's comment says the perk hook "stays in the handler (3.6)"; true, and 3.6 saves the player
          after it.
    But the PLACE is not re-saved, and today's salvage -> to_pack can write the place itself (inventory_actions.py:78-81),
        so the
    row 6 "mended in passing" claim holds (the place is saved first). I confirmed the old fault: on_drop's stale `state` is
        saved at
    470 after to_pack's own save at 81.
C4  move, branch (lying, hand) against take_object lines 417-428.
    RIGHT: objects.take(store, obj, cid, minutes) (417); on success a `carried` row {"what": name}, ref=obj.ref, same say,
         then
    transfer("in", name, row) (426-427); no player save today and none in the pseudocode.
    C9 WRONG    The comment `# the caller refuses; nothing moved` and 3.4's test "nothing moved, no row, why_not returned":
                today
                the failure is not a refusal. Lines 418-424: `self.failed(self.acting, why=why)` (a `failed` row,
                    world.py:2892, with
                no note and no halting) and a narration for "heavy" or "full" that names the hands (423). A caller that calls
                self.refuse would print a bracketed note, write a `refused` row, and may halt the line (world.py:2851-2881).
                Correction: "the caller records `failed` and narrates, as take_object does today; it does not refuse".
    Differences besides: adds `of` and the new line "Now in hand" (Appendix A).
C5  move, branch (lying, pack) against take_object lines 410-416.
    RIGHT: good = inv.is_good(name); objects.change(store, obj, "gone", minutes, "taken into the pack") (412, same text);
         to_pack of
    inv.make_good(good) (413); store.save_player(player) (414). Same order.
    Differences: the pseudocode raises when good is not in GOODS; today that case falls through to taking it in hand (411
    `if good and good in inv.GOODS`). That is intended (caller chooses the pair). Left out: the physical_item refusal
        (406-409) which
    comes first today; it must stay in the handler and bind must not hide such things (A9). The returned Moved has item =
        none, so
    the handler cannot name the good for its narration (today it narrates obj.name, available from b.ref.name).
C6  move, branch (ground, pack) against on_pick_up lines 479-498.
    RIGHT: load_place, remove from state.ground, save_place, to_pack, save_player, in that order (479-480, 495-497).
    C11 CLOSE   today's inv.pick_up calls ground_items(state, now) first (inventory.py:426), which drops what has lain past
                ground_days
                from state.ground and saves that with the place (f492: "dropped from the row the next time the place is
                    written
                (leave_on_ground, pick_up)"). take_ground(state, uid) has no `now` and, as described ("remove the entry
                    whose item uid
                is this one"), prunes nothing. Effect: stale entries stay in the saved row until the next leave_on_ground;
                    reads filter
                them anyway (ground_items prunes on read), so nothing shows. Correction: "inventory.take_ground(state, uid,
                    now):
                ground_items(state, now), then remove the entry".
    Differences: (a) new engine line after the move (Appendix A: "Now in the pack: {what}"); today pick_up prints no line
        (only the
    handler's narration, 498). (b) the line is shown whether or not the thing went into the pack, see D6.
    Left out: nothing else. The handler's coin/none-here/scenery branches (481-493) stay out of move.
C7  move, branch (pack, box) against on_store lines 1091-1100.
    RIGHT: take with max(1, count or 99) (1091); leftover = add(stash, item, stash_cap) (1095); on leftover add back with
         pack_slots()+1
    and the same note (1096-1098); save_player (1099); no transfer today and none in the pseudocode.
    Differences: the line. Today (1100) it is printed always, names the whole taken stack (`item`), even when nothing
        fitted; the
    pseudocode prints only when went > 0 and names the part that went in (admitted in 3.7). The `stored` row is new
        (admitted).
    CLOSE   order against the note: today the note (1098) comes before the line (1100). show_first moves the new line ahead
            of the
            first marker, so in a line of several steps the line is placed before the note that was held earlier after that
                marker:
            "Stored ..." then "The item box is full ...". Same words, reversed order, only in several-step lines.
    CLOSE   the row's item is item.uid, the uid of the stack taken from the pack. In the stash, inv.add makes new stacks with
            new uids (inventory.py:221-227), so the row's id is not the id of anything in the box. The test "a row ... with
                the
            thing's id" passes anyway.
    Not in the pseudocode: a `say` for the stored row, so the narrator is never told (rows without say are skipped by
        ledger.told,
    ledger.py:138). Probably intended; the other rows have one.
C8  move, branch (box, pack) against on_retrieve lines 1110-1116.
    RIGHT: take with max(1, count or 99) (1110), to_pack (1114), save_player (1115), line with the whole `item` label (1116,
         same
    text). The already-in-pack note, the can_store refusal and the "not in your item box" refusal stay in the handler
        (1103-1113).
    Differences: put_in_pack returns the rows and the pack's gained/left rows now carry facts and of (admitted). Same bug as
        today:
    the line says "Took from the item box" even when the pack was full and the thing was left on the ground (to_pack, 78-85).
C9  (listed above under C4.)
C10 The "Every store is changed by the function that changes it today, with one exception" claim: RIGHT apart from
    take_ground's
    missing prune (C11) and the (pack, box) message (C7). I found no store call, save, note, ledger row or transfer that
        today's
    handlers make and the branches drop, other than: the `failed` row and the narration on heavy/full (C4), the physical_item
    refusal (C5), and the pruning (C11).

================================================================================================
D. INTERNAL SOUNDNESS (hand-walked)
================================================================================================
D1  Table of five cases (3.2). Hand-walked with the real _stem. "Today" uses the real finders.
    Row 1 ladder in hand, rope in pack, "the rope ladder": words = {rope, ladder}. Ladder: own {rope, ladder} <= asked, rank
        (1,2,2);
        rope: (1,1,1). Ladder wins. Today: objects.find(carried, ...) score 6 -> ladder; subset test passes -> ladder. SAME.
            RIGHT.
    Row 2 "the rope": ladder rank (0,0,1), rope (1,1,1) -> rope. Today: find: score 3 for ladder; `{rope} <= {rope, ladder}`
        ->
        carried_named returns the ladder, and on_drop uses it before the pack (457). DIFFERS. RIGHT as the doc says.
    Row 3 torch in pack, "torches": stem -> "torch"; own {torch}; rank (1,1,1) -> torch. Today: find words ["torche"];
        "torche" is not
        a substring of "torch ..." -> None, then drop_object finds nothing -> "You aren't carrying that." DIFFERS. RIGHT.
    Row 4 iron sword, "my old sword": asked {old, sword}; "old" is not in or inside {iron, sword, ...} so shared = {sword},
        rank (0,0,1) -> sword. Today: score 1 -> sword. SAME. RIGHT.
    Row 5 torch in pack, whole line "I drop the torch by the door": asked {i, drop, torch, by, door}; i and by are under 3
        letters
        and not equal to a word, drop and door are not inside; shared {torch}, full -> torch. Today: find -> torch (score >=
            1). SAME.
        RIGHT. (Caveat: the real base name of a good comes from CATALOG["goods"].name; if it contained "i" today would still
             be torch.)
D2  words("pick up the stone") = {stone} ("pick", "up", "the" are in SMALL); against "pickaxe": "stone" is not equal to or
    inside
    "pickaxe" -> no match. RIGHT (today "pick" is inside "pickaxe", so it matches). words("axe") = {axe}: inside "battleaxe"
    (len 3 >= 3) -> match. words("bow"): inside "crossbow" -> match. A typed "i": under 3 letters, "i" in {iron, sword} is
        false
    -> no match. All four as the doc says. Weakness not covered: 3-letter words that are not in SMALL still match inside
        names:
    "one" inside "stone", "all" inside "ball", "her" inside "leather". Only when nothing ranks higher.
D3  stem("glove") = _stem "glove" -> "glo"+"f" = "glof"; stem("gloves") = _stem "glof" -> unchanged "glof". Equal.
    stem("knife") = "knif";
    stem("knives") = _stem "knif" -> unchanged. Equal. RIGHT. Not covered: other plural classes still disagree: potatoes
        ("potatoe")
    vs potato, berries ("berrie") vs berry, staves ("staf") vs staff (run). None of the 30 goods names today has such a
        plural.
    Also a possessive keeps a stray word "s" ("the miller's boy" -> {miller, s, boy}), so a typed "the boy" does not say the
        whole
    name (full is false); objects._own_words (objects.py:32) drops possessives and `words` does not. Small, only for named
        things.
D4  show_first with op.held = [waited, ledger L1, marker, narr N]; op.lines = [L1, N] (waited and marker put no line):
    before = 4; console.ledger(new) appends the call to op.held (len 5) and its text to op.lines (len 3: [L1, N, X]).
    pop both. m = index of first "marker" = 2. op.held.insert(2, call) -> [waited, L1, NEW, marker, N]. Count of entries in
        op.held[:m]
    that put a line: evaluated on the list after the insert, held[:2] = [waited, L1] -> 1 (waited skipped).
        op.lines.insert(1, said)
    -> [L1, NEW, N]. Held order and lines order agree: NEW is second in both. With the count evaluated before the insert the
        answer
    is the same. RIGHT. (A marker at index 0, as in a later step, gives m=0, count 0, line first in both.)
    A second result() in the same op goes in at the old marker index, after the first: order kept. RIGHT.
D5  move for (pack, box): partial room. take_item removes max(1, n or 99) = all of the stack (q units). back =
    inv.add(stash, item, cap)
    returns the rest r. back is added to the pack (cap pack_slots()+1, room exists because the stack was removed). note
        shown.
    went = q - r > 0: kept = item with quantity went; a `stored` row what = label(kept), line "Stored: <kept label>. Item
        box used/cap."
    with used = len(stash) after the add. Moved(rows, item, "") returns item = the WHOLE stack of q, not kept.
    D7 CLOSE    the third field names more than went into the box. Correction: "Moved.item is the part that went in".
    Full box: back = copy of the whole item (quantity q); added back to the pack; went = 0; rows = []; note shown; no stored
        row.
    Matches the test row. RIGHT. (Unstackable: the item returns to the pack under a new uid, inventory.py:221-227, same as
        today.)
D6  WRONG   (ground, pack) and (box, pack): `show_first(line_of(rule, what=inv.label(ref.thing)))` runs whatever put_in_pack
            did.
    With a full pack the whole stack (or the part that did not fit) is LEFT on the ground, a `left` row is written and a
        note says so,
    and the line still reads "Now in the pack: <whole stack>" (ground) or "Took from the item box: ..." (box, as today). For
    ground->pack the line is new, so the new code adds a false line that today does not exist, and it contradicts the note
        and the
    stood.left row: exactly the "overflow told as taken" fault the 3.3 test names. For a partial fit the label is the whole
        stack
    too. Correction: build the line from `stowed.kept` and show it only when stowed.kept is not none:
    "if stowed.kept: show_first(line_of(rule, what=inv.label(stowed.kept)))".
D8  Other soundness points.
    D8a CLOSE   moves.yaml has a `row` column, but `move` hard-codes "left", "carried", "gained", "stored" in each branch;
                the column
                is never read, so the test "a row of the table's kind" tests the code, not the data. Correction: read
                    rule.row in
                result(...) or drop the column.
    D8b CLOSE   `(ref.store, to) == (hand, lying)` etc. use bare names; everywhere else the stores are quoted strings
                ("hand").
    D8c CLOSE   In 3.5, prepare_step passes bind() the text `text = _source_clause or (line_text only if dropped_steps) or
                text`
                (world.py:2237-2239) while run_step uses `_source_clause or line_text or text` (world.py:3709). line_text is
                    set at
                3692 and 5003 ("an answer joined to its question"). When they differ, a phrase bound in prepare (whole-line
                    case
                only: intent.item empty) can differ from what the handler binds today. Correction: "bind uses the text the
                    handler
                is given (run_step's), so prepare_<kind> must compute it the way run_step does".
    D8d RIGHT   every variable is set before use in move: player, c, now, store, rows, item set at the top; `kept`,
                `stowed`, `good`,
                `why_not`, `row`, `state`, `back`, `went` are assigned in their branch before use. `stowed` is set and
                    unused in two
                branches. Every path reaches `return Moved(rows, item, "")` or the early return.
    D8e RIGHT   result's `say=` goes into **fields and on to ledger.add as a field: valid. `result("gained", {...},
                of=actor, item=...,
                **fields, say=...)`: Python accepts a keyword after **fields.
    D8f RIGHT   MOVES.get((from, to)) with a miss raising matches the test "a pair not in the table raises".
    D8g CLOSE   put_in_pack and move call store.save_player(player) without `who` (A20).

================================================================================================
E. THE TESTS IN THE FOUR TABLES
================================================================================================
3.2 table (8 rows)
E1  RIGHT   plural finds its thing (torches, leaves, sacks, boxes): buildable from the doc; passes (stems equal, checked by
            run).
E2  RIGHT   glove/knife both ways: passes (D3).
E3  RIGHT   fuller name wins: passes (D1 row 1). Buildable.
E4  RIGHT   shorter whole name does not pick the longer: passes (D1 row 2).
E5  RIGHT   "pick up the stone" vs pickaxe: passes (D2). A builder needs a thing named "pickaxe" and the typed line.
E6  RIGHT   axe/battleaxe, bow/crossbow, stray i: passes (D2). It would catch a floor of 4 (axe and bow fail) and no floor
            (i matches).
            No test catches a floor too low at 2 for words like "on" (shared only if in more), fine; none for "one" inside
                "stone".
E7  RIGHT   second character: buildable only with a scene of its own for that character (player_of raises otherwise,
            world.py:233).
E8  RIGHT   reach writes nothing: passes (load_place returns a new object each call, so the in-memory prune is never saved).
            It would
            catch an implementation that saves.
Faults the 3.2 table names that no test catches: none. Faults with no row: other plural classes (potato, berry, staff), the
    possessive
stray "s", words of 3 letters inside names ("one" in "stone").

3.3 table (8 rows)
E9  RIGHT   rows 1 to 5 (line before the passage; lines and held at the same place; waited before the marker; narrate first;
            no
            operation or empty line): all pass with the pseudocode as written (D4). Row 4 works because narrate() inside a
                line always
            leaves a marker (world.py:4506-4522). Buildable from the doc plus world.py; a builder must know how to fake
                collecting/pending.
E10 RIGHT   rows 6 to 8 (gained has facts.what and of; full pack gives gained for the kept part and left for the rest; second
            character's gain): pass. A fault no test catches: put_in_pack reads ws.pack_slots() and ws.minutes from the scene
            (acting character's perks), so a second character's pack size is not tested.

3.4 table (10 rows)
E11 RIGHT   rows 1 to 3 (store changed; row with of, facts.what, id; unknown pair raises): pass.
E12 CLOSE   row 4 ((lying, hand) full or heavy: nothing moved, no row, why_not): the pseudocode passes it, but it tests the
            wrong
            contract: today the caller writes a `failed` row and narrates (C4/C9). Add: "the handler writes `failed` and
                does not refuse".
E13 RIGHT   row 5 (goods only): passes (raise when good not in GOODS).
E14 RIGHT   rows 6 and 7 (box partly full / full): pass (D5). Row 6 does not check Moved.item (D7).
E15 RIGHT   row 8 (transfer once per move that calls it today): passes. Today's counts: hand->lying 1, pack->ground 1,
            lying->hand 1,
            lying->pack 1 (via to_pack, 2 if overflow), ground->pack 1 (same), pack->box 0, box->pack 1 (same).
E16 RIGHT   row 9 (second character's move changes only that character's stores): buildable with a second scene.
E17 CLOSE   row 10 (thing_writes() and thing_exempt_missing() empty): passes on the doc's definition, but the definition is
            too narrow
            (B20). No test catches a writer through `inventory.` or inv.remove_goods.
Faults with no test: (a) a line shown after a full-pack overflow (D6) for ground->pack and box->pack: the 3.3 "full pack"
    test covers
put_in_pack only, no 3.4 row covers `move` with a pack that is full; (b) a take_ground that does not prune (C11); (c) the
    line ahead of
the note in a several-step line (C7).

3.5 (no table)
E18 There is no test table in 3.5; its three decisions are tested in 3.6 ("on_drop called with no _bound", "body of on_drop
    holds no
            finder call"). The claim "about 50 direct calls" is not what the test needs; it needs the one on_discard path
                (B17).

OUTSIDE THE FOUR SECTIONS BUT FOUND: scenes/inventory_actions.py:243 on_discard calls drop_object and carried_named
    directly, and
3.6 says "drop_object has no caller after this build and is deleted with it". That is wrong: on_discard still calls it
    (243), and
on_discard calls on_drop at 245.


COUNTS: RIGHT 62, CLOSE 20 (plus 4 unnumbered notes in C3 and C7), WRONG 3 (D6, C9, A26), NOT CHECKABLE 2 (B24, B25).
