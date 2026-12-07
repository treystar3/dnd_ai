# h8: every wait and every work offer, the reader's number and the engine's own reading (measured before building; f844 stopped)

Script: scratchpad/f844_run/measure_h8.py (read only), its output scratchpad/f844_run/measure_before.txt. Code at 7ac0577.
Sources: the six blind plays (t1 to t6, logs/turns.jsonl and logs/llm_calls.jsonl), data/replay/interp_cases.yaml (every case
with a wait step), the three goldens' inputs and recorded reader answers.

"The engine's own reading" is everything in the code that reads a line's time words today: engine/clock.py `hour_named` ("until
eight", "till 3 pm", "until noon", f687) and the regex of scenes/world.py `rest_asked` ("until/till" followed by one of
clock.PERIODS' labels, f656). Nothing in the engine reads a length ("an hour", "ten minutes", "two hours") or a day part said in
other words ("nightfall", "dusk", "sundown"), or a day part after "for" ("wait for nightfall"). data/rules/time_words.yaml is the
converter that says how long ago a thing was; it reads nothing.

Item 2 of the brief applied with that reading, as it stands: the engine reads a length, it is used; it reads none and the reader
gave none, the default; it reads none and the reader gave one, "How many hours?"; six hours or more, "Sleep or wait?" unless
`world_improv.is_rest` finds sleep words in the line; over 16 hours, refused.

## Waits

| source | line (short) | at | reader | engine reads | the line states (my reading) | ran then | with item 2 on today's reading | right? |
|---|---|---|---|---|---|---|---|---|
| t1 turn 19 | "...and work for an hour" | morning | 60 min | nothing | an hour | 1 h rest (after 8 h of work) | How many hours? | no: the line says an hour |
| t3 turn 11 | "I wait patiently and let him decide..." | morning | none | nothing | none | 30 min | default 30 min | yes |
| t3 turn 27 | "let me up the tower for ten minutes" | morning | 10 min | nothing | ten minutes | 10 min | How many hours? | no: the line says ten minutes |
| t3 turn 31 | "Ten minutes on the tower and I'll hand you..." | morning | 10 min | nothing | ten minutes | 10 min | How many hours? | no |
| t5 turn 9 | "I wait there, still as a post, until the eyes drift away" | morning | none | nothing | none | 30 min | default 30 min | yes |
| t5 turn 10 | "rest unseen and wait for nightfall, until the smith banks his forge" | morning | until night | nothing | until night | 10 h 50 min sleep | How many hours? | no: the brief wants Sleep or wait? |
| t5 turn 12 | "I wait until the watchman's lantern swings away" | night | until night | nothing | none (an event) | 16 h sleep | How many hours? | yes |
| t5 turn 15 | "I wait for the stares to fade" | midday | none | nothing | none | 30 min | default 30 min | yes |
| t5 turn 20 | "I stay out of sight until Halwald leaves his desk" | afternoon | none | nothing | none | 30 min | default 30 min | yes |
| t6 turn 40 | "...and I wait behind it with my wand ready" | afternoon | none | nothing | none | 30 min | default 30 min | yes |
| corpus waiting_after_a_hire_spoke | "I wait an hour" | (morning, assumed) | 60 min | nothing | an hour | 60 min | How many hours? | no |
| corpus waiting_until_morning | "I wait until morning" | (evening, assumed) | until morning | until morning | until morning | sleep to 8:00 | Sleep or wait? | yes |
| corpus resting_an_hour | "I rest here for an hour" | (morning) | 60 min | nothing | an hour | 60 min | How many hours? | no |
| corpus sleeping_till_dawn_in_the_wild | "I sleep until dawn" | (morning) | until dawn | until dawn | until dawn | 16 h (clamped) | refused, too long (21 h) | yes, by the rule |
| corpus four_actions_keep_three | "...wait an hour and then pray" | (morning) | 60 min | nothing | an hour | 60 min | How many hours? | no |
| corpus morning_read_as_dawn | "I wait until morning" | (evening) | until dawn | until morning | until morning | sleep to 6:00 | Sleep or wait?, to 8:00 | yes; reader and engine differ |
| corpus a_companion_named_resting... | "We sit under the pines for two hours" | (morning) | 120 min | nothing | two hours | 2 h | How many hours? | no |
| golden stub_short input 34 | "I take a room and sleep until morning." | evening | until dawn | until morning | until morning | 10 h 57 min sleep, to dawn | sleep to morning, 12 h 57 min, not asked | moves the golden |

Counts. Blind plays: 10 waits. As the rule would stand on today's reading: 5 run (all five the default, and rightly: the line
states no length), 5 asked "How many hours?" of which 4 are wrong (the line states the length: an hour, ten minutes twice,
nightfall) and 1 right (the lantern), 0 asked sleep or wait (the brief wants t5 turn 10 asked), 0 refused. Corpus: 7 waits, 4
asked "How many hours?" wrongly (an hour three times, two hours), 2 asked sleep or wait, 1 refused as too long. Golden: 1 wait,
not asked (the line says sleep), its length moves by two hours.

Lines that state a length or a time the engine cannot read: 8 of the 12 that state one (4 blind, 4 corpus). The 4 it reads all
say "until" with a label of clock.PERIODS. Of those 4, the reader's answer differs from the engine's reading in 2 (both "until
morning" read as dawn: morning_read_as_dawn, and stub_short's input 34).

What the misses are, by kind: a number and a unit ("an hour", "ten minutes", "two hours": 7 lines); a day part said in other
words after "for" ("wait for nightfall": 1 line). A rate is not a length ("twenty copper an hour", the jugs' offer): a reading of
"an hour" as a length would have to tell the two apart.

## Work offers

| source | the villager's line (short) | model's minutes, pay | engine reads | today | with item 2 |
|---|---|---|---|---|---|
| t1 call 88 | "about twenty copper an hour for your time helping out with these jugs" | 6000000000000000, none | nothing | 480 min (clamped), pay 20 C x 8 | the default, 60 min |
| t3 call 58 | "No spears for sale today... ash clubs at 11 copper" | 0, task "none" | nothing | no offer (task none) | no offer |
| t3 call 90 | "I don't stock spears as ready pieces..." | 0, task "" | nothing | no offer | no offer |
| t3 call 96 | "If we're talking labor, show me exactly what piece of stock..." | 0, task "0" | nothing | no offer | no offer |
| t3 call 125 | "Seven silver makes it an honest start on that bone shield..." | 0, task "work on the bone shield" | nothing | offer, 60 min (the 0 filled) | the default, 60 min |
| golden stub_party call 51 | "The fence by the barn wants mending, if you've the hands for it." | 60, pay 30 | nothing | 60 min, pay 30 | the default, 60 min: no change |

Counts: 6 offers read (5 blind, 1 golden); 3 no offer; 3 offers, none whose line states a length; with item 2 all three are the
default 60 minutes; none asked, none refused. The jugs' job comes out the default. In the blind plays no offer came through an
NPCReply's `offers_work`; the golden's one did.

## Stopped here, then the rule changed

The first measure met both of the brief's stops: the engine's reading of time words could not read 8 of the 12 stated lengths
above, and its reading standing over the reader's moved a golden (stub_short input 34). The rule was then changed: the engine
no longer reads a length in the reader's place, it checks that the line's words back one (engine/clock.py `backs`, by kind:
a quantity and a unit outside a rate, a clock hour, a part of the day or another word for one inside a time phrase ("until dusk",
"all night", never "good morning" or "the night watch"), a span that is one ("overnight"); time_words.yaml `reading`). A span named
with no length the engine can read ("all day", "till dark") is asked, as an until is.

## After f844 (the same script, measure_after.txt)

| source | line (short) | backs | before | now |
|---|---|---|---|---|
| t1 turn 19 | "...and work for an hour" | a length | 8 h of work, then a 1 h wait: 9 h | the job's default hour, then the wait's backed hour: 2 h pass, 1 of them paid |
| t3 turn 11 | "I wait patiently..." | none | 30 min | 30 min, the default |
| t3 turn 27 | "...for ten minutes" | a length | 10 min | 10 min |
| t3 turn 31 | "Ten minutes on the tower..." | a length | 10 min | 10 min |
| t5 turn 9 | "...until the eyes drift away from me" | until | 30 min | How many hours? |
| t5 turn 10 | "...wait for nightfall, until the smith banks his forge" | a length | 10 h 50 min sleep | Sleep or wait? (from morning, about 11 h) |
| t5 turn 12 | "I wait until the watchman's lantern swings away" | until | 16 h sleep | How many hours? |
| t5 turn 15 | "I wait for the stares to fade" | none | 30 min | 30 min |
| t5 turn 20 | "I stay out of sight until Halwald leaves his desk" | until | 30 min | How many hours? |
| t6 turn 40 | "...and I wait behind it with my wand ready" | none | 30 min | 30 min |
| corpus waiting_after_a_hire_spoke | "I wait an hour" | a length | 60 min | 60 min |
| corpus waiting_until_morning | "I wait until morning" | a length | sleep to 8:00 | Sleep or wait? |
| corpus resting_an_hour | "I rest here for an hour" | a length | 60 min | 60 min |
| corpus sleeping_till_dawn_in_the_wild | "I sleep until dawn" | a length | 16 h (cut) | refused, too long (21 h from morning, assumed) |
| corpus four_actions_keep_three | "...wait an hour and then pray" | a length | 60 min | 60 min |
| corpus morning_read_as_dawn | "I wait until morning" | a length | sleep to 6:00 | Sleep or wait?, to 6:00 (reader's); the engine's 8:00 noted |
| corpus a_companion_named... | "We sit under the pines for two hours" | a length | 2 h | 2 h |
| golden stub_short input 34 | "I take a room and sleep until morning." | a length | sleep to dawn | the same (the line says sleep: not asked); the engine's morning noted |

Counts. Of the 12 lines that state a length or a time, 12 are backed. Blind plays, 10 waits: 6 run as before (3 backed, 3 with
no length at the default), 3 asked "How many hours?" (each an "until" an event: the eyes drifting away, the lantern, the clerk
leaving his desk; I read all three as right, the line gives no length; the first and third ran a default half hour before, so they
are new questions), 1 asked sleep or wait (nightfall), 0 refused. Corpus, 7 waits: 4 run, 2 asked sleep or wait, 1 refused as
too long. Golden: 1, unchanged. The reader's number and the engine's own value of the same words differ in 2 (both "until
morning" read as dawn), noted and not used.

Bare rests (a line `world_improv.is_rest` reads as only sleeping, no length): in the evidence none reached a wait step with a
reader's number. The corpus has "I turn in for the night." (backed: "for the night") and "I go upstairs to sleep." (no length),
both read as other kinds; nothing in the evidence changes for a bare rest. Read as a wait step, a bare sleep with no length is
until morning at evening or night and is asked "How many hours?" by day; read as an act of its own (f656, scenes/world.py
on_other), it is as at HEAD: until the time of day it names, at evening or night until morning, else an hour's rest (time_words.yaml
wait rest_minutes), at most sixteen hours. No new number was chosen.

The second round (after review) changed no outcome of the evidence above: the same 10 blind, 7 corpus and 1 golden outcomes,
and the three offers the default hour. It changed lines the evidence does not hold: a part of the day only in a time phrase,
the coin words plural ("twenty coppers an hour" is a rate), spans with no length asked, "until 8pm" read, and the questions'
plain answers ("I sleep", "I'll stay up", "I wait three hours") taken as answers.

Vague spans met: "a bit", "a time" ("one at a time"), none of them a wait's length. The tests' "I wait a while." now takes the
default.

Work offers after: the three offers' lines back no length ("twenty copper an hour" is a rate); each is the job's default, 60
minutes, as the first measure found.

## Left, for the owner (seen, not built)

- A job's backed length past its longest is still held to it without a word ("Nine hours of hauling" runs eight); one under its
  shortest likewise. The line is the model's own, so nobody is there to refuse.
- Every job offered through a person's reply is the default hour before they speak (engine/reply.py's `fair(offer)` is given no
  words); the person is then told that hour and says it.
- The player is shown neither the pay nor the length of a job before agreeing to it.
- A request's count is cut to guild.yaml request_count_most after the speaker was told the uncut count.
- t1 turn 19, "work for an hour" beside a job: the job's hour and then the line's hour as a wait, two hours, one of them paid (a
  length stated once, used by two steps).
- A question in a line of several steps loses the later steps without a word: "I wait six hours and then walk to the guild house"
  asks sleep or wait, and the walk never happens.
- Six to sixteen hours awake by "wait" heal at the rest rate; before, every span that long was a sleep.
- Backed lengths that are figures of speech: "a day's sweat" backs a day, so the model's number stands.
- Counts still cut silently to what is held: drop, store, take out of the item box, give, hand over (and give and hand over to
  inventory.yaml most_at_once). A purchase of 0 or less is read as one.
- A wait step after a room bought in the same line is checked only when its step runs: by day the room is paid for and the sleep
  then asked how long, or refused as too long ("until morning" from nine).
- The same typed line two ways by what the reader returned: read as an act of its own (f656, rest_length), "sleep until morning"
  by day is still cut to the longest wait and slept; read as a wait step, it is refused as too long.
- Awake for six to sixteen hours by "wait", fatigue falls two an hour (needs.yaml rest_fatigue_per_hour), with tiredness switched
  off in needs.yaml today.
- clock.hour_named reads "until 8 people come" as a clock hour (so it did at HEAD, for the wait itself), and that now also backs a
  length; "until 8:75" reads as 8.
- The answer to "Sleep or wait?" misses some plain forms: "I'll wait here" and "please wait" are not answers (the first keeps
  "How many hours?" as it is, being a wait with no length); "wait!" is one.
- While "How many hours?" is open, a deed with a sleep word anywhere in it is kept as a wait with no length and asked again: "I go
  to the inn and sleep" is asked "How many hours?" once more and the walk never happens (the no-length test reads the whole
  line for a rest). Narrowed to lines that open on a wait or sleep word, "I go upstairs to sleep." would be let go instead.
- While it is open, speech that opens on "wait" is an answer: "Wait for me, Maren, I'll be an hour" runs as an hour's wait.
- An answer that goes on to another step loses it, as the line that asked does: "I wait three hours, then walk to the guild
  house" waits three hours and the walk is dropped.
- "to" after a part of the day now backs a length ("I wait for the night to pass"), and with it "at night to hunt" and "at night
  to the mill".
- The second character's case in the test is a pin, not doc 45 rule 8's form: the second stands beside the first
  (simlib.stood_beside) and is made the scene's own to type their line, since the turn takes no other character's line yet.
