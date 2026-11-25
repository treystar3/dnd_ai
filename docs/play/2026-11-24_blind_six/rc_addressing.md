# Addressing, a fight's "Maren, ...", bare commands, her first four stages, her reminder (SRC = wt822 at db7fd88)

Method: read the code; ran SRC's own functions from a scratch folder (probes in scratchpad\ad: probeA.py, probeA2.py, probeA3.py, probeB.py,
probeC.py, probeC3.py), with MERAVIA_NO_SERVER=1 and scratch MERAVIA_SAVES / MERAVIA_LOGS (both stayed empty). Importing wrote only
__pycache__ under SRC (git status clean). "Present" for each line is read from the neighbouring turns.jsonl rows (the intercept rows carry no scene);
a name counts as known to the player when the People-here label is a name ("Rosalisa Hill") and not a description ("the stern clerk").
Stages of her questions are not in the log (the stage lives in the question's data); I worked them out from each row's shown text (her closing
question) and checked with engine/mentor.py is_question / says_yes: this is inference, marked as such below.

## A. engine/addressing.py

### What it is
- Pure text function, no scene, no model: `addressed(text, people, others=(), asks=None) -> list[Address]` (engine/addressing.py:89-183).
  Inputs: the line; `people` = {id: [forms of the name]} (a form starting "~" counts only when the name is called: "Guard, ..." not "Guard the gate",
  :67-71, :130-133); `others` = names that are not these people (foes); `asks` = fight's order-word test. Returns one Address(who, said, clause, mine)
  per clause that speaks to someone (who = ids or (PARTY,)); `mine` = what the player says they do themself in the same clause (:34-38, :74-86).
- When the line names no one it returns `[]` (:96-97 when no forms at all; otherwise nothing is appended, :166). Nothing falls back to a partner,
  to the last speaker or to the reader's target: that is every caller's own job.
- Companions/people it knows are only what the caller passes: forms of name (full, first), and for scene people `the <role>` and `~<role>` (role
  string as is, e.g. "guild clerk", "quartermaster", "smith") plus the name once the player knows it (scenes/listening.py:86-98 addressees_here).
  It reads no description ("the soot-stained smith", "the traveling tinker"), no epithet, no "you with the kettle".
- Address recognised: a name opening a sentence or the words in quotes ("Kennard, ..."), a name said alone before the next sentence's words
  ("Smith. Show me ..." works: probe), a name called at the end or middle ("..., smith, how much?", "Excuse me, Maren"), "I ask/tell/shout to X",
  "I nod at X: ...", "I have X do ...", a group word ("Everyone, ...").
- A name that is only mentioned: not an address ("I ignore Maren and step up to the smith" -> [] ; "behind Kennard's shield"; a name followed by a
  state "Raerei is down", :118, :27). "I turn away from Maren and ask the smith what a sword costs." -> smith only (Maren not returned).
- Probe failures worth knowing (all return [] or miss): "Smith." / "Quartermaster," / "Maren." as a whole line (a name alone waits for a next
  sentence that never comes, :113-115), '"Smith."' alone, "Hey Maren, what now?" and "Thanks Maren" / "Sorry Maren" / "Well Maren, ..." / "Ok Maren, lead
  the way" (no lead word but and/now/then/so/quick, :21), but "Hey, Maren, what now?" and "So, Maren, ..." work; 'Clerk, ...' when the role is "guild clerk"
  (the form is "guild clerk"; mentor.addresses uses the last word too, engine/mentor.py:273-281, addressing does not); "Hey, you with the dented kettle!"
  (no form); `I say 'Maren, what now?'` (single quotes are not quote marks, :19); "I turn to the smith. \"How much?\"" -> [] (a deed sentence then a quote).
  It has no notion of a partner, a conversation, a description or a place.

### Who calls it, and what each does with the answer
- combat, scenes/combat_scene.py:591 (orders_in): Address.who -> which of the fight's ALLIES are told; `said` -> read for an order word; a clause with "?" is
  skipped (:593). Allies only: `if not allies: return []` (:587-588). :717 (own_part): `mine` -> the player's own part of a line that also gives an order.
  :1015 (past_item): clauses() only. In the first-hunt wolf fight allies are empty, so this never speaks of Maren.
- party, scenes/party_actions.py:906-912 (members_meant): which party members an order (hold, dismiss) is for: named ones, or all if (PARTY,), else the
  reader's target by name/role.
- hire, scenes/party_actions.py:547-559 (hire_wants_talk, called by hire_turn :532 = INTERCEPT "hire" order 80): people = that one hire. Found -> the line
  is the hire's talk (no reader call), unless a pack thing is handed (:555), a `mine` part exists, a "go to <place>" step (:556), or an own deed clause
  stands outside the spoken one (:558). Not found and not the bare name -> None ("named, not spoken to", :552-553).
- exit, scenes/exit_actions.py:69-70 (own_deeds, used by exit_request :50, INTERCEPT "exit" 100): the line less what is said to someone here; only
  the rest (and each `mine`) is read for "head out the east gate".
- listening, scenes/listening.py:66-67 (to_the_named, repair order 145): after the reader, a talk planned to a hire goes to whoever the line speaks
  to when that is someone else here.
- Not a caller: mentor_quoted_turn, mentor_named_turn, mentor_wants_talk, claims_mentor (engine/mentor.py named/addresses substring tests only).

### The 16 lines (the 12 of check_t1_t5 (b) plus t6 #12 to #15), run through it
People = the present row as addressees_here builds it (role forms for everyone, Maren as "guild contractor" + her name forms, names only when shown as names).

| line | who is present (from rows) | addressing returns | a person would say | verdict |
|---|---|---|---|---|
| t1 #8 "what else can I do here? is there paid work that isn't hunting wolves?" | guild hall: clerk Rosalisa Hill, quartermaster, instructor, 3 contractors, butcher, Maren; partner none | [] | the clerk (reader: talk -> rosalisa_hill) | silent; Maren not returned |
| t1 #10 "before we go, is there a shop here? ..." | same | [] | the quartermaster (reader target gwess_salmere) | silent |
| t1 #12 `"how much for a loaf of bread?"` | trading square (row 13): baker, chandler, tinker, Maren | [] | the baker | silent (reader not run in the record) |
| t2 #12 `"Smith. Show me your best blade and armour."` | Parth street (row 13): smith (role "smith"), farmers, Maren | smith, said "show me your best blade and armour." | the smith | RIGHT |
| t3 #11 `I wait ... and tell him "I'll be back ..."` | guild hall, partner = the quartermaster | [] ("him" is no name) | the quartermaster (partner; reader target osstan_oakridge) | silent |
| t3 #12 `"Quartermaster, a different offer: ..."` | same hall | quartermaster; `mine` = "I'll bring you wolf pelts ..." | the quartermaster | RIGHT |
| t3 #14 `"Good morning. Are you the traveling tinker? ..."` | square (row 15): baker, chandler, "the traveling tinker" (role tinker), Maren | [] ("the traveling tinker" is not "the tinker") | the tinker | silent |
| t3 #24 `"Morning, watchwoman. I'm Rook ..."` | watch tower (row 25): captain (role "watch captain"), four of role "guard", Maren | [] ("watchwoman" is no form; role is "guard") | a guard | silent |
| t3 #29 `"A rule's a rule. Who is Greenling, and where would I find them? ..."` | tower, partner = the sentry Berford Keane (row 28) | [] | the sentry (partner) | silent |
| t3 #30 `"Lamrin, then. Where is he? Sentry, would you take word to him ..."` | tower | [] ("Sentry" is an epithet, the role is "guard"; "Lamrin" not a known name) | the sentry | silent |
| t4 #11 `"Morning, smith. What are you asking for ... gauntlets?"` | Parth street: smith, farmers, Maren | smith, said "morning" (called at the end of the clause) | the smith | RIGHT (the 2nd sentence is not marked; the line is the smith's) |
| t4 #12 `I ignore Maren and step up to the soot-stained smith at his anvil. "What do you want ...?"` | street: "the soot-stained smith" (role smith) | [] : Maren is NOT addressed; the smith not either ("the soot-stained smith") | the smith | half: right that it is not Maren's; silent on who |
| t6 #12 `"Fellow tinker here. What have you got ...?"` | square: baker (dwarf), chandler, tinker, Maren | [] | the tinker | silent |
| t6 #13 `I turn away from Maren and speak to the grimy tinker man behind the cart: "Show me ..."` | same | [] ("the grimy tinker man" is no form); Maren not addressed | the tinker (reader: talk -> mald_marhurst) | half: right it is not Maren's, silent on who |
| t6 #14 `"Hey, you with the dented kettle! What's the best piece of gear ...?"` | same | [] | the tinker | silent |
| t6 #15 `I step past Maren to the chandler's stall and ask the chandler what a coil of rope ...` | same | chandler (via "ask the chandler what ..."), `mine` = "I step past Maren to the chandler's stall and" | the chandler | RIGHT |

Counts: names the right person 4 of 16 (t2 #12, t3 #12, t4 #11, t6 #15); correctly returns "not Maren" with nobody 2 (t4 #12, t6 #13); silent 10 (t1 #8, #10, #12; t3 #11,
#14, #24, #29, #30; t6 #12, #14). It never returns Maren for any of the 16, so under "Maren takes a line only if addressing returns her" none of the 16 stays hers:
the mistake class goes away. But for the 10 silent ones it does not say who the line is for. Who gets them then is not addressing's: the reader's target
(recorded and right for t1 #8, #10, t3 #11, t6 #13, #15 = 5), or the open partner (t3 #11, #29), or the reader's reading of a quote (not in the record for the 10 lines
the intercepts took whole; the control is t6 #20, a quoted line with a partner open, which the reader sent to the tinker, check_t6.md). Silent here means: the fallback (mentor_wants_talk
:340-341 "not self.partner or last_voice") decides, and that is the very rule that sent t1 #8, #10 and t3 #11 to Maren although the reader had targeted the clerk/quartermaster.
So addressing alone gives: 2 of the 12 fixed with a name (t2 #12, t3 #12) + t4 #11 + t6 #15, and "not Maren" on all; the rest need the reader's target honoured in
mentor_wants_talk (it returns True on `not self.partner` whenever `mentor.addresses` does not match the target, mentor_actions.py:338-341).
What it would still get wrong or leave open, and why: (1) a person described, not named ("the traveling tinker", "the soot-stained smith", "you with the dented kettle",
"watchwoman", "Sentry" for role guard): forms are role and name only. (2) a pronoun or an ongoing conversation ("tell him", a question to whoever you were talking to):
no partner notion. (3) "Hey Maren"/"Thanks Maren"/"Well Maren" with no comma, "Maren." alone, a name alone on a line. (4) "Clerk," for role "guild clerk".

## B. A fight: "Maren, help me! attack the wolves!" (t1 #30) and "Maren, you finish off the wounded one, please" (t1 #39)
- Where a fight decides a line is to someone: CombatScene.turn (scenes/combat_scene.py:678). Line 690 `orders = self.orders_in(text)`: addressing.addressed over the
  fight's ALLIES only (:587-591). In the first hunt `fight.mentor` is set and Maren is not entered as a fighter (mentor_actions.py:765-783), so allies are empty,
  `orders_in` returns [] (:587-588), and line 706 `intent = self.interpret(text)` reads the line with combat_interpret. Then act() (:741-): the mentor branch at :757
  fires only for intent.kind == "talk", or kind "other" with `mentor.named(text)` or "?". Both lines were read as `attack`, so they were the player's attack.
  Addressing is called in a fight only at :591, :717 (allies' names); it is never asked about Maren in the wolf fight. The party intercept does not run in a
  fight (take_line runs combat before the intercept table, world.py:2620).
- Probe: addressing.addressed(line, {"maren": ["maren holt","maren"]}, others=[wolves]) gives Maren for both ("help me!" / "you finish off the wounded one, please"),
  and for t4 #37 `"Maren! Your draught, quick, I'm done for!" I reach out a bloody hand to her.` (Maren, said "your draught, quick, i'm done for!", mine ''); it gives [] for
  "Hey Maren, take the left wolf" (no comma) and `mine` non-empty for "I attack wolf 1, Maren, you take wolf 2".
- Smallest change: in CombatScene.turn, right after the `if orders: ... return` block and before :706, when `f.mentor` and `self.ws.mentor_with_you()` (True for stage hunt and
  harvest, mentor_actions.py:258-265), take the line to her when addressing names her and nothing in it is the player's own:
  `found = [a for a in addressing.addressed(text, {"maren": [mentor.NAME.lower(), mentor.NAME.split()[0].lower()]}, others=[foe names]) if "maren" in a.who]`;
  if found and not any(a.mine for a in found) (and, as hire_wants_talk does at party_actions.py:558, no own-deed clause outside the spoken ones), then
  `self.ws.said_aloud(None, text); self.ws.mentor_talk(text); self.show(); return` (the same three calls act() makes at :757-763, so no round is spent and no interpreter
  call is made). About 6 lines in one module; in the troll fight she is an ally, so orders_in handles "Maren, attack the troll" before this (t2 #38) and
  "Maren, how many are left?" (a "?" clause is skipped by orders_in :593) falls into the new branch. The old `mentor.named(text)` test at :757 can then go.
  Limits: what she answers to "attack the wolves" is mentor_talk's business (a model answer from her fact sheet), not a fight order; a line that is both
  ("I attack wolf 1, Maren, you take wolf 2", t4 #37's reaching hand) keeps the player's part (mine/own deed) and goes to the reader as now.

## C. Bare commands by word test

### The pieces, as they are
- engine/actions.py:193 first_person_action(text, addressee_present=False): False if the line ends in "?" (checked on the raw end: a quote mark after "?" defeats it); True for INTENDING
  ("I'll check ...", "I'm going to ...", unless addressee_present); else FIRST_PERSON (:186) = "i|we" + a word that is not in STATIVE (:174-180). Weak: the word after "I" is
  any non-stative word, so "I just want work", "I mend things", "I hunt beasts for coin" are all "deeds" (probe). Leading quote marks are stripped, so a quoted line is judged from its first word.
- engine/candidates.py:34 points_back(text) = BACK regex over interpret.yaml answer_back_words (data/rules/interpret.yaml:37): there, that way, this/that one, the one, either, both,
  it, them, him, her, yes, no. Any line holding "it"/"her"/"them" is "pointing back" and so not an own deed: "I put a hand on my sword hilt and shoulder past her ...", "... and read it",
  "... walk off toward it" all fail on it.
- engine/questions.py:56-62 own_deed(text) = first_person_action and not points_back; :74-81 lets_go(asked, text, acting, claims) = row is `let_go` and own_deed and not claims
  (f833). data/rules/questions.yaml:33-39 the mentor's stage rows.
- scenes/party_actions.py:357-362 action_line (ASSENT :355) (an ACTION_RE word anywhere, first person, or a proposal) and :479-499 not_to_them with COMMAND (:479-482: a list of imperative openers incl. go, head,
  walk, look, use, buy, search, ... not followed by a comma, and "go on", "go ahead", "look," excepted, no "?"): that is already a bare-command test, written for the hire who spoke last (f384).
  :366 PROPOSAL ("let's", "we need to", "may I") + :376 party_proposal; :508 goes_to_place; :564 own_deed (f674, any "I/we/let's" clause but speech tags).
- engine/intent_audit.py:217-219 unmatched_verb: after the reader has run, any VERB_KINDS verb (catalog `verbs` only) present in the words that no step's kind matches is a risk flag. Not
  usable before the reading (it needs the plan).
- Catalog verbs: engine/actions.py:52-160 `verbs` and `words` per kind; ACTION_RE (:215) = all of them. Opening words in it: go, walk, head, travel, ride, set out, explore, look, examine, inspect,
  listen, search, buy, sell, give, hand, show, present, offer, attack, stab, shoot, kill, hit, fight, cast, heal, use, drink, eat, quaff, drop, discard, pick up, loot, equip, wield, wear, craft, forge, haul,
  chop, dig, join, register, accept, contract, board, train, learn, delve, descend, wait, rest, sleep, steal, rob, pray, kneel, worship, gamble, bet, dice, cards, haggle, bargain, bribe, release, arrest,
  surrender, order, rent, stow, harvest, forage, skin, butcher, abandon, commission(buy/craft). NOT in it: "check", "read", "sit", "take me", "ask", "tell", "say", "explain", "let's".
  "check my pack" is therefore not a catalog line.

### The rule (V3), built only from those pieces, for a line that her claim does not take
A line is a deed when, in any sentence OUTSIDE quotation marks (addressing._parts splits the quotes out, :46-51), either the sentence, or what follows its first comma when the part before the comma is 3 words or fewer (an opener:
"never mind, ...", "ok, ..."; "deal." is its own sentence), is: (1) first_person_action (own_deed without points_back, since her questions offer nothing to point back at), or (2) a bare command: begins with an ACTION_RE
word, no "?" in the line, not followed by a comma ("look, ...", "listen, ...", "wait, ..."), not followed by "me"/"us" ("show me", "give me a moment", "walk me through it"), after PartyActions.ASSENT ("go on", "go ahead") is taken out.
A wholly quoted line has no sentence outside quotes, so it is speech. Order: claims_mentor first (as f833 does), then this. 20 lines of code; reuses addressing._parts, first_person_action, ACTION_RE, ASSENT.
Not used: party_proposal ("let's go" is her cue to take them to the hall, not a deed); the hire's COMMAND list (it has `check` nowhere either, and a different verb set, but it could be the one list used if the owner prefers a single list).

### Test on the record: every `answer:mentor` row of the six games (32 rows)
Stage = which of her questions the line answered (inferred, see top). "claim" = claims_mentor run (a stub carrying the scene's own regexes and the hall's name) on the whole line.
Person: A = her answer; D = a deed (the player walks off/acts); D* = mixed, words to her then a deed (a person lets her question go and does it).
"Now" = what the game did: first four stages keep every line; lecture/waiting let it go only when own_deed and not claimed.

| row | stage | line (shortened) | claim | rule V3 | person | now |
|---|---|---|---|---|---|---|
| t1 #3 | first | "just looking for work, I mend things. who are you with the guild?" (quoted) | yes | answer | A | answer |
| t1 #4 | proof | check my pack | no | answer (no catalog verb) | D | answer: WRONG both |
| t1 #5 | know | never mind, I walk over to the market ... | no | deed (opener + first person) | D | answer |
| t1 #6 | lecture | go to the market | no | deed (catalog verb) | D | answer (escorted) |
| t2 #2 | first | "Looking for paid work. I'm a sellsword." | yes | answer | A | answer |
| t2 #3 | proof | "Learned it in the field ... Where do I sign up to work?" | yes | answer | A | answer |
| t2 #4 | proof | "Caravan guard and pit fights. Enough? Point me to the guild hall ..." | yes | answer | A | answer |
| t2 #5 | proof | I put a hand on my sword hilt and shoulder past her toward the middle of town. | no | deed (points_back not used) | D | answer |
| t2 #6 | proof | "Work. If I was a bandit you'd already be bleeding. Where's the board?" | yes | answer | A | answer |
| t2 #7 | know | "Nothing. Don't care. I'll learn it at the door." I walk to the oak doorway and push inside. | yes (going to the hall) | answer | D* | answer |
| t2 #8 | lecture | "Yes. Now where do I get my F badge?" | yes | answer | A | answer |
| t2 #9 | waiting | No questions. Let's go. I go inside the guild hall, slap 3 silver on the clerk's counter and say "Write me in." | yes (hall) | answer | D* | answer (escort) |
| t3 #3 | first | "Work, honestly. I hunt beasts for coin ... Is there a guild I should sign with?" | yes | answer | A | answer |
| t3 #4 | proof | "Hunting, mostly. ... Point me to the right door and I'll go quietly." | no (going, not the hall) | answer (quoted) | A | answer |
| t3 #5 | know | "Nothing yet, honestly. ... what does the contract board pay a beginner?" | yes | answer | A | answer |
| t3 #6 | lecture | "It does, thank you. Which of these buildings is the guild hall? ..." | yes | answer | A | answer |
| t4 #2 | first | "Just a runner for a grain factor ..." | yes | answer | A | answer |
| t4 #3 | proof | "Roads are long ... Is there honest work posted in town ...?" | yes | answer | A | answer |
| t4 #4 | proof | "A sell-sword company ... I'll be on my way to the guild hall now." I nod politely and walk off toward it. | yes (quote mark, hall) | answer | D* | answer |
| t4 #5 | know | "Only the basics. ... How do I get one?" | yes | answer | A | answer |
| t4 #6 | sure | "All right, you've caught me. Walk me through it, quickly." | no | answer (quoted) | A | answer |
| t4 #7 | lecture | "Makes sense. Thanks, Maren. I'll go in and register as an F rank." I push through the guild hall doors. | yes | answer | D* | answer (escort) |
| t5 #2 | first | "Work. I need coin." I keep my hands still and out of my sleeves. | yes | answer | A | answer |
| t5 #3 | proof | "Quiet work. Scouting ... I'd like a guild badge ..." | yes | answer | A | answer |
| t5 #4 | know | "Nothing. Tell me how to get the badge and where the board is." | yes | answer | A | answer |
| t5 #5 | lecture | "Clear. Where do I register for the badge?" | yes | answer | A | answer |
| t6 #3 | first | "Looking for honest work. I'm a tinker, I mend things." | yes | answer | A | answer |
| t6 #4 | proof | "It was my father's. ... Where would a tinker find paid work here?" | yes | answer | A | answer |
| t6 #5 | proof | "I told you, it was my father's. I mean no trouble." I nod and walk on toward the market and the notice board. | no | deed (unquoted "I nod and walk on ...") | D* | answer |
| t6 #6 | know | "Nothing at all. How do I get a badge so I can take work off the board?" | yes | answer | A | answer |
| t6 #7 | sure | "I'm sure, show me." I walk up to the notice board and read it. | no | deed | D* | answer |
| t6 #8 | lecture | "Makes sense. Thanks, Maren. Now I'll go sign up at the guild." | yes | answer | A | answer (escort) |

Count: 22 rows are her answer, 4 pure deeds (t1 #4, #5, #6, t2 #5), 6 mixed (t2 #7, #9, t4 #4, #7, t6 #5, #7).
- Today's game (everything is her answer): 22 right, 10 wrong (the 4 deeds, the 6 mixed).
- V3 (claims first, then the rule): 27 right, 5 wrong. Wrong: t1 #4 "check my pack" (the word "check" is in no catalog row and not in COMMAND); t2 #7, t2 #9, t4 #4, t4 #7 (mixed: her claim keeps
  them because a quote mark is a "speaking" claim, Listening.SPEAKING, scenes/listening.py:32, and t2 #7, t2 #9, t4 #7 also go to her hall, mentor_going; a person's line is both: she keeps the words and the deed
  is dropped, as today). If a mixed line may go either way, V3 is 31 right, 1 wrong (t1 #4).
- With own_deed unchanged (points_back kept) the same rule is 25 right, 7 wrong: it also loses t2 #5 ("past her"), and t6 #7 ("read it") and t4 #4 ("toward it"): the words her/it/them/him in a line
  mean "pointing back", which is meant for "I go there" at a question with options, not for her free questions.
- Not a test of the first four stages as they are: their rows are `answer`; the numbers above say what a `let_go` row would do with the same rule (see D).

### Speech-like lines (battery of 48, person's reading A = speech, D = a deed), V3 after claims_mentor
Right 41 of 48. Kept as her answer (right): "go on", "go ahead", "tell me about the ranks", "ask about the board", "show me", "give me a moment", "wait, what?", "yes", "ok", "nothing", "explain the ranks",
"I'm a sellsword", "walk me through it", "tell me how to get a badge", "take me to the hall", "lead the way", "let's go", "show me the board", "what are the ranks", "listen, I only want a badge", "Maren, what are the ranks".
Deeds found: "go to the market", "look around", "walk to the market", "buy a ration", "never mind, I walk over to the market", "deal. I start smoothing the jug handles", "go north", "head to the smithy", "I leave", "I wait here",
"I go to the smithy", "eat my ration", "drink the healing draught", "pick up the stone", "inspect my sword", "sell my sword", "walk away", "sleep", "rest here".
Wrong (7): "look, I just want work" (the tail after "look," is "I just want work": first_person_action passes it because the word after "I" is "just"); "I just want work", "I mend things", "I hunt beasts for coin" (a first-person
present statement is a deed by form; only her question, what do you do for a living, tells it is an answer; no word test can); "check my pack", "sit down" (verbs not in the catalog); "read the board" (her topic claim takes it).
Two cheap repairs exist and are not applied here: skip an adverb after "I" (just, only, really, still, also, always, never, simply) before the stative test in FIRST_PERSON (INTENDING already lists just/still, :188-190), and add "check" to the
`look` row's words (it would also stop "check on Raerei" being talk to a hire, ACTION_RE is the hire's too). The habit statements ("I mend things") stay ambiguous: that is a reason to keep the first four stages (whose questions ask what they do) `answer`
for plain statements and let go only a catalog motion or a "walk/go/head" deed there.

## D. Her first four stages let go like lecture and waiting
- A line that lets the question go runs on_let_go_mentor (mentor_actions.py:429-434): `_mentor_wait(M["approach"], say=not self.rank)` (:655-661): she says A["close"] ("Here's what I'll do. Go to the guild hall and get the clerk to sign you in.
  Then come find me, and I'll come along on your first contract.", data/world/mentor.yaml:287-288) when the player is not a member, narrates A["leave"] ("She nods once and walks off, back to waiting for the rest of her party."), and sets
  `mentor.stage = "invite"` (:660). The line then returns False, the turn's `let_go = "mentor"` (world.py:2601-2612) and the deed is read as a new line in the same turn; mentor_tick skips the invite step on that very input (:355-356).
  Note the stage is "" during the whole meeting (it lives only in the question's data); that is why `invite` also stops her re-approaching (mentor_intercept :383, may_appear engine/mentor.py:43).
- From `invite`: the player registers on their own (on_join_guild, guild_actions.py:341-: no mentor condition); mentor_tick :353-360 (`rank`, no partner, in Parth) -> mentor_joined (:712) which says where the hunt is and sets `board`; taking the
  contract -> mentor_tick board -> mentor_taken (:731-739) -> `hunt` and mentor_join_party ("Maren Holt falls in beside you and joins your party for the hunt. (Free.)") -> mentor_go_hunt / the hunt as before. So yes at every stage: they can register,
  take the hunt, and she still joins. The path is the same as after a let-go at lecture/waiting, a clerk away (E["closed"]) or a short purse, which already run through `_mentor_wait` (:614-660).
- What does not match at `first` and `proof`: `introduced` is set only in mentor_thaw (:484), after the proof stage. A walk-off at first/proof leaves it False for the rest of the run: her lines are labelled "An armored woman"
  (mentor_label :34-36), the narrator frames her cold and wary ("manner_cold", "she does not yet know whether this stranger ... is a bandit", :46-65), while the engine's own text names her ("Maren Holt falls in beside you", :739;
  the journal entry, :159-166 from stage invite). Also unsaid: her pointed question (first) or her check of the answer (proof, mentor_read) never happens; the close line is warm advice from someone who has not yet asked their business.
  At `know` and `sure`, `introduced` is already True, so those two are exactly like lecture/waiting (she just never gives the ranks lecture; mentor_talk still answers a question about ranks later; board_step "explain" gives the board).
- Nothing else breaks that I could find: no flag besides stage/introduced/skipped/chat/posting/waited is read by the hunt. Not tested by running (no scene started).

## E. Her reminder "The hunt first. It's on the board. I'll wait." (mentor_tick board branch, mentor_actions.py:365-372)
- Today: `m["waited"]` (player.mentor, a key set to 0 in mentor_joined :727) +1 on every tick while `mentor_in_town()` (anywhere in Parth or its parts, :253-256) and no partner; every 4th (`% 4 == 0`) she says
  `mentor.line_from(player, board_step.waiting)` (two lines, data/world/mentor.yaml:324-326; line_from engine/mentor.py:251-256 rotates the shared counter `mentor["said"]["_from"]`, which every other line_from user also moves).
  Ticks come from world.py:2147 and :2226. No memory of place or of having said it.
- "Once per place" needs one new piece of state: a list of place ids where she has said it this stage, e.g. `m["nagged"] = [self.player.location, ...]` in the same dict as `waited`. It is the acting character's record: the Player's `mentor` dict
  (storage/campaign.py:118), saved with the player (store.save_player; the tail operation saves it, world.py:2230), rolled back with the turn. New code should reach it as `self.player_of(self.acting).mentor`, not `self.player` (CLAUDE.md, doc 45 s.2),
  though mentor_tick today uses `self.player`. Clear it where the board stage begins (mentor_joined sets `waited = 0` at :727: set `nagged = []` there) and where it ends (mentor_taken pops "posting" at :734: pop "nagged" there).
  The test becomes `if place not in m["nagged"]: say; append`, replacing `waited % 4`. Choices for the owner (not in code): whether the board's own place (the guild hall, where `place.type == "guild"`) is ever nagged at all (she has just told them there, mentor_joined :712-728); and
  how many ticks after arriving in a place before the first reminder (a threshold on `waited`, which can stay as is). "Place" = `player.location` (the smithy, the square, the guild house are three), not the town.
- The repetition of the same sentence is separate (the rotating counter is shared): one per place already cuts most of it; the two phrasings alternate as before.

## Not confirmed / silent
- The stage of each answer row is inferred, not logged. The people forms for the 16 lines were rebuilt from the neighbouring present row (the intercept rows have none). Whether the reader would have targeted correctly for the 10 intercept-taken lines is not in the record.
- Whether `say=not self.rank` close line and the unnamed label read well after a walk-off at `first` is a judgement; the code shows no guard.
- No claim dropped for lack of source; one earlier idea ("Hey Maren" returning Maren) was dropped because the probe returned [].
