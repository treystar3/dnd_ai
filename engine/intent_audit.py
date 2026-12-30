"""The intent audit gate. The interpreter reads what the player typed into a plan; before the engine acts on it, the plan passes three layers.

1. invariants - cheap, always on, no model: drop duplicates, and mark steps that name someone who isn't here or an ability the player doesn't have.
2. risk flags - decide whether the plan looks risky enough to be worth a second opinion (several steps, an 'other', money words, an invalid step,
   a common verb with no matching step, a purchase the player never mentioned). A calm plan skips the audit and costs nothing.
3. the audit - two independent readings compared. The model first says in one sentence what the player wants (seeing only their words and the
   scene, not the plan), then is asked whether that matches a plain-English description of the plan. If not it proposes a new plan,
   which goes back through the invariants. If the proposal is still invalid, the player is asked to put it another way.

The model never decides facts (who is here, what exists); the engine does. This module has no model code: the three model calls are handed in."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Protocol

from engine.actions import TARGETED                  # the kinds aimed at someone who must be here: declared with the action (engine/actions.py)
from engine.actions import VERB_KINDS as _TABLE_VERBS
MONEY = re.compile(r"\b(gold|silver|copper|coins?|fee|pay|paid|price|cost|costs|owe|bribe|tip)\b|\d+\s*(g|s|c)\b")

# the verbs each kind of action declares (engine/actions.py): a verb in the text should show up as one of its kinds in the plan
VERB_KINDS: dict[str, tuple[str, ...]] = dict(_TABLE_VERBS)
VERB_KINDS["board"] = VERB_KINDS.get("board", ()) + ("move",)            # "board the ferry" is a move
# thefts and acts of force the plan might not show (words come from data/rules/law.yaml)
from engine import law as _law
for _w in _law.L["words"]["steal"]:
    VERB_KINDS.setdefault(_w, ("steal",))
for _w in _law.L["words"]["unlock"]:
    VERB_KINDS.setdefault(_w, ("unlock", "steal"))
FORCE_WORDS = set(_law.L["words"]["force"])
from engine import actions as _actions
TAKES = frozenset(a.kind for a in _actions.ACTIONS if a.takes)     # (f845) declared on the action table: a step that takes coin or goods
NO_STANDS = "the audit's no stands"                  # (f845) the reasons a count searches for
REPEATED = "the second reading repeated the first"
ADDS = "the second reading kept what the plan takes and added what the line asks for"   # (f845) a reason a count searches for


def taking(plan: list, sit=None) -> list[tuple]:
    """(f845) The steps of a plan that take coin or goods, as what they take: kind, the thing as the engine resolves it (sit.resolve:
    the ware a purchase would buy, the loot a theft would reach for), else the step's own words, and the count."""
    norm = lambda v: " ".join(str(v or "").lower().split())
    out = []
    for s in plan:
        if s.kind in TAKES:
            got = sit.resolve(s) if sit is not None and callable(getattr(sit, "resolve", None)) else None
            out.append((s.kind, got if got is not None else (norm(s.target), norm(s.ware or s.item)), max(1, int(s.count or 1))))
    return out


def adds_only(plan: list, proposal: list) -> bool:
    """(f845) The proposal is the plan's own steps, by alike, and more: what it adds is all it changes."""
    rest = list(proposal)
    for s in plan:
        i = next((i for i, p in enumerate(rest) if alike(s, p)), None)
        if i is None:
            return False
        rest.pop(i)
    return bool(rest)


def keeps_taking(plan: list, proposal: list, sit=None) -> bool:
    """(f845) The proposal keeps every taking of the plan: the same kind and thing, at the same count or more."""
    now = taking(proposal, sit)
    return bool(taking(plan, sit)) and all(any(k == k2 and t == t2 and c2 >= c for k2, t2, c2 in now) for k, t, c in taking(plan, sit))


class RepairFault(RuntimeError):
    """(f845) The world's repairs threw on the audit's second reading: the game's fault, never the model's, so audit() lets it through."""


@dataclass
class Situation:
    """What the engine knows is true right now. Only facts, nothing the model said."""
    present: dict[str, str] = field(default_factory=dict)     # id -> label of people here
    abilities: dict[str, str] = field(default_factory=dict)   # id -> name of usable abilities
    place: str = ""
    partner: str = ""
    wildlife: bool = False
    workers: set[str] = field(default_factory=set)            # ids of people here with a work offer standing
    lines: list[str] = field(default_factory=list)            # plain scene facts shown to the model
    people_at: object = None                                  # (f384) place -> the ids, names and roles of who is found there, or None
    hunts: object = None                                      # (f698) target -> whether it names a creature this place holds, or None
    game: object = None                                       # (f1087) (search, line) -> whether it is a hunt: for a creature or its tracks, in a wild place
    calls: object = None                                      # (f1087) line -> whether it calls on someone here by name or trade
    resolve: object = None                                    # (f845) step -> what a taking step takes, as the engine resolves it, or None
    withheld: tuple[str, ...] = ()                            # (c159) The audit compares the player's words with the entire reading.
    option_line: object = None                                # (c210) (step, cut) -> the scene option a step selects, in plain words, or ""

    def knows_target(self, target: str) -> bool:
        t = target.strip().lower()
        return not t or t in self.present or (t == "wildlife" and self.wildlife)

    def found_at(self, place: str, target: str) -> bool:
        """(f384) Is the one a step is aimed at found where an earlier step of the plan takes the player?"""
        return bool(self.people_at and place and target) and target.strip().lower() in self.people_at(place)


class AuditAsk(Protocol):
    def meaning(self, text: str, sit: Situation) -> str: ...
    def compare(self, text: str, meaning: str, described: str, risk: list[str]) -> tuple[bool, str]: ...
    def propose(self, text: str, hint: str) -> list: ...


@dataclass
class Result:
    status: str                       # skipped | unchanged | changed | failed | unsure (f332: flagged, and the audit could not be made) | repeated (f845)
    plan: list
    reason: str = ""
    risk: list[str] = field(default_factory=list)
    meaning: str = ""
    described: str = ""
    verdict: str = ""
    dropped: list = field(default_factory=list)   # (f707) the audit's own unasked additions, dropped
    calls: int = 0
    read: list | None = None                      # (f845) the last second reading as the reader gave it, before the world's repairs


def _key(step) -> tuple:
    """What makes two steps the same step. (f420) An improvised act is nothing but its summary, so for 'other' the summary counts:
    without it, the audit's own corrected reading ("attempts to grow wings and fly away") compared equal to the joke it replaced and
    was thrown away, and two improvised acts in one line were merged into one."""
    d = step.model_dump(exclude={"summary", "mark", "checks", "looks_for"})
    if getattr(step, "_speech_start", None) is not None:
        d["utterance_start"] = step._speech_start  # (c125) Two identical lines may belong to different occurrences.
    if step.kind == "other":
        d["summary"] = " ".join(re.sub(r"[^a-z0-9' ]+", " ", (step.summary or "").lower()).split())
    return tuple(sorted((k, str(v)) for k, v in d.items()))


def _sought(step) -> str:
    """(f1052) What a look is for. The slot on any other deed says nothing: no other deed reads it."""
    return " ".join((getattr(step, "looks_for", "") or "").lower().split()) if step.kind == "look" else ""


def alike(a, b) -> bool:
    """(f1052) Two readings of one step: the same step, and for a look the same thing, one's words all among the other's ("the knife",
    "my old knife"). An empty slot filled, or a thing with another word in its place ("the red door", "the red book"), is a correction."""
    from engine.holding import words
    if _key(a) != _key(b):
        return False
    mine, theirs = words(_sought(a)), words(_sought(b))
    return _sought(a) == _sought(b) or bool(mine and theirs) and (mine <= theirs or theirs <= mine)


def same(plan: list, proposal: list) -> bool:
    """(f1052) A second reading that is the first again, step by step."""
    return len(plan) == len(proposal) and all(map(alike, plan, proposal))


def problems(plan: list, sit: Situation) -> list[str]:
    """Things that cannot be true in the scene as it is, one line each."""
    out = []
    there = ""                                                # (f384) where an earlier step walks to: "go to the hall and hand it to the clerk"
    for i, s in enumerate(plan, 1):
        if s.kind == "move" and getattr(s, "destination", ""):
            there = s.destination
        if s.kind in TARGETED and s.target and not sit.knows_target(s.target) and not sit.found_at(there, s.target) \
                and not (s.kind in ("attack", "ability") and sit.hunts and sit.hunts(s.target)):    # (f698) gone looking for (f449)
            out.append(f"step {i} ({s.kind}) is aimed at '{s.target}', who is not here")
        if s.kind == "ability" and s.ability and sit.abilities and s.ability.strip().lower() not in sit.abilities:
            out.append(f"step {i} uses ability '{s.ability}', which the player does not have")
    return out


def _content(s: str) -> set[str]:
    from engine.inventory import _stem
    return {_stem(w) for w in re.findall(r"[a-z]+", (s or "").lower()) if len(w) >= 4}


def _own(s, sit: Situation) -> set[str]:
    """A step's own words: what it names, never the model's summary."""
    own = " ".join(str(getattr(s, f, "") or "") for f in ("item", "ware", "destination", "wait_until"))
    return _content(own + " " + sit.present.get((s.target or "").lower(), s.target or ""))


def surplus(plan: list, proposal: list) -> list:
    """(f699) The steps of a longer correction that set no step of the first reading right: each first step is paired with the same
    step, else one of its kind, else the next left in order; what is left over was added."""
    left, extra = list(range(len(plan))), []
    rest = list(proposal)
    for match in (alike, lambda p, f: p.kind == f.kind, lambda p, f: True):
        for p in list(rest):
            i = next((i for i in left if match(p, plan[i])), None)
            if i is not None:
                left.remove(i)
                rest.remove(p)
    return [p for p in proposal if any(p is r for r in rest)]


def unasked(text: str, plan: list, proposal: list, sit: Situation) -> list[tuple]:
    """(f699) What a longer correction adds that the player's own words do not ask for, as (step, why, invented) triples, invented when
    the step names nothing of the line at all (f707: the audit's own, dropped; one that names the line is asked back). An added step stands when
    it is of a kind the first reading holds and names a word of the line no other step claims ("the bear hunt" beside the wolf's and the
    boar's), or is one the action table lets the audit add (a wait), asked for by that action's own words in the line and the only one
    of its kind. Never a new kind of deed, never the same deed again on a word already used. (f1052) What a look is for is a word of its
    own against the other looks alone: to look for a thing and then use it is two deeds."""
    from engine.actions import BY_KIND
    kinds, said, low = {s.kind for s in plan}, _content(text), (text or "").lower()
    out = []
    for s in surplus(plan, proposal):
        what = s.summary or s.kind
        act = BY_KIND.get(s.kind)
        claimed = set().union(*(_own(p, sit) for p in proposal if p is not s))
        looked = _content(_sought(s)).difference(*(_content(_sought(p)) for p in proposal if p is not s))
        invented = not (((_own(s, sit) - claimed) | looked) & said)
        if s.kind not in kinds:
            asked = act is not None and act.audit_adds and any(re.search(rf"\b{re.escape(w)}\w*\b", low) for w in act.verbs + act.words)
            if not asked or sum(1 for p in proposal if p.kind == s.kind) > 1:
                out.append((s, f"'{what}' is a deed the first reading did not hold; only steps the player's own words ask for may be added", invented))
            continue
        if act is not None and act.audit_adds:
            out.append((s, f"'{what}' is a second {s.kind}; the player's words ask for one", invented))
            continue
        if invented:
            out.append((s, f"'{what}' adds what the player's words never name; only steps their own words ask for may be added", True))
    return out


def fix(plan: list) -> list:
    """Drop exact repeats, an 'other' that only restates another step, and a later step with nothing of its own (no target, item,
    ware, words...) whose summary is an earlier step's summary word for word ("I put 2 silver in the tithe box" as a give and again
    as a pray)."""
    seen, out = set(), []
    for s in plan:
        k = (_key(s), _sought(s))                          # (f1052) two things looked for are two looks
        if k in seen:
            continue
        seen.add(k)
        out.append(s)
    said = {re.sub(r"\W+", " ", s.summary.lower()).strip() for s in out if s.kind != "other" and s.summary.strip()}
    kept = [s for s in out if not (s.kind == "other" and re.sub(r"\W+", " ", s.summary.lower()).strip() in said)]
    bare = lambda s: not any(getattr(s, f, "") for f in ("destination", "target", "speech", "seek", "ware", "ability", "item")) and not _sought(s)
    told, final = set(), []
    for s in kept:
        summary = re.sub(r"\W+", " ", s.summary.lower()).strip()
        if summary and summary in told and bare(s) and not getattr(s, "choice", None):
            continue
        told.add(summary)
        final.append(s)
    return final or kept or out


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", text.lower()) if len(w) >= 3}


def _mentions(text: str, *names: str) -> bool:
    """Does the text mention any word of these names (by its first four letters, so 'rations' meets 'ration')?"""
    stems = {w[:4] for n in names for w in re.findall(r"[a-z]+", n.lower().replace("_", " ")) if len(w) >= 3}
    return bool(stems) and any(w[:4] in stems for w in _words(text))


def party_proposal(plan: list) -> bool:
    """(f420) "Gallen, let's head for the guild hall" read as a word to the companion and the walk it names is one thing said and done,
    not two intents to check: the audit flagged it, asked again, and the walk was lost."""
    from engine import actions
    if len(plan) != 2:
        return False
    talk = next((a for a in plan if a.kind == "talk" and str(a.target).startswith("hire:")), None)
    deed = next((a for a in plan if a.kind in ("move", "search", "explore")), None)
    if talk is None or deed is None:
        return False
    words = actions.BY_KIND[deed.kind].verbs + actions.BY_KIND[deed.kind].words + ("let's", "lets", "head", "make our way", "look for", "hunt")
    low = (talk.speech or "").lower()
    return any(re.search(r"\b" + re.escape(w) + r"\b", low) for w in words)


YOU = {"you", "your", "yours", "yourself", "yourselves"}


def asked_and_looked(text: str, plan: list, sit: Situation) -> bool:
    """(f1087) "Any tracks?" read as the question and as the hunt that answers it: one line read two ways, not two intents to check. The
    audit took the search for a deed nobody asked for, and nothing was looked for. Only a line that asks and tells no deed, all of it the
    talk's own words; a question put to someone, by name or as "you", is theirs to answer, and is checked as before."""
    from engine import addressing, questions
    talk, search = (next((a for a in plan if a.kind == kind), None) for kind in ("talk", "search"))
    if len(plan) != 2 or talk is None or search is None or talk.force or search.force:
        return False
    typed, said = ([" ".join(c.lower().split()) for c in addressing.clauses(t)] for t in (text, talk.speech))
    return bool(said) and typed == said and all(map(questions.marked, said)) and not _words(talk.speech) & YOU \
        and not any(questions.own_deed_in(c.replace("?", ".")) for c in said) \
        and bool(sit.game and sit.game(search, text)) and not (sit.calls and sit.calls(text))


def risk_flags(text: str, plan: list, sit: Situation) -> list[str]:
    flags = []
    low = text.lower()
    kinds = {s.kind for s in plan}
    if len(plan) >= 2 and not party_proposal(plan) and not asked_and_looked(text, plan, sit):
        flags.append("multi_intent")
    if "other" in kinds:
        flags.append("other_intent")
    if MONEY.search(low) and kinds & {"buy", "sell", "give", "talk", "other", "work", "commission"}:
        flags.append("money_context")
    if problems(plan, sit):
        flags.append("invalid_step")
    if "work" in kinds and not sit.workers and MONEY.search(low):
        flags.append("work_without_offer")
    words = _words(low)
    if words & FORCE_WORDS and not any(getattr(s, "force", False) for s in plan) and "attack" not in kinds:
        flags.append("unmarked_force")
    for verb, ok in VERB_KINDS.items():
        if verb in words and not kinds & set(ok):
            flags.append(f"unmatched_verb:{verb}")
            break
    for s in plan:
        if s.kind == "buy" and (s.ware or s.item) and not _mentions(f"{text} {s.summary}", s.ware, s.item) \
                and not words & {"sleep", "room", "eat", "meal", "drink", "food", "bed", "stay", "night", "lodging"}:
            flags.append("unmentioned_buy")
            break
    return flags


def sees_whole_plan() -> bool:
    """(f843) The key (interpret.yaml audit_sees_whole_plan): on, the audit is shown a step's speech and summary uncut."""
    from engine import candidates
    return bool(candidates.I.get("audit_sees_whole_plan"))


def describe(plan: list, sit: Situation, whole: bool | None = None) -> str:
    """The plan as plain English, so a model can compare it with what the player meant."""
    whole = sees_whole_plan() if whole is None else whole
    cut = (lambda v: v) if whole else (lambda v: v[:80])
    parts = []
    summaries = {}
    for i, s in enumerate(plan, 1):
        who = sit.present.get(s.target, s.target)
        bits = [s.kind.replace("_", " ")]
        option = sit.option_line(s, cut) if sit.option_line is not None else ""
        if option:                                   # (c210) a selected option is shown as what it will do, its holder named in it
            bits, who = [option], ""
        if mode := getattr(s, "approach", ""):
            from engine.actions import QUARRY_ACTIONS, QUARRY_STOPS
            if mode == "attentive_watch":
                choice = s.choice
                bits.append("watch from the same position")
                if choice.duration_source:
                    bits.append(f"for the stated interval '{choice.duration_source}'")
                if choice.until_rest:
                    bits.append("until the quarry rests")
                if choice.concealment_source:
                    bits.append(f"using concealment '{choice.concealment_source}'")
            elif mode == "await_rest":
                bits.append("stay hidden watching until " + QUARRY_STOPS["when_the_group_rests"])
            else:
                bits.extend(description.split(";")[0] for _, operation, description in QUARRY_ACTIONS.values() if operation == mode)
        if who:
            bits.append(f"aimed at {who}")
        for label, v in (("item", s.item), ("ware", s.ware), ("ability", s.ability), ("destination", s.destination)):
            if v:
                bits.append(f"{label} '{v}'")
        if getattr(s, "force", False):
            bits.append("using physical force")
        if s.speech:
            bits.append(f'saying "{cut(s.speech)}"')
        # (c210) An option's line already quotes its method; a summary that only repeats it is not shown twice.
        if s.summary and not (option and " ".join(s.summary.split()) == " ".join(getattr(s, "method_source", "").split())):
            summary = cut(s.summary)
            first = summaries.setdefault(summary, i)
            reference = f"same summary as step {first}"
            # (c159) A repair can copy the entire input into every step; one full copy suffices for an exact rereading.
            bits.append(f"({reference if whole and first != i and len(reference) < len(summary) else summary})")
        if getattr(s, "_viewer", "") and getattr(s, "questions", None):
            bits.extend(f'answer "{q.source}"' for q in s.questions)
        parts.append(f"{i}. " + " ".join(bits))
    return "\n".join(parts)


LONE_LOOK = "a repair ended at a lone look"         # (f843) the reason a count searches for


def fell_to_look(first: list, shown: list, final: list, read: list | None = None) -> bool:
    """(f843) The plan that would run is one look, and neither the reader's first reading nor the plan the audit was shown held a look:
    the audit's repair lost the deed the line asked for. Steps or their dicts. (f845) `read`, the second reading as the reader gave it:
    a look only the world's repairs made of it (a move within the place) is the world's own road, as it would be for a first reading."""
    kind = lambda s: s.get("kind", "") if isinstance(s, dict) else getattr(s, "kind", "")
    if read is not None and not any(kind(s) == "look" for s in read):
        return False
    return len(final) == 1 and kind(final[0]) == "look" and not any(kind(s) == "look" for s in [*first, *shown])


def own_words(text: str, first: list, second: list) -> None:
    """(f1153) A second reading changes what is done, and never the words said: where both have the line say one thing, to the same person, and the first
    had it as it was typed, that is what they hear ("i sat by the bed telling her what the eggs cost", and not "I tell her stories")."""
    plain = lambda s: " ".join(re.findall(r"[\w']+", (s or "").lower().replace("’", "'")))
    one = lambda plan: [s for s in plan if s.kind == "talk"]
    was, now, line = one(first), one(second), plain(text)
    if len(was) != 1 or len(now) != 1 or was[0].target != now[0].target or len(second) > len(first):
        return
    typed = lambda s: bool(plain(s.speech)) and plain(s.speech) in line
    if plain(was[0].speech) != line and len(plain(was[0].speech).split()) < len(plain(now[0].speech).split()) and plain(was[0].speech):
        return                                             # the second heard more of the line than the first did
    if typed(was[0]) and not typed(now[0]) or not plain(was[0].speech) and len(first) == len(second) == 1 and not typed(now[0]):
        now[0].speech = was[0].speech


def audit(text: str, plan: list, sit: Situation, ask: AuditAsk) -> Result:
    plan = fix(plan)
    risk = risk_flags(text, plan, sit)
    if not risk:
        return Result("skipped", plan)
    res = Result("unchanged", plan, risk=risk)
    bad = problems(plan, sit)
    described = describe(plan, sit)
    if sit.withheld:
        described += "\nAlso requested, beyond the per-line limit. These were read but will be left undone: " + "; ".join(sit.withheld)
    res.described = described
    hint, why = "", ""
    try:
        if not bad:
            res.meaning = ask.meaning(text, sit)
            ok, why = ask.compare(text, res.meaning, described, risk)
            res.calls += 2
            res.verdict = why
            if ok:
                return res
            hint = (f"A second reading of the player's words was: {res.meaning} "
                    f"The first plan was:\n{described}\nIt did not match because: {why}")
        else:
            hint = "The first plan cannot happen: " + "; ".join(bad) + "."
        for attempt in range(2):
            proposal = fix(ask.propose(text, hint))
            res.calls += 1
            res.read = getattr(ask, "read", None)
            still, res.dropped = problems(proposal, sit), []
            if not still and len(proposal) > len(plan):
                added = unasked(text, plan, proposal, sit)       # (f699) what the player's own words ask for may be added, nothing else
                still = [why_ for _, why_, invented in added if not invented]
                if added and not still:                          # (f707) a step naming nothing of the line is the audit's own: dropped
                    res.dropped = [why_ for _, why_, _ in added]
                    proposal = [p for p in proposal if not any(p is s for s, _, _ in added)]
                    still = problems(proposal, sit)
            if not still:
                if not bad and taking(plan, sit):                # (f845) a no on a plan that takes: the first plan never runs
                    kinds = ", ".join(sorted({t[0] for t in taking(plan, sit)}))
                    if keeps_taking(plan, proposal, sit) and adds_only(plan, proposal):    # (f845) what the no was about is seen: run
                        res.status, res.plan, res.reason = "changed", proposal, f"{ADDS} ({kinds})"
                        return res
                    if keeps_taking(plan, proposal, sit) or not why.strip():
                        kept = keeps_taking(plan, proposal, sit)
                        res.status, res.reason = "failed", (
                            f"{NO_STANDS}: the compare said no and the second reading kept what the plan takes ({kinds})"
                            + (f"; {REPEATED}" if same(plan, proposal) else "") if kept
                            else f"{NO_STANDS}: the compare said no, with no reason, on a plan that takes ({kinds})")
                        return res
                    res.status, res.plan = "changed", proposal
                    return res
                if same(plan, proposal):
                    if not bad:                                  # (f845) the compare said no: never recorded as agreeing
                        res.status, res.reason = "repeated", f"the compare said no and {REPEATED}; it runs"
                    return res
                if not why.strip() and not bad:
                    res.verdict = "audit change with no reason ignored"
                    return res
                res.status, res.plan = "changed", proposal
                return res
            hint += " Your last try also failed: " + "; ".join(still) + "."
        res.reason = "; ".join(still)
    except Exception as e:                      # the model is down or rambling
        if getattr(e, "budget", False) or isinstance(e, RepairFault):   # (f468) the turn's budget refused a call; (f845) a repair's own fault
            raise
        res.reason = f"{type(e).__name__}: {e}"
        if not bad:                             # (f332) a flagged plan nobody could check does not run on a shrug: the world asks instead
            res.status, res.verdict = "unsure", "audit unavailable"
            return res
    res.status = "failed"
    return res
