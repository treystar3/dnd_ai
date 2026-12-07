"""Positive argument and event bindings for the declaration owners (c200)."""
import re


# (c200) Only complete physical arguments establish the chosen object; a name inside another noun phrase cannot.
_SUBJECT = r"(?:(?:the|this|that) )?@subject"
_LOT = r"(?:(?:the|my|a|some) )?(?:strand of )?@lot[0-9]+"
_MATERIALS = rf"{_LOT}(?:(?:,? and | with | in | into | through | around | and then ){_LOT})*"
_PART = r"(?:opening|closure|seam|flap|cover|surface|edge|spine|outside)"
_SURFACE = rf"(?:{_SUBJECT}(?:'s {_PART})?|(?:the )?{_PART} of {_SUBJECT})"
_TO_SURFACE = r"(?:across|onto|on|to|over|around|against|along|into|in|at)"
_WORK_VERB = r"(?:seal|decorate|adorn|ornament|embellish|bind|tie|fasten|mark|attach|press|lay|place|set|put|apply|affix|fix|embed|thread|weave|work|wrap|stick|drip|melt|use)"
_WORK = (
    rf"{_WORK_VERB} (?:{_SURFACE}(?: (?:with|using|in) {_MATERIALS})?"
    rf"|{_MATERIALS} {_TO_SURFACE} {_SURFACE}"
    rf"|{_MATERIALS} to {_WORK_VERB} {_SURFACE})"
)
_PURPOSE = r"(?:,? (?:so|in order to|to|for|as) .+)?"
_FERRY = {
    "hold": rf"(?:hold(?: on(?:to)?| onto| on to)?|grip|take hold of|keep hold of|hang on to|keep holding|keep) {_SUBJECT}(?: (?:steady|taut|tight))?",
    "release": rf"(?:release|loosen|drop|let go of) (?:{_SUBJECT}|it|the line|the rope)|let (?:it |the line |the rope )?go",
    "amend": rf"(?:amend|change|revise|update) (?:{_SUBJECT}|(?:my |the )?(?:standing |release )?order (?:for|on) {_SUBJECT})",
    "cancel": rf"(?:cancel|withdraw|revoke) (?:{_SUBJECT}|(?:my |the )?(?:standing |release )?order (?:for|on) {_SUBJECT})",
    "board": rf"(?:board|get (?:aboard|on)|step (?:aboard|onto)|climb (?:aboard|onto)) {_SUBJECT}",
    "leave": rf"(?:leave|disembark from|step (?:off|ashore from)|get off) {_SUBJECT}",
    "launch": rf"(?:launch|push off (?:from|in)|cast off (?:in|with)) {_SUBJECT}",
    "moor": rf"(?:moor|dock|berth) {_SUBJECT}",
    "hoist": rf"(?:raise|hoist|work|lift) {_SUBJECT}",
    "inspect": rf"(?:inspect|examine|look at|check|study) {_SUBJECT}",
}
_CLOSURE = {
    "open": rf"(?:open|unseal|unfasten) {_SURFACE}",
    "close": rf"(?:close|shut|reclose) {_SURFACE}",
    "inspect": rf"(?:inspect|examine|look at|check|study) {_SURFACE}",
}
_GUARD = re.compile(r"(?:^|,? )(?=(?:until|if|when|once|after|as soon as|the next time|upon|on seeing)\b)")


def _text(words):
    return " ".join(words.casefold().replace("’", "'").split()).strip(" \t.,;!")


def _names(refs, key):
    row = next((r for r in refs if r["key"] == key), None)
    if not row:
        return []
    return [_text(name).removeprefix("the ") for name in [row["name"], *row["aliases"]]]


def _replace(text, names, placeholder):
    pattern = "|".join(re.escape(n) for n in sorted(set(names), key=len, reverse=True) if n)
    return re.sub(rf"(?<!\w)(?:{pattern})(?!\w)", placeholder, text) if pattern else text


def _boarding(kind, words, person, vessel):
    marked = _replace(_replace(_text(words), person, "@person"), vessel, "@vessel")
    boat = r"(?:the |this )?@vessel"
    state = rf"@person (?:is (?:already |now |currently )?(?:aboard|on board)(?: {boat})?|is (?:already |now )?on {boat}|has (?:already )?boarded(?: {boat})?)"
    boards = rf"(?:boards(?: {boat})?|(?:steps|gets|climbs) (?:aboard(?: {boat})?|(?:on|onto) {boat}))"
    seeing = rf"i (?:see|watch|observe) @person (?:board(?: {boat})?|(?:step|climb|get) (?:aboard(?: {boat})?|(?:on|onto) {boat}))"
    forms = {
        "until_aboard": rf"until (?:{state}|@person {boards})",
        "aboard_now": rf"if {state}(?: now)?",
        "next_board": rf"(?:(?:when|once|after|as soon as|the next time) @person (?:next )?|until @person next ){boards}",
        "observe_board": rf"(?:when|once|if|after|until|as soon as) {seeing}",
    }
    return kind in forms and bool(re.fullmatch(forms[kind], marked))


def supports(node, condition, public_view):
    """Match the operative words against the owner's argument positions and the full physical trigger."""
    domain = next((row["owner"] for row in public_view["offers"]
                   if row["subject"] == node.subject and row["act"] == node.act), "")
    names = _names(public_view["subjects"], node.subject)
    if not names or not domain or not node.method:
        return False
    before, verb, rest = node.words.partition(node.method)
    if not verb or any(c in node.words for c in ("@", '"', "“", "”", "‘")):
        return False
    words = _text(verb + rest)
    if domain == "folio":
        words = _replace(words, names, "@subject")
        if node.act not in {"seal", "decorate"}:
            return node.act in _CLOSURE and bool(re.fullmatch(_CLOSURE[node.act], words))
        means = [_names(public_view["means"], key) for key in node.means]
        prefix = _text(before)
        leading = re.fullmatch(r"(?:with|using) (.+?), i", prefix)
        lead_lots = leading[1] if leading else ""
        if prefix.startswith(("with ", "using ")) and not leading:
            return False
        physical = words
        # (c200) Each cited material must be an argument of the physical method, even when stated before the verb.
        for i, names_of_lot in enumerate(means):
            physical = _replace(physical, names_of_lot, f"@lot{i}")
            lead_lots = _replace(lead_lots, names_of_lot, f"@lot{i}")
        if leading and not re.fullmatch(_MATERIALS, lead_lots):
            return False
        match = re.fullmatch(rf"(?P<work>{_WORK}){_PURPOSE}", physical)
        if not match:
            return False
        named = set(re.findall(r"@lot[0-9]+", match["work"] + " " + lead_lots))
        return named == {f"@lot{i}" for i in range(len(means))}
    if domain != "ferry" or node.act not in _FERRY:
        return False
    lead = _text(before)
    guard_at = _GUARD.search(words)
    guard = words[guard_at.end():] if guard_at else ""
    action = words[:guard_at.start()] if guard_at else words
    if node.condition.kind != "none" and not guard:
        raw = _text(node.condition.words)
        if raw and lead.startswith(raw + ","):
            guard = raw
    # (c200) A vessel, its tether and its tackle admit different physical methods even when they share one rule owner.
    if node.act in {"hold", "release"}:
        names = [name for name in names if re.search(r"\b(?:line|rope)$", name)]
    elif node.act == "hoist":
        names = [name for name in names if re.search(r"\btackle$", name)]
    elif node.act in {"board", "leave", "launch", "moor"}:
        names = names[:1]
    if not re.fullmatch(_FERRY[node.act], _replace(action, names, "@subject")):
        return False
    if bool(guard) != (node.condition.kind != "none"):
        return False
    if condition.kind == "none":
        return not guard
    target = _names(public_view["subjects"], condition.subject)
    boat = _names(public_view["subjects"], node.subject)[:1]
    return bool(target) and _boarding(condition.kind, guard or condition.words, target, boat)

