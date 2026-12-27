# Check of 87_as_built.md against the branch (HEAD a585731)

## Section 4 (and what it rests on)

1. "The capital lies south of Parth on the game's own map, so 'south' was wrong." (4.1, K3)
   False, and the reverse. data/world/map.yaml:1 says y runs downward and north is up; parth [240, 770] (:27), lethoria [500, 490] (:70).
   The capital is north-east of Parth. The old "the capital sent you south" was right. The new "sent her up here"
   (data/world/mentor.yaml:492, and sentences.md, "The roads") is wrong.

2. "with them the lines for when no call answers (doc 48:335 to 354), among them your two pairs of 2026-11-25" (4.1)
   Doc 48:335-354 holds only one pair (F5, "This one's yours..." / "They're yours..."). The other ("No. You fight. I watch." /
   "I'm not doing it for you. Closest one. Go.") is not there. Neither pair is in the tree any more (grep of data, engine, scenes, npc).
   Section 4 never says they are deleted; sentences.md says so for the second. Doc 48:356-357 and :633 and GOALS.md:151 say the
   owner decided they become fallbacks. Section 4's list of GOALS.md words to change does not include that clause of line 151.

3. "K5, why she helps, stands word for word" (4.1)
   Not word for word: "you" became "she", the verbs changed, "MOTIVATION (yours, private):" was dropped (mentor.yaml:498).
   Its old text is not in doc 48:285-325 either; doc 48:292 points to engine/mentor.py:391.

4. "K2, trolls. The same, but 'One in the Greywood is wrong' is told only once the troll has come." (4.1)
   The after-troll text also adds "and she does not know why it was there" (mentor.yaml:489). sentences.md shows it.

5. "There are five, all the same change, the reader where a word rule was" (4.6)
   a_copper_flipped_to_one_who_goes_along_goes_to_her was already handled_by interpret at cd315f95; its change is target
   hire:h0 to maren (data/replay/interp_cases.yaml:1526). The other four fit. Also changed and not listed:
   maren_thanked_on_the_way_out_is_the_leaving (:1810), the very line under "Gained": its scene moved from stage board to hunt and
   not_by was removed.

## Sections 1 to 3 and 5

6. "Each is given to the model only while it is true and only when your line asks for something like it" (1)
   Rows with no `asked` are handed over whenever true: now, now_low, now_open, now_split, now_unused, her_troll, her_troll_held
   (npc/authored.py:72-75; mentor.yaml:581-589).

7. "After. The clerk has gone home, so there is an evening: she is writing to her brother" (1)
   Only if the desk is shut when they get back (mentor.yaml:321-322, when desk: shut).

8. "one to four things to tell" (3 and the table in 5)
   Row `bought` has none, only a question (mentor.yaml:374-379).

9. "Everything she does and says of her own accord goes through ... mentor_event" (5)
   Not her approach (scenes/mentor_actions.py:270 mentor_comes_over calls mentor_moment and bring_over) and not the letter
   (scenes/mentor_actions.py:353 mentor_letter).

10. "of the plain answer only a sentence with a name or a figure that nothing of hers holds" (5, pseudocode)
    For the kind asks_place with nothing of hers bearing, the whole plain answer is handed over (data/rules/voiced.yaml:527;
    npc/unasked.py:217 answer).

11. "f1059 took out 4,485 lines" (5)
    git diff --shortstat 66bc0eb^ 66bc0eb: 4,486 deletions (1,366 insertions, 132 files).

12. "A line that names nobody is for whoever here you last talked with" (5 table; also 4.7)
    Anyone walking along with a character is left out (scenes/world.py:4912-4913), so never Maren on the hunt.

## Cannot be found

- Section 6 "Measured on the real model": 349 cases / 279 / 280, 28 of 32, 144 of 144 / 135, 82 of 88 / 86, 48 of 48, 62 requests.
  No result file or commit message found for them (searched /root, the Library maren-mentor folder, the branch's commit messages).
- Section 3: the owner's "2026-12-26, 19:21Z, Yes, give her points to tell". No source in the tree.

## Checked and right

sentences.md quotes doc 48's old sentences exactly (K1-K4, L1-L5, E1-E13, F-lines). The two quotes not in doc 48 (K5, the F7 line)
match cd315f95. The section 2 figures for today's games match plays/counts.py. The other doc 48, GOALS.md and doc 77 lines cited
in section 4 say what the document says. make.py: 50 cites, none bad.

Not checked: claims about what the model does when run, and the test table's "fault it catches" column.
