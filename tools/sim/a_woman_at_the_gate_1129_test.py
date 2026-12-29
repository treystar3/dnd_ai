"""(f1129) Somebody a line has just brought up is who "she" is, and nobody a person has told of: a woman at the gate, the girl by the fire, a friend of
mine. What they are likened to is still nobody new."""
from maren_day import check, finish
from npc import authored

FERRY = {"gender": "male", "people_of": {"mara": {"is": "she", "called": ["mara"]}, "tom": {"is": "he", "called": ["tom"]}},
         "knows": [{"id": "drowned", "asked": ["What happened to Mara?"], "text": "Mara went through the ice."}]}
whom = lambda line: authored.meant(FERRY, line, ["Mara built this boat."], ())
for said in ("There's a woman at the gate. Who is she?", "The girl by the fire looks cold. Is she all right?", "A friend of mine died too. I miss her.", "I saw an old woman on the road. Do you know her?", "The woman at the next table keeps staring. What does she want?"):
    check(f"1. nobody of his: {said}", whom(said) == (True, ""), whom(said))
for said in ("She sounds like a good friend. Do you miss her?", "She was a mother to you. What happened to her?", "Was she a friend? What happened to her?", "She was such a good friend. Do you miss her?", "I've never had a sister to me like that. Do you miss her?",
             "Did the woman who taught you sing? What happened to her?", "As a friend, tell me. What happened to her?"):
    check(f"2. still Mara: {said}", whom(said) == (True, "mara"), whom(said))
finish()
