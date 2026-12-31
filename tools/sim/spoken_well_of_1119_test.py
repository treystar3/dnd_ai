"""(f1119) What a line likens somebody to is not somebody else: "like a mother to you", "a good friend", "the woman who taught you" leave "her" whom the
talk was of. The speaker's own mother or dog, the clerk, and anybody by who is named, are."""
from maren_day import check, finish
from npc import authored

FERRY = {"gender": "male", "people_of": {"mara": {"is": "she", "called": ["mara"]}, "tom": {"is": "he", "called": ["tom"]}},
         "knows": [{"id": "drowned", "asked": ["What happened to Mara?"], "text": "Mara went through the ice."}, {"id": "misses", "asked": ["Do you miss Mara?"], "text": "He misses Mara."}]}
whom = lambda line, here=(): authored.meant(FERRY, line, ["Mara built this boat."], (), here)
for said in ("She sounds like a good friend. Do you miss her?", "She was like a mother to you. What happened to her?", "Did the woman who taught you sing? What happened to her?", "I'm a friend. You can tell me. What happened to her?", "Was she a queen? What happened to her?"):
    check(f"1. still Mara: {said}", whom(said) == (True, "mara"), whom(said))
for said in ("My mother died last winter. I miss her.", "My dog died. I miss her.", "My old mare died. Did I hurt her?", "The clerk was rude to me. What is wrong with her?", "That old woman by the door, who is she?"):
    check(f"2. nobody of his: {said}", whom(said) == (True, ""), whom(said))
check("3. one who is by, named, is who is meant", whom("Vessa hurt her arm. Is she all right?", ["Vessa", "Tarn"]) == (True, ""), whom("Vessa hurt her arm. Is she all right?", ["Vessa", "Tarn"]))
check("...and with no such person there the talk's", whom("Is she all right?", ["Vessa"]) == (True, "mara"))
finish()
