# The owner's key check, given in chat

Recorded by Claude on claude/trial-62 from the owner's answers in chat. The items are the prep sheet's
(docs/measure/reader_prep_c246/key-check.html on prep/trial-62, untracked); that sheet and the prep files are not
changed. Nothing here changes a key, a score or a definition yet: these are the owner's rulings, to be applied by the
next labelling and by any owner-approved change to the definitions.

Marks: `[owner]` the owner's words or ruling, `[read]` read in a named file, `[mine]` Claude's reading or proposal.

## Batch 1: the four conventions (2026-12-06)

### 1. Questions and "Can I"

`[owner]` "The can I questions should be routed through the same #help pipeline but they have to be distinguished
between a player saying 'can I' inside a conversation their character says."

`[mine]` As recorded for labelling:
- A "Can I ...?" that the player asks the game, about something their own character might do ("Can I turn what I'm
  holding into a sling?"), is a question, not an act: no deed is done, and the game answers it out of the story,
  the way #help answers.
- A "can I" spoken by the character to someone in the scene ("can i get a room at the plough till tomorow" to the
  innkeeper) is in-world speech, read by the ordinary rules: a request to a seller to supply something is a buy.

`[read]` What #help is today: it fires only on a line that starts with "#help" (core/typed.py:28-34, c207: "Only an
explicit help request takes the player's words outside the game"), and it answers from the game's public command
descriptions and rules, without opening a campaign (ui/help_reference.py:1). So it cannot yet answer a question
about this world ("do I have what a sling needs?"), and it would not fire on a "Can I" without the #.

`[mine]` So the ruling needs two pieces the game does not have: the reader must tell a player's own "Can I" from the
character's speech, and the help path must answer questions about the present world. The labels can carry this now
as "asks, not does"; the routing is a design question for doc 74 and the help path, put to the owner.

### 2. Barter and offers

`[owner]` "These seem right to me." The rule stands: talk for asking about terms, haggle for proposing or bargaining,
buy for ordering, accepting a live quote or paying the posted price, give for a transfer without payment, sell for
offering one's goods for coin.

`[read]` What haggle does today: "bargain a price down before buying" something listed for sale, paid in coin
(engine/actions.py); the handler refuses before any roll when no one here sells the thing (scenes/pastime_actions.py,
on_haggle). So today's engine has no bargaining with someone who is not selling and no goods-for-goods barter, though
the convention's examples include both (a rope-for-candles swap; "Offer the boot scraper a silver for his stick").

`[owner]` 2026-12-06: "I think a trade function between two non traders might be needed especially for
multiplayer."

`[read]` A search of docs/design/45_multiplayer_revised.md finds trades only with traders (quotes and counters per
character), nothing between two characters (a search, not a full read).

`[owner]` 2026-12-06, on Claude's proposal: "Yes, new trade kind." For the labels, trade is proposing an exchange of
goods or coin with anyone who is not selling the thing, including another player, and any goods-for-goods swap;
haggle stays bargaining with a seller over a purchase; sell stays offering one's goods for coin. `[mine]` So
matched/town16 (the boot scraper's stick), matched/stall08 (rope for candles) and W2/stall24 (draught for the staff,
with change) are trade. The engine side is a later design (doc 45 and doc 72): between two players an offer has to stand until the
other accepts or withdraws, which is the kind of lasting fact doc 72's holds are for.

### 3. Looking for something

`[owner]` "I agree with your rulings here." The rule stands (look for examining what is in view, search for setting
out to find something hidden or absent, forage for plants to gather). With Claude's note accepted:
- W2/stall14 "What's the magic on that willow charm? Can I see it up close?" is talk, asked of the seller, not look.
  `[mine: my reading of the owner's answer; one step, talk]`

### 4. Handling your own things

`[owner]` On the three examples:
- matched/town24 "Put my sword in my pack before I walk into the watch tower.": "this one should be store + move".
- W2/wild20 "Keep my sword. Put the little one in my pack.": "I read this as keep my current sword equipped and store
  the other one but I'm not sure."
- W2/wild11 "Can I trade in this long sword for the short one? I mean swap what I'm holding.": "haggle and equip".

`[read]` What the kinds do today: store "put an item in the item box", only if one is here (engine/actions.py:118);
equip takes gear "from YOUR PACK"; pick_up takes something "listed ON THE GROUND HERE". Putting gear away has a pane
command, #unequip (scenes/gear_actions.py:130), but no kind a typed line can reach.

`[read]` The scene of the two wild lines (the Greywood, screen D): the copper longsword is equipped in the main hand,
the copper shortsword lies on the ground, the pack is empty, and no person is on the page.

`[owner]` Putting gear away, 2026-12-06: "New put-away kind." So matched/town24 is put_away + move.

`[mine]` What that means: a new kind for moving worn or wielded gear into one's own pack, reaching the existing
#unequip. It is a game change, built later through the feature process with the owner's yes; until then today's
readers cannot produce it, the frozen definitions do not list it, and the label specification must add it.

`[mine]` Still open, put back to the owner:
- wild20: in this scene "the little one" is the shortsword on the ground, so the key's pick_up does what the owner
  describes (keep the longsword equipped, get the shortsword into the pack). Proposed: keep pick_up.
- wild11: there is no one here to trade with, so haggle has no seller. Proposed: pick_up + equip (take up the
  shortsword and wield it). Its "Can I" falls under ruling 1, but "I mean swap what I'm holding" is an instruction.

## Batch 2: the 21 lines every setup missed (2026-12-06)

`[owner]` On the lines settled by the conventions and on Claude's suggestions for the eight open ones: "the rest i
agree with", with three exceptions below. `[mine: I read "the rest" as every other line in batch 2, settled and open]`

Agreed, as labels for the next labelling:

| Line | Reading |
|---|---|
| W2/stall14 "What's the magic on that willow charm? Can I see it up close?" | talk |
| matched/stall08 "Trade Wolfe this rope straight across for two bundles of candles." | trade |
| matched/town16 "Offer the boot scraper a silver for his stick." | trade |
| W2/town16 "go look around the square for cheap clothes" | search |
| matched/town21 "Follow the smell of the wood smoke." | search |
| matched/wild04 "Hold the fork out ahead of me and see if it dips toward water." | search |
| matched/wild18 "Can I turn what I'm holding into a sling?" | asks, not does |
| W2/stall08 "I need a cheap staff. Buy the bone one, put the sword in my bag and equip the staff." | buy + put_away + equip |
| W2/town15 "I put my sword away, walk over to the guy eating and ask where to get bread like his." | put_away + talk |
| W2/town01 "Who's that sitting on the step? I sit beside him." | look + move |
| W2/road14 "Has Kenomo got any supplies?" (Kenomo is the travelling companion) | look |
| W2/road27 "Go east a little way until I see another wagon, wave it down and bring the driver here." | search + talk |
| matched/town04 "Call down the well and listen for a voice besides my own." | talk + look |
| matched/town13 "I reckon I can beat those carts across by swimming." | asks, not does |
| W2/wild21 "bury my money in the jar between two birches, remember the spot" | other |
| matched/stall04 "Try on the willow charm. I'm only browsing." | talk |
| W2/wild20 "Keep my sword. Put the little one in my pack." (the shortsword lies on the ground) | pick_up |
| W2/wild11 "Can I trade in this long sword for the short one? I mean swap what I'm holding." (no one there) | pick_up + equip |

The three exceptions, put back to the owner:

- W2/stall24 "Try to swap my draught for the staff with her. I'd like the difference in change." `[owner]` "this one is
  just awkward to read, is there more context to this scene?" `[read: the trading square's page and shop pane]` Three
  sellers stand there; "her" can only be Meroina Chase, the tinker, who sells a bone quarterstaff for 28 copper and
  buys anything. The player carries a healing draught worth 1 silver 50 copper. `[mine]` With a seller who both buys
  and sells, the swap is sell the draught + buy the staff, and the difference comes back in coin by today's handlers;
  trade would be for a swap with someone who does not buy or sell those things.
- W2/stall25, shouting "Anyone want to buy a slightly damp coil of rope?" across the square. `[owner]` "could really
  be talk and sell or just talk if nobody wants it."
- matched/stall21 "Get everyone around the baker to bid on my healing potion." `[owner]` "could also be talk into sell
  or just talk to hear what people's offers are."
- `[mine]` Proposed rule for the last two: calling for buyers or bids is talk; sell is offering one's goods to a
  particular buyer, or accepting an offer. Whether anyone wants the goods is the world's answer, decided after the
  line, not part of the reading.

`[owner]` 2026-12-06, on the three exceptions: "Yes to both", taking Claude's two proposals.

| Line | Reading |
|---|---|
| W2/stall24 "Try to swap my draught for the staff with her. I'd like the difference in change." | sell + buy |
| W2/stall25, shouting "Anyone want to buy a slightly damp coil of rope?" across the square | talk |
| matched/stall21 "Get everyone around the baker to bid on my healing potion." | talk |

Rules that follow, for the label specification:
- Calling for buyers or bids is talk. Sell is offering one's goods to a particular buyer, or accepting an offer.
  Whether anyone wants the goods is the world's answer after the line, not part of the reading.
- A swap with a seller who buys and sells those things is sell + buy. Trade is for a swap or an offer with someone
  who does not buy or sell those things (the boot scraper's stick), including another player.

## Batch 3: the 24 disputed lines (2026-12-06)

`[owner]` "Take your suggestions", after the explore and search correction below.

`[read]` Explore and search, from the frozen definitions and the game's reader instructions (engine/actions.py):
explore finds a new place, passage or route not yet on the map (the game's examples include following a stream and
hunting for a spring); search seeks someone, hidden contents, clues, creatures or their tracks in the present place.
`[mine]` Rule of thumb: what would go on the map is explore; something or someone here is search. The game's own
search instruction lists "explore" among its words, a likely source of the move, explore and search confusion; worth
fixing when the definitions go into the game.

Different kinds or step counts:

| Line | Reading |
|---|---|
| W2/town18 "To the watchtower. Once there I want to go all the way up and see if there's smoke in the north." | move + look |
| W2/town26 "Where's the horse trader? Need a mule, preferably one with bags." | look |
| W2/wild15 "Search for a creek, fill up the clay jar if I find one." | explore + other |
| W2/wild29 "Where did my lantern go? light it please" | look + other |
| matched/town29 "I'll stand here and watch for them if you want a break." (spoken) | work |
| W2/road11 "take a look around for bandits before going any closer" | search |
| W2/road26 "Lead the ox back and see if we can get it to haul the beam aside." | other |
| W2/stall01 "read the job postings" | board |
| W2/stall23 "Dangle the end of my rope until I hear a splash. Is this well more than fifty feet deep?" | other |
| W2/wild22 "Tap the rim lightly with my twig. Does it sound empty?" | look |
| matched/road22 "Borrow a light from the watch and have a look around the bend." | talk + look |
| matched/town09 "Hitch a ride out of Parth on the last cart in line." | other |
| matched/town27 "Slip a silver into one of those bundles without anyone seeing." | give |

Rules that follow: offering one's labour to a particular person is work (as offering goods to a particular buyer is
sell); a question that gives an act its purpose is part of that act, not a step of its own; a secret donation is give.

Same kinds, different things named (W2/road23, W2/wild28, matched/road24, matched/town12, W2/road19, W2/road22,
W2/road25, W2/stall12, W2/town20, matched/town26, matched/wild24): resolved by one rule, to be applied by the
labellers. A step names only the things it acts on or speaks to, never the place it happens in, never bystanders.

## Where the check stands

All 49 items are ruled: the 4 conventions, the 21 always-missed lines and the 24 disputes. `[mine]` Three things the
labels now need that the frozen definitions lack: the kinds put_away and trade, and the class "asks, not does" for a
player's own question to the game. Today's engine has no handler for any of the three, so in the correct-input test
they will show as "cannot be expressed", as intended.

## Revisions after the blind review of the label specification (2026-12-06)

Four blind readers reviewed the label specification's first draft (LABEL_SPEC_REVIEW.md, docs/design/72_engine_plan/
on claude/trial-62). `[owner]` "Yes, all four" to Claude's recommendations:

1. **"Can I" scope, narrowed.** A player's own "Can I ...?" is a question (asks) only when they are checking the odds
   on a risky, costly or irreversible act (danger, money, using up goods, a crime, a lasting change); the game's
   answer should end in a one-word "Do it?" offer. For a free or reversible act, and on the player's own turn in a
   fight, "Can I X?" is the act. A "can I" said to someone in the scene stays in-world speech. This narrows ruling 1
   of batch 1.
2. **Swaps are one deal.** Every swap of goods is one trade step, whoever the other side is; sell and buy are kept
   for when the player names a sale or a purchase. This replaces the batch 2 ruling on W2/stall24, which is now
   trade, and the rule "a swap with a seller who buys and sells those things is sell + buy".
3. **Asking a seller for what they sell is buy** ("Odric, can you take us across?" to the ferryman), as with the room
   at the inn.
4. **Plans and hedges.** "I'll ...", "I want to ...", "I'd like to ...", "let me ...", "going to ..." are acts.
   "Maybe ...", "should I ...", "thinking of ..." are questions (asks).
