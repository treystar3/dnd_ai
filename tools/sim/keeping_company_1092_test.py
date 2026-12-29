"""(f1092) Keeping somebody company. A line that only sits, rests or stays with a person here, whoever they are, is time spent with them: a few
minutes, or as long as the line says, with nothing said to them and nobody asked for words. A line with another deed in it stays that deed. Somebody
who asks the character to stay, and is told yes in the character's own words, has them stay, for as long as they said. It ends when the character gets
up, goes, or fights. The lines are ones players typed, with the reader's own readings of them (meravia logs, 2026-12)."""
import sys

from maren_day import HALL, HER, SQUARE, check, end_troll, find, finish, game, line, opened, skin, to_board, to_wood, win
from engine import combat, company
from scenes.combat_scene import CombatScene

# ---------------------------------------------------------------- 1. the reading of a line
MILLER, NELL = ["the miller", "~miller", "cedmund"], ["nell", "nell orme", "the weaver"]
for said, forms, pronoun, want in (
        ("I sit with maren", ["maren"], "she", "only"), ("I sit next to the miller in silence.", MILLER, "he", "only"),
        ("I say nothing. I sit next to the miller.", MILLER, "he", "only"), ("I sit beside Nell for three minutes listening quietly.", NELL, "she", "only"),
        ("I sit down beside Nell and give us both a quiet minute.", NELL, "she", "only"), ("I sit by the fire with her for an hour", NELL, "she", "only"),
        ("All right. I sit down beside the miller for five minutes.", MILLER, "he", "only"), ("I join Nell by the fire", NELL, "she", "only"),
        ("I sit down beside Nell and begin folding the cloth into strips.", NELL, "she", "also"), ("I kneel beside Nell and bind her wound.", NELL, "she", "also"),
        ("I sit beside Nell and listen for wagons.", NELL, "she", "also"), ('I sit beside Nell without a word. "Is something wrong?"', NELL, "she", "also"),
        ("I sit beside Nell, reaching for my rope.", NELL, "she", "also"), ("I sit beside her sword", NELL, "she", ""), ("I sit by the fire.", NELL, "she", ""),
        ("Nell, can I sit with you?", NELL, "she", ""), ("I sit beside Nell if you want me to.", NELL, "she", ""), ("I don't sit with Nell", NELL, "she", ""),
        ("I join the guild", NELL, "she", ""), ("I ask Nell to sit with me for a minute.", NELL, "she", ""), ("I sit with the miller", NELL, "she", ""),
        ('"I sit with Nell every night," I say.', NELL, "she", "")):
    check(f"1. {said!r}: {want or 'nothing of the kind'}", company.kept(said, forms, pronoun) == want, company.kept(said, forms, pronoun))
for said, want in (("Sit. An hour, before I walk anywhere.", True), ("Take a seat, love.", True), ("Come on, let's rest a minute.", True), ("Stay back! Get behind me.", False),
                   ("Stay out of the wood.", False), ("Resting won't help.", False)):
    check(f"...{said!r} {'asks them to stay' if want else 'asks nobody to stay'}", bool(company.asked(said)) == want)
for said, want in (("Okay", True), ("Sure, I could use the rest", True), ("I sit down.", True), ("Alright. An hour then", True), ("No thanks", False), ("I'd rather keep moving", False),
                   ("Okay, let's go to the greywood", False), ("Fine, I'll skin the wolves", False), ("Why?", False)):
    check(f"...{said!r} {'takes it up' if want else 'does not'}", company.takes_up(said) == want)
check("...and its words are checked as the game starts", not company.problems(company.R) and company.problems({**company.R, "minutes": 0, "quiet": ["("]}))


def spent(ws, text, **step):
    """One line, and the minutes it took."""
    before = ws.minutes
    got = line(ws, text, **step)
    return got, ws.minutes - before


# ---------------------------------------------------------------- 2. with anyone: the clerk of the guild
g, ws = game("company_1092")
to_board(ws)
clerk = ws.clerk_here()
label = clerk.label(ws.acting)
trade = f"the {clerk.role.replace('_', ' ')}"
for kind, extra in (("other", {}), ("look", {}), ("talk", {"target": clerk.id, "speech": f"I sit with {trade}"})):
    ws.end_company(ws.acting)
    got, went = spent(ws, f"I sit with {trade}", kind=kind, **extra)
    now = ws.company_of(ws.acting)
    check(f"2. read as {kind}: it is ten minutes with them, and nothing said to them", went == company.R["minutes"] and now.get("with") == clerk.id and now["quiet"] == 1
          and not [x for x in got if x[0] == "says"], (went, now, got))
got, went = spent(ws, f"I sit quietly beside {trade} for five minutes and listen.", kind="other")
check("...as long as the line says, and one more quiet stretch of the same company", went == 5 and ws.company_of(ws.acting)["quiet"] == 2, (went, ws.company_of(ws.acting)))
since = ws.company_of(ws.acting)["since"]
line(ws, "How long have you kept this desk?", kind="talk", target=clerk.id, speech="How long have you kept this desk?")
check("...talk goes on beside them, and it is the same company, (f1111) its quiet begun again", ws.company_of(ws.acting).get("since") == since and ws.company_of(ws.acting)["quiet"] == 0, ws.company_of(ws.acting))
g.close()
g, ws = opened("company_1092")
check("...and it is there when the save is opened again", ws.company_of(ws.acting).get("with") == clerk.id, ws.player.company)
line(ws, "I stand up.", kind="look")
check("...getting up ends it", ws.company_of(ws.acting) == {} and ws.player.company == {})
line(ws, f"I sit with {trade}", kind="other")
line(ws, "I go out to the square.", kind="move", destination=SQUARE)
check("...and so does going", ws.company_of(ws.acting) == {} and ws.player.company == {}, ws.player.company)
line(ws, "I go to the guild hall.", kind="move", destination=HALL)

# ---------------------------------------------------------------- 3. a deed beside them, and words beside them
got, went = spent(ws, f"I sit down beside {trade} and look the board over.", kind="look")
check("3. a line with a look in it is that look, and (f1102) company, (f1116) a quiet stretch of it", ws.company_of(ws.acting).get("with") == clerk.id and ws.company_of(ws.acting)["quiet"] == 1 and went < 10, (went, ws.company_of(ws.acting)))
ask = f'I sit down beside {trade}. "How is your day?"'
line(ws, ask, kind="talk", target=clerk.id, speech="How is your day?")
check("...and one that speaks as it sits down is talk, and company with no quiet in it", ws.company_of(ws.acting).get("with") == clerk.id and ws.company_of(ws.acting)["quiet"] == 0,
      ws.company_of(ws.acting))

# ---------------------------------------------------------------- 4. asked to stay
ws.end_company(ws.acting)
ws.convo = [("Stranger", "Hello."), (clerk.name, "You look done in. Sit. Half an hour, before you go anywhere.")]
ws.partner = next(n for n in ws.present if n.id == clerk.id)
got, went = spent(ws, "Alright, I could use the rest", kind="talk", target=clerk.id, speech="Alright, I could use the rest")
check("4. told yes in the character's own words, they stay, for as long as was asked", ws.company_of(ws.acting).get("with") == clerk.id and went >= 30, (went, ws.company_of(ws.acting)))
ws.end_company(ws.acting)
ws.convo = [("Stranger", "Hello."), (clerk.name, "Take a seat, if you like.")]
got, went = spent(ws, "I sit down.", kind="look")
check("...a line that only sits down once it is asked for is that", ws.company_of(ws.acting).get("with") == clerk.id and went == company.R["minutes"], (went, ws.company_of(ws.acting)))
ws.end_company(ws.acting)
ws.convo = [("Stranger", "Hello."), (clerk.name, "Take a seat, if you like.")]
line(ws, "No thanks. What work is there?", kind="talk", target=clerk.id, speech="No thanks. What work is there?")
check("...and a no is a no", ws.company_of(ws.acting) == {})
ws.convo = [("Stranger", "Hello."), (clerk.name, "The board is by the door.")]
got, went = spent(ws, "I sit down.", kind="look")
check("...nobody having asked, sitting down is what it was", ws.company_of(ws.acting) == {}, ws.company_of(ws.acting))

# ---------------------------------------------------------------- 5. with a companion
odly = {"id": "h1", "name": "Odly Garth", "role": "fighter", "level": 2, "permanent": True, "rank": "F", "bond": 12, "pronoun": "she", "hp_frac": 1.0, "hp_at": 0,
        "memories": [], "said": [], "talk": [], "blurb": "a sellsword with a dented shield", "temper": ["dry"]}
ws.player.party = [odly]
ws.store.save_player(ws.player)
got, went = spent(ws, "I sit beside Odly in silence.", kind="talk", target="hire:h1", speech="I sit beside Odly in silence.")
check("5. the same with a companion", went == company.R["minutes"] and ws.company_of(ws.acting).get("with") == "hire:h1" and not odly["talk"], (went, ws.company_of(ws.acting)))
ws.end_company(ws.acting)
me = next(m for m in ws.player.party if m["id"] == "h1")
me["talk"] = [["Player", "Long day."], ["Odly", "It was. Come sit with me."]]
ws._hire_last = (me["name"], ws.store.meta.turn)
line(ws, "Sure", kind="talk", target="hire:h1", speech="Sure")
check("...who asked them to stay, and was told yes", ws.company_of(ws.acting).get("with") == "hire:h1", ws.company_of(ws.acting))
g.close()

# ---------------------------------------------------------------- 6. with her, as the owner typed it, and a fight ends it
g, ws = game("company_1092b")
to_wood(ws)
find(ws)
win(ws)
skin(ws)
end_troll(ws)
got, went = spent(ws, "I sit with maren", kind="talk", target=HER, speech="I sit with maren")
check("6. with her, after the troll, in the line the owner typed", ws.company_of(ws.acting).get("with") == HER and went == company.R["minutes"] and not [x for x in got if x[0] == "says"],
      (went, ws.company_of(ws.acting), got))
wolf = ws.world.bestiary["wolf"]
ws.combat = CombatScene.begin(ws, wolf, [combat.fighter_from_creature(wolf, 1, "normal", "e1", name="wolf")], "It is on you:")
check("...and a fight ends it", ws.player.company == {}, ws.player.company)
g.close()

sys.exit(finish())
