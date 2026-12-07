"""Bind an ordinary ruling's portable-object write to the actor's physical method and its patient (c201)."""
import re

from engine import objects
from scenes import material_declaration


UNBOUND = "the declaration does not establish that effect on this object"
_NOUN = r"(?:(?:the|a|an|my|this|that|some) )?[a-z][a-z' -]*?"


def _names(ws, targets, target):
    candidates = {t.ref: obj.name for t in targets.rows if t.kind == target.kind and (obj := ws.store.load_entity(t.ref))}
    name = candidates.get(target.ref, "").lower().removeprefix("the ")
    words = name.split()
    aliases = [" ".join(words[i:]) for i in range(len(words))]
    return [alias for alias in aliases if {ref for ref, name in candidates.items() if objects.same_thing(alias, name)} == {target.ref}]


def _pattern(ws, targets, target):
    names = _names(ws, targets, target)
    return rf"(?:(?:the|a|an|my|this|that) )?(?:{'|'.join(map(re.escape, names))})" if names else r"(?!)"


def _clauses(text, rules):
    source = " ".join(text.casefold().replace("’", "'").split()).rstrip(".!")
    if material_declaration.conditional(source) or not re.fullmatch(r"[a-z ,'.-]+", source):
        return []
    # (c201) An order, quote or hypothetical cannot lend its subject to an embedded verb.
    direct = re.fullmatch(r"(?:i|we) (?:first |try to |attempt to )?(.+)", source)
    if not direct:
        return []
    parts = re.split(r"(?:,? and (?:then )?|, then |\. )", direct[1])
    # (c201) Only an explicit two-part rule may carry its bound patient into the next physical act.
    admitted = [" THEN ".join(parts)] if len(parts) == 2 else []
    simple_noun = r"(?:the|an?|my|this|that) (?:[a-z]+ ){0,1}[a-z]+"
    for part in parts:
        part = part.removeprefix("i ")
        if part.partition(" ")[0] not in rules["physical"]:
            break
        admitted.append(part)
        # (c201) A coordinated verb can inherit the speaker only through a complete physical clause with no embedded speaker.
        if not re.fullmatch(rf"[a-z]+ {simple_noun}(?: (?:by|with|at|into|from|on|to|beside|against) {simple_noun})?", part):
            break
    return admitted


def allows(ws, targets, target, change, source, rules):
    """Match the offered patient's literal role; only a supported destination can receive a moved object."""
    clauses = _clauses(source, rules)
    if not clauses:
        return False
    patient = _pattern(ws, targets, target)
    forms = rules["effects"].get(change.becomes, ())
    destination = targets.get(change.to) if change.becomes == "moved" else None
    receiver = _pattern(ws, targets, destination) if destination and destination.kind == "part" else r"(?!)"
    return any(re.fullmatch(form.replace("PATIENT", patient).replace("DEST", receiver).replace("NOUN", _NOUN), clause)
               for clause in clauses for form in forms)


def load_bearing(ws, targets, ruling, source, rules):
    """Return the used object actually bearing the actor's weight or force, when the failure would break it."""
    for use in ruling.uses:
        t = targets.get(use)
        if t is None or t.kind != "object":
            continue
        patient = _pattern(ws, targets, t)
        for clause in _clauses(source, rules):
            for form in rules["load"]:
                if re.fullmatch(form.replace("PATIENT", patient).replace("NOUN", _NOUN), clause):
                    return use, clause.partition(" ")[0]
    return "", ""


def problems(rules, effects):
    if (not isinstance(rules, dict) or not isinstance(rules.get("effects"), dict) or set(rules["effects"]) != set(effects)
            or not isinstance(rules.get("physical"), list) or not rules["physical"]
            or not all(isinstance(w, str) and re.fullmatch("[a-z]+", w) for w in rules["physical"])):
        return ["act.yaml object_methods: expected physical verbs and a grammar for each portable object change"]
    for kind, forms in {**rules["effects"], "load": rules.get("load")}.items():
        if not isinstance(forms, list) or not forms:
            return [f"act.yaml object_methods.{kind}: expected one or more patterns"]
        for form in forms:
            if not isinstance(form, str) or form.count("PATIENT") != 1 or form.count("DEST") != int(kind == "moved"):
                return [f"act.yaml object_methods.{kind}: expected a patient and a destination only for movement"]
            try:
                re.compile(form)
            except re.error as error:
                return [f"act.yaml object_methods.{kind}: {error}"]
    return []
