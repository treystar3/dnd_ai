"""Select literal evidence from a saved Meravia prompt for the opt-in speech and narration bench (c308)."""
import re

from engine.prompt import KINDS, STOP, words


HEADER = "THIS MOMENT, AS THE GAME READS IT (all of it true; answer to this, not only to the words):"
WORLD_NARRATION = {"narrate", "combat_opening"}
WORLD_LINE = re.compile(r"^PLAYER'S WORDS(?: \([^\n]*\))?:[ \t]*(.*)$", re.M)
ANCHOR = {
    "npc_conversation": re.compile(r"^THEY SAY:[ \t]*(.*)$", re.M),
    "narrate": WORLD_LINE, "combat_opening": WORLD_LINE,
    "combat_narrate": re.compile(r'^THE PLAYER SAID: "([^\r\n]*)"$', re.M),
    "dialogue_frame": re.compile(r'^THE PLAYER DID: "([^\r\n]*)"$', re.M),
}
HEADING = re.compile(r"^([A-Z][A-Z0-9 ,'/_-]*?)(?:\s*\([^\n]*\))?:\s*(.*)$")
COMMITTED = {"WHAT THE GAME DID THIS TURN", "WHAT THE GAME HAS DECIDED THIS TURN"}
EARLIER = {"EARLIER, ALREADY SETTLED", "SETTLED EARLIER"}
NPC_CONTEXT = {"YOU ARE", "RIGHT NOW", "YOUR PLACE"}
NARRATOR_CONTEXT = {"PLACE"}
ROUND_CONTEXT = {"THE PLAYER IS", "FOES NOW", "OUT OF THE FIGHT"}
FRAME_CONTEXT = {"TIME AND WEATHER", "PLACE", "HOW THE PLAYER KNOWS THEM", "WAS DOING"}
QUOTED_SECTIONS = {
    "THIS CONVERSATION SO FAR", "SAID LATELY BY YOU", "YOUR MEMORIES OF THEM", "YOUR OWN DAYS LATELY",
    "HOW YOU SOUND", "HOW PEOPLE SOUND HERE", "HOW NARRATION SOUNDS HERE", "WORDS YOU MAY USE THIS TIME, AS THEY ARE",
    "ALREADY SHOWN THIS VISIT", "RECENT NARRATION",
}
TOPICS = {
    "WHAT YOU SELL": {"sell", "stock", "wares", "merchandise"},
    "WORK YOU HAVE OFFERED THEM": {"job", "work", "offer", "offered", "terms"},
    "ON THE GUILD BOARD": {"job", "jobs", "posting", "postings", "contracts", "board"},
    "WHO IS HERE": {"present", "room", "crowd", "gathered"},
    "NEWS THAT HAS REACHED HERE": {"news", "rumours", "rumors", "lately", "happening"},
    "HAPPENING HERE": {"news", "lately", "happening", "happened"},
    "WHAT THE STRANGER DID HERE LATELY": {"earlier", "before", "bought", "paid", "sold"},
}
NPC_SECTIONS = NPC_CONTEXT | set(TOPICS) | {"WHAT YOU KNOW", "WHAT THIS TOWN HAS", "ON YOUR MIND"}
NARRATOR_SECTIONS = NARRATOR_CONTEXT | COMMITTED | EARLIER | {
    "GAME EVENT", "VISIBLE", "PEOPLE HERE", "LYING ON THE GROUND HERE", "THE PARTS OF THIS PLACE", "LASTING MARKS ON THIS PLACE",
}
GENERIC = STOP | {"ask", "asked", "asks", "tell", "told", "player", "stranger", "today", "someone", "something", "please"}
INSTRUCTION = re.compile(r"(?:^|[.!?;:]\s+)(?:describe|show|tell|write|mention|say|avoid|never|do not|use only|end (?:as|with))\b"
                         r"|\b(?:example|illustrative|for instance|template|you may invent)\b", re.I)
EVENT_ACTOR = re.compile(r"^(?:(?:after|before|while|when|as) [^,]+,\s*)?(?:the player|you|they|it)\s+"
                         r"(?!(?:must|should|may|might|could|would)\b)", re.I)


def _input(task, messages, player_text=None):
    if task not in ANCHOR or len(messages) != 2 or [m.get("role") for m in messages] != ["system", "user"]:
        return None
    user = messages[1].get("content")
    if not isinstance(user, str):
        return None
    anchors = list(ANCHOR[task].finditer(user))
    if len(anchors) != 1 or HEADER in user[:anchors[0].start()]:
        return None
    anchor = anchors[0]
    if not anchor[1].strip(' "\t'):
        return None
    if task == "dialogue_frame":
        # (c308) The frame also accepts deed descriptions and an automatic listening cue. Only the submitted line establishes who said it.
        if (anchor[1] != player_text or anchor[1] == "(listening)" or not user.startswith("SCENE\n")
                or not user[anchor.end():].startswith('\nTHEY WILL SAY (printed by the game, do not repeat): "')):
            return None
    if task in WORLD_NARRATION and user.startswith("GAME STATE\n"):
        recent = list(re.finditer(r"^RECENT NARRATION:[ \t]*\r?$", user, re.M))
        # (c308) A wordless turn can still quote a past player's line; the real line directly precedes the one narration-history section.
        if len(recent) != 1 or user[anchor.end():recent[0].start()] != "\n":
            return None
    return user, anchor


def _records(prefix, task):
    allowed = NPC_SECTIONS if task == "npc_conversation" else NARRATOR_SECTIONS
    section = ""
    for line in prefix.splitlines():
        if not line.strip():
            continue
        heading = HEADING.fullmatch(line)
        if heading:
            section, value = heading.groups()
            # (c308) The wire format does not escape newlines in earlier prose, memories, dialogue or voice examples.
            if section in QUOTED_SECTIONS:
                return
        elif line.startswith((" ", "\t")):
            value = line.strip().removeprefix("- ").strip()
            nested = HEADING.fullmatch(value)
            if (task == "npc_conversation" and section == "RIGHT NOW YOU ALSO KNOW" and line.startswith("  - ")
                    and nested and nested[1] in {"WHAT THE GAME HAS DECIDED THIS TURN", "SETTLED EARLIER"}):
                yield nested[1], nested[2]
                continue
            value = re.sub(r"^\[[^\]]+\]\s+", "", value)
        elif section in COMMITTED | EARLIER:
            value = line
        else:
            section = ""
            continue
        if section in allowed and value and not value.startswith(("(", "{")):
            yield section, value


def _typed_spans(sizes, user, system):
    """Read the game's out-of-band gateway.shape sizes only when the sizes, labels and separators fit this request."""
    if not isinstance(sizes, (list, tuple)) or len(sizes) < 2 or sizes[0] != ["system", "", len(system)]:
        return None
    spans, start = [], 0
    for row in sizes[1:]:
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            return None
        kind, label, size = row
        if kind not in KINDS or not isinstance(label, str) or type(size) is not int or size <= 0:
            return None
        end = start + size
        if end > len(user) or (label and not user.startswith(label + ":", start, end)):
            return None
        if spans and user[start - 2:start] != "\n\n":
            return None
        spans.append((kind, start, end))
        start = end + 2
    return spans if spans[-1][2] == len(user) else None


def _narration_tail(prefix):
    # (c308) narration_request ends prior prose with a blank line even when there are no optional facts or current receipts.
    if not prefix.startswith("GAME STATE\n") or "\n\n" not in prefix:
        return
    lines = prefix.rstrip("\n").rsplit("\n\n", 1)[-1].splitlines()
    order = ("LASTING MARKS ON THIS PLACE", "LYING ON THE GROUND HERE", "WHAT'S GOING ON HERE LATELY",
             "WHAT PEOPLE HERE ARE TALKING ABOUT", "IN VIEW", "WHAT THE GAME DID THIS TURN", "EARLIER, ALREADY SETTLED", "GAME EVENT")
    rows, last = [], -1
    for line in lines:
        heading = HEADING.fullmatch(line)
        if not heading or heading[1] not in order or order.index(heading[1]) <= last:
            return
        last = order.index(heading[1])
        if heading[1] in COMMITTED | EARLIER | {"GAME EVENT"}:
            rows.append(heading.groups())
    if last == len(order) - 1:
        yield from rows


def _conversation_knowledge(prefix):
    # (c308) conversation_prompt always encloses the knowledge part between these unique headings in this order.
    required = ("THE PERSON IN FRONT OF YOU", "WHAT YOU KNOW", "YOUR MEMORIES OF THEM", "THIS CONVERSATION SO FAR")
    boundaries = list(re.finditer(r"^(THE PERSON IN FRONT OF YOU|WHAT YOU KNOW|YOUR MEMORIES OF THEM|THIS CONVERSATION SO FAR):", prefix, re.M))
    if tuple(match[1] for match in boundaries) != required:
        return
    knowledge = prefix[boundaries[1].start():boundaries[2].start()]
    allowed = ("WHAT YOU KNOW", "WHAT YOU SELL", "WORK YOU HAVE OFFERED THEM", "RIGHT NOW YOU ALSO KNOW")
    last = -1
    for line in knowledge.splitlines():
        if not line or line.startswith((" ", "\t")):
            continue
        heading = HEADING.fullmatch(line)
        if not heading or heading[1] not in allowed or allowed.index(heading[1]) <= last:
            return
        last = allowed.index(heading[1])
    yield from _records(knowledge, "npc_conversation")


def _round_evidence(user, anchor):
    # (c308) The round's actual event list follows the player and any ability descriptions, before examples or a position appendix.
    tail = user[anchor.end():].removeprefix("\n")
    if not user.startswith("PLACE: ") or len(re.findall(r"^EVENTS:$", tail, re.M)) != 1:
        return
    section = tail.partition("\n\n")[0].partition("\nCOMMITTED POSITION (after the exchange):")[0].splitlines()
    if "EVENTS:" not in section:
        return
    at = section.index("EVENTS:")
    if at and (not section[0].startswith("WHAT THE PLAYER'S ABILITIES LOOK LIKE (") or not section[0].endswith("):")
               or not all(line.startswith("  - ") for line in section[1:at])):
        return
    events = section[at + 1:]
    if not events or not all(line.startswith("  - ") for line in events):
        return
    current = list(re.finditer(r"^MOMENT: (?:the opening clash|the fight goes on \(exchange \d+\))\n"
                               r"THE PLAYER IS: ([^\n]+)\nFOES NOW: ([^\n]+)"
                               r"(?:\nOUT OF THE FIGHT \([^\n]*\): ([^\n]+))?", user[:anchor.start()], re.M))
    if len(current) != 1:
        return
    for line in events:
        # (c308) Each figure marker is owned by its original blow and must occur once in the written passage.
        value = re.split(r"\s*\[h\d+\]", line[4:], maxsplit=1)[0].strip()
        if value:
            yield "EVENTS", value
    for label, value in zip(("THE PLAYER IS", "FOES NOW", "OUT OF THE FIGHT"), current[0].groups()):
        if value:
            yield label, value


def _frame_evidence(prefix):
    scene = re.match(r"SCENE\nTIME AND WEATHER: ([^\n]+)\nPLACE: ([^\n]+)\nOTHERS PRESENT:", prefix)
    character = re.search(r"\n\nTHE CHARACTER\nHOW THE PLAYER KNOWS THEM: ([^\n]+)\nLOOKS: ([^\n]*)\nWAS DOING: ([^\n]*)\n"
                          r"MANNER \([^\n]*\): [^\n]*\nWITHIN REACH: [^\n]*\n"
                          r"(?:They are already talking\.|This is the first time the player has spoken to them\.)\n\n\Z", prefix)
    if scene and character:
        yield from zip(("TIME AND WEATHER", "PLACE"), scene.groups())
        yield from zip(("HOW THE PLAYER KNOWS THEM", "LOOKS", "WAS DOING"), character.groups())


def _evidence(task, user, anchor, spans):
    if task == "combat_narrate":
        yield from _round_evidence(user, anchor)
        return
    if task == "dialogue_frame":
        yield from _frame_evidence(user[:anchor.start()])
        return
    if spans is not None:
        if any(kind == "fact" and start == anchor.start() for kind, start, end in spans):
            for kind, start, end in spans:
                if kind == "fact" and end <= anchor.start():
                    yield from _records(user[start:end], task)
        return
    prefix = user[:anchor.start()]
    yield from _records(prefix, task)
    if task in WORLD_NARRATION:
        yield from _narration_tail(prefix)
    else:
        yield from _conversation_knowledge(prefix)


def _opening_details(event):
    odds = list(re.finditer(r"(?:^| )THE ODDS: ([^.!?\n]+[.!?])", event))
    if len(odds) != 1:
        return
    yield "THE ODDS", odds[0][1]
    # (c308) HuntOpening.directions appends its observed results after a fixed instruction, only when opening evidence exists.
    marker = "Before the first combat choice, show positions and readiness. The player's words are intent. Only these events occurred. "
    tail = event[odds[0].end():]
    if tail.count(marker) == 1:
        for fact in re.split(r"(?<=[.!?])\s+", tail.partition(marker)[2]):
            if not re.match(r"^(?:(?:An|No) opening blow|The attack|(?:No|Every) foe)\b", fact) or INSTRUCTION.search(fact):
                break
            yield "GAME EVENT", fact


def _candidates(task, records):
    for source, value in records:
        if task == "combat_opening" and source == "GAME EVENT":
            yield from _opening_details(value)
        decided = False
        if source == "GAME EVENT":
            assertion = re.match(r"^\[?THE GAME HAS DECIDED:\s*([^\]]+)", value)
            if assertion:
                decided, value = True, assertion[1]
        sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", value) if source in COMMITTED | EARLIER | {"GAME EVENT"} else [value]
        for sentence in sentences:
            if INSTRUCTION.search(sentence) or "{" in sentence or "}" in sentence:
                break
            # (c308) An unmarked event mixes actor-led descriptions with arbitrary directions to its writer.
            if source == "GAME EVENT" and not decided and not EVENT_ACTOR.match(sentence):
                break
            if sentence.strip() and sentence.casefold().strip(" .") not in {"none", "unknown", "nothing in particular"}:
                yield source, sentence.strip()


def _matching_wares(records, tokens):
    names, spans = {}, []
    for source, quote in records:
        if source != "WHAT YOU SELL" or quote in names:
            continue
        name = words(quote.partition(":")[0].partition("(")[0])
        if name and name[0] in ("a", "an", "the"):
            name = name[1:]
        if not name:
            continue
        names[quote] = set(name) - GENERIC
        for start in range(len(tokens) - len(name) + 1):
            end = start + len(name)
            if tokens[start:end] == name:
                spans.append((start, end, quote))

    # (c308) A lamp within 'brass lamp oil' is only the longer ware, unless the player also names a lamp elsewhere in the line.
    named = {quote for start, end, quote in spans if not any(left <= start and end <= right and end - start < right - left
                                                             for left, right, _ in spans)}
    unmatched = {word for pos, word in enumerate(tokens) if not any(left <= pos < right for left, right, _ in spans)} - GENERIC
    matches = {quote: name & unmatched for quote, name in names.items() if quote not in named}
    if not any(matches.values()):
        return named or (set(names) if unmatched & TOPICS["WHAT YOU SELL"] else set())
    return named | {quote for quote, matched in matches.items() if matched and not any(matched < other for other in matches.values())}


def moment_facts(case):
    """Return up to six literal facts from the dispatched messages, using the gateway's typed sizes when available."""
    task = case.get("task")
    found = _input(task, case.get("messages") or [], case.get("player_text"))
    if found is None:
        return []
    user, anchor = found
    tokens = words(anchor[1])
    question = set(tokens) - GENERIC
    context = {"npc_conversation": NPC_CONTEXT, "combat_narrate": ROUND_CONTEXT, "dialogue_frame": FRAME_CONTEXT}.get(task, NARRATOR_CONTEXT)
    spans = _typed_spans(case.get("sizes"), user, case["messages"][0].get("content") or "")
    records = list(_candidates(task, _evidence(task, user, anchor, spans)))
    wares = _matching_wares(records, tokens)
    candidates = []
    for source, quote in records:
        if source == "WHAT YOU SELL" and quote not in wares:
            continue
        if source == "EVENTS":
            candidates.append((110, source, quote))  # (c308) The engine records the exchange in order, including the weight of each result.
            continue
        matches = len(question.intersection(words(quote)))
        if source in COMMITTED:
            priority = 100
        elif source in {"GAME EVENT", "THE ODDS"}:
            priority = 80
        elif matches:
            priority = 60
        elif source in EARLIER:
            continue
        elif question & TOPICS.get(source, set()):
            priority = 40
        elif source in context:
            priority = 20
        else:
            continue
        candidates.append((priority + min(matches, 12), source, quote))
    seen, result = set(), []
    for _, source, quote in sorted(candidates, key=lambda candidate: -candidate[0]):
        normalized = quote.casefold()
        if normalized in seen or (task != "combat_narrate" and any(normalized in other or other in normalized for other in seen)):
            continue
        seen.add(normalized)
        result.append({"source": source, "text": quote})
        if len(result) == 6:
            break
    return result


def rewrite_messages(task, messages, *, enabled=False, sizes=None, player_text=None):
    """Keep the normal prompt intact unless the bench requests a block and a single player-line anchor is present."""
    if not enabled:
        return messages
    facts = moment_facts({"task": task, "messages": messages, "sizes": sizes, "player_text": player_text})
    if not facts:
        return messages
    user, anchor = _input(task, messages, player_text)
    block = HEADER + "\n" + "\n".join(f"  - {row['source']}: {row['text']}" for row in facts) + "\n\n"
    return [messages[0], {**messages[1], "content": user[:anchor.start()] + block + user[anchor.start():]}]
