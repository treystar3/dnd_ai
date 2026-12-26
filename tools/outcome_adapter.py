"""Exercise an alternative primary reader through the ordinary action pipeline in a diagnostic run."""
from contextlib import contextmanager
import re


_ONSET = r"(?:only (?:if|when|after)|if|unless|when|once|after|provided(?: that)?|as soon as|on condition that)"
_GUARD = rf"(?P<guard>{_ONSET} (?P<event>[\w'’-]+(?: [\w'’-]+)*?))"
_WAIT = r"(?P<wait>(?:i|we)\b.+)"
_WAIT_FORMS = tuple(re.compile(form, re.I) for form in (rf"{_GUARD},? {_WAIT}", rf"{_WAIT},? {_GUARD}"))


def guarded_wait_duration(source, condition, now):
    from engine import addressing, clock
    from scenes import journey_motion

    # (c196) Removing the complete onset condition must leave exactly one independently timed wait.
    parts = addressing.parts(source)
    if len(parts) != 1 or parts[0].quoted or parts[0].text.endswith("?") or condition not in source:
        return None
    text = " ".join(parts[0].text.rstrip(".!").split())
    copied = " ".join(condition.replace(addressing.APOS, "'").strip(" \t\r\n,.!").split())
    for form in _WAIT_FORMS:
        match = form.fullmatch(text)
        if not match or copied not in (match["guard"], match["event"]) or re.search(r"\b(?:and|or|but|then)\b", match["event"], re.I):
            continue
        wait = match["wait"].removesuffix(",")
        duration = clock.sourced_wait(wait, wait, now)
        if duration and journey_motion.bounded_wait(wait, duration, now):
            return duration
    return None


def lower(ws, reading, refs):
    import config
    from engine import clock, features, inventory

    actions = []
    for deed in reading.deeds:
        effect = deed.effect
        ref = refs.get(deed.target, {})
        listener = refs.get(deed.listener, {})
        if deed.who != "self" or deed.timing not in {"now", "conditional"}:
            raise ValueError("this actor and timing have no equivalent ordinary action")
        if deed.timing == "conditional" and effect not in {"walk", "acquire", "bid"}:
            raise ValueError("no enrolled authority for this conditional effect")
        if listener and listener["kind"] != "person":
            raise ValueError("the nominated listener is not a person")
        if effect in {"acquire", "bid", "price", "service"} and ref.get("kind") == "goods":
            if not inventory.RULES.get("verify_purchase_authority"):
                raise ValueError("purchase authority disabled")
            if ref["ware_kind"] != "stock" and not (ref["ware_kind"] == "ware" and ref["purpose"] in {"item", "material"}):
                raise ValueError("the ordinary handler owns this service or nonphysical ware")
            if listener and listener["id"] != ref["seller"]:
                raise ValueError("addressed person differs from the nominated counter")
            if effect in {"price", "service"}:
                action = dict(kind="talk", target=ref["seller"], speech=deed.words)
            else:
                action = dict(kind="buy" if effect == "acquire" else "haggle", target=ref["seller"],
                              ware=ref["id"], count=deed.amount or 1)
        elif effect == "walk" and ref.get("kind") == "place" and (config.LOCAL_JOURNEY_AUTHORITY or
                config.SCOPED_JOURNEYS and getattr(reading, "_program", None)):
            action = dict(kind="move", destination=ref["id"])
        elif effect == "directions" and ref.get("kind") == "place" and config.LOCAL_JOURNEY_AUTHORITY:
            target = listener.get("id") or (ws.partner.id if ws.partner and ws.partner in ws.present else "")
            if not target:
                raise ValueError("no grounded listener for the route question")
            action = dict(kind="talk", target=target, speech=deed.words)
        elif effect in {"address", "service"} and (listener or ref).get("kind") == "person":
            if ref and listener and ref["id"] != listener["id"]:
                raise ValueError("two different listeners nominated")
            action = dict(kind="talk", target=(listener or ref)["id"], speech=deed.words)
        elif effect in {"operate", "inspect"} and ref.get("kind") == "feature" and config.REGISTERED_OPENING:
            if effect == "operate":
                part, _ = features.resolve(ws, ref["id"], ws.player_of(ws.acting).location)
                if not part or not features.operable(part):
                    raise ValueError("no registered state transition owner for this feature")
            action = dict(kind="other" if effect == "operate" else "look", target=ref["id"])
        elif effect == "wait" and not ref:
            from scenes import journey_motion
            duration = clock.sourced_wait(deed.words, deed.words, ws.minutes)
            if not duration or not journey_motion.bounded_wait(deed.words, duration, ws.minutes):
                raise ValueError("no fixed wait bound by the game's clock")
            action = dict(kind="wait", wait_minutes=duration)
        else:
            raise ValueError("effect or target outside enrolled ordinary actions")
        actions.append(dict(action, summary=deed.words))
    if not actions:
        raise ValueError("empty outcome reading")
    return actions


@contextmanager
def installed(ws, declaration, records, mode, *, recover_checkout=False, posted_checkout=False):
    from llm import outcome_reader
    from llm.contracts import ActionPlan, reader_contract
    from llm.gateway import LLMError
    from scenes import inference_frame, inference_trial, world

    candidate = outcome_reader
    if mode == "previews":
        from llm import preview_reader
        candidate = preview_reader
    elif mode == "contrasts":
        from llm import contrast_reader
        candidate = contrast_reader
    elif mode == "choices":
        from llm import choice_reader
        candidate = choice_reader
    elif mode == "routes":
        from llm import route_policy_reader
        candidate = route_policy_reader
    elif mode in {"invoices", "assisted"}:
        from llm import invoice_reader
        candidate = invoice_reader
    generate = world.generate
    attempted = False
    wait_condition = None

    def read(task, system, prompt, contract, **kwargs):
        nonlocal attempted, wait_condition
        if task != "interpret_action" or attempted:
            return generate(task, system, prompt, contract, **kwargs)
        attempted = True
        record = {"candidate": mode, "origin": "ordinary_fallback", "outcome": None, "lowered": [], "reason": ""}
        records.append(record)
        try:
            if contract is not reader_contract(ActionPlan):          # (f1052) the reader's own, with the slots its keys ask for
                raise ValueError("the game's specialized primary contract still owns this input")
            frame = inference_frame.build(ws)
            reader = candidate
            component = mode
            if mode == "composed":
                from llm import choice_reader, route_policy_reader
                reader, component = ((route_policy_reader, "routes") if route_policy_reader.offered(declaration, frame)
                                     else (choice_reader, "choices"))
                record["component"] = component
            kwargs_read = {"disclose_schema": True} if mode == "disclosed" else {}
            if mode == "assisted":
                kwargs_read["challenge"] = False
            if mode == "composed" and component == "routes":
                kwargs_read["bind_actor"] = True
            reading, refs = reader.read(declaration, frame, **kwargs_read)
            record["outcome"] = reading.model_dump()
            if len(reading.deeds) == 1:
                deed = reading.deeds[0]
                if (deed.who == "self" and deed.effect == "wait" and deed.timing == "conditional"
                        and deed.words == declaration and deed.condition.strip()
                        and (duration := guarded_wait_duration(declaration, deed.condition, ws.minutes))):
                    wait_condition = deed.condition, duration, record
            if table := getattr(reading, "_decision_table", None):
                record["decision_table"] = table
            actions = lower(ws, reading, refs)
            proposal = contract.model_validate({"actions": actions}, context=kwargs.get("validation_context"))
            if proposal.dropped:
                raise ValueError("ordinary contract would drop or combine parts of the alternative reading")
        except (ValueError, LLMError) as err:
            if table := getattr(err, "decision_table", None):
                record["decision_table"] = table
            rejected = getattr(err, "reading", None)
            if rejected is not None:
                if isinstance(rejected, outcome_reader.OutcomeReading):
                    record["outcome"] = rejected.model_dump()
                else:
                    record["rejected"] = rejected.model_dump()
            record["reason"] = str(err)
            return generate(task, system, prompt, contract, **kwargs)
        # (c186) A lowered proposal still goes through audits, player authority, normal settlement and the writer.
        record.update(origin=component, lowered=[a.model_dump(exclude_defaults=True) for a in proposal.actions])
        if nominate:
            nominate(reading, refs, record)
        if nominate_route:
            nominate_route(reading, record)
        if nominate_posted:
            nominate_posted(reading, refs, record)
        return proposal

    nominate = review = None
    if recover_checkout:
        from tools import checkout_recovery
        nominate, review = checkout_recovery.callbacks(ws, declaration)
    nominate_route = journey = None
    if mode in {"routes", "composed"}:
        from scenes import route_policy
        nominate_route, journey = route_policy.callbacks(ws, declaration)
    from tools import posted_checkout as checkout
    nominate_posted, posted = checkout.callbacks(ws, declaration, allow_checkout=posted_checkout)

    def final_scope(plan):
        if not wait_condition or len(plan) != 1:
            return None
        condition, duration, record = wait_condition
        step = plan[0]
        if (step.kind != "wait" or step.wait_until or step.wait_minutes not in (0, duration)
                or getattr(step, "_material_guard", None)):
            return None
        record["withheld_condition"] = condition
        return "Ask whether the player wants to wait now or only after the stated condition is met."

    with inference_trial.use(ws, declaration, read, review, journey, posted, final_scope=final_scope):
        yield
