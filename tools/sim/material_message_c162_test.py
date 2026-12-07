"""(c162) Independently addressed messages reach their own listeners, pages and durable memories."""
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
import config
from engine import actor, regard, reply
from scenes import investigation
from ui import console


WORDS = "My name is Bracken."
ANSWER = ("I'll keep that to myself.", "Your secret is safe.")


class Speakers(simlib.Stub):
    def a_ActionPlan(self, prompt, request):
        return {"actions": self.plan}

    def a_MaterialCoverage(self, prompt, request):
        return {"clauses": self.clauses}

    def a_PrivateVoice(self, prompt, request):
        return self.voice

    def a_SingleUtterance(self, prompt, request):
        return {"sole_deed": "pack my bag" not in prompt, "recipients": self.voice["recipients"]}

    def a_Clarify(self, prompt, request):
        self.questions.append(prompt)
        return {"speaker": "narrator", "line": "Who shall hear which message?"}

    def a_AuditMeaning(self, prompt, request):
        return {"meaning": "The two people each receive a separate whispered message."}

    def a_AuditVerdict(self, prompt, request):
        return {"matches": True, "reason": "They speak to each person in order."}

    def a_NPCReply(self, prompt, request):
        who = next(key for key, person in self.people.items() if "YOU ARE: " + person.name in prompt)
        self.prompts.append((who, prompt))
        if self.greeting:
            return {"speech": "Good morning.", "intent": "small_talk"}
        return {"speech": ANSWER[list(self.people).index(who)], "intent": "small_talk",
                "remember": WORDS, "learned_player_name": "Bracken"}


stub = Speakers("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
page = []
for channel in ("narrate", "npc_says", "dialogue", "say", "ledger", "note"):
    console.put(channel, lambda *args, **kw: page.extend(map(str, args)))


def exercise(game, mode):
    config.INVESTIGATION_EVIDENCE = config.AUDIT_ENABLED = True
    reply.R["decide_then_speak"] = False
    actor.prefs().dialogue = True
    scene = game.scene
    if mode == "absent":
        scene.enter("guild_house")
        elsewhere = next(n for n in scene.present if n.role == "guild_master")
    scene.enter("tilted_plough")
    who = scene.acting
    by_role = {n.role: n for n in scene.present}
    intended = [by_role["server"], by_role["cook"]]
    witness = by_role["innkeeper"]
    stub.people = {n.id: n for n in [*intended, witness]}
    stub.voice = {"delivery": "only_listens", "called": "", "private": False, "recipients": []}
    stub.prompts, stub.clauses, stub.plan, stub.questions, stub.greeting = [], [], [], [], False
    for n in intended:
        recipient = n.label(who)
        source = f'I whisper to {recipient}, "{WORDS}"'
        stub.clauses.append(dict(kind="private_message", deed=source, source=source, recipient=recipient,
                                 speech=WORDS))
        stub.plan.append(dict(kind="talk", target=n.id, speech=WORDS))
    if mode == "absent":
        second = stub.clauses[1]
        second["recipient"] = elsewhere.label(who)
        second["deed"] = second["source"] = f'I whisper to {second["recipient"]}, "{WORDS}"'
        stub.plan[-1]["target"] = elsewhere.id
    if mode == "one_proposed":
        stub.plan = stub.plan[:1]
    if mode in {"single", "unquoted", "unquoted_as_deed"}:
        intended = intended[:1]
        stub.plan, stub.clauses = stub.plan[:1], stub.clauses[:1]
        if mode in {"unquoted", "unquoted_as_deed"}:
            label = intended[0].label(who)
            source = f"I make sure only {label} can hear me say: {WORDS}"
            stub.clauses[0].update(source=source, deed=source)
            stub.voice = {"delivery": "speaks", "called": label, "private": True, "recipients": [label]}
            if mode == "unquoted_as_deed":
                source = f"I whisper to {label}: {WORDS}"
                stub.clauses = [dict(kind="action", action_kind="other", deed=source, source=source)]
    if mode in {"together", "indirect", "conditional_group", "misread_as_deed", "split_frame", "independent_deed"}:
        labels = [n.label(who) for n in intended]
        group = " and ".join(labels)
        raw = (f"I gather {group} by the window and let only those two hear me say, '{WORDS}'" if mode in {"together", "misread_as_deed", "split_frame", "independent_deed"}
               else f"I hear someone tell {group} in confidence, '{WORDS}'")
        if mode == "conditional_group":
            raw = f"If the door closes, I whisper to {group}, '{WORDS}'"
        stub.plan = [dict(stub.plan[0], force=True, summary="draw the listeners closer")]
        stub.clauses = [dict(kind="private_message", source=raw, recipients=labels, speech=WORDS)]
        if mode == "misread_as_deed":
            stub.clauses = [dict(kind="action", action_kind="other", deed=raw, source=raw)]
        if mode != "indirect":
            stub.voice = {"delivery": "speaks", "called": group, "private": True, "recipients": labels}
        if mode in {"split_frame", "independent_deed"}:
            frame, tail = raw.split(" and let only ")
            if mode == "independent_deed":
                frame = "I pack my bag and gather " + group + " by the window"
            stub.clauses = [dict(kind="other", source=frame, speech=frame),
                            dict(kind="private_message", source="let only " + tail, recipients=[n.id for n in intended], speech=WORDS)]
    raw = " ".join(c["source"] for c in stub.clauses)
    if mode in {"split_frame", "independent_deed"}:
        raw = " and ".join(c["source"] for c in stub.clauses)
    if mode == "one_accounted":
        stub.clauses = stub.clauses[:1]
    if mode == "public":
        stub.clauses = [dict(kind="other", source=f'I ask {n.label(who)}, "{q}"') for n, q in
                        zip(intended, ("Is your work finished?", "Has anyone had supper?"))]
        stub.plan = [dict(kind="talk", target=n.id, speech=c["source"].split('"')[1]) for n, c in zip(intended, stub.clauses)]
        raw = " ".join(c["source"] for c in stub.clauses)
        stub.greeting = True
    page.clear()
    before = scene.minutes
    people_before = {n.id for n in game.store.npc_rows()}
    scene.play(raw)
    assert {n.id for n in game.store.npc_rows()} == people_before, "the way a message was delivered created a person"
    if mode in {"one_accounted", "absent", "indirect", "conditional_group", "misread_as_deed", "unquoted_as_deed", "independent_deed"}:
        assert scene.pending_clarify and stub.questions and not stub.prompts, (mode, stub.questions, stub.prompts)
        assert scene.minutes == before and scene.player_of(who).location == "tilted_plough"
        assert all(private not in stub.questions[-1] for private in (WORDS, *stub.people)), stub.questions[-1]
        scene = game.reopen()
        assert scene.pending_clarify and not stub.prompts and not (game.store.load_talk() or {}).get("lines")
        stub.greeting = True
        stub.plan = [dict(kind="talk", target=witness.id, speech="Is the tea ready?")]
        stub.clauses = []
        scene.play(f'I ask {witness.label(who)}, "Is the tea ready?"')
        assert [key for key, _ in stub.prompts] == [witness.id]
        assert WORDS not in stub.prompts[0][1] and not scene.pending_clarify
        assert not any("Bracken" in str(game.store.npc_memories(n.id)) for n in [*intended, witness])
        return
    listeners = [key for key, _ in stub.prompts]
    assert listeners == [n.id for n in intended], ("private addressees after normalization, audit and dispatch", listeners)
    if mode == "public":
        assert "Is your work finished?" in stub.prompts[0][1] and "Has anyone had supper?" in stub.prompts[1][1]
        assert not scene.pending_clarify
        return
    action_rows = [op for op in game.store.load_operations()["ops"] if op["kind"].startswith("action:")]
    expected_talks = 1 if mode == "split_frame" else len(stub.clauses)
    assert len(action_rows) == expected_talks and all(op["kind"] == "action:talk" for op in action_rows)
    assert not any(row.get("kind") == "made" for op in action_rows for row in op["rows"])
    assert all(WORDS.rstrip(".") in p for _, p in stub.prompts)
    if expected_talks == 2:
        assert all(stub.clauses[1-i]["source"] not in p for i, (_, p) in enumerate(stub.prompts))
    assert all(line in page for line in ANSWER[:len(intended)]), page
    for _ in range(2):
        history = game.store.recent_inputs(who, None)[-1]["shown"]
        assert [p["text"] for p in history if p["kind"] == "speech"] == [
            f"{n.label(who)}: {ans}" for n, ans in zip(intended, ANSWER)], history
        for n in intended:
            memories = game.store.npc_memories(n.id)
            saved = game.store.load_npc(n.id)
            assert saved.heard.count(WORDS) == 1 and regard.of(saved, who).knows_as == "Bracken"
            assert sum(m.text == WORDS and m.source == who and m.kind == "told" for m in memories) == 1
            assert not any(m.kind == "heard" and "Bracken" in m.text for m in memories)
        for bystander in [n for n in scene.present if n.id not in {i.id for i in intended}]:
            assert "Bracken" not in str(game.store.npc_memories(bystander.id)), (mode, bystander.role)
            assert "Bracken" not in str(regard.of(game.store.load_npc(bystander.id), who))
        scene = game.reopen()
    assert len(stub.prompts) == len(intended), "opening the save ran a private message again"
    stub.greeting = True
    stub.plan = [dict(kind="talk", target=witness.id, speech="How is your morning?")]
    stub.clauses = []
    page.clear()
    scene.play(f'I ask {witness.label(who)}, "How is your morning?"')
    assert len(stub.prompts) == len(intended) + 1 and stub.prompts[-1][0] == witness.id, stub.prompts
    assert "Bracken" not in stub.prompts[-1][1] and not any(a in stub.prompts[-1][1] for a in ANSWER)
    assert "Good morning." in page and game.store.load_talk()["speaker"] == witness.id

    recipient = intended[0].label(who)
    stub.voice = {"delivery": "only_listens", "called": "", "private": False, "recipients": []}
    hidden = witness.name.split()[0]
    assert witness.label(who) != witness.name
    controls = [
        (f'I whisper to {recipient}, "{WORDS}"', recipient, "Bracken"),
        (f'I whisper to {recipient}, "{witness.label(who)}, please wait."', witness.label(who),
         witness.label(who) + ", please wait."),
        (f'I hear a traveler whisper to {recipient}, "{WORDS}"', recipient, WORDS),
        (f'I shout to {recipient}, "{WORDS}"', recipient, WORDS),
        (f'I whisper to {hidden}, "{WORDS}"', hidden, WORDS),
    ]
    for source, target, words in controls:
        assert investigation.private_delivery(scene, who, source, target, words) is None, source


def current_conversation(game, mode):
    config.INVESTIGATION_EVIDENCE = True
    scene = game.scene
    scene.enter("tilted_plough")
    actor_id = scene.acting
    people = {p.role: p for p in scene.present}
    server = people["server"]
    stub.people = {p.id: p for p in [server, people["cook"], people["innkeeper"]]}
    stub.prompts, stub.questions, stub.greeting, stub.clauses = [], [], True, []
    def greet(n):
        stub.plan = [dict(kind="talk", target=n.id, speech="How is the morning?")]
        scene.play(f'I ask {n.label(actor_id)}, "How is the morning?"')
    if mode != "no_partner":
        greet(server)
        if mode == "different_partner":
            greet(people["innkeeper"])
        if mode == "another_room":
            scene.enter("guild_house")
            game.store.save_player(scene.player_of(actor_id))
        scene = game.reopen()
    if mode in {"private", "implicit", "unquoted", "wrong_target", "public", "someone_else", "ambiguous", "unclear"}:
        assert scene.partner.id == server.id
    raw = f'I speak softly into her ear, "{WORDS}"'
    if mode == "implicit":
        raw = f'I lower my voice so nobody else can hear. "{WORDS}"'
    if mode == "unquoted":
        raw = f"I lean towards her and say in confidence: {WORDS}"
    if mode == "someone_else":
        raw = f'I hear somebody else speak softly into her ear, "{WORDS}"'
    if mode == "ambiguous":
        raw = f'I look from the cook to the server and speak into her ear, "{WORDS}"'
    if mode == "public":
        raw = f'I say out loud for all to hear, "{WORDS}"'
    proposed = people["innkeeper"] if mode in {"different_partner", "wrong_target"} else server
    stub.plan = [dict(kind="talk", target=proposed.id, speech=WORDS)]
    called = [] if mode == "implicit" else ["her"]
    stub.clauses = [dict(kind="other" if mode == "public" else "private_message", source=raw, recipients=called, speech=WORDS)]
    stub.voice = dict(delivery="only_listens" if mode == "someone_else" else "speaks", called="", recipients=called,
                      audience_link="unclear" if mode in {"ambiguous", "unclear"} else "current_partner", private=mode != "public")
    stub.greeting = False
    stub.prompts.clear()
    scene.play(raw)
    addressed = mode in {"private", "implicit", "unquoted", "wrong_target", "public"}
    if addressed:
        assert [who for who, _ in stub.prompts] == [server.id], (mode, stub.prompts)
    else:
        assert not stub.prompts and scene.pending_clarify, (mode, stub.prompts, page)
    scene = game.reopen()
    for n in people.values():
        memories = game.store.npc_memories(n.id)
        expected = mode == "public" or (addressed and n.id == server.id)
        assert bool(any("Bracken" in m.text for m in memories)) == expected, (mode, n.role, memories)


with contextlib.redirect_stdout(io.StringIO()):
    for mode in ("private", "implicit", "unquoted", "wrong_target", "public", "someone_else", "ambiguous", "unclear",
                 "no_partner", "different_partner", "another_room"):
        game = simlib.campaign("material_pronoun_c162_" + mode, seed=7, minutes=640, location="tilted_plough")
        try:
            current_conversation(game, mode)
        finally:
            game.close()
    for mode in ("single", "unquoted", "together", "split_frame", "independent_deed", "indirect", "conditional_group", "misread_as_deed", "unquoted_as_deed",
                 "both_proposed", "one_proposed", "one_accounted", "absent", "public"):
        game = simlib.campaign("material_message_c162_" + mode, seed=7, minutes=640, location="tilted_plough")
        try:
            exercise(game, mode)
        finally:
            game.close()
print("PASS separate private recipients, published answers, bystander and saved memories across reload")
