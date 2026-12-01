"""The travel owner must find the character's present departure and its positive endpoint in the actual submission."""
import sys
sys.path.insert(0, ".")
from scenes.journey_motion import chosen_destination, source_for_destination

places = {"swan": ("The Swan and Hart", "inn"), "hillside_ferry": "the hillside ferry",
          "tanners_hall": "the tanners' hall", "north": "the north gate"}
for words, expected in [
    ("I’m off to the inn.", "swan"), ("Then walk over to the hillside ferry.", "hillside_ferry"),
    ("I'll head over to the north gate on foot.", "north"),
    ("I walk to the hillside ferry, away from the north gate.", "hillside_ferry"),
    ("I make my way back to the tanners’ hall.", "tanners_hall"), ("Ride to the north gate!", "north"),
    ("My brother marches to the north gate.", None), ("I ordered the rider to go to the north gate.", None),
    ("I used to ride to the north gate.", None), ("I will ride to the north gate once the bell rings.", None),
    ("If my brother nods, then walk to the north gate.", None),
    ("I walk away from the north gate.", None), ("I’m heading past the north gate.", None),
    ("I march for the tanners' hall.", None), ("I set off for the inn.", "swan"),
    ("I can walk to the north gate on foot.", None), ("Walk to the north gate?", None),
    ("I never walk to the north gate.", None), ("I nearly walk to the north gate.", None),
    ("Walking to the north gate took a week.", None),
    ("My instructions say, “I walk to the north gate.”", None),
    ("I head for the north gate or the hillside ferry.", None),
    ("I walk to the north gate and the hillside ferry.", None),
]:
    assert chosen_destination(words, places) == expected, words
assert chosen_destination("I'm off to the inn.", {**places, "hare": ("the White Hare", "inn")}) is None
assert chosen_destination("I’ll head there.", places) is None
assert chosen_destination("I’ll head there.", {**places, "north": ("the north gate", "there")}) == "north"
for source, expected in [
    ("I buy a fresh bun. I walk to the north gate.", "I walk to the north gate."),
    ("I wait five minutes, then walk to the north gate.", "then walk to the north gate."),
    ("I wait five minutes and then walk to the north gate.", "and then walk to the north gate."),
    ("Which road leads to the ferry? I’ll go to the north gate.", "I’ll go to the north gate."),
    ("If the ferry comes in, then walk to the north gate.", ""),
    ("I tell the rider: walk to the north gate.", ""),
    ("I tell the rider to wait. Then walk to the north gate.", ""),
    ("I wait for the ferryman, then walk to the north gate.", ""),
    ("I write ‘I wait. Then walk to the north gate.’", ""),
    ("Unless the watch sees me. I walk to the north gate.", ""),
    ("I walk to the north gate. Only if the bell rings.", ""),
    ("I wait five minutes, then my sister goes to the north gate.", ""),
    ("I walk to the hillside ferry, away from the north gate.", ""),
]:
    assert source_for_destination(source, "north", places) == expected, source
print("PASS actor, tense, endpoint, relative directions, questions, literal independent clauses and retained conditions")
