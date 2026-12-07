"""Check the whole stated condition against the inventory cost of the proposed physical act (c199)."""
import re

from engine import clock, inventory
from scenes import material_declaration, trade_narration


_TRIM = " \t\r\n,.;:!"
_LINK = r"(?:(?:and|but) )?(?:(?:only if|if|provided that|as long as|on condition that) )?"
_SELF = r"(?:i (?:can |may |will )?)?"
_TIME_UNITS = "|".join(map(re.escape, clock.time_words()["reading"]["units"]))
_UNVERIFIED = re.compile(rf"\b(?:without|unless|only|but|except|provided|pending|until|subject to|"
                         rf"consent|permission|approval|not|never|don't|won't|temporar(?:y|ily)|reversib\w*|{_TIME_UNITS})\b")


def _normal(text):
    return " ".join(text.strip(_TRIM).casefold().replace("’", "'").split())


def _residual_ok(words):
    return not (_UNVERIFIED.search(words) or material_declaration.conditional(words))


def _names(good):
    record = inventory.GOODS.get(good)
    name = _normal(record.name if record else good.replace("_", " "))
    names = {name, name.split()[-1]}
    for label in tuple(names):
        names.add(label[:-1] if label.endswith("s") else label + "s")
    return "(?:" + "|".join(re.escape(label) for label in sorted(names, key=len, reverse=True)) + ")"


def _predicate(term, target, good):
    if term.kind in {"retain_units", "spend_at_most"}:
        number = [str(term.amount)]
        if spoken := trade_narration._spoken(term.amount):
            number.append(re.escape(spoken).replace(r"\ ", "[ -]"))
        if term.amount == 1:
            number.append("single")
        n = "(?:" + "|".join(number) + ")"
        noun = _names(good)
        lot = rf"(?: (?:units?(?: of {noun})?|of them|{noun}))?"
        if term.kind == "retain_units":
            bound = r"(?:(?P<bound>at least|no fewer than|more than|exactly) )?"
            return rf"{_LINK}{_SELF}(?:keep|retain|reserve|leave) {bound}{n}{lot}(?: in reserve| left| unused| spare)?"
        bound = r"(?P<bound>at most|no more than|up to|fewer than|less than)"
        return rf"{_LINK}(?:{_SELF}(?:use|spend|consume)|(?:it|this|that) (?:uses|takes|costs)) {bound} {n}{lot}"
    subject = rf"(?:anything|it|the site|{re.escape(_normal(target))})"
    if term.kind == "no_change":
        return (rf"{_LINK}(?:without (?:moving|changing|altering) {subject}|"
                rf"(?:do not|don't|never) (?:move|change|alter) {subject}|leave it (?:unchanged|as it is))")
    if term.kind == "no_material":
        material = r"material(?:s)?" + ("|" + _names(term.good) if term.good else "")
        return (rf"{_LINK}(?:without (?:using|spending|consuming) (?:any |my )?(?:{material})|"
                rf"(?:do not|don't|never) (?:use|spend|consume) (?:any |my )?(?:{material})|"
                rf"(?:use|spend|consume) no (?:{material}))")
    return None


def _bind(clause, term, target, good):
    words, quote = _normal(clause.words), _normal(term.words)
    pattern = _predicate(term, target, good)
    if not pattern or not quote:
        return None
    if clause.stance in {"condition", "prohibit"}:
        match = re.fullmatch(pattern, words)
        return match if match and quote in match[0] else None
    if clause.stance != "attempt":
        return None
    # (c199) A qualifier can bookend the deed. Unexplained text within its scope cannot become permission.
    matches = (re.search(rf"(?<!\w)(?:{pattern})$", words), re.match(rf"(?:{pattern})(?=\s*[,;])", words))
    for match in matches:
        if match and quote in match[0]:
            rest = _normal(words[:match.start()] + " " + words[match.end():])
            if (clause.method and _normal(clause.method) in rest
                    and _normal(clause.target) in rest and _residual_ok(rest)
                    and not re.search(r"[,;:]|\b(?:and|or|while)\b", rest)):
                return match
    return None


def permits(source, declaration, proposal, *, mode, good="", quantity=0, units=0) -> bool:
    if mode not in {"observe", "reinforce"} or proposal.mode != mode:
        return False
    if mode == "observe":
        if proposal.means or good or units:
            return False
    elif not good or good != proposal.good or not 0 < units <= quantity:
        return False
    clauses = declaration.clauses
    terms = {term.words: term for term in proposal.terms}
    restrictions = {words for c in clauses for words in c.limitations} | set(proposal.limitations)
    if (set(terms) != restrictions or len(terms) != len(proposal.terms)
            or set(proposal.evidence) != set(range(len(clauses)))):
        return False
    consumed = set()
    end = 0
    for clause in clauses:
        start = source.find(clause.words, end)
        if not clause.words.strip() or start < 0 or source[end:start].strip():
            return False
        end = start + len(clause.words)
        local = [term for words, term in terms.items() if words and words in clause.words]
        if not local:
            if clause.stance in {"condition", "prohibit"} or not _residual_ok(_normal(clause.words)):
                return False
            continue
        if len(local) != 1:
            return False
        term = local[0]
        if term.words in consumed or clause.words.count(term.words) != 1:
            return False
        consumed.add(term.words)
        if mode == "observe":
            if term.kind not in {"no_change", "no_material"} or term.amount != 0:
                return False
        elif term.kind not in {"retain_units", "spend_at_most"} or term.good != good:
            return False
        match = _bind(clause, term, proposal.target, good)
        if not match:
            return False
        bound = match.groupdict().get("bound")
        if term.kind == "retain_units":
            remaining = quantity - units
            if remaining < term.amount or (bound == "more than" and remaining == term.amount):
                return False
            if bound == "exactly" and remaining != term.amount:
                return False
        if term.kind == "spend_at_most" and (units > term.amount
                or (bound in {"less than", "fewer than"} and units == term.amount)):
            return False
    return not source[end:].strip() and consumed == set(terms)
