"""Source intervals and public role binding for the single contract reader (c209)."""
from __future__ import annotations

import json
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from engine import actions
from engine.contract_limits import LIMITS


class Evidence(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    start: int | None = None
    end: int | None = None
    text: str
    value: str = ""


class SourceRange(Evidence):
    role: Literal["actor", "attempt", "method", "item", "support", "site", "target", "words", "stake",
                  "relation", "setting", "delegated", "effect", "guard", "guard_item", "guard_site",
                  "guard_relation", "order", "independent", "join", "purpose", "limit", "unknown"]


class EffectWitness(Evidence):
    role: str


class Occurrence(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    method: Literal["Place", "MoveClosure", "Inspect", "Take", "Speak", "AskPerson", "Wager", "Unknown", ""]
    activity: Literal["position", "alter_item", ""]
    scope: Literal["now", "attempt", "conditional", "future", "quoted", "reported", "negated", "hypothetical", "unknown"]
    audience: Literal["ordinary", "private", "unknown"]
    grouping: Literal["ordered", "independent", "atomic"]
    needs: int | None = None
    parts: list[SourceRange] = Field(min_length=1)
    effect_basis: list[EffectWitness] = Field(default_factory=list)


INSTRUCTIONS = """
For physical or compound declarations, use occurrences INSTEAD OF effects/legacy. Each alternative covers the
whole input once. List each occurrence's parts in their original word order as exact copies from the declaration.
Offsets are optional. Supply both half-open Unicode offsets only when needed to distinguish repeated passages.
Include every word and qualifier somewhere. One part per semantic role, except connectors or
repeated references. Use method for the exact operative verb, including unfamiliar methods. Its value is empty,
except open/closed when the verb itself specifies a closure setting. Use item, support, site, target for named
role spans; value is the corresponding public handle. Copy words/stake as in direct speech or wagering.
For direct placement describe the explicitly selected relation in a relation part (floor, fixed, moving, pinched).
For chosen positioning with the position left to the game use activity=position, method="", a method span and a
delegated span (value=relation). Do not supply a placement relation or a rule ID. For a desired future effect,
match the public card and copy its COMPLETE condition and consequence as one effect span with that card's handle.
In effect_basis ground that span a second time, using the effect card's event, result,
and each named role. Copy the exact words for each. An event or result uses its value from the card, and a
role uses its public subject handle. For all other grammatical material use link with empty value. Do not
propose performing the future event now on this basis.
Take takes one loose item for the acting character to pick up. Inspect can take item, site, or both.
MoveClosure takes support and setting. Speak and AskPerson take target
and words. Wager takes target and stake. A desired result alone supplies no authority to use a method.
For a speech act conditioned on a requested inspection, supply needs (zero-based index of that inspection),
scope=conditional, guard (the actor's seeing condition), guard_item, optional guard_site and guard_relation.
Assign all of that condition to the guarded act regardless of clause order. Mark conjunctions as order or
independent; independent grouping needs explicit independence. order marks sequencing only. Use join only for
function words. Use purpose for other stated aims, limit for conditions, privacy, costs, risk or other
constraints, and unknown for everything you cannot account for. For an unsupported method use Unknown and keep
its actual words, roles, purpose and limits. Use activity=alter_item ONLY for a chosen physical change to one
object itself; a missing role for another activity does not choose alteration. For an affirmative personal try use scope=attempt and an attempt
span for the words making it an attempt. Quoted speech is words of its speaker; an act merely mentioned
inside speech is never an additional requested act. Use additional alternatives for materially distinct readings.
"""


class Disputed(ValueError):
    pass


GAP = re.compile(r"""[\s,.:;!?"“”‘’']*""")
QUOTE = re.compile(r'''(?:"[^"]*"|“[^”]*”|(?<!\w)'[^']*'(?!\w)|‘[^’]*’)''', re.S)
JOIN = {"a", "an", "the", "my", "at", "to", "for", "from", "of", "on", "in", "by", "with", "against", "into", "that"}
ORDER = {"and", "then", "and then", "before", "after", "first", "next", "afterward", "afterwards"}
INDEPENDENT = {"independently", "regardless", "in any case", "either way", "separately"}
ROLES = {"item": "item", "support": "site", "site": "site", "target": "person",
         "guard_item": "item", "guard_site": "site"}
RELATIONS = {"floor", "fixed", "moving", "pinched"}
KINDS = {"Inspect": {"item", "site"}, "Take": {"item"}, "Place": {"item", "support"}, "": {"item", "support"},
         "MoveClosure": {"support"}, "Speak": {"target"}, "AskPerson": {"target"}, "Wager": {"target"}}
PARTICLES = {"up", "in", "on", "off", "out", "aside", "away", "over", "down", "back", "through", "around"}
GUARD = re.compile(r"(?:only if|if|provided(?: that)?|on condition that) I (?:see|spot|notice|find|observe|can see)", re.I)


def norm(s):
    return " ".join(s.casefold().split())


def noun(s):
    return re.sub(r"^(?:(?:a|an|the|my|this|that|its) )+", "", norm(s))


def _match_name(text, forms):
    term = noun(text)
    return bool(term and any(name == term or name.endswith(" " + term) for name in map(noun, forms)))


def _source(raw, parts):
    # (c209) Leading/trailing punctuation belongs to the clause; words of another clause never do.
    start, end = parts[0].start, parts[-1].end
    if parts[-1].role == "words" and raw[end:end + 1] in {'"', "”", "'", "’"}:
        end += 1
    if GAP.fullmatch(raw[:start]):
        start = 0
    if GAP.fullmatch(raw[end:]):
        end = len(raw)
    return raw[start:end]


def _located(raw, parts, start, end):
    if all(p.start is not None and p.end is not None for p in parts):
        return parts
    if not parts or any(not p.text.strip() or (p.start is None) != (p.end is None) for p in parts):
        raise Disputed("Incomplete source evidence.")
    found = None
    first = raw.find(parts[0].text, start, end)
    while first >= 0:
        matched, cursor = [], first
        for part in parts:
            at = raw.find(part.text, cursor, end)
            if (at < 0 or not GAP.fullmatch(raw[cursor:at]) or part.start is not None and
                    (at, at + len(part.text)) != (part.start, part.end)):
                break
            cursor = at + len(part.text)
            matched.append(part.model_copy(update={"start": at, "end": cursor}))
        else:
            if found is not None:
                raise Disputed("The evidence matches more than one passage.")
            found = matched
        first = raw.find(parts[0].text, first + 1, end)
    if found is None:
        raise Disputed("The copied evidence does not match the declaration.")
    return found


def _locate_row(raw, row):
    parts = _located(raw, row.parts, 0, len(raw))
    future = next((p for p in parts if p.role == "effect"), None)
    evidence = row.effect_basis
    if future and evidence:
        evidence = _located(raw, evidence, future.start, future.end)
    return row.model_copy(update={"parts": parts, "effect_basis": evidence})


def _coverage(raw, rows):
    if not 0 < len(rows) <= LIMITS["occurrences"]:
        raise Disputed("The requested occurrences do not fit one reading.")
    spans = sorted(((p.start, p.end, seq, p) for seq, row in enumerate(rows) for p in row.parts),
                   key=lambda span: span[:3])
    cursor = 0
    quotes = list(QUOTE.finditer(raw))
    for start, end, seq, p in spans:
        if (not 0 <= cursor <= start < end <= len(raw) or raw[start:end] != p.text or not p.text.strip()
                or not GAP.fullmatch(raw[cursor:start])
                or (start and raw[start-1].isalnum() and p.text[0].isalnum())
                or (end < len(raw) and raw[end].isalnum() and p.text[-1].isalnum())):
            raise Disputed("Unaccounted, overlapping, or changed source interval.")
        if p.role not in {"words", "unknown", "limit"} and any(q.start() < end and start < q.end() for q in quotes):
            if rows[seq].scope not in {"quoted", "reported"}:
                raise Disputed("Quoted source cannot grant authority to a present act.")
        cursor = end
    if not GAP.fullmatch(raw[cursor:]):
        raise Disputed("The declaration has an unaccounted ending.")
    punctuation = list(raw)
    for _, _, _, p in spans:
        if p.role in {"words", "unknown", "limit"}:
            punctuation[p.start:p.end] = " " * (p.end-p.start)
    for q in quotes:
        punctuation[q.start()] = punctuation[q.end()-1] = " "
    if re.search(r"""["“”‘]|(?<!\w)'|'(?!\w)""", "".join(punctuation)):
        raise Disputed("Quotation boundaries are unresolved.")
    return spans


def _value(parts, role):
    return next((p.value for p in parts if p.role == role), "")


def _text(parts, role):
    return next((p.text for p in parts if p.role == role), "")


def _future(raw, effect, evidence, card, nodes, subjects, ambiguity):
    # (c209) Only the public goal's arguments and sources bind here. The planner chooses its producer.
    if not card or not evidence:
        return False
    roles = card["roles"]
    expected = {"event", "result", *roles}
    supplied = set()
    cursor = effect.start
    for p in sorted(evidence, key=lambda p: p.start):
        if (not cursor <= p.start < p.end <= effect.end or raw[p.start:p.end] != p.text or not p.text.strip()
                or not GAP.fullmatch(raw[cursor:p.start])):
            return False
        cursor = p.end
        if p.role == "link":
            if p.value or set(norm(p.text).split()) - (JOIN | {"so", "when", "when the", "if", "once", "whenever",
                    "as", "will", "would", "should", "can", "its", "it", "does", "is", "a", "that", "each", "time"}):
                return False
            continue
        if p.role not in expected or p.role in supplied:
            return False
        supplied.add(p.role)
        if p.role in roles:
            node = nodes.get(roles[p.role])
            if not node or subjects.get(p.value) != node:
                return False
            if norm(p.text) not in {"it", "its", "this", "that", "there"}:
                typed = SourceRange(role=roles[p.role], **p.model_dump(exclude={"role"}))
                _source_role(typed, subjects, ambiguity)
        elif p.value != card[p.role] or _withheld(p.text):
            return False
    return supplied == expected and GAP.fullmatch(raw[cursor:effect.end]) is not None


def _withheld(words):
    return bool(re.search(r"[\d;!?\x22“”]|\b(?:if|when|whenever|until|once|unless|only|provided|without|except|before|after|never|not|"
                          r"no|nor|otherwise|instead|or|and|but|refuse|deny|guarantee|guaranteed|privately|secretly|"
                          r"promise|pay|risk|spend|coin|gold|copper|silver)\b|n['’]t\b", words, re.I))


def _verb_ok(text):
    from llm import action_reading
    words = norm(text).split()
    return (bool(words) and all(w.isalpha() for w in words)
            and not action_reading.NON_IMMEDIATE.search(text) and not action_reading.PRIVATE.search(text)
            and not re.search(r"\b(?:cannot|avoid|decline|declines|pretend|pretends|refuse|refuses|forgo|might|must)\b", text, re.I)
            and all(word in PARTICLES for word in words[1:]))


def _source_role(part, subjects, ambiguity):
    matching = {key for key, node in subjects.items() if node["kind"] == ROLES[part.role]
                and _match_name(part.text, (node["label"], *node.get("forms", ())))}
    if part.value not in matching:
        raise Disputed("A role does not identify this public referent.")
    if len(matching) > 1:
        ambiguity[(part.start, part.end)] = (matching, part.value)
    return subjects[part.value]


def _speech(raw, parts, row, actor, people, partner):
    from llm import action_reading
    from engine.action_contracts import ASK, SAY, WAGER
    families = {"Speak": SAY, "AskPerson": ASK, "Wager": WAGER}
    source_parts = [p for p in parts if p.role in {"actor","method","target","words","stake","join"}]
    if not source_parts:
        return {}
    first, last = source_parts[0].start, source_parts[-1].end
    left, right = raw[:first], raw[last:]
    # (c209) Preserve quote delimiters for the native speech witness without including a neighboring guard.
    if right[:1] in action_reading.QUOTES.values():
        last += 1
    if not left.strip() and not raw[last:].strip(" \t.!?"):
        first, last = 0, len(raw)
    source = raw[first:last]
    target = _value(parts, "target") or partner
    effect = families[row.method].effect
    declared = action_reading.ProposedEffect(effect=effect, source=source, scope="now", audience="ordinary",
        target=target, target_words=_text(parts, "target"), words=_text(parts, "words"), stake_words=_text(parts, "stake"))
    if row.method == "Wager":
        goal = action_reading._wager_goal(declared, source, actor, people, partner)
        if not goal:
            declared.basis = [action_reading.SourcePart(role=p.role, text=p.text) for p in source_parts]
            goal = action_reading._proposed_option(declared, source, actor, people, partner)
    else:
        candidates_ = action_reading._speech_witnesses(source, people, partner)
        witness = next((w for w in candidates_ if w.alias == target and w.name == declared.target_words
                        and w.words == declared.words and (effect != ASK.effect or w.asked)), None)
        goal = action_reading._speech_goal(source, actor, people, witness, effect) if witness and len(candidates_) == 1 else None
    return goal.record() if goal else {}


def _ruling_attempt(row, source, parts, subjects):
    from scenes import placement_reading
    roles = [p.role for p in parts]
    if (row.scope != "attempt" or row.activity != "alter_item" or row.grouping != "ordered" or row.needs is not None
            or roles not in (["actor", "attempt", "method", "item"], ["actor", "attempt", "method", "item", "purpose"])):
        return False
    method = _text(parts, "method")
    if (not _verb_ok(method) or actions.ACTION_RE.search(method) or _withheld(source)
            or any(re.fullmatch(form, method, re.I) for form in placement_reading._METHOD.values())):
        return False
    purpose = _text(parts, "purpose")
    if not purpose:
        return True
    if re.search(r"\b(?:if|when|until|later|should|would|could|he|she|they|you|his|her|them|their|somebody|anyone)\b", purpose, re.I):
        return False
    if not re.match(r"(?:so (?:it|the|this)|to |for )", purpose, re.I):
        return False
    for node in subjects.values():
        if node["kind"] == "person" and any(re.search(r"(?<!\w)" + re.escape(noun(name)) + r"(?!\w)", purpose, re.I)
                for name in (node["label"], *node.get("forms", ())) if noun(name)):
            return False
    return True


def _bind(raw, row, i, actor, subjects, people, partner, ambiguity, effects):
    parts = sorted(row.parts, key=lambda p: p.start)
    source = _source(raw, parts)
    roles, incarnations, nodes = {}, {}, {}
    problem = ""
    seen = set()
    for part in parts:
        role, words = part.role, norm(part.text)
        if role in seen and role not in {"join", "order", "unknown", "limit", "purpose"}:
            raise Disputed("A role is sourced more than once in this occurrence.")
        seen.add(role)
        if role in ROLES:
            node = nodes[role] = _source_role(part, subjects, ambiguity)
            if role in {"guard_item", "guard_site"}:
                continue
            roles[role] = node["id"]
            if "incarnation" in node:
                incarnations[role] = node["incarnation"]
        elif role == "actor" and words != "i":
            problem = "The acting character did not choose this act."
        elif role == "join" and (set(words.split()) - JOIN):
            raise Disputed("A connective contains unexplained material.")
        elif role == "order" and words not in ORDER:
            raise Disputed("An ordering constraint is unsupported.")
        elif role == "independent" and words not in INDEPENDENT:
            raise Disputed("Independence requires an explicit source witness.")
        elif role in {"unknown", "limit"} or role == "purpose" and row.method != "Unknown":
            problem = "A material qualification or purpose still needs a rule."
        if role not in {*ROLES, "method", "setting", "relation", "delegated", "effect", "guard_relation"} and part.value:
            raise Disputed("An undeclared role value was supplied.")
    if row.grouping == "atomic" or (row.grouping == "independent") != ("independent" in seen):
        problem = "The stated grouping needs resolution."
    if row.audience != "ordinary" or row.scope not in {"now","attempt","conditional"}:
        problem = "The audience or scope withholds ordinary present authority."
    if row.method in KINDS and set(roles) - KINDS[row.method]:
        problem = "The proposed method cannot account for every role."
    if row.scope == "conditional" and row.needs is None:
        problem = "The present condition lacks its requested observation."
    if row.method not in {"Speak","AskPerson","Wager","Unknown"} and (
            not _verb_ok(_text(parts,"method")) or "?" in source or re.search(r"(?<!\w)please\s+don't", source, re.I)):
        problem = "The proposed method lacks an affirmative present predicate."
    if row.method not in {"Speak", "AskPerson", "Wager", "Unknown"}:
        main_roles = [p.role for p in parts if p.role in {"actor", "method", "item", "support", "site", "target"}]
        if not main_roles or main_roles[0] not in {"actor", "method"}:
            problem = "The subject of this action is unresolved."
    if "actor" in seen and _text(parts,"method") and next(p for p in parts if p.role=="actor").start > next(
            p for p in parts if p.role=="method").start:
        problem = "Actor and method scope are unresolved."
    method_value = _value(parts,"method")
    relation, setting = _value(parts,"relation"), _value(parts,"setting") or method_value
    delegated = [_value(parts,"delegated")] if "delegated" in seen else []
    effect = _value(parts,"effect")
    allowed = {"actor","attempt","method","order","independent","join",*ROLES,"unknown","limit","purpose","guard","guard_relation"}
    allowed |= {"Place":{"relation","effect"}, "":{"delegated","effect"}, "MoveClosure":{"setting"},
                "Speak":{"words"}, "AskPerson":{"words"}, "Wager":{"stake"}}.get(row.method,set())
    if seen - allowed or method_value and row.method != "MoveClosure":
        problem = "A selected term belongs to another method."
    if row.activity and not (row.activity == "position" and row.method in {"", "Place"}
                             or row.activity == "alter_item" and row.method == "Unknown"):
        problem = "The chosen activity and method differ."
    if ("attempt" in seen) != (row.scope == "attempt") or ("attempt" in seen and
            norm(_text(parts, "attempt")) not in {"try to", "attempt to", "try", "attempt"}):
        problem = "A material attempt qualification is unresolved."
    if row.effect_basis and "effect" not in seen:
        problem = "Future evidence lacks its own source scope."
    if row.method in {"Place",""}:
        if set(roles) != {"item","support"}:
            problem = "Positioning needs both chosen subjects."
        if row.method == "" and (row.activity != "position" or delegated != ["relation"] or not effect
                                or relation or _withheld(_text(parts,"delegated"))):
            problem = "Selecting a position requires a delegated slot and a sourced effect."
        if row.method == "Place" and (relation not in RELATIONS or not _relation(
                _text(parts, "relation"), relation, nodes.get("support"), _text(parts, "support"))):
            problem = "The selected position lacks a source witness."
        if "effect" in seen and not _future(raw, next(p for p in parts if p.role == "effect"),
                                            row.effect_basis, effects.get(effect), nodes, subjects, ambiguity):
            problem = "The later effect or its subjects are unresolved."
    if row.method == "Inspect" and not roles:
        problem = "Inspection needs a public subject or site."
    if row.method == "Take":
        chosen = [p for p in parts if p.role not in {"order", "independent"}]
        if chosen and chosen[0].role == "actor":
            chosen = chosen[1:]
        elif not chosen or _source(raw, chosen) != raw:
            problem = "This pickup lacks an acting subject."
        if (row.scope != "now" or set(roles) != {"item"} or norm(_text(parts, "method")) not in {"take", "pick up"}
                or [p.role for p in chosen] not in (["method", "item"], ["method", "join", "item"])
                or any(p.role == "join" and norm(p.text) not in {"the", "a", "an"} for p in chosen)):
            problem = "This pickup lacks an affirmative choice of the object."
    if row.method == "MoveClosure":
        verb = norm(_text(parts, "method"))
        witness = norm(_text(parts, "setting")) or verb
        opposite = {"open": {"shut", "close"}, "closed": {"open"}}
        settings = {"open": {"open", "opened"}, "closed": {"close", "closed", "shut"}}
        if (set(roles) != {"support"} or witness not in settings.get(setting, set())
                or verb in {"opened", "closed"} or verb in opposite.get(setting, set())):
            problem = "The closure setting needs a source witness."
    guard = {}
    if {"guard", "guard_relation", "guard_item", "guard_site"} & seen or row.scope == "conditional":
        from engine import physical_placement
        relation_test = _value(parts, "guard_relation")
        if (row.scope != "conditional" or row.method not in {"AskPerson","Speak"} or row.needs is None
                or not GUARD.fullmatch(_text(parts,"guard")) or "guard_item" not in nodes
                or relation_test not in physical_placement.RULES["position"]):
            problem = "The condition is not a supported personal observation."
        else:
            guard = dict(previous=row.needs, kind="Observed", actor=actor, item=nodes["guard_item"]["id"],
                         site=nodes.get("guard_site",{}).get("id",""), relation=relation_test)
    goal = {}
    if row.method in {"Speak","AskPerson","Wager"} and not problem:
        goal = _speech(raw, parts, row, actor, people, partner)
        if not goal:
            problem = "The ordinary speech or wager terms lack an independent source witness."
    eligible = False
    if row.method == "Unknown":
        eligible = not problem and _ruling_attempt(row, source, parts, subjects)
        if not eligible:
            problem = problem or "No registered method for the requested act."
    recipient = people.get(_value(parts, "target") or partner)
    target_kind = ("seat" if recipient.role == "player character" else "npc") if recipient else ""
    return dict(id=i, actor=actor, method=row.method, activity=row.activity, source=source, target_kind=target_kind,
                ranges=[p.model_dump() for p in parts], effect_basis=[p.model_dump() for p in row.effect_basis],
                ruling_eligible=eligible, purpose=_text(parts,"purpose"),
                roles=roles, incarnations=incarnations, relation=relation, setting=setting, delegated=delegated,
                desired_effect=effect, grouping=row.grouping, guard=guard, needs=row.needs, scope=row.scope, audience=row.audience,
                words=_text(parts,"words"), stake=goal.get("stake",0), goal=goal, problem=problem)


def _relation(text, relation, support, support_words=""):
    name = norm(text)
    if relation == "floor":
        return bool(re.fullmatch(r"(?:on(?:to)? |to |at )?(?:the )?(?:floor(?:boards?)?|ground)(?: beneath| below| under)?", name))
    if relation == "pinched":
        return bool(re.fullmatch(r"(?:pinched|wedged|trapped)(?: (?:against|between|in))?|between|in (?:the )?(?:joint|seam|gap) of",name))
    if relation in {"moving","fixed"}:
        if name == relation:
            return True
        if not support or name not in {"on", "upon", "atop", "onto", "on top of"}:
            return False
        if support.get("motion") == "fixed":
            return relation == "fixed"
        face = support.get("frame_name" if relation == "fixed" else "moving_name", "")
        return bool(face and _match_name(support_words, [face]))
    return False


def _observed_relation(text, relation, support, site_words):
    from engine import objects, physical_placement
    if _relation(text, relation, support, site_words):
        return True
    if relation == "hand":
        return norm(text) in {"in my hand", "in my hands"}
    rules = physical_placement.RULES
    source = rules["source"].get(relation)
    if not source:
        return False
    moving = objects.name_of(support.get("moving_name", ""))
    frame = objects.name_of(support.get("frame_name", ""))
    base = objects.name_of(support["label"])
    point = source.format(support=frame if relation == "fixed" and frame else base, moving=moving, frame=frame)
    position = rules["position"][relation].format(source=point)
    if norm(text) == norm(position):
        return True
    if relation in {"fixed", "moving"}:
        face = frame if relation == "fixed" else moving
        match = re.fullmatch(r"(?:on|upon|atop) (.+)", norm(text))
        return bool(face and match and noun(face) == noun(match[1]))
    return False


def _source_order(bound):
    anchors = sorted((next((p["start"] for p in o["ranges"] if p["role"] == "method"),
                           o["ranges"][0]["start"]), o["id"]) for o in bound)
    by_id = {o["id"]: o for o in bound}
    directed = set()
    for o in bound:
        for part in o["ranges"]:
            word = norm(part["text"])
            if part["role"] != "order" or word not in {"after", "before"}:
                continue
            left = [idx for at, idx in anchors if at < part["start"]]
            right = [idx for at, idx in anchors if at > part["end"]]
            if left and right:
                first, second = left[-1], right[0]
                if word == "after":
                    first, second = second, first
            elif not left and len(right) >= 2:
                first, second = right[:2]
                if word == "before":
                    first, second = second, first
            else:
                raise Disputed("An ordering condition has no two sourced acts.")
            dependent = by_id[second]
            if dependent["needs"] not in {None, first}:
                raise Disputed("A proposed dependency contradicts the declared order.")
            dependent["needs"] = first
            directed.add((first, second))
    for i, (_, idx) in enumerate(anchors):
        o = by_id[idx]
        if o["needs"] is None or o["guard"] or (o["needs"], idx) in directed:
            continue
        if not i or o["needs"] != anchors[i-1][1]:
            raise Disputed("The dependency would reorder acts without a source witness.")


def _order(bound, subjects):
    by_id = {o["id"]: o for o in bound}
    _source_order(bound)
    by_ref = {node["id"]: node for node in subjects.values()}
    for o in bound:
        if o["needs"] is not None and o["needs"] not in by_id:
            raise Disputed("The named predecessor does not exist.")
        if guard := o["guard"]:
            earlier = by_id[guard["previous"]]
            site = earlier["roles"].get("site")
            if (earlier["method"] != "Inspect" or not site or earlier["roles"].get("item", guard["item"]) != guard["item"]
                    or guard["site"] and guard["site"] != site):
                o["problem"] = "The observation is about a different subject or site."
            else:
                words = next(p["text"] for p in o["ranges"] if p["role"] == "guard_relation")
                site_words = next((p["text"] for p in o["ranges"] if p["role"] == "guard_site"), "")
                if not _observed_relation(words, guard["relation"], by_ref[site], site_words):
                    o["problem"] = "The observed relation lacks its source witness."
                guard["site"] = site
                guard["site_incarnation"] = earlier["incarnations"]["site"]
                guard["item_incarnation"] = by_ref[guard["item"]]["incarnation"]
    done, ordered = set(), []
    while len(ordered) < len(bound):
        ready = [o for o in bound if o["id"] not in done and (o["needs"] is None or o["needs"] in done)]
        if not ready:
            raise Disputed("The requested ordering is cyclic.")
        chosen = min(ready, key=lambda o:o["ranges"][0]["start"])
        ordered.append(chosen)
        done.add(chosen["id"])
    return tuple(ordered)


def plans_for(raw, actor, alternatives, people, partner, subjects, effects):
    view = {**subjects, **{key: {"kind":"person", "id":p.id, "label":p.label, "forms":p.forms}
                         for key,p in people.items()}}
    candidates_, ambiguous = [], []
    for meaning in alternatives:
        if meaning.effects or meaning.legacy or meaning.unresolved:
            raise Disputed("A competing or unaccounted scope needs resolution.")
        rows = [_locate_row(raw, row) for row in meaning.occurrences]
        _coverage(raw, rows)
        multibind = {}
        bound = [_bind(raw, r, i, actor, view, people, partner, multibind, effects) for i,r in enumerate(rows)]
        candidates_.append(_order(bound, subjects))
        ambiguous.append(multibind)
    for mapping in ambiguous:
        for span,(possible, _) in mapping.items():
            supplied = {m[span][1] for m in ambiguous if span in m}
            if possible != supplied:
                raise Disputed("The source names more than one visible subject.")
    distinct = {}
    for plan in candidates_:
        signature = json.dumps([{k:v for k,v in o.items() if k not in {"ranges"}} for o in plan], sort_keys=True)
        distinct.setdefault(signature, plan)
    if len(distinct) > 1:
        for plan in distinct.values():
            for o in plan:
                if o["ruling_eligible"]:
                    o["ruling_eligible"] = False
                    o["problem"] = "An unresolved alternative prevents an improvised ruling."
    return tuple(distinct.values())
