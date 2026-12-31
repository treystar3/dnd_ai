"""(f1124) With no helper model to compare meanings, a line is matched by all its words, the short ones too, and one that is asked in the very words of a
thing they know is about that first. Of anyone's; and of hers, what a joke about the draught or "How did she die?" is about."""
from collections import defaultdict
from maren_day import M, check, finish
from engine import mentor, relevance
from npc import authored

first = lambda line, asks: next(iter(relevance.asked_for(line, asks)), "")
SMITH = {"dog": ["He has a dog.", "Whose dog is that?", "How old is he?"], "forge": ["He built the forge.", "Who built the forge?"], "drink": ["He likes his beer.", "Can I buy you a drink?"], "owes": ["He owes you for the nails.", "You owe me a drink.", "Those nails were mine."]}
for said, want in (("Those nails were mine, you know. You owe me a drink.", "owes"), ("Can I buy you a drink?", "drink"), ("Who built the forge?", "forge")):
    check(f"1. {said!r}: {want}", first(said, SMITH) == want, relevance.asked_for(said, SMITH))
known = lambda line, told=(), talk=(), **now: authored.known_lines({**M["npc"]}, line, {**dict.fromkeys(mentor.KNOWS_WHEN, False), "answered": {}, "drew": [], **now}, told, defaultdict(str, who=""), talk)
near = lambda *a, **k: next((i for i, _ in known(*a, **k).rows if i), "")
ANSA = ["Whose sword was that?", "It was Ansa Pike's."]
for said, want in (("How did she die?", "ansa_died"), ("Do you miss her?", "misses"), ("Who was she?", "taught"), ("What happened to her?", "ansa_died")):
    check(f"2. of Ansa, {said!r}: {want}", near(said, ["sword"], ANSA) == want, [i for i, _ in known(said, ["sword"], ANSA).rows if i])
for said in ("That bottle was mine, you know. You owe me a drink.", "You owe me a drink.", "You drank my draught."):
    got = known(said, gave_draught=True)
    check(f"3. a joke about the draught is about the draught: {said}", near(said, gave_draught=True) == "owes" and "eat" not in got.asked, (got.asked, [i for i, _ in got.rows if i]))
check("...and where none was given her, nothing is owed", "owes" not in dict(known("You owe me a drink.").rows))
for said in ("that was my drink you know", "you owe me a new one", "hey, I want my draught back"):
    for left, row in ((True, "owes_kept"), (False, "owes_gone")):
        got, first_of = known(said, troll=True, draught=left), near(said, troll=True, draught=left)
        check(f"...and she knows whose it was, and that she had none of it: {said} ({row})", row in got.asked and first_of == row, (first_of, got.asked))      # (f1139)
for said in ("im sorry. I drank it", "I already drank mine"):
    got = [i for i, _ in known(said, troll=True, draught=True, stage="harvest").rows if i]
    check(f"4. told that yours is drunk, she knows that it was for drinking: {said}", "drank_own" in got, got)      # (f1140)
check("...a drink offered is still hers to take", near("Can I buy you a drink?") == "eat")
finish()
