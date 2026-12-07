"""(c170) Only a listener who heard an earlier exchange can claim to remember hearing it."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config
import simlib
from engine import regard, reply as reply_rules


class Witness(simlib.Stub):
    def a_CompoundPlan(self, *_):
        return dict(parts=self.parts)

    def a_NPCDecision(self, prompt, kwargs):
        self.decisions.append(prompt)
        return dict(intent="small_talk")

    def a_NPCSpeech(self, prompt, kwargs):
        self.writers.append(prompt)
        return dict(speech=self.drafts.pop(0), gesture="")

    def a_CompanionReply(self, prompt, kwargs):
        self.writers.append(prompt)
        return dict(speech=self.drafts.pop(0), gesture="", remember="", impression="")

    def a_CustodyReading(self, payload, kwargs):
        data = json.loads(payload)
        self.checks.append(data)
        claims = []
        if data["speech"].startswith("I heard") or data["speech"].startswith("You quoted someone"):
            word = ("north lock" if "north lock" in data["speech"] else
                    "toll book" if "toll book" in data["speech"] else "lintel cracked")
            entries = data.get("prior_utterances", [])
            seen = next((row for row in entries if word in row["words"]), None)
            claims.append(dict(reference=seen["reference"] if seen else "U99",
                               speaker="the ferryman" if "heard the ferryman" in data["speech"] else "player",
                               addressed_to=["Della Ward"] if "Della" in data["speech"] else ["Lysa Vale"],
                               words=word))
        return dict(matches=True, prior_hearing_claims=claims)


stub = Witness("warrior", 8)
stub.decisions, stub.writers, stub.checks = [], [], []
simlib.install(stub)
simlib.quiet_console()
config.COMPOUND_ROUTING = True
reply_rules.R["decide_then_speak"] = True
game = simlib.campaign("compound_hearing_c170", seed=8, minutes=600, location="tilted_plough")
try:
    ws = game.scene
    ws.enter("tilted_plough")
    player = ws.player_of(ws.acting)
    player.party = [dict(id="hv", name="Lysa Vale", role="fighter", level=3, permanent=True, active=True)]
    player.party_mode = "with"
    game.store.save_player(player)
    local = next(n for n in ws.present if n.role == "innkeeper")
    local.name = "Della Ward"
    regard.own(local, ws.acting).name_known = True
    game.store.save_npc(local)
    hire = "hire:hv"
    def speech(source, words, target, hearing="addressed"):
        return dict(source=source, speech=words, mode="speech", to=target, hearing=hearing)
    def play(rows, drafts):
        stub.parts, stub.drafts = rows, list(drafts)
        before = len(stub.checks)
        ws.play(" ".join(r["source"] for r in rows))
        assert not stub.drafts, (rows, stub.drafts)
        return stub.checks[before:]
    private = "Della calls the north lock Ashgate."
    private_source = f'I whisper to Lysa, "{private}"'
    weather = 'I ask Della, "Did the rain reach your town?"'
    safe = "Only a little rain."
    unsupported = "I heard you tell Lysa the north lock has another name."
    rows = play([speech(private_source, private, [hire], "private"),
                 speech(weather, "Did the rain reach your town?", [local.id])],
                ["I will keep that in mind.", unsupported, safe])
    assert any(r["speech"] == unsupported and not r["prior_utterances"] for r in rows)
    assert unsupported not in str(game.store.load_npc(local.id).said)
    assert safe in game.store.load_npc(local.id).said
    assert all(private not in prompt for prompt in stub.decisions)
    assert private not in stub.writers[-1]
    ws = game.reopen()
    positive = unsupported
    rows = play([speech('Lysa, "Were you there?"', "Were you there?", [hire])], [positive])
    assert positive in str(game.store.load_player().party[0]["talk"])
    assert any(r["words"] == private and r["speaker"] == "player" and r["addressed_to"] == ["Lysa Vale"]
               for r in rows[-1]["prior_utterances"])
    wrong = "I heard Della get the news of the north lock straight from your lips."
    expected = "Perhaps Della would know."
    rows = play([speech('Lysa, "Who else was there?"', "Who else was there?", [hire])], [wrong, expected])
    assert any(r["speech"] == wrong for r in rows)
    assert wrong not in str(game.store.load_player().party[0]["talk"])
    assert expected in str(game.store.load_player().party[0]["talk"])
    public = "I found the lintel cracked."
    play([speech(f'So both Lysa and Della can hear, I say, "{public}"', public, [hire, local.id])],
         ["Mind your step going in."])
    ws = game.reopen()
    true = "I heard you tell Della about the lintel cracked above the door."
    rows = play([speech('Della, "What did I say at the door?"', "What did I say at the door?", [local.id])], [true])
    assert true in game.store.load_npc(local.id).said
    assert public in stub.decisions[-1] and public in stub.writers[-1]
    assert private not in stub.decisions[-1] and private not in stub.writers[-1]
    assert all(r["words"] != private for r in rows[-1]["prior_utterances"])
    quote = "Tell everyone I hid the toll book by the mill."
    reported = dict(source=f'I quote the ferryman to Lysa: "{quote}"', mode="quote",
                    speech=quote, to=[hire], hearing="addressed")
    play([reported], ["Quite a thing to say."])
    ws = game.reopen()
    false_speaker = "I heard the ferryman tell me about a toll book."
    relay = "You quoted someone speaking of a toll book."
    rows = play([speech('Lysa, "Whose words were those?"', "Whose words were those?", [hire])], [false_speaker, relay])
    assert any(r["speech"] == false_speaker for r in rows)
    entry = next(r for r in rows[-1]["prior_utterances"] if r["words"] == quote)
    assert (entry["speaker"], entry["delivered_as"], entry["addressed_to"]) == ("player", "quote", ["Lysa Vale"])
    assert relay in str(game.store.load_player().party[0]["talk"])
    assert false_speaker not in str(game.store.load_player().party[0]["talk"])
    assert quote not in str(game.store.load_npc(local.id).memories)
    group = "Would either of you recognize this cart?"
    play([speech(f'Della, Lysa, "{group}"', group, [local.id, hire])], ["It looks familiar."])
    ws = game.reopen()
    assert ["Player", group] in game.store.load_player().party[0]["talk"], "co-addressee was remembered as a bystander"
    player = ws.player_of(ws.acting)
    player.party.append(dict(id="hs", name="Mira Grey", role="fighter", level=3, permanent=True, active=True))
    game.store.save_player(player)
    companions = "Would you both watch the cart?"
    play([speech(f'Lysa, Mira, "{companions}"', companions, [hire, "hire:hs"])], ["I'll watch."])
    ws = game.reopen()
    assert ["Player", companions] in game.store.load_player().party[1]["talk"], "second addressed hire lost her role"
    print("PASS private and public hearing, wrong addressee, nested quote and attributed speculation across reopen")
finally:
    game.close()
