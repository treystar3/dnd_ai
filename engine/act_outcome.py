"""The observable part of an ordinary ruling that the engine can affirm without a world change (c201)."""
import re

from engine import inventory, passage_facts, wages


def _body_words(what):
    return inventory.RULES["trade_prose_words"][what].split()


def _handling_verb(verb):
    return verb in {w.removesuffix("s") for w in _body_words("transitive")}


def _body_motion(source):
    words = source.casefold().strip().removesuffix(".").split()
    if len(words) < 4 or words[0] != "i" or not _handling_verb(words[1]) or words[2] != "my" or words[3] not in _body_words("body"):
        return ""
    if any(w not in _body_words("manner") and not re.fullmatch(r"[a-z]+ly", w) for w in words[4:]):
        return ""
    return " ".join(words[1:])


def private_action(text, targets, rules, *, self_only=False):
    """A complete, present act. An opaque subject can never supply a possession, finding or destination."""
    source = " ".join(text.lower().split()).removesuffix(".")
    source = re.sub(r", (?:again|once more)$", "", source)
    if source.startswith("*") and source.endswith("*"):
        source = source[1:-1].strip()
    clause = re.fullmatch(r"i (?:try to |attempt to )?(.+)", source)
    if not clause:
        return ""
    action = clause[1]
    if re.fullmatch(r'(?:say|call out|whisper|shout),? ["“][^"“”]+["”]', action):
        return "speak"
    if re.fullmatch(r"(?:call out|shout|whistle)(?: to (?:see|hear|find out) (?:if|whether) (?:anyone|anybody|someone|somebody) "
                    r"(?:is (?:here|there|nearby)|answers|responds))?", action):
        return action.partition(" to ")[0]
    if re.fullmatch(r"(?:try my (?:luck|hand) at|play) (?:a (?:game|round|hand) of )?(?:dice|cards|chance)", action):
        return "" if self_only else "try a game of chance"
    if not re.fullmatch(r"[a-z0-9'’ ]+", action):
        return ""
    # (c201) A complete noun argument can direct an action; no part of it becomes a finding or a claim of ownership.
    labels = set()
    for target in targets.rows:
        label = target.line.split(":")[0].split(" (")[0].lower()
        names = re.sub(r"^(?:the|an?) ", "", label).split()
        labels.update(" ".join(names[n:]) for n in range(len(names)))
    named = "|".join(map(re.escape, sorted(labels, key=len, reverse=True)))
    noun = rf"(?:(?:a|an|the|this|that|my) )?(?:(?:{'|'.join(rules['quality'])}) )*(?:{named + '|' if named else ''}[a-z]+)"
    at = r"(?:at|across|along|around|against|beside|between|by|for|from|in|into|of|off|on|onto|over|past|through|under)"
    argument = rf"(?:{at} )?{noun}(?: {at} {noun})*"
    parts = [action] if re.fullmatch(r"[a-z]+ and [a-z]+ my .+", action) and _of_oneself(action, rules, named) else re.split(r" and (?:then )?(?:i )?", action)
    moments = [_moment(part, rules, named, argument, self_only) for part in parts]
    return " and ".join(moments) if all(moments) else ""


def on_ones_body(words, rules):
    """(f1172) What somebody shows of themselves, in another's words: "their hands", "the crescent just above their wrist". "" for anything that could be
    a thing they carry ("the coin in my hand")."""
    mine = "|".join(sorted({*rules["own"], *_body_words("body")}, key=len, reverse=True))
    own = rf"\b(?:my|me|mine)(?= (?:[a-z]+ ){{0,2}}(?:{mine})\b)"
    said = " ".join(words.lower().split()).strip(" .!")
    plain = {*rules["small"], *rules["marks"], *rules["where"], *rules["own"], *_body_words("body"), "me", "mine"}
    if not re.search(own, said) or any(w not in plain and not re.fullmatch(r"[a-z]{3,}(?:[^e]ed|ly)", w) for w in said.split()):      # (f1180) every word of it: "my hand axe" is a thing
        return ""
    return re.sub(r"\bmy\b", "their", re.sub(own, "their", said))


def _of_oneself(action, rules, named):
    """(f1169) Something done to one's own body or what is worn on it and to nothing else: "take my hair down", "wipe my mouth on the inside of my shirt".
    Every word of it but the first is known, and one of them is one's own, so it says nothing of the world; "to her" may end it. "" for any other."""
    verb, *rest = re.sub(r"\bme(?= (?:[a-z]+ )?(?:%s)\b)" % "|".join(mine := sorted({*rules["own"], *_body_words("body")})), "my", action).split()
    words = re.sub(rf"\bthe (?=(?:{'|'.join(rules['fastened'])})\b)", "my ", " ".join(rest)) if verb in rules["fastens"] else " ".join(rest)
    rest = words.split()
    words = re.sub(rf"(?:^| )(?:to|at|towards) (?:her|him|them{'|' + named if named else ''})$", "", words)
    known = {*mine, *rules["comes_off"], *rules["small"], *rules["manner"], *_body_words("manner")}
    breath = re.search(r"\b(?:a|some) (?:[a-z]+ )*breaths?$", words)
    does = {*rules["does"], *(w.removesuffix("s") for w in _body_words("transitive"))}      # (f1180) what is done so, by name: any other may free, treat or cost them something
    off = "|".join(rules["comes_off"])
    if (re.search(rf"\b(?:out of|from) (?:the |a |some )?(?:{off})\b", words)                    # out of the mud, which has hold of it
            or verb in rules["frees"] and re.search(rf"\b(?:{'|'.join(mine)}) out$", words)):
        return ""
    if re.search(rf"\b(?:the|a|an|that|this) (?:{'|'.join(mine)})\b(?! of my\b)", words):      # (f1184) "kick the chest open with my boot"
        return ""
    if verb not in does and not (verb == "get" and re.search(rf"\b(?:{off})\b", words)) or not (breath or re.search(rf"\bmy (?:[a-z]+ ){{0,2}}(?:{'|'.join(mine)})\b", words)):
        return ""
    if two := re.match(r"and ([a-z]+) (?=my\b)", words):       # (f1172) "open and close my hands"
        if two[1] not in does:
            return ""
        words = words[two.end():]
    if not all(w in known or re.fullmatch(r"[a-z]+ly", w) for w in words.split()):
        return ""
    return re.sub(r"\bmy\b", "your", " ".join((verb, *rest))).replace(" me ", " your ") if rest else ""


def _moment(action, rules, named, argument, self_only):
    if gesture := _body_motion("i " + action):
        return re.sub(r"\bmy\b", "your", gesture)
    verb, _, rest = action.partition(" ")
    for whole in rules["posture"]:                           # (f1136)
        if action == whole or action.startswith(whole + " ") and (action[len(whole) + 1:] in {*rules["manner"], *_body_words("manner")} or re.fullmatch(r"very [a-z]+", action[len(whole) + 1:])):
            return re.sub(r"\bmy\b", "your", action)
    if verb in rules["gesture"] and (mine := re.fullmatch(r"my ([a-z]+)(?: (?:out|a little|a bit))?", rest)) and mine[1] in {*_body_words("body"), "leg", "legs"}:
        return action
    if done := _of_oneself(action, rules, named):
        return done
    if named and (sense := re.fullmatch(rf"(?:hold|press|put|place) my (ear|eye) (?:to|at|against) "
                                        rf"(?:the |a |an )?(?:[a-z]+ )?(?:{named})", action)):
        return "" if self_only else ("listen" if sense[1] == "ear" else "look closely")
    if verb == "count" and rest.startswith("to "):
        count = rest[3:]
        return action if count in wages.SMALL_NUMBERS or count in wages.TENS else ""
    manner = {*rules["manner"], *_body_words("manner")}
    movement = {w.removesuffix("s") for w in _body_words("intransitive")}
    if verb in rules["sound"]:
        music = re.fullmatch(r"((?:(?:an?|the) (?:(?:old|new|slow|quick|marching|folk|simple) )*(?:song|melody|tune))?)"
                             r"(?: ?while i wait| for (?:the|a) [a-z]+)?", rest)
        if music:
            return " ".join((verb, music[1])).strip()
    if verb in rules["gesture"] or verb in movement:
        if not rest or rest in manner:
            return action
        if named and re.fullmatch(rf"(?:to|at) (?:the )?(?:{named})", rest):
            return verb
    if verb in rules["speech"] and re.fullmatch(rf"(?:myself |that i am )?{argument}", rest):
        return "speak"
    direction, _, toward = rest.partition(" ")
    orient = direction if direction in manner and toward else ""
    target = toward if orient else rest
    if verb in rules["senses"] and (not rest or rest in manner or re.fullmatch(argument, target)):
        if self_only and rest and rest not in manner:
            return ""
        if verb in movement or verb in {"look", "listen", "watch", "count"}:
            return " ".join(w for w in (verb, orient or (rest if rest in manner else "")) if w)
        return "look closely"
    if not self_only and verb in rules["motion"] and (not rest or re.fullmatch(argument, rest.removesuffix(" again"))):
        return verb
    return ""


def addressed_step(ws, actor_id, targets, source):
    """Recognize what this speaker did with a present listener, independent of any response."""
    from engine import addressing
    from scenes import markup
    step = ws.step
    if step is None or step.kind != "other" or markup.conditional(source):
        return ""
    text = " ".join(source.casefold().split()).rstrip(".!")
    parts = re.split(r"(?:,? (?:and then|then) |;\s*)", text)
    clause = parts[-1]
    if len(parts) > 1:
        # (c201) An earlier step may fail while the separately read, literal utterance still stands.
        plan = ws.plan_now or []
        if (not text.startswith("i ") or not any(p is step for p in plan[1:])
                or clause != step.summary.casefold().strip(" .!")):
            return ""
    elif not clause.startswith("i "):
        return ""
    clause = clause.removeprefix("i ")
    if not re.match(addressing.TELLING, clause) or any(c in clause for c in '"“”'):
        return ""
    present = {t.ref.removeprefix("hire:") for t in targets.rows if t.kind == "person"}
    names = {ref: forms for ref, forms in ws.addressees_here(actor_id).items() if ref.removeprefix("hire:") in present}
    read = addressing.as_typed("i " + clause, names)
    return "speak" if len(read) == 1 and len(read[0].who) == 1 and not read[0].mine else ""


def tell(ws, event):
    # (c201) A buffered passage must keep its own outcome when the enclosing line is flushed.
    ws.narrate(passage_facts.Passage(event), "")


def unsupported(ws, actor_id, targets, dropped):
    from engine import act
    if ws.step is not None:
        ws.step._improv_unsettled = True
    ws.refuse_for(actor_id, act.A["unsettled"], private=True)
    if dropped:
        tell(ws, "WHAT DID NOT HAPPEN (the game refused it; never show it happening): "
             + "; ".join(act._said(targets, ch) for ch, _ in dropped) + ".")
    return ""
