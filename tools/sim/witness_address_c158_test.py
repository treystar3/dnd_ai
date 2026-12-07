"""(c158) The addressee and complete audible account govern both the interview and ordinary saved conversation."""
import contextlib
import io
import json
import sys

sys.path.insert(0, ".")
import config
import simlib
from engine import features, regard, reply
from scenes import markup
from ui import console


FIRST = "I saw chalk in the notch."
LAST = "I could not tell who put it there."
WORDS = FIRST + " " + LAST
OPEN = "You may inspect the night book."
OTHER = "I heard what you said."
SECRET = "My brother signed a false name."


class WitnessStub(simlib.Stub):
    def a_MaterialCoverage(self, prompt, request):
        assert self.mode == "creative"
        source = json.loads(prompt)["declaration"]
        return {"clauses": [{"kind": "private_message", "source": source, "recipients": ["the innkeeper"], "speech": WORDS}]}

    def a_PrivateVoice(self, prompt, request):
        return {"delivery": "speaks", "private": True, "called": "the innkeeper", "recipients": ["the innkeeper"]}

    def a_ActionPlan(self, prompt, request):
        evidence = [{"source": self.source, "to": self.keeper.id, "spoken": self.cited, "meaning": "present"}] if self.cited else []
        return {"actions": [{"kind": "talk", "target": self.keeper.id, "speech": self.planned}], "evidence": evidence}

    def a_SpeechFrame(self, prompt, request):
        return {"delivery": "reported_or_qualified" if self.mode == "reported" else "personally_says_now",
                "circumstances": self.frame}

    def a_InterviewVoice(self, prompt, request):
        self.voices.append(json.loads(prompt))
        if self.mode == "frame_outage":
            raise ConnectionError("controlled voice reader outage")
        if self.mode == "bad_anchor":
            return {"delivery": "speaks", "called": "a person the player never mentioned"}
        if self.mode in ("unintroduced", "stranger"):
            return {"delivery": "speaks", "called": self.called}
        if self.mode == "silent":
            return {"delivery": "only_listens", "called": ""}
        return {"delivery": "reports" if self.mode == "reported" else "speaks", "called": ""}

    def a_Clarify(self, prompt, request):
        self.questions.append(prompt)
        return {"speaker": "narrator", "line": "Who did you mean to speak to?"}

    def a_Narration(self, prompt, request):
        self.looks.append(prompt)
        return {"text": "Glasses clink near the hearth."}

    def a_WitnessReading(self, prompt, request):
        self.judgments.append(json.loads(prompt))
        return {"account": "faithful_firsthand", "relevance": "meets", "risk": "respected"}

    def a_NPCReply(self, prompt, request):
        self.speakers.append(prompt)
        return {"speech": OPEN if '"outcome": "open"' in prompt else OTHER, "intent": "small_talk"}

    def a_WitnessPageReading(self, prompt, request):
        return {"consistent": True}


stub = WitnessStub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
shown = []
for channel in ("narrate", "say", "npc_says", "dialogue", "ledger", "note"):
    console.put(channel, lambda *args, **kw: shown.extend(map(str, args)))


def exercise(game, mode):
    config.INVESTIGATION_EVIDENCE = True
    reply.R["decide_then_speak"] = False
    scene = game.scene
    scene.enter("tilted_plough")
    actor = scene.acting
    keeper = next(n for n in scene.present if n.role == "innkeeper")
    alternate = next(n for n in scene.present if n.id != keeper.id and sum(x.role == n.role for x in scene.present) == 1)
    role = alternate.role.replace("_", " ")
    regard.own(keeper, actor).trust = 80
    game.store.save_npc(keeper)
    src = features.register(scene, "tilted_plough", "the chalk notch", "ledge", "A notch marks one stave.", "known",
                            "authored", extra={"holds": "clue", "clue": "The notch held chalk.", "interview_contact": keeper.id})
    book = features.register(scene, "tilted_plough", "the night book", "ledge", "A thin book lies on a shelf.", "known",
                             "authored", extra={"holds": "none", "confidence_source": src.ref, "account_by": keeper.id,
                                                "private_account": SECRET})
    src.data.update(confidence=dict(record_ref=book.ref, motive="Keep good records.", requires="A firsthand observation.",
                                    risk="Protect innocent people."), observations={actor: {"text": src.data["clue"], "minute": scene.minutes}})
    game.store.save_entity(src)
    stub.mode, stub.keeper, stub.source, stub.cited, stub.planned = mode, keeper, src.ref, WORDS, WORDS
    stub.judgments, stub.speakers, stub.frame = [], [], ""
    stub.voices, stub.questions, stub.looks, stub.called = [], [], [], ""
    spoken = WORDS
    expected = keeper
    opening = mode in ("postfix", "partition", "creative", "quoted_about", "unquoted", "dialogue_comma", "manner", "plain")
    clarify = mode in ("unintroduced", "stranger", "frame_outage", "bad_anchor")
    if mode == "postfix":
        raw = f'"{WORDS}" I tell the innkeeper.'
    elif mode == "partition":
        raw = f'I tell the innkeeper, "{FIRST}" *I touch the rim of my cup* "{LAST}"'
    elif mode == "creative":
        stub.frame = "I lean across the counter and whisper to the innkeeper"
        raw = f'"{WORDS}" {stub.frame}.'
    elif mode == "dialogue_comma":
        raw = f'"{WORDS.rstrip(".")}," I tell the innkeeper.'
    elif mode == "unquoted":
        raw = f"I tell the innkeeper: {WORDS}"
    elif mode == "quoted_about":
        stub.cited = stub.planned = spoken = f"I tell the {role} when chalk gets spilled. " + WORDS
        raw = f'"{spoken}"'
    elif mode == "cropped":
        raw = f'I tell the innkeeper, "{FIRST}" *I lower my voice* "{LAST}"'
        stub.cited = stub.planned = FIRST
    elif mode == "reported":
        stub.frame = "those were the carter's words and I dispute them"
        raw = f'"{WORDS}" {stub.frame}.'
        spoken = "I dispute them"
    elif clarify:
        assert alternate.label(actor) != alternate.name
        stub.called = alternate.name.split()[0] if mode == "unintroduced" else "Tressan"
        raw = f'{stub.called}, "{WORDS}"'
        stub.frame = stub.called
    elif mode == "manner":
        stub.frame = "Quietly"
        raw = f'Quietly, "{WORDS}"'
    elif mode == "plain":
        raw = WORDS
    elif mode == "silent":
        raw = f'I hear the {role} say, "{WORDS}" I keep my mouth shut.'
    else:
        expected = alternate
        raw = f'I tell the {role}, "{WORDS}"'
        if mode == "no_reference":
            stub.cited = ""
    shown.clear()
    scene.play(raw)
    saved = game.store.load_talk() or {}
    row = features.observation(game.store.load_entity(src.ref), actor)
    heard = saved.get("lines", [])[-2][1] if saved.get("lines") else ""
    own = row.get("interview") or {}
    problems = []
    def check(ok, message):
        if not ok:
            problems.append(mode + ": " + message)
    if clarify or mode == "silent":
        check(not stub.speakers and not stub.judgments and not heard and not own and not row.get("record_access"),
              "another person's words or an unresolved address entered ordinary conversation")
        if clarify:
            check(scene.pending_clarify and stub.questions and "Who did you mean" in str(shown), "no question before disclosure")
            check(stub.questions and all(private not in stub.questions[-1] for private in (alternate.name.split()[0],
                  keeper.name.split()[0], alternate.id, keeper.id, FIRST, SECRET)), "private identities or spoken content in the question")
            check(stub.questions and all(n.label(actor) in stub.questions[-1] for n in (alternate, keeper)), "visible listeners missing")
        else:
            check(scene.stood and stub.looks and FIRST not in stub.looks[-1] and OPEN not in str(shown),
                  "unverified words were supplied for narration or listening was lost")
        scene = game.reopen()
        check(not (game.store.load_talk() or {}).get("lines") and bool(scene.pending_clarify) == clarify,
              "the question or absence of conversation changed after reload")
        if mode == "silent":
            # (c161) Overhearing someone else's inspection leaves the listener's action intact.
            listener = scene.player_of(actor)
            listener.spot = book.ref
            game.store.save_player(listener)
            before = scene.minutes
            shown.clear()
            scene.play(f'I hear the {role} ask a friend to inspect it and say, "{WORDS}" I keep my mouth shut.')
            check(scene.minutes > before and not scene.pending_clarify and "Glasses clink" in str(shown)
                  and not game.store.load_entity(book.ref).data.get("readings"),
                  "the bystander's instruction displaced the player's listening")
            stub.cited, stub.planned = "", "How has your morning been?"
            scene.play(f'I ask the innkeeper, "{stub.planned}"')
            check(stub.speakers and FIRST not in stub.speakers[-1], "silent listening reappeared as prior testimony")
        if mode == "unintroduced":
            stub.cited, stub.planned, stub.called = "", "How has your morning been?", ""
            scene.play("Innkeeper, how has your morning been?")
            talk = game.store.load_talk() or {}
            check(talk.get("speaker") == keeper.id and "how has your morning been" in str(talk.get("lines")).lower()
                  and FIRST not in str(talk) and not scene.pending_clarify,
                  "a new unquoted question for a visible listener was lost or inherited the unverified testimony")
        if mode == "stranger":
            stub.frame = ""
            scene.play(f"The {role}.")
            check((game.store.load_talk() or {}).get("speaker") == alternate.id and stub.speakers
                  and f"YOU ARE: {alternate.name}" in stub.speakers[-1] and WORDS.rstrip(".") in stub.speakers[-1]
                  and not scene.pending_clarify, "a visible role alone did not resolve the saved recipient question")
        if mode in ("frame_outage", "bad_anchor"):
            scene.play(f"The {role}.")
            check(not stub.speakers and not (game.store.load_talk() or {}).get("lines") and
                  "Try it in different words" in str(shown), "answering retrospectively spoke unverified words")
        return problems
    check(scene.stood and saved.get("speaker") == expected.id, "talk went to the wrong listener")
    check(stub.speakers and f"YOU ARE: {expected.name}" in stub.speakers[-1], "the wrong speaker received the prompt")
    check(stub.speakers and spoken.rstrip(".") in stub.speakers[-1] and spoken.rstrip(".") in heard, "audible words or attribution changed")
    check(bool(row.get("record_access")) == opening and bool(own) == opening, "wrong account or permission")
    check(bool(stub.judgments) == opening, "a clipped or unsupported reading reached the decision")
    if opening:
        audible = markup.scrub_speech(spoken, raw) if markup.has_markup(raw) else spoken
        check(own.get("said") == audible and own.get("contact") == keeper.id and stub.judgments and
              stub.judgments[-1].get("heard") == audible, "the account differs from the ruled or saved words")
    check((OPEN if opening else OTHER) in str(shown) and SECRET not in str(shown) + str(stub.speakers), "incorrect page")
    return problems


problems = []
with contextlib.redirect_stdout(io.StringIO()):
    for mode in ("postfix", "partition", "creative", "dialogue_comma", "unquoted", "quoted_about",
                 "cropped", "reported", "other_person", "no_reference", "unintroduced", "stranger", "frame_outage",
                 "bad_anchor", "manner", "plain", "silent"):
        game = simlib.campaign("witness_address_c158_" + mode, seed=7, minutes=640, location="tilted_plough")
        try:
            problems += exercise(game, mode)
        finally:
            game.close()
assert not problems, "\n".join(problems)
print("PASS complete spoken account and actual recipient across ordinary prompts, permissions, saved talk and page")
