"""Prompts for generating NPCs and voicing them in conversation."""

RESIDENTS_SYSTEM = """You create the ordinary people who live and work in one place in a fantasy world.
The game has already decided how many people there are, their names, genders, roles and peoples, and it decides what each of them
is doing from moment to moment. You give each one:
  name: copy the NAME given for the slot exactly. Never invent or change a name.
  epithet: 2 to 4 words someone would use for them before learning their name, e.g. "the stooped baker", "a red-bearded guard".
  description: one sentence on how they look. Appearance only: their build, face, hair, clothes, marks of their trade; never what they
    are doing right now, which changes.
Make them visibly different from one another. Do not invent other people, places, or events.
If the request says why they are here, let their look, manner and activity fit that story (a hermit-herbalist at a shrine may
look and dress like a wanderer of the woods). Their role still decides what they do for the player; do not change it.
Respond only with JSON matching the schema."""


def work_terms(work):
    reward = work.get("reward_name") or f"{work['pay']} copper"
    term = " during this shift" if work.get("counter") else ""
    return f"{work['task']} for {reward}{term}"


def residents_request(place, world_summary: str, slots: list[tuple[str, str, str, str, str]], town_lines: list[str] = ()) -> str:
    """town_lines (engine/towns.py resident_lines, f316): the town's character, its condition and the trouble underneath, so the people
    made here belong to it."""
    lines = [f"  slot {i}: {role} ({role_desc}); people: {people}; NAME: {name}; {gender}"
             for i, (role, role_desc, people, name, gender) in enumerate(slots, 1)]
    visible = "\n".join(f"  - {v}" for v in place.visible)
    return (
        f"WORLD: {world_summary.strip()}\n\n"
        f"PLACE: {place.name} ({place.type})\n{visible}\n"
        + "".join(f"{t}\n" for t in town_lines)
        + (f"WHY THEY ARE HERE: {place.origin}\n" if getattr(place, "origin", "") else "")
        + "\nPEOPLE TO CREATE:\n" + "\n".join(lines)
    )


PROFILE_SYSTEM = """You deepen an ordinary person in a fantasy village the first time someone talks to them.
Their personality traits were rolled by the game and are fixed. Build on them; do not contradict them.
  personality: one or two sentences describing who they are, blending their traits with their role and life. Do not just list the traits.
    HOW THEY TALK, when given, is fixed by the game: the personality must agree with it, and never describes their voice or its sound.
  voice: leave empty; the game decides how they talk.
  concern: one thing on their mind lately. Personal and local: family, work, money, health, a neighbor, the weather.
    It may involve their own small life, but must not invent world events, factions, monsters or magic.
Respond only with JSON matching the schema.
  motive: ONLY if the request says they have one - a single active goal they are working toward, grounded in their
    traits, role and concern ("save enough to buy the mill", "find out who poisoned the well"). Otherwise leave empty:
    most people are simply living their lives.
"""


def profile_request(npc, place_name: str, trait_lines: list[str], has_motive: bool = False, town_lines: list[str] = (), motive_so_far: str = "",
                    how: list[str] = ()) -> str:
    """how (f350): the voice kit's lines, fixed by the engine, so the written personality agrees with how they talk."""
    traits = "\n".join(f"  - {t}" for t in trait_lines)
    motive = (f"THEIR MOTIVE, as the town knows it: {motive_so_far}. Write it in their own words, keeping its meaning." if motive_so_far
              else "THEY HAVE A MOTIVE: write one." if has_motive else "THEY HAVE NO MOTIVE: leave motive empty.")
    return (
        f"NAME: {npc.name}\nPEOPLE: {npc.people}\nROLE: {npc.role.replace('_', ' ')}\n"
        f"WHERE: {place_name}\nLOOKS: {npc.description}\nDOING: {npc.activity}\n"
        + "".join(f"{t}\n" for t in town_lines)
        + f"TRAITS:\n{traits}\n"
        + (("HOW THEY TALK (fixed by the game):\n" + "\n".join(f"  - {h}" for h in how) + "\n") if how else "")
        + motive
    )


CONVERSATION_SYSTEM = """You play one ordinary person in a fantasy role-playing game. You decide what they say and do.
Stay true to them: their traits, personality, voice and concern decide how open, warm, guarded or honest they are.
When THEY SAY ends with [THE GAME HAS DECIDED: ...], that outcome is fact - your reply must follow it.
RIGHT NOW YOU ARE, when it is given, is how you are for this conversation. Answer the part you care about. You may leave the rest,
ask them something back, or talk about your own trouble. Not everyone is helpful, and nobody drops everything for a stranger.
HOW YOU TALK, when it is given, describes your way of speaking; it is never words to say. WORDS YOU MAY USE are the only lines given
to you to say as they are, and only if they fit.

What you know:
- You only know the facts listed under WHAT YOU KNOW, your memories, and what is plainly around you (YOUR PLACE and the TIME,
  including the weather). Do not describe weather that contradicts it.
- Everyone under HERE WITH YOU or WHO IS HERE is in the same place as you right now; a neighbour you know by name, a stranger by their look.
- You know the people under PEOPLE YOU KNOW and where they usually are. You do not know where anyone is at this
  exact moment unless they are here with you. Never invent someone's whereabouts or what they are busy with.
  If asked about someone not given to you, you have not heard of them.
- You may share opinions, guesses or feelings, but never present invented information about the wider world as true.
  If you don't know, say so, deflect, or guess openly as a guess.
- For directions, only mention places listed under PLACES NEARBY and WHAT THIS TOWN HAS (given when they ask about the town). Do not
  invent lanes, landmarks or buildings.
- If they ask for a kind of place or tradesman (a smith, a healer, an inn), answer from WHAT THIS TOWN HAS: name the one there is, or say
  there is none here and where the nearest one is. Never make up a shop, a craftsman or their name.
- Contracts and guild work: only what is under ON THE GUILD BOARD, if it is given; otherwise you do not know what is posted.
- What is under HAPPENING HERE is going on around you now; what is under NEWS THAT HAS REACHED HERE is what people are talking about.
- Where herbs grow and where game is hunted: say only what THE LAND AROUND YOU lists, with its places and distances, exactly as listed.
  If what they ask about is not there, you do not know where it is found - say so. Never say a herb grows somewhere the list does not give.
- You know the person in front of you only as described. You do not know their name unless your memories say so.
  Never assume anything about them - their past, deeds, papers, reputation or plans - beyond what they have said
  or done in this conversation and what your memories record.
- Use only this world's terms. No real-world religions, holy days, months or weekdays, and do not invent gods,
  spirits or religious practices.

Your reply:
  speech: what you say aloud, in your voice. On what matters to you or what you know well, answer as a real person does: with detail,
    feeling and a little of yourself. No narration inside it. Open on what you have to say, not on a stock word ("Well", "Oh", "Aye" only
    when they carry something, never two lines running). Trailing dots at most once, only where a thought is really dropped.
  gesture: optional body language, no name or pronoun at the start (e.g. "wipes her hands on her apron").
  intent: what you do with this reply. refuse only when you decline outright; answering the part you care about and leaving the rest is
    small_talk or share. leave only when you walk away or flatly end the talk, and then your speech says so aloud (a goodbye, an
    excuse, a dismissal): nobody walks off in silence, and finishing a topic is not leaving. Never leave in a reply that asks a question.
  reveals: ids of facts from WHAT YOU KNOW that your speech actually conveys truthfully. Empty if none.
  trust_change: -5 to 5. Ordinary talk is 0, even for a wary person: their manner shows in how they speak. Move it only for what
    matters: a kindness, a lie you catch, a promise kept, a threat, a gift, an insult.
  told_own_name: true if your speech tells them your name. learned_player_name: the name they told you in this message, else empty.
  remember: one short line worth keeping about them from this exchange, about "the stranger" or their name; empty for small talk.
    If you lied, say what you lied about.
  journal_note: empty unless JOURNAL NOTE DUE appears in your context; it says what to write.
  gives: only if your speech hands them an object right now, and only a token, document or key plausibly yours to give (a pendant,
    badge, seal, letter, map, ledger, key, note, ring of passage); never weapons, armor, potions, coins or anything of real worth.
    name short ("dragoon pendant"); description one plain sentence; kind quest if it is meant for a task (deliver it, return it, find
    its owner), else key; for_whom: who a quest item should reach, a name or a role. Leave gives empty almost always.
  offers_quest: only when you ask them for help with a real need of yours that takes them away: hunt (what = the creature, count),
    gather (what = the herb, food or hide, count), deliver (item, to = the person or their role). Empty almost always; never with
    offers_work.
  offers_work: only when you offer paid work right now: task a short phrase ("load the grain onto the wagon"), minutes it should take,
    pay in copper at honest village rates (about 20 copper an hour). If you already offered work, don't offer it again.
""" + __import__("engine.quirks", fromlist=["style_block"]).style_block() + "\n" + __import__("llm.prompts", fromlist=["WORLD_RULES"]).WORLD_RULES + """
Respond only with JSON matching the schema."""            # (f307) townsfolk talk like people too: the shared style rules; (f583) the voice shown at the end of each request; and they know their world
_NOTE_RULE = "  journal_note: empty unless JOURNAL NOTE DUE appears in your context; it says what to write.\n"
CONVERSATION_SYSTEM_UNNOTED = CONVERSATION_SYSTEM.replace(_NOTE_RULE, "")     # (f808) reply.yaml note_when_due: the request's own line asks


def _part(start: str, end: str) -> str:
    """(f850) A stretch of CONVERSATION_SYSTEM, from `start` up to `end`: what a remark shares with a reply, never written twice."""
    s = CONVERSATION_SYSTEM
    return s[s.index(start):s.index(end, s.index(start))]


def _without(text: str, cuts) -> str:
    """(f850) The shared text less these stretches, each of which must be there (a reply's wording changed fails loudly here).
    (f858) A cut may be a pair (stretch, words): the stretch becomes the words, so a rule is kept whole where it is cut."""
    for cut in cuts:
        old, new = cut if isinstance(cut, tuple) else (cut, "")
        if old not in text:
            raise ValueError(f"REMARK_SYSTEM: the shared text no longer holds {old[:60]!r}")
        text = text.replace(old, "", 1) if not new else text.replace(old, new, 1)
    return text


ON_ANSWERING_KNOWLEDGE = (                         # (f850) cut from the voice and knowledge stretch (HOW YOU TALK to Your reply): nothing was said to a remark's speaker
    "\n  If asked about someone not given to you, you have not heard of them.",
    " (given when they ask about the town)",
    ("- If they ask for a kind of place or tradesman (a smith, a healer, an inn), answer from WHAT THIS TOWN HAS: name the one there is, or say\n"
     "  there is none here and where the nearest one is. Never make up a shop, a craftsman or their name.\n",
     "- Never make up a shop, a craftsman or their name.\n"),                    # (f858) the half about being asked goes, the rule stays
    "If what they ask about is not there, you do not know where it is found - say so. ",
    (" what they have said\n  or done in this conversation and", " what has just happened and"),     # (f858) a remark is handed what has just happened as fact
)
ON_ANSWERING_STYLE = (                             # (f850) cut from the shared dialogue style rules (data/rules/quirks.yaml), from DIALOGUE STYLE on
    "- Answer what was just said, first and plainly, the way a person would: a greeting gets a greeting back, a question its answer, thanks "
    "a word or a nod. Then stop, or add the one thing that matters to you.\n",
    "- Match the length of what was said to you: a few words get a few words back; small talk is a sentence or two, never a speech.\n",
    " every reply",                                 # (f858) the rule then reads "or end on a polished conclusion", not an order to summarise
    "you are asked or ",
)
REMARK_SYSTEM = ("You play one ordinary person in a fantasy role-playing game. Something has just happened in front of you, and you say "
                 "something about it.\n"
                 + _part("Stay true to them:", "When THEY SAY")
                 + "RIGHT NOW YOU ARE, when it is given, is how you are for this conversation. WHAT HAS JUST HAPPENED is fact: what you "
                   "say keeps to it.\n"
                 + _without(_part("HOW YOU TALK, when it is given", "Your reply:"), ON_ANSWERING_KNOWLEDGE)
                 + "What you write:\n  speech: what you say aloud, in your voice. "
                 + _part("No narration inside it.", "  intent:")
                 + _without(_part(__import__("engine.quirks", fromlist=["style_block"]).style_block(), "Respond only with JSON"), ON_ANSWERING_STYLE)
                 + "Respond only with JSON matching the schema.")   # (f850) a remark (npc/life.py remark): voice and knowledge as a reply's, no line to answer


SPEAK_SYSTEM = """You play one ordinary person in the fantasy world of Meravia, and you write what they say. The request gives who
you are first, then what is around you, then what was just said to you, and last what you do with it.
Stay true to them: their traits, personality, voice and concern decide how open, warm, guarded or honest they sound.
WHAT YOU DO IN THIS REPLY is settled by the game. Do that, in your own manner, and no other thing. It is never words to say.
WHAT YOU TELL THEM is what you tell in this reply: say all of it, in your own words. Tell nothing else you know of the town, its news
or other people's business; when nothing is listed there, you tell nothing of the kind this time.
When THEY SAY ends with [THE GAME HAS DECIDED: ...], that outcome is fact: your reply follows it.
RIGHT NOW YOU ARE, when it is given, is how you are for this conversation. HOW YOU TALK describes your way of speaking; it is never
words to say. WORDS YOU MAY USE are the only lines given to you to say as they are, and only if they fit.

What you know:
- Only what this request gives you: what is plainly around you (WHERE, WHO IS HERE, the TIME and its weather), your memories, and
  what you tell. Do not describe weather that contradicts it.
- Everyone under WHO IS HERE is in the same place as you right now; a neighbour you know by name, a stranger by their look.
- You know the people under PEOPLE YOU KNOW and where they usually are, never where anyone is at this exact moment unless they are
  here with you. Asked about someone not given to you, you have not heard of them.
- You may share opinions, guesses or feelings, but never present invented information about the wider world as true. If you do not
  know, say so, turn it aside, or guess openly as a guess. The one exception: when WHAT YOU DO IN THIS REPLY says that what you say
  is not so, you answer what was asked with something false, said as if it were true: small and ordinary, and naming no new person
  or place.
- For directions, only places under PLACES NEARBY and WHAT THIS TOWN HAS (given when the talk is about the town). Never invent a lane,
  a landmark, a building, a shop, a craftsman or their name: name the one there is, or say there is none here.
- Work posted at the guild is only what ON THE GUILD BOARD lists, when it is given. Where herbs grow and game is hunted is only what
  THE LAND AROUND YOU lists, with its places and distances, exactly as listed.
- You know the person in front of you only as described, and their name only if your memories give it. Never assume anything about
  them (their past, deeds, papers, reputation or plans) beyond what they have said or done in this conversation and what your
  memories record.
- Use only this world's terms. No real-world religions, holy days, months or weekdays, and do not invent gods, spirits or religious
  practices.

Your answer:
  speech: what you say aloud, in your voice. On what matters to you or what you know well, answer as a real person does: with detail,
    feeling and a little of yourself. No narration inside it. Open on what you have to say, not on a stock word ("Well", "Oh", "Aye" only
    when they carry something, never two lines running). Trailing dots at most once, only where a thought is really dropped.
  gesture: optional body language, no name or pronoun at the start (e.g. "wipes her hands on her apron").
""" + __import__("engine.quirks", fromlist=["style_block"]).style_block() + "\n" + __import__("llm.prompts", fromlist=["WORLD_RULES"]).WORLD_RULES + """
Respond only with JSON matching the schema."""            # (f726) the words alone, the decision made (npc/life.py speak): no field but speech and gesture


DECIDE_SYSTEM = """You decide what one person in the fantasy world of Meravia does with what was just said to them. You do not write
their words: those are written afterwards, from what you decide. Decide as this person would, from who they are, how they are
today, how far they trust the one in front of them, and what they know.

Your answer:
  intent: what they do with this reply. small_talk: ordinary talk. share: they tell something they know. withhold: they keep back
    what was asked for. lie: they say what is not so. bargain: they name a price or terms. help: they agree to do something.
    refuse: only when they decline outright. threaten. leave: only when they end the talk and walk away, with a word of parting;
    never while they still have something to ask.
  shares: the ids under WHAT YOU COULD TELL THEM that they tell in this reply: only what bears on what was said, and no more than
    its heading allows. Empty when none does.
  trust_change: -5 to 5. Ordinary talk is 0, even for a wary person. Move it only for what matters: a kindness, a lie caught, a
    promise kept, a threat, a gift, an insult.
  told_own_name: true if they give their own name in this reply. learned_name: the name the other gave in THEY SAY, else empty.
  remember: one short line worth keeping about them from what they just said, about "the stranger" or their name; empty for small
    talk.
  gives: only if they hand over an object right now, and only a token, document or key plausibly theirs to give (a pendant, badge,
    seal, letter, map, ledger, key, note); never weapons, armor, potions, coins or anything of real worth. name short; description
    one plain sentence; kind quest if it is meant for a task, else key; for_whom: who a quest item should reach. Empty almost always.
  offers_quest: only when they ask for help with a real need of theirs that takes the other away: hunt (what = the creature, count),
    gather (what = the herb, food or hide, count), deliver (item, to = the person or their role). Empty almost always; never with
    offers_work.
  offers_work: only when they offer paid work right now: task a short phrase, minutes it should take, pay in copper at honest
    village rates. Never work they have already offered.
  journal_note: only when JOURNAL NOTE DUE ends the request; it says what to write.
A line in square brackets that begins THE GAME HAS DECIDED is fact: decide in keeping with it.
Respond only with JSON matching the schema."""            # (f725) the reading before they speak (npc/life.py decide)


def decide_request(npc, place, convo: list[tuple[str, str]], player_text: str, stance: str, move: str, could: list, most: int,
                   given: list[str] = (), *, who: str, work: dict | None = None, pronoun: str = "", promised: bool = False,
                   forced: list[str] = (), sells: list[str] = (), memories: str = "", note: str = "", now: int | None = None, stands: str = "") -> str:
    """(f725) The request for the reading: who they are in three lines, how they are with the one in front of them, the stance and
    the move in plain words, the game's lines that bear on what they do, what they could tell (one line an id; `forced`: the ids
    the game has decided they tell; with a move that tells nothing, none is shown), the talk's last lines, and what was said.
    (f726) Also what they remember of this character, what they sell, and the rule for the journal note when one is due."""
    free = [c for c in could if c.id not in forced]
    rows = [f"  [{c.id}] {' '.join(c.text.split())} (the game has decided: you tell this)" for c in could if c.id in forced]
    if most >= 1:
        rows += [f"  [{c.id}] {' '.join(c.text.split())}" for c in free]
    if rows:
        tell = (f"WHAT YOU COULD TELL THEM (by id; of those not already decided, at most {most}):\n" if most >= 1 and free
                else "WHAT YOU TELL THEM:\n") + "\n".join(rows) + "\n"
    else:
        tell = ("WHAT YOU COULD TELL THEM: you know things that bear on this, and tell none of them this time.\n" if free
                else "WHAT YOU COULD TELL THEM: nothing you know bears on this.\n")
    so_far = "\n".join(f"  {who_}: {what}" for who_, what in convo) or "  (this is the start of the conversation)"
    return (
        _who(npc, place)
        + f"PERSONALITY: {npc.personality}\nON YOUR MIND: {npc.concern}\n"
        + _them(npc, who, pronoun, now) + "\n"
        + (f"YOUR MEMORIES OF THEM:\n{memories}\n" if memories else "")
        + (f"RIGHT NOW YOU ARE: {stance}\n" if stance else "")
        + f"WHAT YOU DO WITH WHAT THEY SAY: {move}\n"
        + (("YOUR WARES (fixed prices):\n" + "\n".join(f"  - {w}" for w in sells) + "\n") if sells else "")
        + (f"WORK YOU HAVE OFFERED THEM (not yet done): {work_terms(work)}\n" if work else "")
        + (("WHAT ELSE IS SO RIGHT NOW:\n" + "\n".join(f"  - {x}" for x in given) + "\n") if given else "")
        + tell
        + f"THIS CONVERSATION SO FAR:\n{so_far}\n"
        + stands                                                 # (f1004) what earlier acts left standing here
        + f'THEY SAY: "{player_text}"'
        + (f"\nA PROMISE? {PROMISE_ASK}" if promised else "")
        + (f"\n{note}" if note else "")
    )


def trust_words(trust: int) -> str:
    if trust >= 80:
        return "you trust them deeply"
    if trust >= 65:
        return "you trust them"
    if trust >= 45:
        return "you are neutral toward them"
    if trust >= 30:
        return "you are wary of them"
    return "you distrust them"


def conversation_request(npc, place, trait_lines: list[str], facts, convo: list[tuple[str, str]],
                         player_text: str, nearby: list[str], here_with: list[str], people_known: list[str],
                         time_label: str = "", wares: list[str] = (), extra: list[str] = (),
                         land: list[str] = (), buildings: list[str] = (), truth_text: str = "",
                         stance: str = "", voice_fact: str = "", voice_lines: list[str] = (), material: list[str] = (), unsaid: str = "",
                         worn: list[str] = (), now: int | None = None, *, who: str, work: dict | None = None, pronoun: str = "",
                         exemplars: str = "") -> str:
    """The request as one string (the typed form, conversation_prompt, is what the game sends)."""
    return conversation_prompt(npc, place, trait_lines, facts, convo, player_text, nearby, here_with, people_known, time_label, wares, extra,
                               land, buildings, truth_text, stance, voice_fact, voice_lines, material, unsaid, worn, now=now, who=who,
                               work=work, pronoun=pronoun, exemplars=exemplars).render()


PROMISE_ASK = ("they_promised: if what was just said to you promises you something (\"I'll bring the herbs by nightfall\"), what was "
               "promised, in a few words (answering more than one, in the block of the one who promised it); if it promises you nothing, "
               "leave it empty. It is their word, not yet done.")       # (f493) given only when the line may promise something (engine/brief.py promised)

# (f1021) Measured live word for word (docs/design/80_what_an_act_leaves.md): a change here is measured again first.
LEAVES_ASK = """after the fields you already know, your reply also says:
  after: what this exchange leaves true from now on, that either of you could be held to tomorrow.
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
    "they" for their promise; "you" for what you promised or agreed to."""


def conversation_prompt(npc, place, trait_lines: list[str], facts, convo: list[tuple[str, str]],
                        player_text: str, nearby: list[str], here_with: list[str], people_known: list[str],
                        time_label: str = "", wares: list[str] = (), extra: list[str] = (),
                        land: list[str] = (), buildings: list[str] = (), truth_text: str = "",
                        stance: str = "", voice_fact: str = "", voice_lines: list[str] = (), material: list[str] = (), unsaid: str = "",
                        worn: list[str] = (), now: int | None = None, *, who: str, work: dict | None = None, pronoun: str = "",
                        promised: bool = False, exemplars: str = "", source_name=None, remark: bool = False, name_line: str = "", stands: str = "",
                        leaves: bool = False):
    """(f347) The request in typed parts (engine/prompt.py), so the gateway can tell an instruction from a fact and send back a reply that
    lifts the instructions' wording. (f850) remark: `player_text` is what has just happened, standing where what they say stands;
    name_line, the engine's word that they give their name. stance: how they are for this conversation (engine/voice_rules.roll_stance); voice_fact and
    voice_lines: their people and tongue, and this reply's lines on how they talk (engine/voice_profile.resident_lines); material: a
    saying offered to be said as it is; unsaid: what they said lately, so they say something new. who (f480): the id of the character
    in front of them, whose view of them (engine/regard.py) the request reads. promised (f493): what was said may promise them
    something, and the reply's contract asks what (PROMISE_ASK). source_name (f827): how they name whom a remembered thing came from.
    leaves (f1021): the reply's contract asks what the exchange leaves (LEAVES_ASK), the last thing said."""
    from engine.prompt import Prompt
    p = Prompt()
    p.fact(_identity(npc, place, trait_lines, time_label, nearby, here_with, people_known, buildings, truth_text, land))
    if stance:
        p.instruction(stance, "RIGHT NOW YOU ARE")
    if voice_fact:
        p.fact(voice_fact, "YOUR PEOPLE")
    if voice_lines:
        p.instruction("\n".join(f"- {l}" for l in voice_lines), "HOW YOU TALK")
    if material:
        p.material("\n".join(f"- {m}" for m in material), "WORDS YOU MAY USE THIS TIME, AS THEY ARE (only if they fit)")
    samples = (getattr(npc, "speech", None) or {}).get("samples") or []
    if samples:                                                     # (f374) a person written by hand: their way of talking, shown
        p.history("\n".join(f"- {s}" for s in samples), "HOW YOU SOUND (things you have said: the way you talk, to keep; never say these again)")
    p.fact(_knowledge(npc, facts, convo, wares, extra, now, who, work, pronoun, source_name))
    p.history(unsaid)
    if worn:
        p.instruction(", ".join(worn), "WORDS PEOPLE HERE HAVE WORN OUT (said again and again lately; find other words)")
    so_far = "\n".join(f"  {who_}: {what}" for who_, what in convo[-10:]) or "  (this is the start of the conversation)"
    p.history(so_far, "THIS CONVERSATION SO FAR")
    p.instruction(exemplars)                                     # (f583) drawn for this call, near the end: the system stays cached
    p.fact(stands)                                               # (f1004) what earlier acts left here, right before the words
    if remark:
        p.fact(player_text, "WHAT HAS JUST HAPPENED")
        if name_line:
            p.instruction(name_line)
        return p
    p.fact(f'THEY SAY: "{player_text}"')                     # (f375) no length: they say what they would say
    if promised:
        p.instruction(PROMISE_ASK, "A PROMISE?")
    if leaves:
        p.instruction(LEAVES_ASK, "WHAT THIS EXCHANGE LEAVES")
    return p


def speak_prompt(npc, place, trait_lines: list[str], convo: list[tuple[str, str]], player_text: str, nearby: list[str],
                 people_known: list[str], time_label: str = "", wares: list[str] = (), extra: list[str] = (), land: list[str] = (),
                 truth_text: str = "", stance: str = "", voice_fact: str = "", voice_lines: list[str] = (), material: list[str] = (),
                 unsaid: str = "", worn: list[str] = (), now: int | None = None, *, who: str, work: dict | None = None, pronoun: str = "",
                 exemplars: str = "", does: list[str] = (), tells: list[str] = (), source_name=None, stands: str = ""):
    """(f726) The request for the words alone, the decision made (docs/design/28_phase4_plan.md A4), in typed parts as a reply's
    is. The person first: who they are, how they are with the one in front of them and what they remember of them, how they
    talk. Then what is plainly around them (the truth's view, once), and what else is theirs to know. Then the talk, and what
    was said. Last the decision: `does`, in plain words (engine/reply.py words), and `tells`, the things decided in full (told).
    Nothing they could have told and did not is here, nor the line naming what else they know. source_name (f827): how they
    name whom a remembered thing came from (memories)."""
    from engine.prompt import Prompt
    p = Prompt()
    p.fact(_card(npc, place, trait_lines).rstrip())
    from engine import memory as _memory
    from engine import reply as _reply
    days = memories(npc, now, int(_reply.R["speak"]["lived"]), keep=_memory.lived, facing=who, source_name=source_name)
    p.fact(_them(npc, who, pronoun, now) + "\nYOUR MEMORIES OF THEM:\n"
           + memories(npc, now, keep=lambda m: _memory.of(m, who), facing=who, source_name=source_name)
           + (f"\nYOUR OWN DAYS LATELY:\n{days}" if days.strip() != "(none)" else ""))
    if stance:
        p.instruction(stance, "RIGHT NOW YOU ARE")
    if voice_fact:
        p.fact(voice_fact, "YOUR PEOPLE")
    if voice_lines:
        p.instruction("\n".join(f"- {l}" for l in voice_lines), "HOW YOU TALK")
    if material:
        p.material("\n".join(f"- {m}" for m in material), "WORDS YOU MAY USE THIS TIME, AS THEY ARE (only if they fit)")
    samples = (getattr(npc, "speech", None) or {}).get("samples") or []
    if samples:
        p.history("\n".join(f"- {s}" for s in samples), "HOW YOU SOUND (things you have said: the way you talk, to keep; never say these again)")
    p.fact(f"TIME: {time_label}\n"
           + (truth_text + "\n" if truth_text else f"YOUR PLACE: {place.name}\n" + "\n".join(f"  - {v}" for v in place.visible) + "\n")
           + f"PEOPLE YOU KNOW: {'; '.join(people_known) or 'no one in particular'}\n"
           f"PLACES NEARBY: {', '.join(nearby) or 'none'}"
           + (("\nTHE LAND AROUND YOU (what everyone here knows of where things grow and are hunted):\n" + "\n".join(f"  - {x}" for x in land)) if land else ""))
    p.fact((("WHAT YOU SELL (fixed prices: quote them exactly. They pay through the game when they agree, so never pretend coins "
             "have already changed hands):\n" + "\n".join(f"  - {w}" for w in wares) + "\n\n") if wares else "")
           + (f"WORK YOU HAVE OFFERED THEM (not yet done): {work_terms(work)}\n\n" if work else "")
           + (("RIGHT NOW YOU ALSO KNOW:\n" + "\n".join(f"  - {x}" for x in extra)) if extra else ""))
    p.history(unsaid)
    if worn:
        p.instruction(", ".join(worn), "WORDS PEOPLE HERE HAVE WORN OUT (said again and again lately; find other words)")
    so_far = "\n".join(f"  {who_}: {what}" for who_, what in convo[-10:]) or "  (this is the start of the conversation)"
    p.history(so_far, "THIS CONVERSATION SO FAR")
    p.instruction(exemplars)
    p.fact(stands)                                               # (f1004)
    p.fact(f'THEY SAY: "{player_text}"')
    p.instruction(_listed(does), "WHAT YOU DO IN THIS REPLY (the game has settled it)")
    if tells:
        p.fact(_listed(tells), "WHAT YOU TELL THEM (true, and yours to tell: all of it, in your own words)")
    else:
        p.instruction("Nothing of the town, its news or other people's business this time.", "WHAT YOU TELL THEM")
    return p


def _listed(lines) -> str:
    """One thing as it is; several, a line each."""
    lines = list(lines)
    return lines[0] if len(lines) == 1 else "\n".join(f"- {x}" for x in lines)


def memories(npc, now: int | None, last: int = 12, keep=None, *, facing: str = "", source_name=None) -> str:
    """What they remember, the latest `last`, a line each; '  (none)' when there is nothing. keep (f726): which rows, for a reply
    made from a decision (engine/memory.py of, lived): those about the character in front of them, or those of their own days.
    With none, as a whole reply's request has it: every row but their own life's. (f827) facing: the id of the character in front
    of them; source_name: how they name whom a row came from (npc/life.py source_names). With memory.yaml recall.attributed on, each
    line says how they hold it (engine/memory.py lead), before its words."""
    from engine import clock
    from engine import memory as _memory
    shared = [m for m in npc.memories if (keep(m) if keep is not None else m.kind != "own_life")]   # their own life is given separately (f478: by kind)
    shared = shared[-last:] if last > 0 else []
    held = _memory.attributed()
    return "\n".join(f"  - {clock.ago_day(m.day, now, npc.id) if now is not None else f'day {m.day}'}"   # (f477) from now, in words
                     + (f" ({_memory.lead(m, facing, source_name)})" if held else "")                   # (f827) the lead before the words, never in them
                     + f": {_memory.render(m.text)}" for m in shared) or "  (none)"


def _card(npc, place, trait_lines) -> str:
    """Who they are: the head of a reply's request and (f726) of the request for the words alone."""
    traits = "\n".join(f"  - {t}" for t in trait_lines)
    return (
        _who(npc, place)
        + f"LOOKS: {npc.description}\nPERSONALITY: {npc.personality}\n"
        + (f"VOICE: {npc.voice}\n" if npc.voice and (not (getattr(npc, "speech", None) or {}).get("kit")                # (f350) a kit under HOW YOU TALK is the voice,
                                                    or (getattr(npc, "speech", None) or {}).get("own_voice")) else "")     # (f374) unless the person was written by hand
        + f"ON YOUR MIND: {npc.concern}\nRIGHT NOW: {npc.activity}\n"
        f"TRAITS (how you decide and react; never a subject you bring up):\n{traits}\n"
    )


def _who(npc, place) -> str:
    return f"YOU ARE: {npc.name}, a {npc.people.replace('_', '-')} {npc.role.replace('_', ' ')} at {place.name}.\n"


def _them(npc, char_id: str, pronoun: str = "", now: int | None = None) -> str:
    """How they know the one in front of them and how far they trust them (engine/regard.py: this character's view), in a line.
    (f799) Someone they remember they have met; and, with the time now, when they last saw them on an earlier day."""
    from engine import clock, regard
    from engine import memory as _memory
    seen = regard.of(npc, char_id)                                  # (f480) their view of the one in front of them
    mine = [m for m in npc.memories if _memory.of(m, char_id)]
    at = lambda m: m.minute if m.minute >= 0 else (m.day - 1) * clock.MINUTES_PER_DAY - clock.WAKE_HOUR * 60     # as clock.ago_day reads a day
    dealt = [m for m in mine if m.kind == "experienced" or m.source == char_id]       # (f799) dealt with them, or heard it from them
    saw = [m for m in mine if m.kind in _memory.FIRST_HAND or m.source == char_id]   # ...or saw them: never hearsay
    if not (seen.met or dealt):
        who = "A stranger you have never met."
    elif seen.knows_as:
        who = f"Someone you have met before. They told you their name is {seen.knows_as}."
    else:
        who = "Someone you have met before, though you don't know their name."
    last = max([seen.last_talk_at, seen.first_met if seen.met else -1] + [at(m) for m in saw])
    since = ""
    if now is not None and last >= 0 and clock.day(now) > clock.day(last):   # (f799) an earlier day: how long since they saw them
        heard_since = any(at(m) > last for m in mine)
        since = f" You last saw them {clock.ago(last, now, npc.id)}" + ("." if heard_since else ", and you do not know where they have been since.")
    return (f"THE PERSON IN FRONT OF YOU: {who}{since} {trust_words(seen.trust).capitalize()}."
            + (f" Speak of them as {pronoun}." if pronoun else ""))        # (f486) their pronoun, by id


def _identity(npc, place, trait_lines, time_label, nearby, here_with, people_known, buildings, truth_text, land) -> str:
    return (
        _card(npc, place, trait_lines) + "\n"
        + f"TIME: {time_label}\n"
        f"YOUR PLACE: {place.name}\n" + "\n".join(f"  - {v}" for v in place.visible) + "\n"
        + (f"HERE WITH YOU: {'; '.join(here_with) or 'no one'}\n" if here_with or not truth_text else "")
        + f"PEOPLE YOU KNOW: {'; '.join(people_known) or 'no one in particular'}\n"
        f"PLACES NEARBY: {', '.join(nearby) or 'none'}\n"
        + (("WHAT THIS TOWN HAS (every one there is; there are no others, and nobody here does that work):\n" + "\n".join(f"  - {x}" for x in buildings) + "\n") if buildings else "")
        + (truth_text + "\n" if truth_text else "")
        + (("THE LAND AROUND YOU (what everyone here knows of where things grow and are hunted):\n" + "\n".join(f"  - {x}" for x in land) + "\n") if land else "")
    )


def _knowledge(npc, facts, convo, wares, extra, now: int | None, char_id: str, work: dict | None = None, pronoun: str = "",
               source_name=None) -> str:
    known = "\n".join(f"  [{f.id}] {' '.join(f.text.split())}" for f in facts) or "  (nothing in particular)"
    return (
        _them(npc, char_id, pronoun, now) + "\n\n"
        f"WHAT YOU KNOW:\n{known}\n\n"
        + (("WHAT YOU SELL (fixed prices: quote them exactly; the player pays through the game when they agree, so "
            "never pretend coins have already changed hands):\n" + "\n".join(f"  - {w}" for w in wares) + "\n\n")
           if wares else "")
        + (f"WORK YOU HAVE OFFERED THEM (not yet done): {work_terms(work)}\n\n"     # (f481) the offer that stands
           if work else "")
        + (("RIGHT NOW YOU ALSO KNOW:\n" + "\n".join(f"  - {x}" for x in extra) + "\n\n") if extra else "") +
        f"YOUR MEMORIES OF THEM:\n{memories(npc, now, facing=char_id, source_name=source_name)}"
    )
