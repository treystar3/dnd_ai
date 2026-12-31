"""(f1117) What somebody holds is given when it leaves their hand or they tell you to take it, in words that say that and nothing else. "Take it easy"
gives nothing, and a last drop let fall from a flask is not the flask."""
from maren_day import check, finish
from npc import passing, voiced

went = lambda t: passing.refused(passing.passed(voiced.action(t), said=voiced.words(t)))
for t in ('Maren holds her sword across her knees and works the cloth down it. "Take it easy. I\'m all right."', 'She holds the kindling up to the light. "Take one guess."', 'She holds the empty flask over your hand. "That one was for you, and you poured it down my neck."',
          "She holds the empty flask over your hand, and lets the last drop fall.", 'He holds the lamp over your hand. "Hold still."', 'He holds the bandage against your arm. "Keep it down, will you?"', 'Joss holds the oar beside your hand. "Take this road and you will be wet."'):
    check(f"1. theirs still: {t}", went(t) == [], went(t))
for t in ("He holds the coin over your hand and opens his fingers.", "He holds the key over your palm and tips it in.", 'She holds the flask against your chest. "Drink it."', 'He holds the key over your hand. "Take the key."', "He holds the key over your hand and lets the key fall.",
          'She holds the coin above your palm. "Here, take it. It\'s yours."', "She holds the flask over your hand and lets go of it.", "He holds a coin over your palm and lets go."):
    check(f"2. given: {t}", went(t) != [], went(t))
finish()
