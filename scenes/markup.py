"""Player markup: *asterisks* mark actions, "quotes" mark speech. Plain text is read as usual."""

import re

PATTERN = re.compile(r'\*([^*]+)\*|"([^"]+)"|“([^”]+)”')


def segments(text: str) -> list[tuple[str, str]]:
    """[('action', ...), ('speech', ...), ('plain', ...)] in order."""
    out, pos = [], 0
    for m in PATTERN.finditer(text):
        before = text[pos:m.start()].strip(" .,;")
        if before:
            out.append(("plain", before))
        if m.group(1):
            out.append(("action", m.group(1).strip()))
        else:
            out.append(("speech", (m.group(2) or m.group(3)).strip()))
        pos = m.end()
    rest = text[pos:].strip(" .,;")
    if rest:
        out.append(("plain", rest))
    return out


_SINGLE_QUOTE = re.compile(r"(?<!\w)'([^'\n]*(?:'(?=\w)[^'\n]*)*)'(?!\w)|(?<!\w)‘(.+?)’(?!\w)")


def speech_segments(text: str) -> list[tuple[str, str]]:
    """Keep single-quoted dialogue apart from apostrophes and from the attribution around it."""
    out = []
    for kind, part in segments(text):
        if kind != "plain":
            out.append((kind, part))
            continue
        pos = 0
        for quote in _SINGLE_QUOTE.finditer(part):
            before = part[pos:quote.start()].strip(" .,;")
            if before:
                out.append(("plain", before))
            out.append(("speech", (quote[1] or quote[2] or "").strip()))
            pos = quote.end()
        if rest := part[pos:].strip(" .,;"):
            out.append(("plain", rest))
    return out


_CONDITION = re.compile(r"\b(?:if|unless|provided that|on condition that|as long as|when|after|"
                        r"once(?=\s+(?:the|a|I|we|you|she|he|they|it)\b))\b", re.I)
_CONTENT_QUESTION = re.compile(r"\b(?:see|learn|check|discover|determine|find out|tell me)\s*$", re.I)


def conditional(text: str) -> bool:
    """(f1150) Whether what the player does hangs on a condition ("if", "once the"): "see if" asks a question and is none, nor is
    anything said aloud."""
    return any(match[0].casefold() not in {"if", "when"} or not _CONTENT_QUESTION.search(phrase[:match.start()])
               for kind, phrase in speech_segments(text) if kind != "speech" for match in _CONDITION.finditer(phrase))


def has_markup(text: str) -> bool:
    return bool(PATTERN.search(text))


def describe(text: str) -> str:
    """A line for the reader spelling out what is action and what is speech."""
    parts = []
    for kind, part in segments(text):
        label = {"action": "ACTION (do it, never say it)", "speech": "SPOKEN ALOUD", "plain": "PLAIN"}[kind]
        parts.append(f"  {label}: {part}")
    return "\n".join(parts)


def actions_in(text: str) -> list[str]:
    return [p for k, p in segments(text) if k == "action"]


def scrub_speech(speech: str, text: str) -> str:
    """Remove anything the player marked as an action from words someone will hear."""
    for act in actions_in(text):
        speech = speech.replace(f"*{act}*", "").replace(act, "")
    return re.sub(r"\s{2,}", " ", speech).strip(" .,;") or ""


def spoken(intent, text: str, others=()) -> str:
    """(f824) The words the character said aloud in this step, decided once for the turn; "" when nothing was said. The reader's
    speech (as the plan's repair scrubbed it); else a marked line's quoted words, or, with none quoted, its plain words read as usual;
    else the whole line (indirect speech is something said). A step that lays hands on someone says only what it quotes: the rest is
    the deed. `others`: the words the line's other steps say (scenes/world.py words_said)."""
    if (getattr(intent, "speech", "") or "").strip():
        return intent.speech
    forced = bool(getattr(intent, "force", False))
    if has_markup(text or ""):
        parts = segments(text)
        quoted = [p for k, p in parts if k == "speech"]
        if quoted or forced:
            return " ".join(p for p in quoted if not carried(p, others))   # (f915) each quoted span said once, by the step that says it
        return " ".join(p for k, p in parts if k == "plain")
    return "" if forced else (text or "")


_SAYS = r"(?:ask|tell|say|greet|thank|address|answer|call to|speak to|talk to|introduce)"
_TOLD_DEED = re.compile(rf"i\s+(?:{_SAYS}|[a-z]+\b.*?(?:,|\band\b|\bthen\b)\s*(?:then\s+)?(?:i\s+)?{_SAYS})\s+"
                        r"(?:the (?!gods?\b|heavens?\b|lord\b|truth\b|day\b)|him\b|her\b|them\b|his\b|their\b|what\b|how\b|if\b|whether\b|where\b|hello\b|good (?:day|morning|evening)\b|[\"“])", re.I)


def told_deed(line: str) -> str:
    """(f1033) A line that tells what the character does to the one they speak to ("I go up to the cook and ask their name"), told of "you"; ""
    for words said aloud, and wherever there is a doubt: it opens on "I", does a thing (engine/actions.py) and asks or tells somebody."""
    from engine import actions
    low = (line or "").replace("’", "'").strip()
    if (not _TOLD_DEED.match(low) or re.search(r"\byou(?:r|rs|rself|'\w+)?\b", re.sub(r"[\"“].*", "", low), re.I)
            or not actions.first_person_action(low, True) and not re.match(rf"i\s+{_SAYS}\b", low, re.I)):
        return ""
    own = {"i": "you", "me": "you", "my": "your", "mine": "yours", "myself": "yourself", "i'm": "you're", "i've": "you've", "i'll": "you'll"}
    head, quote, rest = re.match(r"([^\"“]*)([\"“]?)(.*)", low, re.S).groups()
    told = re.sub(r"\b(?:i'(?:m|ve|ll)|i|me|my|mine|myself)\b", lambda m: own[m[0].lower()], head, flags=re.I)
    return told[:1].upper() + told[1:] + quote + rest


def _words(s: str) -> str:
    return " ".join(re.findall(r"[\w']+", (s or "").lower()))


def carried(span: str, others) -> bool:
    """(f915) Whether another step of the line says this quoted span, whole, in its own words (its stops and case aside)."""
    mine = f" {_words(span)} "
    return mine.strip() != "" and any(mine in f" {_words(w)} " for w in others)


_NAME_SKIP = {"the", "of", "von", "van", "de", "del", "la", "le", "and"}


def hide_names(text: str, npcs, who: str) -> str:
    """Swap the real name of anyone the character `who` has not been told for how they know them (f480: their view), so narration never
    gives it away."""
    if not text:
        return text
    from engine import regard
    for n in npcs:
        if not hasattr(n, "regard") or regard.of(n, who).name_known or not n.name:
            continue
        label = n.label(who)
        parts = [p for p in re.split(r"\s+", n.name.strip()) if len(p) >= 3 and p.lower() not in _NAME_SKIP]
        for token in sorted({n.name.strip(), *parts}, key=len, reverse=True):
            pattern = r"(?<![\w'])" + re.escape(token) + r"(?![\w])"

            def swap(m, label=label):
                start = m.start()
                lead = text_before(m.string, start)
                return label[:1].upper() + label[1:] if lead in ("", ".", "!", "?", '"', "\n") else label
            text = re.sub(pattern, swap, text)
    return text


def text_before(s: str, i: int) -> str:
    """The last non-space character before position i ('' at the start)."""
    j = i - 1
    while j >= 0 and s[j] in " \t":
        j -= 1
    return s[j] if j >= 0 else ""
