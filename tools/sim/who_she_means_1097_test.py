"""(f1097) "What happened to her?" A "she" or a "he" in a question is somebody: the one of them last named in the talk, else the only one this
character has been told of. What a person written in data knows of others is not what was asked for, and while nobody can be meant nothing of
anybody is taken as asked for outright. And to be left alone may be asked before sitting down as well as after."""
import sys
sys.path.insert(0, "tools/sim")
from maren_day import HER, M, SILENT, check, end_troll, find, finish, game, line, skin, to_wood, win  # noqa: E402
from engine import data_check                                                              # noqa: E402
from npc import authored, voiced                                                           # noqa: E402
import maren_day                                                                           # noqa: E402

# ---------------------------------------------------------------- 1. somebody who is not her
FERRY = {"gender": "male", "people_of": {"mara": {"is": "she", "called": ["mara"]}, "ides": {"is": "she", "called": ["ides", "sister"]}, "tom": {"is": "he", "called": ["tom"]}},
         "knows": [{"id": "drowned", "asked": ["What happened to Mara?"], "text": "Mara went through the ice."}, {"id": "wed", "asked": ["What happened to Ides?", "Is Ides well?"], "text": "Ides married a miller."},
                   {"id": "boat", "asked": ["Whose boat is it?", "What happened to the boat?"], "text": "The boat was Tom's."}, {"id": "fare", "asked": ["What does it cost?"], "text": "It is two coppers."}]}
own = lambda said, told=(), talk=(): authored.known_lines(FERRY, said, {}, told, {}, talk)
near = lambda *a, **k: [i for i, _ in own(*a, **k).rows]
check("1. she is the one last named, by either of them", own("What happened to her?", talk=["Mara?", "Ides is my sister."]).asked == {"wed"} and own("What happened to her?", talk=["Ides is my sister.", "And Mara?"]).asked == {"drowned"},
      own("What happened to her?", talk=["Mara?", "Ides is my sister."]))
check("...a man named since is not her", own("What happened to her?", talk=["Mara built it.", "Tom has it now."]).asked == {"drowned"})
check("...what is known only of somebody else is not near", "wed" not in near("What happened to her?", talk=["Mara built it."]))
check("...with nobody named, the one this character has been told of", own("What happened to her?", told=("wed",)).asked == {"wed"} and "drowned" not in near("What happened to her?", told=("wed",)))
check("...two told of and neither named: nothing outright, both still near", own("What happened to her?", told=("wed", "drowned")).asked == set() and {"wed", "drowned"} <= {*near("What happened to her?", told=("wed", "drowned"))})
check("...nobody told of: nothing outright", own("What happened to her?").asked == set())
check("...one named in the line is who it says", own("What happened to Mara, was she old?", talk=["Ides is my sister."]).asked == {"drowned"}, own("What happened to Mara, was she old?", talk=["Ides is my sister."]))
check("...a line with no she or he in it is as it was", own("What does it cost?", talk=["Mara built it."]).asked == {"fare"} and own("Whose boat is it?", talk=["Mara built it."]).asked == {"boat"})
check("...the owner of a name is named", authored.named(FERRY, "It was Mara's.") == ["mara"] and authored.named({}, "It was Mara's.") == [])

# ---------------------------------------------------------------- 2. Maren
check("2. the tables are sound", data_check.check() == [], data_check.check())
check("...and refuse one of no pronoun, or called nothing", all(any("people_of" in x for x in data_check.authored_problems({**M["npc"], "people_of": {"x": bad}})) for bad in ({"is": "they", "called": ["x"]}, {"is": "she", "called": []}, {"is": "she", "called": ["Ansa"]})))
voiced.V["enabled"] = True
SILENT.discard("NPCVoice")
SAYS = {"text": '"Ansa Pike\'s. She called it the plank." Maren looks along it.'}
maren_day.stub.a_NPCVoice = lambda u, k: {"passage": SAYS["text"]}
g, ws = game("who_she_means_1097")
to_wood(ws)
find(ws)
win(ws)
skin(ws)
end_troll(ws, give=True)


def says(said, answer=""):
    SAYS["text"] = answer or SAYS["text"]
    n = len(maren_day.ASKED)
    line(ws, f'"{said}"', kind="talk", target=HER, speech=said)
    return next((a.text.split("KNOW:")[-1].split("FOR:")[0] for a in maren_day.ASKED[n:] if a.title == "NPCVoice"), "")


first = says("What happened to her?", '"Who?" Maren looks up.')
check("...asked after nobody she has spoken of, nothing of Ansa's death is handed over", "Ansa" not in first, first)
says("Whose sword is that?", '"Ansa Pike\'s. She called it the plank." Maren looks along it.')
then = says("What happened to her?", '"The hills. One winter." Maren goes on cutting.')
check("...and after the sword it is Ansa", "Ansa" in then and "Linnet" not in then, then)

# ---------------------------------------------------------------- 3. left alone before anybody sat down
line(ws, '"Leave me alone for a bit."', kind="talk", target=HER, speech="Leave me alone for a bit.")
check("3. asked for with nobody sitting, it is kept, and is no company", ws.player.company.get("hush") and not ws.company_of(ws.acting), ws.player.company)
n = len(maren_day.ASKED)
for _ in range(3):
    line(ws, "I sit quietly beside Maren.", kind="wait", target=HER)
check("...it holds when they sit down with her after", ws.company_of(ws.acting).get("hush") and ws.company_of(ws.acting)["quiet"] == 3 and not [a for a in maren_day.ASKED[n:] if a.title == "NPCVoice"], ws.company_of(ws.acting))
says("Do you miss her?")
check("...until they speak to her", not ws.company_of(ws.acting).get("hush"), ws.company_of(ws.acting))
line(ws, "I stand up.", kind="other")
says("Leave me alone.")
says("I'm sorry.")
check("...and spoken to with nobody sitting, nothing is left of it", ws.player.company == {}, ws.player.company)
g.close()
finish()
