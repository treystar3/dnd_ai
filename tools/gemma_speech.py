"""Bench-only prompt ordering and slot routing for a townsperson's reply."""
import re

PERSON, HISTORY, FACTS, PLAYER = range(4)
_LINE = re.compile(r'^THEY SAY: "[^\r\n]*"[ \t]*$')
_HISTORY_HEADER = re.compile(r"^(?:WHAT THE STRANGER DID HERE LATELY(?: \([^\n]*\))?:(?=\n  - )"
                             r"|EARLIER, ALREADY SETTLED(?: \([^\n]*\))?: (?=\S))", re.M)
_AFTER_HISTORY = re.compile(r"^(?:(NEWS THAT HAS REACHED HERE|THE ONE IN FRONT OF YOU|THE FALLEN|THE LAND AROUND YOU)"
                            r"(?: \([^\n]*\))?:(?=\n  - )|(PEOPLE YOU KNOW):[^\n]*(?=\nPLACES NEARBY:))", re.M)


def _typed_parts(system, text, sizes):
    if (not isinstance(sizes, (list, tuple)) or not sizes or not isinstance(sizes[0], (list, tuple))
            or tuple(sizes[0]) != ("system", "", len(system))):
        return []
    parts, start = [], 0
    for row in sizes[1:]:
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            return []
        kind, label, length = row
        if kind not in ("fact", "history", "material", "instruction") or not isinstance(label, str) or type(length) is not int or length < 1:
            return []
        if parts:
            if text[start:start + 2] != "\n\n":
                return []
            start += 2
        part = text[start:start + length]
        if len(part) != length or (label and not part.startswith(label + ":")):
            return []
        parts.append((kind, label, part))
        start += length
    return parts if start == len(text) else []


def _scene_starts(part, start):
    # (c310) A truth facet has bulleted rows; the split speech builder appends its people and places as a pair.
    starts = [(start, FACTS)]
    history = list(_HISTORY_HEADER.finditer(part, start))
    if len(history) != 1:
        return starts
    ends = list(_AFTER_HISTORY.finditer(part, history[0].end()))
    names = [m.group(1) or m.group(2) for m in ends]
    if len(set(names)) != len(names):
        return starts
    starts.append((history[0].start(), HISTORY))
    if ends:
        starts.append((ends[0].start(), FACTS))
    return starts


def _card_starts(part):
    # (c310) The native identity fact embeds its card before TIME. Optional voice text belongs to that card.
    starts = [(0, PERSON)]
    scene = re.search(r"\n\n(?=TIME:)", part)
    card_end = scene.start() if scene else len(part)
    state = re.search(r"^(?:ON YOUR MIND|RIGHT NOW):", part[:card_end], re.M)
    if state:
        starts.append((state.start(), FACTS))
        traits = re.search(r"^TRAITS(?: \([^\n]*\))?:", part[state.end():card_end], re.M)
        if traits:
            starts.append((state.end() + traits.start(), PERSON))
    if scene:
        starts.extend(_scene_starts(part, scene.end()))
    return sorted(set(starts))


def _knowledge_starts(part):
    # (c310) The knowledge builder ends with the entire memory block, including any headings someone once quoted.
    starts = [(0, HISTORY)]
    known = "\n\nWHAT YOU KNOW:"
    knowledge = part.find(known)
    first_memory = part.find("\nYOUR MEMORIES OF THEM:")
    if knowledge != -1 and (first_memory == -1 or knowledge < first_memory):
        starts.append((knowledge + 2, FACTS))
        memory = part.find("\n\nYOUR MEMORIES OF THEM:", knowledge + len(known))
        if memory != -1:
            starts.append((memory + 2, HISTORY))
    return starts


def _speech_order(system, text, sizes):
    typed = _typed_parts(system, text, sizes)
    if not typed or typed[0][:2] != ("fact", "") or not typed[0][2].startswith("YOU ARE:"):
        return text
    conversations = [i for i, (k, label, _) in enumerate(typed) if (k, label) == ("history", "THIS CONVERSATION SO FAR")]
    players = [i for i, (k, label, part) in enumerate(typed) if (k, label) == ("fact", "") and _LINE.fullmatch(part)]
    if len(players) != 1 or len(conversations) != 1 or players[0] <= conversations[0]:
        return text

    chunks, separators = [], []
    for i, (kind, label, part) in enumerate(typed):
        if i == 0:
            starts = _card_starts(part)
        elif i == players[0]:
            starts = [(0, PLAYER)]
        elif label in ("YOUR PEOPLE", "HOW YOU TALK") or label.startswith("HOW YOU SOUND ("):
            starts = [(0, PERSON)]
        elif kind == "history":
            starts = [(0, HISTORY)]
        elif kind == "fact" and not label and part.startswith("TIME:"):
            starts = _scene_starts(part, 0)
        elif kind == "fact" and not label and part.startswith("THE PERSON IN FRONT OF YOU:"):
            starts = _knowledge_starts(part)
        else:
            starts = [(0, FACTS)]
        for j, (start, group) in enumerate(starts):
            end = starts[j + 1][0] if j + 1 < len(starts) else len(part)
            block = part[start:end]
            words = block.rstrip("\r\n")
            chunks.append((group, words))
            separators.append(block[len(words):])
        if i + 1 < len(typed):
            separators[-1] += "\n\n"
    return "".join(words + sep for (_, words), sep in zip(sorted(chunks, key=lambda p: p[0]), separators))


def speech_request(body, task, *, reorder=False, dedicated=False, slots=2, sizes=None):
    """Transform one frozen HTTP body. The two options can be measured separately."""
    if task != "npc_conversation" or not (reorder or dedicated):
        return body
    changed = dict(body)
    if dedicated:
        if slots != 3:
            raise ValueError("The speech slot requires three physical slots")
        changed["id_slot"] = 2
    if reorder:
        messages = list(body["messages"])
        if (len(messages) >= 2 and messages[0].get("role") == "system" and messages[1].get("role") == "user"
                and isinstance(messages[0].get("content"), str) and isinstance(messages[1].get("content"), str)):
            messages[1] = {**messages[1], "content": _speech_order(messages[0]["content"], messages[1]["content"], sizes)}
            changed["messages"] = messages
    return changed


def speech_slots(server, *, dedicated=False):
    """Return the measured server layout without editing the game's configuration."""
    if not dedicated:
        return server
    if server["slots"] != 2 or server["other_slot"] != 1:
        raise ValueError("The speech-slot trial starts from the standard two-slot layout")
    return {**server, "slots": 3, "slot_of": {**server["slot_of"], "npc_conversation": 2}}
