"""(c125) Keep the question about an action attached to its occurrence and its viewer."""
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, PrivateAttr

from llm.contracts import (ActionIntent, ActionPlan, CampIntent, EncounterPlan, EncounterStep,
                           IndependentWait, OtherWorldAction, QuarryAction, QuarryWatch)


DIRECTIONS = """
Read the things the player actually does now, in their original order. Exclude a declined or deferred action.
A polite request for time here is a wait now, even if a later decision is mentioned. For wait_source copy the
chosen time phrase exactly, including its modifiers. Leave empty for a time merely mentioned.
For a stationary timed watch copy the entire chosen watch clause into action_source, including its end.
concealment_source quotes an explicit attempt to avoid detection during this deed. Otherwise leave it empty.
For when_the_group_rests, event_source quotes the chosen stopping condition. Otherwise leave it empty.
For a world action: action_source quotes the clause committing to this deed. method records that SAME clause:
pass_time for a wait, observe_from_here for stationary inspection, actively_search for seeking new evidence,
move_or_follow for travel or pursuit, watch_for_an_event for an ongoing vigil, speak for words aloud.
A close examination of evidence already at hand is observe_from_here with stop=check_now. Pursuit seeks a
different position; following the trail to its maker ends on_first_sight.
A condition for ENDING a vigil belongs in stop, not questions. when_the_group_rests means bed down or sleep;
after_the_stated_time means a measured duration. Do not turn either into a second action.
Aloud speech, including to oneself or to the air, is a wider_world talk. Put its exact frame plus words in
utterance.source, its exact content in words, its intended audience in audience (self/public/person), and its
delivery and form. A later silent examination is a separate look. An inscription or a thought is not speech.
For each action, questions lists every distinct detail the player asks to ascertain by observation, in order.
A general examination with no particular detail requested uses [] and reports the available evidence.
Use [] for an ordinary deed. Copy the question or inspection goal exactly into source; subject quotes the thing
being examined, empty if implicit. referent names THAT THING: quarry = hunted animals or people, trail = their
physical signs, camp = occupants/activity/features of this camp, self = a property of the player's own character,
other = unrelated subject. The "I" doing the seeing or hearing is the player, not the thing being examined.
property: visibility = whether the subjects themselves can be seen, including a choice between seeing them and
seeing only their traces. group_size = how many make up the whole group in view. A count conditional on an
unobserved detail is other. tracks = whether physical signs are present or usable; range = how far;
rest = awake or asleep; wounds = current injury; appearance = bodily markings, color, old scars; event = what
happened or caused it; identity = who/what; attention = alertness or being noticed; speech = spoken words;
time_since_finding = elapsed since the player found the sign; elapsed = other time passed;
the age of marks left by an animal concerns their maker's past event. Other covers remaining details.
sense is the sense actually used, time is current/earlier/change, scope is current_group/individual/
previous_group/another_group/unspecified. Separate two requested properties even if asked in one sentence."""


def _explicit_fields(schema: dict) -> None:
    required = schema.setdefault("required", [])
    for name in ("questions", "scope", "method", "action_source", "utterance", "wait_source", "concealment_source", "event_source"):
        if name in schema["properties"] and name not in required:
            required.append(name)
    if "kind" in schema["properties"]:
        # (c125) Gemma selects the ordinary deed before it fills the observation fields of that deed.
        fields = schema["properties"]
        first = ("summary", "subject", "kind", "stop", "purpose", "action_source", "method", "wait_source", "questions", "utterance")
        schema["properties"] = {**{name: fields[name] for name in first if name in fields}, **fields}


class Question(BaseModel):
    model_config = ConfigDict(frozen=True, json_schema_extra=_explicit_fields)
    source: str
    subject: str
    referent: Literal["quarry", "trail", "camp", "self", "other"]
    property: Literal["visibility", "group_size", "tracks", "range", "rest", "wounds", "appearance", "event", "identity",
                    "attention", "speech", "elapsed", "time_since_finding", "other"]
    sense: Literal["sight", "hearing", "scent", "touch", "other"]
    time: Literal["current", "earlier", "change"]
    scope: Literal["current_group", "individual", "previous_group", "another_group", "unspecified"] = "unspecified"


class QuestionFields(BaseModel):
    model_config = ConfigDict(json_schema_extra=_explicit_fields)
    questions: list[Question] = []
    _viewer: str = PrivateAttr(default="")


class Utterance(BaseModel):
    model_config = ConfigDict(frozen=True)
    source: str
    words: str
    audience: Literal["self", "public", "person"]
    delivery: Literal["quiet", "ordinary", "loud"]
    form: Literal["direct", "reported"]


class DecisionFields(QuestionFields):
    method: Literal["observe_from_here", "actively_search", "move_or_follow", "watch_for_an_event", "pass_time",
                    "speak", "other_committed", "mentioned_only"] = "other_committed"
    action_source: str = ""
    concealment_source: str = ""


class SpeechFields(DecisionFields):
    utterance: Utterance | None = None
    _speech_start: int | None = PrivateAttr(default=None)


class ObservedAction(ActionIntent, SpeechFields):
    wait_source: str = ""


class ObservedEncounterStep(EncounterStep, SpeechFields):
    wait_source: str = ""


class WatchChoice(BaseModel):
    model_config = ConfigDict(frozen=True)
    input_index: int
    start: int
    source: str
    duration_source: str
    duration_input: int
    concealment_source: str
    until_rest: bool
    quarry: bool

    def occurrence(self):
        # (c126) Reader quotations may include the pronoun and punctuation around the same physical deed.
        opener = re.match(r"(?:i|we)\s+", self.source, re.I)
        offset = opener.end() if opener else 0
        return self.input_index, self.start + offset, self.source[offset:].rstrip(" .!?,;").casefold()

    def effects(self):
        duration = re.sub(r"^for\s+", "", self.duration_source.strip(" .!?").casefold())
        return self.occurrence(), self.duration_input, duration, self.until_rest, self.quarry, self.concealment_source.casefold()


class AttentiveStep(ObservedEncounterStep):
    approach: Literal["attentive_watch"] = "attentive_watch"
    choice: WatchChoice
    _place: str = PrivateAttr(default="")
    _subjects: tuple[str, ...] = PrivateAttr(default=())
    _trail: bool = PrivateAttr(default=False)
    _person: bool = PrivateAttr(default=False)


def repeated_watch(watch, line, subjects):
    # (c172) An independently confirmed repeat carries the earlier watch's method and its actual interval.
    choice = WatchChoice(input_index=0, start=0, source=line, duration_input=0, **watch)
    step = AttentiveStep(kind="look", choice=choice, summary=line, action_source=line, method="observe_from_here")
    step._quarry_subjects = subjects
    return step


class ObservedActionPlan(ActionPlan):
    actions: list[ObservedAction]


class ObservedCampIntent(QuestionFields, CampIntent):
    pass


class ObservedQuarryWatch(QuarryWatch, DecisionFields):
    wait_source: str = ""
    event_source: str = ""


class ObservedQuarryAction(QuarryAction, DecisionFields):
    pass


class ObservedIndependentWait(IndependentWait, DecisionFields):
    wait_source: str = ""


class ObservedOtherAction(OtherWorldAction, SpeechFields):
    wait_source: str = ""


class ObservedEncounterPlan(EncounterPlan):
    actions: list[ObservedQuarryWatch | ObservedQuarryAction | ObservedIndependentWait | ObservedOtherAction]


def _span(line: str, words: str) -> str:
    words = words.strip()
    if words:
        left = r"(?<!\w)" if words[0].isalnum() else ""
        right = r"(?!\w)" if words[-1].isalnum() else ""
        match = re.search(left + re.escape(words) + right, line, re.IGNORECASE)
        if match:
            return match.group()
    return ""


_NEXT_CLAUSE = re.compile(r"\b(?:but|then|and(?=\s+(?:if|unless|i|we)\b))\s+", re.I)
_WITHHELD = r"(?:never|(?:do|did|will|would|could|can) not|(?:do|did|wo|would|could|ca)n't|cannot)"
_UNCOMMITTED = re.compile(
    rf"\b(?:i|we)\s+(?:might|would|could|{_WITHHELD})\b|"
    rf"\b(?:might|would|could|can|should)\s+(?:i|we)\b|\b{_WITHHELD}\s*$", re.I)
_CONDITION = re.compile(r"\b(?:if|unless|provided that)\b", re.I)
_INQUIRY = re.compile(r"\b(?:see|hear|learn|check|tell|determine|notice|discover|find out)\s+if\b", re.I)


def _deed_spans(line, source, after):
    from engine import addressing
    target = _span(line, source)
    if not target:
        return
    normalized = line.replace(addressing.APOS, "'")
    offset = 0
    for part, quoted in addressing.parts(line):
        pos = normalized.find(part, offset)
        offset = pos + len(part)
        if quoted or offset <= after:
            continue
        for match in re.finditer(re.escape(target.replace(addressing.APOS, "'")), part, re.I):
            start = pos + match.start()
            # (c126) A modifier can govern this occurrence from either side of the reader's quotation.
            opener = _NEXT_CLAUSE.match(part, match.start(), match.end())
            deed_start = opener.end() if opener else match.start()
            if start < after or _NEXT_CLAUSE.search(part, deed_start, match.end()):
                continue
            clause_start = 0
            for split in _NEXT_CLAUSE.finditer(part, 0, deed_start):
                before = part[clause_start:split.start()]
                if split[0].strip().casefold() != "then" or not _CONDITION.search(_INQUIRY.sub("", before)):
                    clause_start = split.end()
            prefix = part[clause_start:deed_start]
            suffix = _NEXT_CLAUSE.split(part[match.end():], maxsplit=1)[0]
            governed = part[clause_start:match.end()]
            if _UNCOMMITTED.search(prefix) or _UNCOMMITTED.search(governed):
                continue
            if _CONDITION.search(_INQUIRY.sub("", governed + suffix)):
                continue
            if any(q.start() <= match.start() and match.end() <= q.end()
                   for q in re.finditer(r"(?<!\w)'[^']+'(?!\w)|‘[^’]+’", part)):
                continue
            yield start, line[start:start + len(target)]


_END = r"\b(?:until|till|when|once|as soon as)\s+"
_REST = (r"(?:rests?|resting|asleep|sleep(?:s|ing)?|slumber(?:s|ing)?|doz(?:e|es|ing)(?: off)?|"
         r"(?:beds?|bedding|lies?|lying|lays?|settles?|settling) down|(?:falls?|fallen) asleep|(?:go|goes|gone) to sleep)")
_HIDING = re.compile(r"\b(?:hide|hiding|hidden|conceal(?:ed|ing)?|undetected|unnoticed|unseen|stealthily|"
                     r"out of (?:their |its |his |her )?(?:sight|view)|avoid(?:ing)? detection|"
                     r"without being (?:seen|noticed|detected))\b", re.I)


def _rest_slot(deed, selection, quarry):
    from engine import quests
    span = _span(deed, selection)
    if not span or not quarry:
        return False
    names = "|".join(re.escape(n) for n in (quarry, quests.plural(quarry)))
    group = rf"(?:they|it|he|she|(?:the |my |those |these )?(?:quarry|herd|pack|group|creatures?|animals?|{names}))"
    ending = rf"{_END}{group}\s+(?:all\s+)?(?:(?:are|is|have|has|start to|starts to|begin to|begins to)\s+)?{_REST}"
    # (c126) Match the whole stopping clause so a sleeping animal mentioned in another event cannot end the watch.
    for match in re.finditer(ending + r"\b(?: for (?:the )?(?:night|day))?\s*(?=[.!?,;]|$)", deed, re.I):
        if _span(match.group(), span.strip(" .!?")) and re.search(_REST, span, re.I):
            return True
    return False


def _concealment_slot(deed, selection):
    span = _span(deed, selection)
    manner = _HIDING.search(span)
    if not manner:
        return ""
    at = deed.index(span) + manner.start()
    prefix = deed[:at].replace("’", "'")
    actor_frame = (r"(?:^|[,;]\s*|\b(?:while|and|by|to)\s+)(?:(?:i|we)\s+)?"
                   r"(?:(?:stay|staying|keep|keeping|remain|remaining|try to|trying to)\s+)?(?:myself\s+|ourselves\s+)?$")
    if re.search(actor_frame, prefix, re.I) or (manner[0].lower().startswith("without being") and at > 0):
        return span
    return ""


_STATIONARY = re.compile(
    r"^\s*(?:(?:i|we)\s+)?(?:(?:keep|stand|sit|remain|stay)\s+(?:still|motionless|put|here|in place|where (?:i am|we are))\b|"
    r"hold\s+(?:my|our|this|the)\s+(?:position|ground)\b|"
    r"(?:watch|look|listen|observe|study|inspect|examine)\b[^.!?;]*\b(?:from here|from (?:my|our|this) (?:spot|position)|without moving)\b)", re.I)
_CAPABILITY = re.compile(r"^\s*(?:(?:can|could|may|might|should)\s+(?:i|we)\b|(?:am i|are we)\s+able\b|"
                         r"(?:is|would)\s+it\s+(?:be\s+)?(?:still\s+)?possible\b)", re.I)


def _capability_source(line, source):
    from engine import addressing
    if not source:
        return ""
    frames = [part for part, quoted in addressing.parts(line) if not quoted and _span(part, source)]
    return frames[0] if frames and all(_CAPABILITY.match(part) for part in frames) else ""


def _watch_choice(action, inputs, cursor, quarry_name):
    from engine import clock
    end = getattr(action, "stop", "")
    timed = getattr(action, "wait_source", "")
    stationary = action.kind == "observe_the_group_from_here" or action.method == "observe_from_here" or (
        action.kind in ("observe_the_group_from_here", "look", "wait") and action.method == "watch_for_an_event")
    if action.kind in ("follow_the_groups_tracks", "shadow_the_group", "search", "move") and _STATIONARY.match(action.action_source):
        stationary = True
    if not stationary or not (timed or end in ("after_the_stated_time", "when_the_group_rests")):
        return None
    quarry = getattr(action, "subject", "") == "current_quarry"
    for index, line in enumerate(inputs):
        for at, source in _deed_spans(line, action.action_source, cursor.get(index, 0)):
            duration = clock.wait_source(source, timed)
            duration_input = index
            # (c126) An amended length in a direct clarification supersedes the first value.
            if index == 0 and len(inputs) == 2 and clock.backs(inputs[1]) == "length":
                duration_input = 1
                duration = clock.wait_source(inputs[1], timed)
                if duration.strip().casefold() != inputs[1].strip(" .!?").casefold():
                    continue
            until_rest = end == "when_the_group_rests"
            if until_rest and not (quarry and _rest_slot(source, getattr(action, "event_source", ""), quarry_name)):
                continue
            concealment = _concealment_slot(source, action.concealment_source)
            if action.concealment_source and not concealment:
                continue
            if not (duration or until_rest):
                continue
            cursor[index] = at + len(source)
            return WatchChoice(input_index=index, start=at, source=source, duration_source=duration,
                               duration_input=duration_input, concealment_source=concealment,
                               until_rest=until_rest, quarry=quarry)
    return False


def authorized_steps(read, line: str, *, inputs=None, quarry=""):
    from engine.actions import QUARRY_ACTIONS
    steps = []
    cursor = {}
    for action in read.actions:
        if action.method == "mentioned_only":
            continue
        previous = steps[-1] if steps and isinstance(steps[-1], AttentiveStep) else None
        source = _span(line, action.action_source)
        capability = (action.kind in QUARRY_ACTIONS or action.kind in ("search", "move", "ability", "look")) and _capability_source(line, source)
        if capability:
            # (c126) Asking about a possible deed can earn information at this position, never an attempt at the deed.
            if not action.questions or not any(_span(capability, q.source) for q in action.questions):
                return []
            if previous and line.casefold().count(source.casefold()) == 1:
                previous.questions = list(dict.fromkeys([*previous.questions, *action.questions]))
                continue
        choice = None if capability else _watch_choice(action, inputs or (line,), cursor, quarry)
        if choice is False:
            duplicate = _watch_choice(action, inputs or (line,), {}, quarry) if previous else None
            if duplicate and duplicate.effects() == previous.choice.effects():
                previous.questions = list(dict.fromkeys([*previous.questions, *action.questions]))
                continue
            return []
        if choice:
            steps.append(AttentiveStep(kind="look", choice=choice, summary=choice.source,
                                       action_source=choice.source, method="observe_from_here",
                                       wait_source=choice.duration_source, questions=action.questions))
            continue
        if (source and steps and steps[-1].kind == "search" and steps[-1].method == "actively_search"
                and steps[-1].action_source == source and line.casefold().count(source.casefold()) == 1
                and action.method == "observe_from_here" and not getattr(action, "utterance", None)):
            steps[-1].questions = list(dict.fromkeys([*steps[-1].questions, *action.questions]))
            continue
        if (previous and source and not getattr(action, "utterance", None) and not getattr(action, "speech", "")
                and action.kind in ("look", "observe_the_group_from_here") and line.casefold().count(source.casefold()) == 1):
            # (c126) An extra reading of a watch or its attached questions cannot spend a second action.
            original = (inputs or (line,))[previous.choice.input_index]
            at = original.casefold().find(source.casefold())
            same_deed = (at >= 0 and action.method == "observe_from_here"
                         and previous.choice.model_copy(update={"start": at, "source": source}).occurrence() == previous.choice.occurrence())
            requested = [q.source for q in previous.questions]
            same_questions = source in requested or source == " ".join(requested)
            if same_deed or same_questions and action.method in ("observe_from_here", "speak"):
                previous.questions = list(dict.fromkeys([*previous.questions, *action.questions]))
                continue
        requested = any(_span(line, q.source) for q in action.questions)
        immediate = capability or getattr(action, "stop", "") == "check_now" and requested
        if (action.method == "observe_from_here" or immediate) and (source or requested):
            if capability or action.kind in QUARRY_ACTIONS or action.kind in ("wait", "look", "search", "move"):
                fields = dict(summary=source or action.summary, action_source=source,
                              method="observe_from_here", questions=action.questions)
                about_quarry = getattr(action, "subject", "") == "current_quarry" or any(q.referent in ("quarry", "trail") for q in action.questions)
                if isinstance(read, EncounterPlan) and about_quarry:
                    action = ObservedQuarryWatch(kind="observe_the_group_from_here", stop="check_now",
                                                 subject="current_quarry", **fields)
                elif isinstance(read, EncounterPlan):
                    action = ObservedOtherAction(kind="look", subject="wider_world", **fields)
                else:
                    action = ObservedAction(kind="look", **fields)
        steps.append(action)
    return steps


def _bind_search(step, deed, questions):
    # (c126) Finding the object of a search fulfills a deed. Only a separate request for information earns an answer.
    requested = re.search(r"\bfor\s+(.+)", deed, re.I)
    obj = requested[1] if requested else deed
    split = re.split(r"\s+(?:in order to|to|so that|so (?:I|we) can)\s+", obj, maxsplit=1, flags=re.I)
    sought = split[0].strip(" .!?")
    purpose = split[1].strip(" .!?") if len(split) > 1 else ""
    subjects = {q.subject for q in questions if q.referent in ("quarry", "trail") and _span(sought, q.subject)}
    if not step.seek and len(subjects) == 1:
        step.seek = subjects.pop()
    inquiry = r"\b(?:whether|if|who|whose|what|where|when|why|which|how|check|determine|establish|identify|measure|estimate|count|compare|verify|assess|tell)\b"
    kept = []
    for q in questions:
        phrase = q.source.rstrip(" .!?").casefold()
        same_target = phrase == sought.casefold() or (
            requested and deed.casefold().startswith(phrase) and _span(phrase, "for") and
            not q.source.endswith("?") and not re.search(inquiry, phrase, re.I))
        if (same_target and q.referent in ("quarry", "trail") and q.property in ("identity", "visibility", "tracks")
                and not re.search(inquiry, sought, re.I)):
            continue
        if purpose and _span(purpose, q.source.strip(" .!?")) and not re.search(inquiry, purpose, re.I):
            continue
        kept.append(q)
    return kept


_TRACE_ORIGIN = re.compile(
    r"(?:who|(?:what|which)(?: (?:kind|sort|type) of)?(?: (?:animals?|beasts?|creatures?|people|person))?)"
    r"\s+(?:made|left|created|produced)\s+(?:them|it|(?:(?:the|those|these|this|that)\s+)?"
    r"(?:tracks?|prints?|footprints?|hoofprints?|pawprints?|signs?|trail|spoor))\s*[.!?]*", re.I)


def bind(step, viewer: str, line: str, *, quarry="", bestiary=()):
    if isinstance(step, QuestionFields):
        kept = []
        deed = _span(line, getattr(step, "action_source", ""))
        for q in step.questions:
            source = _span(line, q.source)
            if not source:
                continue
            subject = _span(source, q.subject) or _span(deed, q.subject)
            update = {"source": source, "subject": subject}
            # (c126) A followed sign supplies the target of an explicit inquiry about its maker.
            origin = (quarry and isinstance(step, ObservedEncounterStep) and step.kind == "search" and step.method == "move_or_follow"
                      and q.property == "identity" and q.scope in ("current_group", "unspecified")
                      and (q.referent in ("quarry", "trail") or q.subject.casefold() == "current_quarry" and q.scope == "current_group")
                      and _span(deed, source) and _TRACE_ORIGIN.fullmatch(source.strip()))
            if origin or q.subject and not subject:
                # (c125) A typed encounter reference can stand for an implicit subject only in this unambiguous deed.
                from engine import phantoms
                current = (quarry and deed and isinstance(step, ObservedEncounterStep) and
                           q.referent in ("quarry", "trail") and q.scope in ("current_group", "individual") and
                           (q.subject.casefold() in ("current_quarry", quarry.casefold()) or
                            q.referent == "trail" and q.subject.casefold() == "trail" and
                            re.search(r"\b(?:tracks?|prints?|signs?|trail|spoor)\b", source, re.I)))
                another = any(name.casefold() != quarry.casefold() for name in phantoms.named(line, bestiary, strict=False))
                finding = (isinstance(step, AttentiveStep) and step._viewer in ("", viewer) and quarry
                           and q.referent == "self" and q.property == "time_since_finding" and q.scope == "current_group"
                           and q.subject.casefold() == "current_quarry" and re.search(
                               r"\b(?:find|found|finding|discover(?:ed|ing)?)\s+((?:these|this|the)\s+(?:tracks?|prints?|signs?|trail|spoor))\b", source, re.I))
                if finding and not another:
                    update.update(referent="trail", subject=finding[1])
                elif origin and not another:
                    update["referent"] = "trail"
                elif not current or another:
                    update.update(referent="other", scope="unspecified")
            grounded = q.model_copy(update=update)
            if grounded not in kept:
                kept.append(grounded)
        searching = getattr(step, "kind", "") == "search" and getattr(step, "method", "") == "actively_search"
        step.questions = _bind_search(step, deed, kept) if searching and deed else kept
        step._viewer = viewer
        if hasattr(step, "wait_source"):
            from engine import clock
            step.wait_source = clock.wait_source(line, step.wait_source)
    return step


def questions_for(step, viewer: str) -> tuple[Question, ...]:
    if viewer and isinstance(step, QuestionFields) and step._viewer == viewer:
        return tuple(step.questions)
    return ()


def utterance_for(step, viewer: str) -> Utterance | None:
    if viewer and isinstance(step, SpeechFields) and step._viewer == viewer and step._speech_start is not None:
        return step.utterance
    return None


def unaddressed(step, viewer: str) -> Utterance | None:
    voice = utterance_for(step, viewer)
    if voice and voice.audience in ("self", "public") and not step.force and not step.checks:
        return voice
    return None


def _speech_frames(line: str, voice):
    frame = _span(line, voice.source)
    if not frame or not voice.words.strip():
        return
    quoted = r"(?:\"%s\"|'%s'|“%s”|‘%s’)" % ((re.escape(voice.words),) * 4)
    if _span(frame, voice.words):
        pattern = re.escape(frame)
    else:
        # (c125) A separately copied frame and quotation must touch in the original occurrence.
        join = r"[\s,:]*"
        pattern = f"(?:{re.escape(frame)}{join}{quoted}|{quoted}{join}{re.escape(frame)})"
    for match in re.finditer(pattern, line, re.I):
        actual = match.group()
        words = _span(actual, voice.words)
        if not words or actual == words and (voice.audience != "person" or voice.form == "reported"):
            continue
        form = "direct" if re.search(quoted, actual, re.I) else voice.form
        yield match.start() + actual.casefold().index(words.casefold()), voice.model_copy(update={"source":actual, "words":words, "form":form})


def bind_actions(steps, viewer: str, line: str, *, quarry="", bestiary=()):
    used = set()
    kept = []
    for step in steps:
        bind(step, viewer, line, quarry=quarry, bestiary=bestiary)
        if step.kind == "talk":
            for start, voice in _speech_frames(line, step.utterance) if step.utterance else ():
                if start not in used:
                    used.add(start)
                    step._speech_start = start
                    step.speech = voice.words
                    step.utterance = voice
                    if voice.audience in ("self", "public"):
                        step.target = ""
                    break
            else:
                if not step.force or not _span(line, step.action_source):
                    continue
                step.speech = ""
        kept.append(step)
    return kept
