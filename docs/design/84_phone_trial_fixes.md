# 84 · Fixing the phone-trial bugs of 2026-12-10

**Approved by the owner on 2026-12-10:** "Go ahead with D1-D3". D4 was not taken, so no new kind of job is built; C1 only
stops bounties on kept animals. The bugs, traced to main `d2f2b3b`, are in
`C:/Users/tstil/Projects/meravia-evidence/2026-12-10_phone_trial_bugs/BUGS.md`. The draft this was made from, and its fact
check and goals review, are in the same folder. Code lines are at `d2f2b3b`.

**State:** built: f909 (A4), f910 (A1), f911 (A2), f912 (A5), f913 (A7), f914 (B1), f915 (B2), f916 (B3, with the owner's D5), f917 (B5), f918 (C1), f919 (C3) and f920 (C2). Brought onto main's code on 2026-12-29, when the owner asked for it ("yes begin 2 to 4"). The live replay below was never run.

**What changed on the way in, 2026-12-29.** Main had moved on 2 weeks. All twelve tests failed on it before the merge, so every fault was still there.
- **f910:** a remark is written from a moment now, not from `talk_request`, so it is not told what is owed; Maren answers through a townsperson's two calls now (doc 87): the first is told what is owed, the second, which writes her passage, is not.
- **f911:** the page check it leaned on (`CustodyPage`) left main with the Stage 0 cuts. What came of a heal is one line in RIGHT NOW; nothing checks the words that come back. When no words come back, no stock line stands in. f1064: "fix me up" and "see to me" are heard as asking again, and "who taught you to treat burns?" is not.
- **f913:** in the speech card of f1051, which came later: a bracketed deed at the head or end of a line goes into the card's round brackets, and a companion's words stand in quotation marks, as a townsperson's do. The turn's record is as it was.
- **f914:** the part about Maren's own talk path went with that path. A review found it kept "I nod, and climb." as talk; f1062 and f1064 send a
  last word that is a deed to the reader; only "friend", a hire's name and their like (`interpret.yaml` `called`) end a line said to them.
- **f920:** f1064: a request with sample exchanges before it (f1033) is mended from its own words, not from the first sample's.
- **f917:** f1063 builds the owner's D6: no roll only for an animal with an owner, which a farm or a town implies.
- **f919:** a key item named whole is found first (f1058's `named_key`), then by the stricter match, then (f1064) the one key item whose name holds the thing said: "the captain's dispatch" for the "sealed guild dispatch". "The sealed letter" does not find it.

Every feature is one feature with its own test in tools/sim, named by the fault it catches and run on a case other than the one
that found it. Before each build: a touch list made by search, then the builder's brief is frozen and fact checked (doc 70, 0.2).

## Decided

| # | The question | The owner, 2026-12-10 |
|---|---|---|
| D1 | Build these now, beside doc 72 (doc 70's decision 7 left open whether feature work pauses while the rewrite moves handlers) | Yes |
| D2 | Speakers are told what their step did not do, as doc 40 part 3 computes it for the narrator, given as f863's lines are for people by a fight (`data/rules/reply.yaml:120`) | Yes |
| D3 | A `kept` mark in data for animals people keep, approached and touched without a Stealth roll; the line "You lose sight of it." | Yes |
| D4 | A "bring back a lost animal" job | Not taken: nothing is built for it |
| D5 | f916: an attack naming an ability the character does not have (2026-12-15) | "plain attack": it goes ahead as a plain attack; only an ability the reading names that is left in the book is refused |
| D6 | f917: which kept animals are approached without a roll (2026-12-15) | "only if they have an owner which being in a farm or town would imply"; built as f1063: a kept animal has an owner where the land is farmland or a town (`data/rules/creatures.yaml` `owned_in`); anywhere else it is wild and rolls |

**Already ruled, so not a question.** Picking up something only spoken of (the "piece of paper") is doc 72's "fleece fault", left as it is until stage 8 asks the world (72_engine_plan.md:2766-2768). It stays there unless the owner asks for it sooner.

**The owner's current horse job** can only be finished by beating the horse. There is no past-save compatibility (2026-12-01): it is abandoned in Quests, not mended.

## The live replay

The two hunters came from the engine's own words ("The hunter sees draft horse"), so A4 is built first. Tonight's horse and
satchel lines are replayed live and judged once A4, A1, A2 and A5 stand. The model server is in use by the owner's trial game
until then, and the replay decides the two questions under "Measured after, then decided".

## Group A: what the player is told is true (pillar 1)

### A4 · f909 · The engine never names the player by a role word in text for a model

**What the player sees.** No strangers made from the player.

**Touch list** (by search, still to be completed at the freeze):
- `scenes/hunt_actions.py:77`: "The hunter sees…".
- `scenes/encounter_watch.py`:
  - :79 "The hunter stays…";
  - :182 "The observer's watch is interrupted by";
  - :212 "The observer withdraws";
  - :257-260, four "The observer…" sentences;
  - :270 "has lost sight";
  - :292 "The group notices the observer";
  - :295 "The observer loses contact".
- `scenes/world.py:6812`: "The hunter searches…".
- `scenes/combat_prompts.py:149`: "Open on the hunter's preparation".
- The reader's mode text in `engine/actions.py:61-71`.

**The change.** Each takes a form without a person where one exists ("Draft horse seen at a distance"), as doc 45 rule 7 prefers. Otherwise it says "the player", the narrator's own word for the player (the narrator's system prompt calls the model "you").

**The fence.** A scan of every string literal and f-string in `scenes/` and `engine/` that is passed to `narrate`, `CombatScene.begin` or a request's event. The case that started this was an f-string held in a variable before it was passed. The scan fails on a role noun as the subject for the player: hunter, observer, the group's observer; the role list is widened to hunter, observer, scout, listener, traveller, traveler, caller, viewer, watcher as the subject for the player (amended at review, 2026-12-10). It works as an allow-list of subject forms.

- **Test:** the player is never a third person in text for the model. The scan has one planted line, and the sighting event is rendered for a creature other than the horse.
- **Recordings:** the prompt text changes, so check that the goldens still replay; rebless only through the rebless skill.
- **Builder:** routine.

### A1 · f910 · A speaker is told what is still pending with the character, and what this step did not do

**What the player sees.** The watch captain, talked to by someone carrying his letter, knows a letter is meant for him and is not yet handed over. He asks for it instead of reading it aloud. A clerk knows an unfinished job is unfinished and does not say "your work here is done".

**Today.**
- A board posting's issuer is told whether the job is taken (`engine/stakes.py:144-152`, through `talk_asks`, `scenes/world.py:6095-6101`).
- The turn's decided rows reach a speaker only when the ledger has some for them (:6135).
- Nobody is told of an item carried for them, or that a job is unfinished.
- Nothing says what the step did not do.

As built (f910; the words are `data/rules/reply.yaml` `owed`):

```
owed.lines(ws, who, listener) -> [line]               # engine/owed.py: one function, for talk_request and hire_talk
  if listener is a townsperson and the scene holds a record for `who`:
    for each key item `who` holds (holding.reach(ws, who, ("key",))):
        if meant_for(listener, key, who): carried     # the delivery's own test; "...meant for you: <item>. It has not been handed to you."
    for each job of `who`'s that listener settles:    # the clerk a guild job, the issuer any other (as turn_in pays), the to_id
        ready if quests.done else open                # beside stakes.talk_lines' own line for an issuer, never in its place
  unless a fight is on, or ended this turn (combat_scene.ended marks the turn's `ran`):   # a fight's acts are no rows yet
    each not_done line, said only to one who could be its row's party and unless a row of this turn between `who` and
    listener is one of its rows (a row naming no character or no party counts):
      handed (to anyone; given, paid, received.sale, received.reward)
      finished (to one who settles a job of who's; received.reward, received.wage)
      treated (to one whose role has a heal, party.yaml kits; tended)
talk_request (on_talk and the remark): after the decided and earlier blocks, into the lines, the bearing and the knows
hire_talk: beside a companion's "now" (RIGHT NOW), so "nothing presses" still stands; companion_line is not told them
every give that stands writes `given` (of, to, item, count): give_goods on any route, and a key item's delivery
```

Maren's reply (mentor_talk) reads neither the decided rows nor these lines: she is left out of f910.

- **Test:** a speaker owed something is told it, and is told what did not happen. Cases unlike the dispatch:
  - a gatherer's delivery carried to a healer, before and on the turn it is handed over, and its issuer;
  - an unfinished hunt talked of with its clerk, a finished one, and one handed in;
  - a plain gift;
  - companions asked something (a priest and a fighter; a companion settles no job);
  - a remark after a fight won in the same turn.

  A bystander, and a second character's item, are never mentioned (`tools/sim/speaker_facts_910_test.py`).
- **Multiplayer.** Keyed by `who` throughout.
- **Builder:** complex (the turn's requests).

### A2 · f911 · The engine's answer to "heal me" reaches the companion's line

**What the player sees.** No promise of healing after "Nothing needs tending."

**Today.** `tend_when_asked` (`scenes/party_actions.py:1199-1204`) returns a bool, so the fact is lost before `hire_talk` (:572).

**The change.** The plain path takes the route the compound path already has. `tend_for_reply` (:1206-1209) builds a `CustodyPage(…, treatment=True)`, which `hire_talk` takes as `page_review` and checks (:865), as `scenes/world.py:5793-5799` does.

- **Touch list:** `tools/sim/hire_kit_test.py:156-162` relies on the return's truthiness.
- **Test:** every outcome of a heal asked of a companion reaches their line. Three cases: full health, too soon, and treated, by a companion other than Fana.
- **Builder:** routine.

### A5 · f912 · A find says what it is, and a found thing can be picked up

**What the player sees.** A search that finds what a job needed either finds a thing lying there, which you can pick up (the owner's road-find ruling, Q2: "let the player pick up items they find if they choose"), or a sign told as a sign. The narrator can no longer invent a satchel.

**Today.**
- `engine/matters.py:403-404` sends "THE PLAYER FINDS WHAT THEY WERE LOOKING FOR… Show the finding as it would be seen and handled", and makes nothing.
- Find paths also complete at `engine/events.py:368` and `engine/threads.py:349`.

```
the stakes call already writes a find path (engine/stakes.py:35, "a thing seen or found"):
  its schema gains  object: the thing, if the find is a thing; "" if it is a sign, a mark or knowledge
on a found path (all three places):
  object  -> placed on the ground here through the existing place-an-item path, never a direct list write
             (doc 72's fence on writes to things, 72_engine_plan.md:1188); event: "<object> was found lying at <the place>." + how
  else    -> event: "<how>. It is a sign or a piece of knowledge, not an object to take."
the character is self.acting, not ws.player (matters.py:394 reads ws.player)
```

- **Test:** a find is either a thing on the ground or said to be no object. Two different matters: one with an object, one with a mark on a wall.
- **Builder:** complex (a world write in the turn, and a model contract).
- **Left for follow-on work, not built in f912:** the reveals (`engine/matters.py` reveal, `engine/stakes.py` _open_matter) tell the narrator what the player finds "as a thing seen or found" and make nothing, the same fault.

### A7 · f913 · Speech is shown as speech

**What the player sees.**
- "(Osnard presses a heavy wax seal…) There." shows the bracketed part as narration and the rest as words.
- Companion lines have quotation marks like everyone else's.

**Today.**
- `engine/quirks.py:553-563` treats only a paragraph wholly in brackets as action.
- Companion lines go through `console.say` (`ui/console.py:400-416`, no quotes) where others go through `dialogue` (:445).

**The change.**
- A leading `(…)` span is split off a paragraph before `acted` is asked.
- The frameless companion line uses the quoted form.

**Touch list:**
- the other readers of `acted`/`acts_in`: `interpreter_context.py:63`; `contracts.py:392`, `:1063`, `:2466`; `gateway.py:369`;
- the gateway's own refusal of a bracketed paragraph changes, and must be stated in the build;
- the pin "Fine (and I mean it), then." at `page_words_848_test.py:1121`.

- **Test:** a stage direction never reaches the player as speech. Cases: a leading bracket, a trailing one, and one inside a sentence (stays speech).
- **Builder:** routine.

## Group B: what the player does is done (pillar 2)

### B1 · f914 · A line to a companion with an action in it goes to the reader

**What the player sees.** "I agree. I add the silver wire to my inventory" is read and acted on. Today Thyrun just answers.

**Today.** A line naming a companion is already checked clause by clause (`words_only`, `scenes/party_actions.py:596-606`), and goes to the reader when a clause is the player's own deed. Two gaps:
- A follow-up line without the name is checked only at its start (`hire_followup` and `action_line`, :500 and :390; `engine/actions.py:212` is start-anchored).
- "I add" counts as a speech tag (`SAYING`, :608) even with no speech after it.

**The change.**
- The follow-up check uses the same clause-by-clause test as a named line.
- A speech tag counts only when speech follows it.
- A mixed line goes to the reader whole, as named lines already do. There is no splitting and no second reader call, so it does not collide with doc 72 stage I's step record.

- **Test:** an action said after words to a companion is still done. Cases:
  - "Mira, good work. I head to the smithy." (passes today; kept as a guard);
  - an unnamed follow-up "Right. I draw my sword";
  - "I add the rope to my pack";
  - a pure chat line that stays chat.
- **Builder:** complex (the turn's routing).

### B2 · f915 · The markup repair drops only a talk it emptied

**What the player sees.** A whispered question in quotes is no longer thrown away.

**Today.** `scrub_markup` (`scenes/world.py:4132-4138`) drops every wordless talk when the line has quotes. That includes a talk the reader left wordless, with its words in its summary.

**The change.** It drops only a talk whose words the scrub emptied. A surviving wordless talk is spoken from the line's quoted words by the existing `markup.spoken` (`scenes/markup.py:50`, f824). This narrows an existing repair; it adds no repair for a misread.

- **Touch list:** the tests that pin this repair:
  - `actions_test.py:46`;
  - `own_words_845_test.py:503-504`;
  - `repairs_dropped_887_test.py:106`;
  - `approaches_826_test.py:478`.
- **Test:** a repair drops only what it emptied. Two lines, each speaking to two people, one in straight quotes and one in curly.
- **Builder:** complex (plan repairs).
- **Since f915** doc 42's 942-947 ("the game keeps no talk that said nothing" on a marked line) no longer holds: a talk read wordless beside another step is kept, and `markup.spoken` gives it the quoted spans no other step of the line says.

### B3 · f916 · An attack that names an ability opens with it

**What the player sees.** "I cast lingering smolder at the harpies" opens the fight with that spell.

**Today.**
- The dispatch (`scenes/world.py:4043`) calls `on_attack(intent, text)`, which uses only an `opener` argument that only other callers pass (:6531, :6902, :6922).
- The reader read the line correctly; the engine dropped the ability.

**The change.** When the intent names an ability, `on_attack` resolves it as `on_ability` does (:6490-6537), with the same refusals for an ability not prepared or not known, and passes its id as the opener.

- **Test:** a named ability is the fight's first blow. Cases:
  - a different ability and creature;
  - the `hunt_named` path;
  - an ability in the book but not brought;
  - an ability not known.
- **Builder:** complex (a fight begins in the turn).

### B5 · f917 · A kept animal is approached without a roll, and losing one says "it"

**What the player sees.**
- Petting the horse no longer loses it.
- A raven may still fly off. Its line says "it", and is never the whole passage nor added after narration that has the player touching the animal.

**Today.**
- Walking up rolls Stealth inside `watch_group` (`scenes/encounter_watch.py:234`). This is reached from `watch_quarry` (:285) and from `scenes/camp_actions.py:573`.
- A non-success forgets the animal (:288-298).
- `data/rules/creatures.yaml:30` is plural only.
- `engine/encounter_prose.py:145-155` appends it.
- `passive` means "avoids you" (bestiary.yaml:14). It is the wrong mark for this.

**The change.**
- A `kept: true` mark in `data/world/bestiary.yaml` for animals people keep (D3). `close_in` on a kept animal succeeds without a roll.
- The line becomes `lost_one` / `lost_many`, as `asleep_one` / `asleep_many` already are.
- `review` does not append a lost line when the step succeeded.
- The raven case is NOT built: a lost line standing as the whole passage, or added after narration of touching a wild animal after a failed roll (`engine/encounter_prose.py` review, and the capture in `observation_answers`), stays as before, because changing how the encounter check replaces a contradicting passage is a design of its own (not built; left for the owner, 2026-12-10).

- **Test:** a kept animal is approached without a roll. Cases: a goat and a dog. A deer and a wolf still roll, and so do a goat and a dog met in the forest (f1063).
- **Data:** yes, so re-stamp the goldens and fight fixtures last.
- **Line:** the owner reads it first.
- **Builder:** routine.

## Group C: the generator, the gate and a lookup

### C1 · f918 · No bounty on a kept animal, and a posting knows what finishes it (pillar 1)

**What the player sees.** No more "Bounty: the draft horse… find it and bring it back".

**Today.**
- `_bounty` (`engine/quests.py:312`) has no filter; `_hunt` (:292) and `nearby_bounty` (:334) skip passive creatures.
- The reason prompt (`engine/stakes.py:27-39`) is not told what finishes each kind.

**The change.**
- `_bounty` takes the same filter as the others, with the same `None` when nothing is left (:310).
- The stakes request is told, per posting, what finishes it, from data:
  - a hunt is a count;
  - a bounty is the creature beaten, killed or taken alive (Q28, "A bounty taken alive counts"; `tally_foes`, `scenes/guild_actions.py:574`);
  - a delivery is a handover to the named person.
- No new refusal: one refusal in this one call would cost the whole board its reasons (`engine/stakes.py:93-96`).

- **Test:** a posting's kind and its words agree. A roster with only passive animals gives no bounty. The stakes request for each kind carries its finishing line.
- **Builder:** routine.

### C3 · f919 · A thing given or shown must be named, not guessed from one word (pillar 1)

**What the player sees.** "Give the sealed guild dispatch", with only a guild badge held, says you have no such thing. It no longer shows the badge.

**Today.** `find_key` (`scenes/inventory_actions.py:134-141`) takes any key item sharing one word.
- Its callers: `refuse_key` (:147), `on_discard` (:240), :277, and `on_give` (:927, :937).
- Doc 72 moves `give` only in stage 5 (72_engine_plan.md:1949), not yet designed.

**The change.** `find_key` asks doc 72 B1's resolver, already on main (`holding.resolve`), over the character's key items. A miss refuses through `refuse_key`.

- **Scope:** the stricter match applies to the item phrase the reader gives only; a match on the whole typed line (no item read) is left as it is, to doc 72's D9.
- **The rule as built (f919):** every word of the reader's item phrase, reduced by `holding.words`, is a word of the key item's name; the matches are ranked by `holding.resolve`. `resolve` alone would still match on one shared word, so this filter runs ahead of doc 72's open D11 (which thing a typed name means) for key items only, and is replaced by D11's ruling when it is made. Proposed to the owner, not built: a match also when the phrase's head word is a whole word of the name (it finds "the rusty key", "the guild letter" and "my adventurer badge" again and still refuses the wrong items), and in `on_give` the tied item that `delivers()` to the person preferred.
- **Touch list:** B1's finder census (it may only fall).
- **Test:** a key item is matched by its name. A held "iron key" and "give the old iron lantern"; and the badge case.
- **Builder:** complex (doc 72's lookup).

### C2 · f920 · The gate mends an underscore-joined word before refusing (pillars 1 and 5)

**What the player sees.** A whole fight opening is no longer lost to "wing_can".

**Today.**
- `engine/hygiene.py:136-137` refuses an underscore-joined pair as a game label.
- `hygiene.clean` (:256-263) mends exactly that for display.
- The retry copies the draft and stops on a repeated reason (`llm/gateway.py:469`).

**The change.** An answer-level mend before `hygiene.problem`, after the escapes mend that already precedes it (`llm/gateway.py:357-360`). It mends only underscore-joined words, kind `id`. Placeholders are not mended: `clean` deletes them, which would leave broken text. They and codes stay refused as today. A `#command` is not touched.

**The rule as built (f920).** For every task the gate reads (`guard.guarded`), the gateway mends a copy of a parsed answer (`hygiene.unjoin_answer`, over the fields the dash and escape mends walk) before any check reads it: outside a `#command`, each underscore-joined word (`SNAKE`, `TRAILING`) is written as its words, as `clean` writes it, or as the request writes them when it writes them as a name ("osnard_vell" with "Osnard Vell" in the request: a run of the same words, first and last capitalised, not a heading in capitals), and counted under `id` once the answer is taken, one for each line mended. An id copied from the request is mended like any other, since a word sent back is the one most likely written again. Left as written, so the gate still refuses them as before, because they are codes and not words run together: anything inside a code (`CODED`), a word before a placeholder brace, and a joined word holding a digit, written in capitals or holding a machinery word (`situations.yaml` `machinery_words`), a joined field name of any record class in the game's own code (`hygiene.game_fields`, imported once from the modules in `hygiene.RECORDS`, which the test keeps whole from the source; `max_hp`, found by the build's review) whether or not the request names it, and anything inside braces or square brackets (a placeholder such as `{place_name}`, a cited id such as `[tithe_boxes]`; found by the blind check). The close of a markdown emphasis ("_soft words_") is never mended, so it is never half mended. A townsperson's words (`NPCReply`, `NPCSpeech`, `NPCRemark`, `Parting`) reach the mend too: their contracts now refuse only an asterisk and an underscore the gate neither mends nor names (`hygiene.loose_underscore`: "_softly_", an underscore opening a word or standing alone).

- **Test:** an underscore-joined word never costs the passage. A planted one in a narration, an opening and a spoken line. A placeholder and a `#goto` are still sent back.
- **Builder:** complex (the gateway; it changes every passage, so it is not in the small first group).

## Traced next, before they are planned

- **T1.** The board postings invented when the player looked at the board (morning, turn 52). Is the board given to the narrator when the player looks at it? Doc 40 calls this kind of fault "an input fault, fixed in what the narrator is given".
- **T2.** Morm's false answer that hiring is not done at the guild (morning, turn 50). Is the board's list of hires given to the clerk when asked about hiring (`brief.asked`, `scenes/world.py:6147`)?

## Measured after, then decided

After A4, A1, A2 and A5, tonight's lines are replayed live and judged. Two things are decided from that replay, not before:
- **A check for acts a speaker claims.** If it is still needed, it joins doc 40 step 1's one fact pass, keyed to the verbs of each action kind (`actions.BY_KIND`), with one send-back and the second answer standing (docs 37 and 40).
- **Doc 40 step 6** (approved): a narrated person made real where the place could have them, sent back once where not. It is built when a case the engine did not cause appears.

## For Codex's reading-accuracy work

Each of these is a reading case, never a repair of its own (the owner's rows of 2026-11-17 and 2026-11-23):
- A handover said in words ("I’ve been sent from the guild to give them something") is read as talk (turns 59 to 68).
- "guide the horse back to parth" is read as a search (turn 100).
- "Which contract should we do first?" is aimed at a bystander, not the new party (turn 54).
- The shout at the invented hunters went to Thyrun through the plan audit (turn 101).
- "Can I mark this quest as complete?", asked of the game, is taken as in-world speech (turns 61 to 68). The owner's key check of 2026-12-06 rules this kind of question.
- Unarmed acts (a leg sweep, a punch) are played as wand attacks without saying so (morning, turns 21 and 28).
- "I lean in so only the guild master can hear me “has morm always had a stick up his butt?”" was read as a talk marked `force: true`, its words in the summary (morning, turn 46). Since f915 that talk is kept, so it is ruled as a deed, and when the ruling changes nothing it shows "Your action could not be settled." and the guild master never answers.

**For doc 43** (combat on the one ruling, unread): "attacking before they’re ready" had no effect. Only a Stealth success sets the foes unaware.

## Order

1. **A4.**
2. **Small and contained, one feature at a time:** B3, B2, A2, A7, C1.
3. **A1, A5, B1, B5, C3.**
4. **C2.**
5. **The live replay, judged**, then the two decisions above.

Each group ends with a goals review, a full suite on the merged tree and a phone sitting on the live narrator.
