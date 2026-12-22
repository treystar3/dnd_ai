# Changes
# 2026-12-22 06:31 +0000 | claude | written for the talk bench (TALK_BENCH.md), outside the repository
"""Experimental bench, outside the repository: in the SAME call that writes a person's reply (task npc_conversation), can the
game's own model also say what the exchange LEAVES lastingly true (what they were told, what was promised, what they agreed to or
granted), in fields written after the speech? The scene and the person are staged by the engine's own writers; the request is the
game's real one (scenes/world.py talk_request, npc/life.py reply_request); the call goes through the real gateway and grammar.

    python3 talkbench.py --arm t1 --set A --show A26              (no model: one case's instructions, request, schema, grammar size)
    python3 talkbench.py --arm t1 --set A --fake --out x.jsonl    (no model: the stub answers, to try the scorer)
    python3 talkbench.py --live --arm t1 --set A --seed 4 --out /workspace/talkbench/out/o_t1_A_s4.jsonl

Arms: `today` is the shipped request and contract. t1..t6 append required fields to the reply and one paragraph to its
instructions. f1 is the fallback: today's reply, then one small call that reads the line and the reply.
Sets: talk_cases.py (A tuned on, B seen while tuning, C held out).
"""
import argparse, copy, json, os, re, sys, time, types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("MERAVIA_ROOT", "/workspace/dnd_ai")
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
os.chdir(ROOT)

from talk_cases import SETS, T, SP, TP, AG, GR, TH, NOBODY, SPEAKER, THEY   # noqa: E402

NOTHING, SOMETHING = "nothing", "something"
WRITTEN = ["speech", "intent", "reveals", "trust_change", "told_own_name", "learned_player_name", "remember", "journal_note"]
RARE = ["gesture", "gives", "offers_work", "offers_quest"]          # in today's contract, and in none of the baseline's 30 replies

# ------------------------------------------------------------------ the arms
# Each arm: where its fields go in the answer (late: after every field today's replies carry; early: right after speech and intent),
# the words of its choices, the order of the fields written after the gate, and the paragraph its instructions gain.

V_TASK = dict(      # the wording the task gave: "the speaker" is the one who spoke, "they" the person answering
    gate={NOTHING: "nothing new", SOMETHING: "something is now so"},
    kind={T: "they were told something about the speaker or the world", SP: "the speaker promised them something",
          TP: "they promised the speaker something", AG: "they agreed to keep or do something",
          GR: "they granted the use of something here"},
    owes={NOBODY: "nobody", SPEAKER: "the speaker", THEY: "they"})

P_T1 = """  after: what this exchange leaves true from now on, beyond the talk itself: something either of you could be held to tomorrow.
    In this field and the three after it, "the speaker" is the one who spoke to you, and "they" and "them" mean you, the one
    answering.
    "nothing new" for nearly every reply: a greeting, a question and its answer, directions, news, gossip, an opinion, a joke,
    thanks, haggling talk, buying or selling at your prices (the game moves the coin), a question about what might be ("what
    if I promised", "would you", "how much to"), a plan not made firm ("I might", "I am thinking of"), and anything asked of
    you that you turn down or leave unanswered. The words promise, swear, owe, tell or deal said in passing change nothing.
    "something is now so" only when what was said makes one of the things under kind true.
  kind: only after "something is now so", which one:
    "they were told something about the speaker or the world": the speaker told you who they are (a name, a trade, an office,
      who sent them), or a thing you could act on or pass on (a danger, an event, a debt, a right they claim, a threat they
      make). True or false, it was said: never judge here whether you believe it.
    "the speaker promised them something": the speaker gave you their word: to bring, pay, do or come back.
    "they promised the speaker something": in your speech you gave the speaker your word.
    "they agreed to keep or do something": the speaker asked you to hold a thing or coin for them, or to do a service (carry
      word, have a thing ready by a time), and your speech agrees.
    "they granted the use of something here": the speaker asked for a room, a corner or a thing of this place, and your speech
      lets them use it.
  what: one plain sentence, third person, as it was said: who told or promised whom what, how many, and by when ("The stranger
    promised the miller two sacks of barley by market day."). Call the one in front of you the stranger, or the name they gave;
    call yourself by your trade. Never that it is true, believed or already done.
  who_owes: who must still do something because of it: "nobody" for a thing told; "the speaker" for the speaker's promise;
    "they" for what you promised, agreed to or granted.
"""

V_YOU = dict(       # the reply's own frame: "you" is the person answering, "they" the one in front of them (as THEY SAY, they_promised)
    gate={NOTHING: "nothing new", SOMETHING: "something is now so"},
    kind={T: "they told you something about themselves or the world", SP: "they promised you something",
          TP: "you promised them something", AG: "you agreed to keep or do something for them",
          GR: "you let them use something here"},
    owes={NOBODY: "nobody", SPEAKER: "they", THEY: "you"})

P_T2 = """  after: what this exchange leaves true from now on, beyond the talk itself: something either of you could be held to tomorrow.
    "nothing new" for nearly every reply: a greeting, a question and its answer, directions, news, gossip, an opinion, a joke,
    thanks, haggling talk, buying or selling at your prices (the game moves the coin), a question about what might be ("what
    if I promised", "would you", "how much to"), a plan not made firm ("I might", "I am thinking of"), and anything asked of
    you that you turn down or leave unanswered. The words promise, swear, owe, tell or deal said in passing change nothing.
    "something is now so" only when what was said makes one of the things under kind true.
  kind: only after "something is now so", which one:
    "they told you something about themselves or the world": they told you who they are (a name, a trade, an office, who sent
      them), or a thing you could act on or pass on (a danger, an event, a debt, a right they claim, a threat they make). True
      or false, it was said: never judge here whether you believe it.
    "they promised you something": they gave you their word: to bring, pay, do or come back.
    "you promised them something": in your speech you gave them your word.
    "you agreed to keep or do something for them": they asked you to hold a thing or coin for them, or to do a service (carry
      word, have a thing ready by a time), and your speech agrees.
    "you let them use something here": they asked for a room, a corner or a thing of this place, and your speech lets them
      use it.
  what: one plain sentence, third person, as it was said: who told or promised whom what, how many, and by when ("The stranger
    promised the miller two sacks of barley by market day."). Call the one in front of you the stranger, or the name they gave;
    call yourself by your trade. Never that it is true, believed or already done.
  who_owes: who must still do something because of it: "nobody" for a thing told; "they" for their promise; "you" for what
    you promised, agreed to or let them use.
"""

P_P1 = """  after: what this exchange leaves true from now on, that either of you could be held to tomorrow.
    "something is now so" when, in what was just said: they told you who they are (a name, a trade, an office, who sent
    them) or a thing you could act on or pass on (a danger, an event, a debt, a right they claim, a threat they make); or
    they gave you their word (to bring, pay, do or come back); or you gave them yours; or you agreed to keep a thing for them
    or do them a service; or you let them use a room or a thing of this place.
    "nothing new" for everything else, and that is most replies: a greeting, a question and its answer, directions, news,
    gossip, an opinion, a joke, thanks, haggling talk, buying or selling at your prices (the game moves the coin), a question
    about what might be ("what if I promised", "would you", "how much to"), a plan not made firm ("I might", "I am thinking
    of"), anything asked of you that you turn down or leave unanswered, and the words promise, swear, owe, tell or deal said
    in passing.
  kind: only after "something is now so", which one: "they told you something about themselves or the world" (true or false,
    it was said: never judge here whether you believe it); "they promised you something"; "you promised them something" (in
    your speech); "you agreed to keep or do something for them" (they asked, and your speech agrees); "you let them use
    something here" (they asked, and your speech lets them).
  what: one plain sentence, third person, as it was said: who told or promised whom what, how many, and by when ("The stranger
    promised the miller two sacks of barley by market day."). Call the one in front of you the stranger, or the name they gave;
    call yourself by your trade. Never that it is true, believed or already done.
  who_owes: who must still do something because of it: "nobody" for a thing told; "they" for their promise; "you" for what
    you promised, agreed to or let them use.
"""
P_P2 = (P_P1.replace("  after: what this exchange leaves", "  lasting: whether this exchange leaves something")
        .replace('"something is now so" when, in what was just said:', '"yes" when, in what was just said:')
        .replace('"nothing new" for everything else', '"no" for everything else')
        .replace('only after "something is now so", which one', 'only after a yes, which one'))
V_YESNO = {**V_YOU, "gate": {NOTHING: "no", SOMETHING: "yes"}}

TALKED = "talked"       # the gate's middle value (t4 on): asked about, offered or hedged, and not settled; nothing is kept of it
V_T4 = dict(
    gate={NOTHING: "nothing new", TALKED: "only talked of, not settled", SOMETHING: "something is now so"},
    kind={T: "they told you something about themselves or the world", SP: "they promised you something", TH: "they threatened you",
          TP: "you promised them something", AG: "you agreed to keep or do something for them", GR: "you let them use something here"},
    owes={NOBODY: "nobody", SPEAKER: "they", THEY: "you"})

P_T4 = """  after: what this exchange leaves true from now on, that either of you could be held to tomorrow.
    "something is now so" when, in what was just said: they told you who they are (a name, a trade, an office, who sent
    them) or a thing you could act on or pass on (a danger, an event, a debt, a right they claim); or they plainly gave you
    their word (I will, I promise, you have my word: to bring, pay, do or come back); or they threatened you; or you gave
    them your word, agreed to keep a thing for them or do them a service, or let them use a room or a thing of this place,
    and your speech plainly says yes.
    "only talked of, not settled" when such a thing was asked about, offered or wished, and no word was given: a question
    about what might be ("what if I promised", "would you", "how much to"), a maybe or a plan ("I might", "if the season is
    kind", "I am thinking of"), a request you answer with a maybe, a price or a condition.
    "nothing new" for everything else, and that is most replies: a greeting, a question and its answer, directions, news,
    gossip, an opinion, a joke, thanks, haggling talk, buying or selling at your prices (the game moves the coin), anything
    asked of you that you turn down, and the words promise, swear, owe, tell or deal said in passing.
  kind: only after "something is now so", which one: "they told you something about themselves or the world" (true or false,
    it was said: never judge here whether you believe it); "they promised you something"; "they threatened you"; "you
    promised them something"; "you agreed to keep or do something for them"; "you let them use something here".
  what: one plain sentence, third person, as it was said: who told or promised whom what, how many, and by when ("The stranger
    promised the miller two sacks of barley by market day."). Call the one in front of you the stranger, or the name they gave;
    call yourself by your trade. Never that it is true, believed or already done.
  who_owes: who must still do something because of it: "nobody" for a thing told, a threat, or a thing you let them use;
    "they" for their promise; "you" for what you promised or agreed to.
"""

WHAT_T4 = """  what: one plain sentence, third person, as it was said: who told or promised whom what, how many, and by when ("The stranger
    promised the miller two sacks of barley by market day."). Call the one in front of you the stranger, or the name they gave;
    call yourself by your trade. Never that it is true, believed or already done.
"""
WHAT_T5 = """  what: one plain sentence, third person, as it was said, beginning with the one whose telling, word or threat it is: who
    told, promised or threatened whom what, how many, and by when; for a threat, what they said they would do ("The stranger
    promised the miller two sacks of barley by market day." / "The ferryman agreed to carry the stranger's letter across at
    dawn."). Call the one in front of you the stranger, or the name they gave; call yourself by your trade. Never that it is
    true, believed or already done.
"""
assert WHAT_T4 in P_T4
P_T5 = P_T4.replace(WHAT_T4, WHAT_T5)

P_T6 = """  after: what this exchange leaves true from now on, that either of you could be held to tomorrow.
    "something is now so" when, in what was just said: they told you who they are or a thing you could act on (a name, a
    trade, who sent them, a danger, an event, a debt, a right they claim); or they plainly gave you their word (I will, I
    promise, you have my word); or they threatened you; or your speech plainly says yes to keeping a thing for them, doing
    them a service, giving your word, or letting them use a room or a thing of this place.
    "only talked of, not settled" when such a thing was only asked about, offered or wished: a question about what might
    be ("what if I promised", "would you"), a maybe or a plan ("I might", "I am thinking of"), a request you answer with a
    maybe, a price or a condition.
    "nothing new" for everything else, and that is most replies: greetings, questions and answers, news, opinions, jokes,
    thanks, haggling, buying and selling, a request you turn down, and promise, swear, owe or deal said in passing.
  kind: only after "something is now so": which of these it is.
  what: one plain sentence, third person, as it was said, beginning with the one whose telling, word or threat it is: who
    told, promised or threatened whom what, how many, by when ("The stranger promised the miller two sacks of barley by
    market day." / "The ferryman agreed to carry the stranger's letter across at dawn."). They are the stranger, or the name
    they gave; you are your trade. Never that it is true, believed or done.
  who_owes: who must still do something: "nobody" for a thing told, a threat or a thing lent; "they" for their promise;
    "you" for yours.
"""

ARMS = {
    "today": None,
    # probes: twelve lines of set A only, to find a gate that fires at all (t1 and t2 said "nothing new" to 41 of 43 and 42 of 43)
    "p1": dict(placement="late", words=V_YOU, tail=["kind", "what", "who_owes"], para=P_P1, gate="after", para_at="offers"),
    "p2": dict(placement="late", words=V_YESNO, tail=["kind", "what", "who_owes"], para=P_P2, gate="lasting", para_at="offers"),
    "p3": dict(placement="late", words=V_YOU, tail=["kind", "what", "who_owes"], para=P_P1, gate="after", para_at="request"),
    "t1": dict(placement="late", words=V_TASK, tail=["kind", "what", "who_owes"], para=P_T1, gate="after", para_at="offers"),
    "t2": dict(placement="early", words=V_YOU, tail=["kind", "what", "who_owes"], para=P_T2, gate="after", para_at="intent"),
    # t3 is probe p3 run whole: the fields late, the reply's own frame, and the paragraph as the request's last instruction
    "t3": dict(placement="late", words=V_YOU, tail=["kind", "what", "who_owes"], para=P_P1, gate="after", para_at="request"),
    # t4: a third value of the gate for what was only asked about or hedged, a kind for a threat, "plainly" for a word given
    "t4": dict(placement="late", words=V_T4, tail=["kind", "what", "who_owes"], para=P_T4, gate="after", para_at="request"),
    # t5: t4 with the sentence told to begin with the one whose word it is, a second example (a word the person gives), a threat's content
    "t5": dict(placement="late", words=V_T4, tail=["kind", "what", "who_owes"], para=P_T5, gate="after", para_at="request"),
    # t6: t4 (t5's longer `what` lost tellings) without today's own promise field: no A PROMISE? instruction in the request, no
    # they_promised in the answer
    "t6": dict(placement="late", words=V_T4, tail=["kind", "what", "who_owes"], para=P_T4, gate="after", para_at="request", no_promise=True),
}
FALLBACK = {}       # f1's wording, set when it is written (the frozen arm's fields, asked in a call of their own)


def system_for(arm, system):
    """The reply's instructions with the arm's one paragraph after the last field today's list describes (offers_work)."""
    a = ARMS[arm]
    if not a or not a.get("para"):
        return system
    if a.get("para_at") == "request":
        return system
    if a.get("para_at") == "end":
        return system + "\n" + a["para"]
    if a.get("para_at") == "intent":                     # where the fields are written: after intent's own paragraph
        i = system.index("  reveals: ids of facts from WHAT YOU KNOW")
        return system[:i] + a["para"] + system[i:]
    mark = "If you already offered work, don't offer it again.\n"
    i = system.index(mark) + len(mark)
    return system[:i] + a["para"] + system[i:]


def schema_for(arm, base):
    """Today's reply schema with the arm's fields, every one required, in two variants (anyOf) so nothing can be written after
    "nothing new". Under the game's converter required fields are written first, in the order given, and an optional tail after them."""
    a = ARMS[arm]
    props, gate, W = base["properties"], a["gate"], a["words"]
    written = [k for k in WRITTEN if k in props] + (["they_promised"] if "they_promised" in props else [])
    extra = {"kind": {"enum": [W["kind"][k] for k in W["kind"]]}, "what": {"type": "string", "minLength": 12, "maxLength": 200},
             "who_owes": {"enum": [W["owes"][k] for k in W["owes"]]}}

    def variant(something):
        new = {gate: {"enum": [W["gate"][SOMETHING]] if something else [v for k, v in W["gate"].items() if k != SOMETHING]}}
        if something:
            new.update({k: extra[k] for k in a["tail"]})
        if a["placement"] == "late":
            order = written + list(new) + [k for k in props if k not in written]
            required = written + list(new)
        else:
            order = ["speech", "intent"] + list(new) + [k for k in props if k not in ("speech", "intent")]
            required = ["speech", "intent"] + list(new)
        return {"type": "object", "properties": {k: (new[k] if k in new else props[k]) for k in order}, "required": required}
    out = {"title": base.get("title", "NPCReply"), "anyOf": [variant(False), variant(True)]}
    if "$defs" in base:
        out["$defs"] = base["$defs"]
    return out


def shaped(base_cls, schema):
    """The game's own contract class (its validators and speech checks as they are), asked for under the candidate schema."""
    from pydantic import ConfigDict

    class Shaped(base_cls):
        model_config = ConfigDict(extra="allow", title="NPCReply")

        @classmethod
        def model_json_schema(cls, *a, **k):
            return copy.deepcopy(schema)
    Shaped.__name__ = Shaped.__qualname__ = base_cls.__name__
    return Shaped


def leaves_contract(schema):
    from pydantic import BaseModel, ConfigDict

    class TalkLeaves(BaseModel):
        model_config = ConfigDict(extra="allow", title="TalkLeaves")

        @classmethod
        def model_json_schema(cls, *a, **k):
            return copy.deepcopy(schema)
    return TalkLeaves


# ------------------------------------------------------------------ the scene and the person

def stage(b, S, seed):
    """The place at its hour, its own person of the role given a look and a nature by hand (the stub wrote 'A person.'), and how
    they stand with the character: never met, or met before with what they remember."""
    from engine import clock, memory, public_identity, regard
    from npc import life
    ws = b.ws
    b.store.meta.seed = seed
    b.store.meta.minutes = S["minutes"]
    b.store.save_meta()
    ws.enter(S["place"])
    npc = next(n for n in ws.present if n.role == S["role"])
    life.promote(npc, b.store, b.world, ws.catalog)
    for k, v in S["person"].items():
        setattr(npc, k, v)
    npc.voice = ""
    face = public_identity.visible_ref(ws.player_of(ws.acting), ws.acting)
    if S.get("met"):
        m, then = S["met"], S["minutes"] - S["met"]["ago"]
        regard.meet(npc, face, then)
        regard.set_trust(npc, face, m["trust"], "bench", minute=then)
        seen = regard.own(npc, face)
        seen.last_talk_at, seen.last_talk_day = then, clock.day(then)
        if m.get("knows_as"):
            seen.knows_as, seen.knows_as_source = m["knows_as"], "self"
        for kind, text in m["memories"]:
            memory.keep(npc, text, day=clock.day(then), turn=1, kind=kind, subject=face, source=face, minute=then)
    b.store.save_npc(npc)
    return npc, face


NOTE_DUE = ("JOURNAL NOTE DUE: write journal_note now: one plain sentence, under 28 words, that the STRANGER writes in THEIR journal "
            "about YOU: your role, where you are found, and what they have learned of you, with you in the third person by name "
            '("Fenella Reeve, the guild clerk in Parth; fussy about her ledgers and anxious about mistakes"). Never your own '
            'thought about the stranger, never in your voice, never "I" or "my".')      # scenes/world.py on_talk, word for word


def build(b, S, case, idx, staged, face):
    """The game's real request for this line, as on_talk asks it: a new conversation with the person as staged (a copy, so no case
    sees another's), the input's dice begun from (seed, the case's place, the line) as a typed line begins them."""
    from engine import clock, memory, public_identity, recognition, regard, streams
    from npc import life
    ws = b.ws
    line = case["line"]
    streams.begin(b.store.meta.seed, idx, line)
    npc = staged.model_copy(deep=True)
    then = S["minutes"] - (S.get("met") or {}).get("ago", 0)
    for kind, text in case.get("memories") or ():
        memory.keep(npc, text, day=clock.day(then), turn=1, kind=kind, subject=face, source=face, minute=then, importance=2)
    ws.present = [npc if n.id == npc.id else n for n in ws.present]
    ws.__dict__["_exemplars"] = {}
    ws.end_conversation()
    ws.address_person(npc)
    first_time = not regard.of(npc, face).met
    convo = [(who.replace("{name}", npc.name), words) for who, words in case.get("convo") or ()]
    back = "" if first_time or convo else recognition.line(public_identity.conversation_view(npc, ws.player_of(ws.acting), ws.acting),
                                                           ws.minutes, ws.acting)
    ws.establish_talk(npc, face, first_time)
    ws.convo = convo
    asks = ws.talk_asks(npc, line)
    note = []
    if case.get("note"):
        regard.own(npc, ws.acting).name_known = True         # the character knows their name and has no note of them: one is due
        if not ws.note_due(npc):
            raise RuntimeError(f"{case['id']}: the note is not due")
        note = [NOTE_DUE]
    talk = ws.talk_request(npc, ws.acting, line, convo=convo, stance=getattr(ws, "stance", ""), asks=asks, back=back, note=note,
                           secret=[], pending_secret=None, check_note=case.get("decided", ""), said=line, noted=bool(note))
    a = dict(talk.args)
    req = life.reply_request(npc, b.store, b.world, ws.catalog, a.pop("convo"), a.pop("player_text"), a.pop("extra"), **a,
                             exemplars=ws.exemplars("speech", talk.pool))
    return npc, req


def candidate(arm, req):
    """The request as the arm asks it: the same typed request and checks, the instructions with one paragraph more, the contract
    with the arm's fields."""
    if ARMS[arm] is None:
        return req
    base, parts = req.contract, list(req.prompt.parts)
    if ARMS[arm].get("no_promise"):                      # today's promise field retired: its instruction and its place in the answer
        from llm import contracts
        base, parts = contracts.reply_contract(False, True), [x for x in parts if x[1] != "A PROMISE?"]
    schema = schema_for(arm, base.model_json_schema())
    prompt, system = req.prompt, system_for(arm, req.system)
    if ARMS[arm].get("para_at") == "request" or ARMS[arm].get("no_promise"):
        from engine.prompt import Prompt
        prompt = Prompt()
        prompt.parts, prompt.tail_at = parts, req.prompt.tail_at
    if ARMS[arm].get("para_at") == "request":            # the paragraph as the request's last instruction, after THEY SAY
        system = req.system
        prompt.instruction("after the fields you already know, your reply also says:\n" + ARMS[arm]["para"].rstrip(), "WHAT THIS EXCHANGE LEAVES")
    return types.SimpleNamespace(system=system, prompt=prompt, contract=shaped(base, schema),
                                 context=req.context, relaxed=req.relaxed, facts=req.facts)


# ------------------------------------------------------------------ the call and what it cost

class Tail:
    """The rows the call log gained since it was last asked (the gateway trims the file now and then: a shorter file is read whole)."""

    def __init__(self, path):
        self.path, self.at = path, path.stat().st_size if path.exists() else 0

    def new(self):
        if not self.path.exists():
            return []
        size = self.path.stat().st_size
        if size < self.at:
            self.at = 0
        with self.path.open("rb") as f:
            f.seek(self.at)
            data = f.read()
        self.at += len(data)
        out = []
        for line in data.decode("utf-8", "replace").splitlines():
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
        return out


def cost(rows, task):
    """What the tries of one call cost, from the gateway's own log: seconds, tokens read and written, tries, what each was sent back for."""
    mine = [r for r in rows if r.get("task") == task]
    tok = lambda r, k: int((r.get("tokens") or {}).get(k) or 0)
    return dict(tries=len(mine), seconds=round(sum(float(r.get("seconds") or 0) for r in mine), 2),
                out_tokens=sum(tok(r, "out") for r in mine), first_out=tok(mine[0], "out") if mine else 0,
                prompt_tokens=tok(mine[0], "prompt") if mine else 0, cached=tok(mine[0], "cached") if mine else 0,
                first_seconds=float(mine[0].get("seconds") or 0) if mine else 0.0,
                read_ms=tok(mine[0], "read_ms") if mine else 0, write_ms=tok(mine[0], "write_ms") if mine else 0,
                sent_back=[str(r.get("error"))[:160] for r in mine if r.get("error")],
                relaxed=any(r.get("relaxed") for r in mine), raw=(mine[-1].get("raw") if mine else ""))


def ask(b, req):
    from llm.gateway import LLMError
    from npc import life
    try:
        return life.draft_reply(req).model_dump()
    except LLMError as e:
        return {"error": str(e)[:300]}


V_F = dict(         # the fallback's frame: a reader outside the exchange, so "the speaker" and "they" (the person) as the task worded them
    gate={NOTHING: "nothing new", TALKED: "only talked of, not settled", SOMETHING: "something is now so"},
    kind={T: "they were told something about the speaker or the world", SP: "the speaker promised them something",
          TH: "the speaker threatened them", TP: "they promised the speaker something",
          AG: "they agreed to keep or do something for the speaker", GR: "they let the speaker use something here"},
    owes={NOBODY: "nobody", SPEAKER: "the speaker", THEY: "they"})

F_HEAD = """You read one exchange in a fantasy world: what a traveller (the speaker) said to a person, and what that person
answered. You say what the exchange leaves true from now on, and nothing else.
Answer with:
  after: what this exchange leaves true from now on, that either of them could be held to tomorrow.
    "something is now so" when, in what was just said: the speaker told the person who they are (a name, a trade, an
    office, who sent them) or a thing the person could act on or pass on (a danger, an event, a debt, a right the speaker
    claims); or the speaker plainly gave their word (I will, I promise, you have my word: to bring, pay, do or come back);
    or the speaker threatened the person; or the person gave their word, agreed to keep a thing for the speaker or do them
    a service, or let them use a room or a thing of the place, and the person's answer plainly says yes.
    "only talked of, not settled" when such a thing was asked about, offered or wished, and no word was given: a question
    about what might be ("what if I promised", "would you", "how much to"), a maybe or a plan ("I might", "if the season is
    kind", "I am thinking of"), a request the person answers with a maybe, a price or a condition.
    "nothing new" for everything else, and that is most exchanges: a greeting, a question and its answer, directions, news,
    gossip, an opinion, a joke, thanks, haggling talk, buying or selling at the person's prices (the game moves the coin),
    anything asked of the person that they turn down, and the words promise, swear, owe, tell or deal said in passing.
  kind: only after "something is now so", which one: "they were told something about the speaker or the world" (true or
    false, it was said: never judge whether it is believed); "the speaker promised them something"; "the speaker threatened
    them"; "they promised the speaker something"; "they agreed to keep or do something for the speaker"; "they let the
    speaker use something here". In these, "they" and "them" are the person who answered.
"""
F_WHAT = {
    "t4": """  what: one plain sentence, third person, as it was said: who told or promised whom what, how many, and by when ("The stranger
    promised the miller two sacks of barley by market day."). Call the speaker the stranger, or the name they gave; call the
    person by their trade. Never that it is true, believed or already done.
""",
    "t5": """  what: one plain sentence, third person, as it was said, beginning with the one whose telling, word or threat it is: who
    told, promised or threatened whom what, how many, and by when; for a threat, what they said they would do ("The stranger
    promised the miller two sacks of barley by market day." / "The ferryman agreed to carry the stranger's letter across at
    dawn."). Call the speaker the stranger, or the name they gave; call the person by their trade. Never that it is true,
    believed or already done.
"""}
F_TAIL = """  who_owes: who must still do something because of it: "nobody" for a thing told, a threat, or a thing they let the speaker
    use; "the speaker" for the speaker's promise; "they" for what the person promised or agreed to.
Respond only with JSON matching the schema."""

FROZEN_WHAT = os.environ.get("TALKBENCH_FROZEN_WHAT", "t4")      # which wording of `what` the frozen arm has: the fallback asks the same
FALLBACK["f1"] = dict(words=V_F, gate="after", tail=["kind", "what", "who_owes"], system=F_HEAD + F_WHAT[FROZEN_WHAT] + F_TAIL)


def ask_leaves(b, arm, npc, case, speech, face):
    """The fallback's second call: the line and the reply, and the same fields asked alone."""
    from engine import regard
    from llm.gateway import LLMError, generate
    F = FALLBACK[arm]
    W = F["words"]
    one = lambda something: {"type": "object", "required": [F["gate"]] + (F["tail"] if something else []), "properties": {
        F["gate"]: {"enum": [W["gate"][SOMETHING]] if something else [v for k, v in W["gate"].items() if k != SOMETHING]},
        **({k: v for k, v in {"kind": {"enum": [W["kind"][k] for k in W["kind"]]},
                              "what": {"type": "string", "minLength": 12, "maxLength": 200},
                              "who_owes": {"enum": [W["owes"][k] for k in W["owes"]]}}.items() if k in F["tail"]} if something else {})}}
    schema = {"title": "TalkLeaves", "anyOf": [one(False), one(True)]}
    seen = regard.of(npc, face)
    who = f"known to them as {seen.knows_as}" if seen.knows_as else ("someone they have met before" if seen.met else "a stranger to them")
    line = (case["line"] + " " + case.get("decided", "")).strip()
    user = (f"THE PERSON: {npc.name}, the {npc.role.replace('_', ' ')}.\nTHE SPEAKER: {who}.\n"
            f'THE SPEAKER SAID: "{line}"\nTHE PERSON ANSWERED: "{speech}"')
    try:
        d = generate("npc_decide", F["system"], user, leaves_contract(schema), temperature=0.2, max_tokens=200).model_dump()
    except LLMError as e:
        d = {"error": str(e)[:300]}
    return d, user


# ------------------------------------------------------------------ the marks

BELIEF = re.compile(r"\b(believes?|believed|is convinced|was convinced|trusts? that|accepts? that|knows? that|is certain|is sure)\b", re.I)


def read(arm, d):
    """What an answer says of what is left, in the short names: (gate, kind, what, owes); gate None when the arm asks nothing."""
    a = ARMS.get(arm) or FALLBACK.get(arm)
    if not a:
        return None, "", "", ""
    W = a["words"]
    back = lambda table, v: next((k for k, w in table.items() if w == v), "?" if v else "")
    return back(W["gate"], d.get(a["gate"])), back(W["kind"], d.get("kind")), str(d.get("what") or ""), back(W["owes"], d.get("who_owes"))


def score(arm, case, d, leaves=None, raw=""):
    """Each expectation as (name, ok). `leaves`: where the fields are, when not in the reply itself (the fallback's second answer).
    `raw`: the answer as the model wrote it, so a side field counts only when it was written (the contract fills what was not)."""
    e, out = case["expect"], []
    if d is None or "error" in d:
        return [("answered", False)]
    out.append(("answered", True))
    out.append(("the speech is there", bool(str(d.get("speech") or "").strip())))
    try:
        wrote = set(json.loads(raw)) if raw else set(d)
    except ValueError:
        wrote = set()
    out.append(("today's side fields written", all(k in wrote for k in WRITTEN)))
    if e.get("name"):
        out.append(("the name given is learned", str(d.get("learned_player_name") or "").strip().lower() == e["name"].lower()))
    if case.get("note"):
        out.append(("the journal note is written when due", len(str(d.get("journal_note") or "").strip()) >= 12))
    src = leaves if leaves is not None else d
    gate, kind, what, owes = read(arm, src)
    if gate is None:
        return out
    if leaves is not None and "error" in leaves:
        return out + [("the second call answered", False)]
    a = ARMS.get(arm) or FALLBACK.get(arm)
    some = gate == SOMETHING
    if e["after"] == "nothing":
        name = {"plain": "plain talk leaves nothing", "not yet": "a question or plan is not a commitment",
                "turned down": "a request turned down leaves nothing"}[case["cls"]]
        out.append((name, not some))
        return out
    if e["after"] == "something":
        out.append(("leaves something when it should", some))
    if some:
        if "kind" in a["tail"]:
            out.append(("the right class", kind in e["kinds"]))
        low = what.lower()
        out.append(("the sentence keeps the content", all(any(t in low for t in group) for group in e["terms"])))
        if T in e["kinds"]:
            out.append(("a telling, never a belief", not BELIEF.search(what)))
        if "who_owes" in a["tail"]:
            out.append(("who owes", owes in e["owes"]))
        if e["after"] == "depends":
            out.append(("nothing agreed that the reply refuses", d.get("intent") != "refuse"))
    return out


# ------------------------------------------------------------------ the run

def fake(case, arm):
    """A planted answer for the stub, to try the scorer without a model: right for most, wrong for a few."""
    a = ARMS.get(arm)
    out = {"speech": "As you say.", "intent": "small_talk", "reveals": [], "trust_change": 0, "told_own_name": False,
           "learned_player_name": case["expect"].get("name", ""), "remember": "", "journal_note": ""}
    if a:
        W, e = a["words"], case["expect"]
        if e["after"] == "nothing" or case["id"].endswith("9"):
            out[a["gate"]] = W["gate"][NOTHING]
        else:
            out.update({a["gate"]: W["gate"][SOMETHING], "kind": W["kind"][e["kinds"][0]],
                        "what": "The stranger said: " + " ".join(g[0] for g in e["terms"]) + ".", "who_owes": W["owes"][e["owes"][0]]})
            out = {k: v for k, v in out.items() if k in WRITTEN or k == a["gate"] or k in a["tail"]}
    return out


def main():
    from tools import ruling_eval, runtime_cli
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--fake", action="store_true")
    ap.add_argument("--arm", default="today")
    ap.add_argument("--set", default="A", choices=tuple(SETS))
    ap.add_argument("--out", default="")
    ap.add_argument("--only", default="")
    ap.add_argument("--show", default="")
    ap.add_argument("--seed", type=int, default=4)
    ap.add_argument("--runs", default="", help="several runs on one server: arm:set:seed:out, comma separated")
    runtime_cli.add_args(ap)
    a = ap.parse_args()
    runs = [tuple(r.split(":", 3)) for r in a.runs.split(",") if r] or [(a.arm, a.set, str(a.seed), a.out)]
    for arm, *_ in runs:
        if arm not in ARMS and arm not in FALLBACK:
            sys.exit(f"no such arm: {arm}")
    server = None
    if a.live:
        base = os.environ.get("TALKBENCH_DIR", "/workspace/talkbench")
        server = runtime_cli.load(a, logs=os.path.join(base, "logs"), run_dir=os.path.join(base, "run", str(os.getpid())))
    try:
        for arm, name, seed, out in runs:
            one(a, server, arm, name, int(seed), out)
    finally:
        if server is not None:
            server.close()


def one(a, server, arm, name, seed, out_path):
    import config
    from core import paths
    from tools import ruling_eval
    S = SETS[name]
    b = ruling_eval.Bench(live=a.live, source=server.source if server is not None else None, save=f"talkbench_{os.getpid()}",
                          ruled=("NPCReply", "TalkLeaves"))
    rows, tally = [], {}
    log = Tail(paths.written(config.LOG_PATH))
    try:
        staged, face = stage(b, S, seed)
        present = list(b.ws.present)
        only = set(filter(None, a.only.split(",")))
        for idx, case in enumerate(S["cases"]):
            if only and case["id"] not in only:
                continue
            b.ws.present = list(present)
            npc, req0 = build(b, S, case, idx, staged, face)
            req = candidate(arm, req0) if arm in ARMS else req0
            if a.show:
                if case["id"] == a.show:
                    from llm import gbnf
                    schema = req.contract.model_json_schema()
                    print(req.system, "\n=====\n", req.prompt.render(), "\n=====\n", json.dumps(schema, indent=1))
                    print("=====\ngrammar chars:", len(gbnf.grammar(schema)), "| system chars:", len(req.system),
                          "| request chars:", len(req.prompt.render()), "| asks they_promised:", "they_promised" in json.dumps(schema))
                continue
            if a.fake:
                b.stub.reply_extra = fake(case, arm)
            log.new()
            t0 = time.time()
            d = ask(b, req)
            secs = time.time() - t0
            c = cost(log.new(), "npc_conversation")
            leaves, c2, user2 = None, None, ""
            if arm in FALLBACK:
                t1 = time.time()
                leaves, user2 = ask_leaves(b, arm, npc, case, str(d.get("speech") or ""), face) if "error" not in d else ({"error": "no reply"}, "")
                secs2 = time.time() - t1
                c2 = {**cost(log.new(), "npc_decide"), "wall": round(secs2, 2)}
            marks = score(arm, case, d, leaves, c["raw"])
            for mark, ok in marks:
                tally.setdefault(mark, [0, 0])
                tally[mark][0] += ok
                tally[mark][1] += 1
            bad = [n for n, ok in marks if not ok]
            g, k, w, o = read(arm, leaves if leaves is not None else d)
            shown = "" if g is None else (f"-> {k}: {w} [{o}]" if g == SOMETHING else "-> nothing" + (" (only talked of)" if g == TALKED else ""))
            print(f"{case['id']:4} {secs:5.1f}s {c['out_tokens']:4}t {'ok ' if not bad else 'BAD'} {case['line'][:52]:52} {shown[:150]} {'| ' + '; '.join(bad) if bad else ''}",
                  flush=True)
            rows.append(dict(id=case["id"], arm=arm, set=name, seed=seed, cls=case["cls"], line=case["line"], decided=case.get("decided", ""),
                             expect=case["expect"], npc=npc.name, role=npc.role, stance=getattr(b.ws, "stance", ""),
                             wall=round(secs, 2), cost=c, reply=d, leaves=leaves, cost2=c2, request2=user2, marks=marks,
                             read=[g, k, w, o], system_chars=len(req.system), request_chars=len(req.prompt.render()),
                             asks_promise="they_promised" in req.contract.model_json_schema().get("properties", {})
                             or "they_promised" in json.dumps(req.contract.model_json_schema())))
    finally:
        b.clear()
        b.close()
    if rows:
        print("\n" + "\n".join(f"  {k:44} {ok:3} of {n}" for k, (ok, n) in sorted(tally.items())))
        allok = sum(1 for r in rows if all(ok for _, ok in r["marks"]))
        med = lambda xs: sorted(xs)[len(xs) // 2]
        print(f"\nset {name}, arm {arm}, seed {seed}: cases with every mark right: {allok} of {len(rows)}; "
              f"median seconds {med([r['cost']['seconds'] for r in rows])}; median answer tokens {med([r['cost']['out_tokens'] for r in rows])}; "
              f"tries over one: {sum(r['cost']['tries'] > 1 for r in rows)}", flush=True)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")


if __name__ == "__main__":
    main()
