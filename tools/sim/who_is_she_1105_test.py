"""(f1105) Whom a "she" or a "he" is after. What is known of the one last named comes before what is known of nobody. A question in a row's very own
words keeps that row near, whoever was named last: the reply then reads the talk for whom it is after. Somebody else spoken of in the line itself
("My mother died last winter. I miss her.") is not one of theirs. And one asked after by name is known of, told of before or not."""
import sys
sys.path.insert(0, "tools/sim")
from maren_day import M, check, finish                                                      # noqa: E402
from npc import authored                                                                    # noqa: E402

FERRY = {"gender": "male", "people_of": {"mara": {"is": "she", "called": ["mara"]}, "ides": {"is": "she", "called": ["ides", "sister"]}, "tom": {"is": "he", "called": ["tom"]}},
         "knows": [{"id": "tale", "asked": ["What is the worst thing that ever happened to you?"], "text": "He slept through a flood."}, {"id": "drowned", "asked": ["What happened to Mara?", "How did she drown?"], "text": "Mara went through the ice."},
                   {"id": "kind", "asked": ["What was Mara like?"], "text": "Mara was kind."}, {"id": "wed", "asked": ["What happened to Ides?", "Is Ides well?"], "text": "Ides married a miller."}, {"id": "left", "asked": ["Where did Tom go?", "Did he write?"], "text": "Tom went south."},
                   {"id": "longs", "when": {"heard": ["drowned"]}, "asked": ["Do you long for Mara?"], "text": "He longs for Mara."}]}
own = lambda said, talk=(), told=(), block=FERRY: authored.known_lines(block, said, {}, told, {}, talk)
near = lambda *a, **k: [i for i, _ in own(*a, **k).rows]

got = own("What happened to her?", ["Mara built it."])
check("1. what is known of her, not a tale that names nobody, and one thing of it", got.asked == {"drowned"} and "tale" not in [i for i, _ in got.rows], got)
got = own("How did she drown?", ["Mara built it.", "Ides is my sister."])
check("...asked in the row's own words with another named since, it is near, and the reply is to say", "drowned" in [i for i, _ in got.rows] and "drowned" not in got.asked, got)
got = own("Did he write?", ["Tom went off.", "Is there bread?"])
check("...and with him named last it is asked outright", got.asked == {"left"}, got)
for said in ("My mother drowned last winter. What happened to her?", "The clerk was rude to me. What happened to her?", "That old woman fell. What happened to her?"):
    got = own(said, ["Mara built it."])
    check(f"2. {said!r} is after nobody of his", not {"drowned", "wed", "kind"} & got.asked, got)
check("...your sister is his", own("How is your sister, is she well?").asked <= {"wed"} and "wed" in near("How is your sister, is she well?"), own("How is your sister, is she well?"))
check("3. asked by name, he knows what he would not have brought up", "longs" in near("Do you long for Mara?") and "longs" not in near("Do you long for her?"), near("Do you long for Mara?"))

# ---------------------------------------------------------------- hers
KNOWS = M["npc"]
hers = lambda said, talk=(), told=(), **now: authored.known_lines(KNOWS, said, {"stage": "harvest", "troll": True, "last_day": False, "keepsake": False, "gave_draught": True, "close": False, "draught": False, "fight": False} | now, told, SLOTS, talk)
SLOTS = {k: "x" for k in ("who", "fee", "pay", "best", "best_line", "worst", "worst_line", "left_things", "hurt", "unused", "rounds", "bites", "posted", "animal", "animal_a", "animal_why", "animal_line", "e_level", "draught_price", "e_done", "board_active", "hire", "lands", "times")}
got = hers("What happened to her?", ["Whose sword is that?", "Ansa Pike's. She called it the plank."])
check("4. of hers: after the sword, what happened to her is what happened to Ansa, not the bridge", got.asked == {"ansa_died"} and "stories" not in [i for i, _ in got.rows], got.rows)
got = hers("Did he write back?", ["Wilf does accounts.", "Dov is late."])
check("...did he write back, with Dov named after Wilf: her brother is near", "brother" in [i for i, _ in got.rows], got.rows)
got = hers("How did she die?", ["Ansa Pike's.", "Linnet has never been late."])
check("...how did she die, with Linnet named since: Ansa is near", "ansa_died" in [i for i, _ in got.rows], got.rows)
got = hers("My mother died last winter. I miss her.", ["Ansa Pike's."])
check("...my mother is nobody of hers", not got.asked & {"misses", "ansa_died", "taught"}, got.asked)
got = hers("Do you miss Ansa?")
check("...do you miss Ansa, asked by one who knows the name", "misses" in [i for i, _ in got.rows], got.rows)
finish()
