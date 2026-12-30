"""(f1106) What a thing does next says whether it was handed over. Held over your palm and let go of, held out until your fingers close on it, or
held out with "Take it." said, it is yours, wherever it was held first. Held up, over your hand or level with their own shoulder, and nothing more,
it is in their hand still (f1100). At arm's length, or in front of them, says nothing either way: held out is held out."""
import sys
sys.path.insert(0, "tools/sim")
from maren_day import check, finish                                                         # noqa: E402
from engine import data_check                                                               # noqa: E402
from npc import passing                                                                     # noqa: E402

went = lambda text: passing.refused(passing.passed(text))
KEPT = ["Bram holds the empty jar upside down over your hand, and one drop comes out.", "Odile pulls the flask out of her belt, holds it upside down over your hand, and one drop comes out.", "He holds the lamp above your head.",
        "She holds the measuring stick against your shoulder and frowns.", "Maren holds the knife out flat, level with her own shoulder.", "The smith holds the blade out over the coals.", "He holds the key out, away from you.", "She holds the lamp over your shoulder and lets out a breath."]
GIVEN = ["Bram holds out a ring.", "She holds the key out.", "He holds the coin out to you.", "Odile holds the knife out, handle first.", "She holds out the purse over the counter.", "She drops the key into your hand.", "He holds the ring over your palm, and drops it into your hand.",
         "He holds a coin over your palm and lets go.", "She holds the flask over your hand and lets it fall.", "He holds the purse out at arm's length.", "He holds out a coin in front of him, waiting.", "She holds a coin beside your hand until your fingers close on it.",
         "She holds the chain above your hand and lowers it in.", "He holds the letter near your hand until you take it.", "She holds the ring over your palm. It drops, and she closes your fingers round it."]
SAID = ['He holds the key over your hand. "Take it."', 'She holds the coin above your palm. "It\'s yours."', 'He holds the ring level with his own eye. "Here. Keep it."']
for t in KEPT:
    check(f"1. theirs still: {t}", went(t) == [], went(t))
for t in GIVEN:
    check(f"2. given: {t}", went(t) != [], went(t))
from npc import voiced                                                                      # noqa: E402
for t in SAID:
    check(f"3. given by what is said with it: {t}", bool(passing.refused(passing.passed(voiced.action(t), said=voiced.words(t)))), passing.passed(voiced.action(t), said=voiced.words(t)))
check("...and not by words that give nothing", not passing.refused(passing.passed("He holds the lamp over your hand.", said="That is a bad cut.")))
check("the tables are sound", data_check.check() == [], data_check.check())
sys.exit(finish())
