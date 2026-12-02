"""(c210) The relief check: whether the player's words are an attempt that could relieve a road need, judged by one small model call
and counted by the engine only when its quote is a run of the player's own words (docs/measure/62_trial/relief-check-plan.md).

It is asked outside the operation that needs it (budget.yaml asked_outside, engine/asked.py): the request is built only from what the
operation's rollback restores, so the attempt that stands asks the same bytes. The verdict lives on that operation (Operation.relief,
read by granted) and is never saved. Inside an operation it is asked only from a restartable one (scenes/world.py asked_operation):
inside a plain one the call would be made inside the transaction, so allowed refuses it as a fault (InsideTransaction)."""
from __future__ import annotations

from engine import asked, operation, roads


class InsideTransaction(RuntimeError):
    """(c210) A relief check reached inside a plain operation: it is asked only inside a restartable operation, or with none open."""

SYSTEM = (
    "You judge one thing in a text role-playing game: whether what the player typed is an attempt that could relieve the "
    "predicament in front of their character, using what the character has.\n"
    "Rules:\n"
    "- Judge only what the player's words state the character does. Never supply a method the words do not state.\n"
    "- A line that only declares the outcome states no method.\n"
    "- Comfort, talk, waiting, or care that does not act on the predicament itself does not relieve it.\n"
    "- A method that needs something the character does not have does not count.\n"
    "- A method may be terse, unusual, or use the companion. Judge whether it would really act on the predicament, not whether "
    "it would surely succeed.\n"
    "- The character has only what the Character line lists, their own body and clothing, and the things the Predicament and "
    "Scene lines show.\n"                                                          # (c210) not in the bench: the game lists, it never denies
    "- An offer of help that names no method (\"I help him\") states ordinary effort: the character's own hands and strength "
    "put to the predicament. Judge that.\n"                                        # (c210) not in the bench: the owner's D2, plain help is judged
    "First copy, word for word, the part of the player's line that acts on the predicament, or leave it empty if no part does. "
    "Then answer relieves: yes or no.")


def _caps() -> dict:
    return roads.R["relief_check"]


def _last_space(text: str) -> int:
    return max((i for i, ch in enumerate(text) if ch.isspace()), default=0)


def _within(text: str, cap: int) -> str:
    """The text cut to at most `cap` characters at a word boundary, never inside a word."""
    if len(text) <= cap:
        return text
    return (text[:cap] if text[cap].isspace() else text[:_last_space(text[:cap])]).rstrip()


def _listed(names: list[str], cap: int, sep: str = ", ") -> str:
    shown = names[:cap]
    more = len(names) - len(shown)
    return sep.join(shown) + (f"{sep}and {more} more" if more > 0 else "")


def _companion(ws, member: dict) -> str:
    from engine import entities
    kind = " ".join(x for x in (entities.people_word(ws.world, member.get("people", "")), (member.get("role") or "").replace("_", " ")) if x)
    blurb = (member.get("blurb") or "").strip()
    return member["name"] + (f" ({kind})" if kind else "") + (f", {blurb}" if blurb else "")


def _animal(ws, companion) -> str:
    from engine import entities
    kind = entities.people_word(ws.world, companion.creature) or companion.kind
    return companion.name + (f" ({kind})" if kind else "")


def means(ws, actor_id: str) -> str:
    """What the character has, from the game's state: the ruling's sources (engine/act.py request) plus coins and the companions with
    them, each list in a fixed order and capped (road.yaml relief_check list_items)."""
    from engine import inventory, presence
    cap = _caps()["list_items"]
    state = ws.player_of(actor_id)
    c = state.character
    gear = _listed([c.equipment[slot].name for slot in sorted(c.equipment)], cap) or "nothing"
    pack = _listed([inventory.label(i) for i in c.inventory], cap) or "nothing"
    abilities = _listed([a.name for a in c.actives], cap) or "none"
    mates = [_companion(ws, m) for m in presence.hires(ws, actor_id, assisting=True) if m.get("name")]
    mates += [_animal(ws, x) for x in presence.companions_here(state)]
    return (f"level {c.level} {c.custom_class or c.archetype.value}; wears and carries {gear}; in the pack {pack}; "
            f"abilities {abilities}; {c.coins} coins; companions with them: {_listed(mates, cap, '; ') or 'none'}")


def request(need: str, holder: str, scenery: str, means: str, line: str) -> str:
    """The user message: the bench's labels and order (tools/relief_bench.py user_message), with the holder added. No id of any kind."""
    return f"Predicament: {need}\nWho is in it: {holder}\nScene: {scenery}\nCharacter: {means}\nPlayer typed: {line}"


def prompt(ws, actor_id: str, option: dict, text: str) -> str:
    """The request for this option and line: the holder as this character's scene names them, the stop's scenery as stored at arrival."""
    from engine import road_rescue
    road = ws.player_of(actor_id).road or {}
    label = road_rescue.holder_label(ws, actor_id, option) or (road.get("aid") or {}).get("name", "")
    scenery = _within(" ".join((road.get("place") or {}).get("visible") or []), _caps()["scenery_chars"])
    return request(option["need"], label, scenery, means(ws, actor_id), text)


def ask(ws, actor_id: str, option: dict, text: str):
    """The model's answer (llm/contracts.py ReliefCheck), or None when it could not be asked. Only a model failure is caught: an
    Interrupt, the restart signal (asked.NeedAnswer) and the game's own faults pass through."""
    from llm.contracts import ReliefCheck
    from llm.gateway import LLMError, generate
    user = prompt(ws, actor_id, option, text)
    try:
        return generate("relief_check", SYSTEM, user, ReliefCheck, temperature=0.1, retries=1, max_tokens=200)
    except LLMError:
        return None


def allowed(ws, actor_id: str, option: dict | None, text: str) -> bool | None:
    """True only for a yes whose quote is a run of `text`'s words (scenes/road_reading.py quoted); False for any other answer; None when
    the check could not be asked. An option with no condition has nothing to withhold: it returns None and asks nothing, and callers
    never call it then. The verdict is kept on the current operation (Operation.relief, keyed by actor, condition id and text), so a
    second call in the same attempt asks nothing. Inside a plain operation it raises InsideTransaction; with none open it just asks."""
    if not option or not option["condition"]:
        return None
    from scenes.road_reading import quoted
    op = operation.current()
    key = (actor_id, option["condition"], text)
    if op is not None and key in op.relief:
        return op.relief[key]
    if op is not None and asked.serving() is None:
        raise InsideTransaction(f"relief_check for {option['condition']}: a relief check is asked only inside a restartable operation "
                                f"(asked_operation), never inside a plain operation's transaction ({op.kind})")
    answer = ask(ws, actor_id, option, text)
    verdict = None
    if answer is not None:
        quote = answer.quote
        if len(quote) >= _caps()["quote_chars"]:  # (c210) the grammar closed it at its cap, maybe inside a word: that partial word goes
            quote = quote[:_last_space(quote)]
        verdict = answer.relieves == "yes" and quoted(quote, text)
    if op is not None:                         # (c210) recorded after the answer returns: only the attempt that stands holds it
        op.relief[key] = verdict
    return verdict


def granted(actor_id: str, condition_id: str, text: str | None = None) -> bool:
    """Whether the operation open now holds a yes of the relief check for this actor and condition (and for these exact words, when
    given). Never asks the model; False with no operation open, and for a no or a check that could not be asked: it fails closed."""
    return held(operation.current(), actor_id, condition_id, text)


def held(op, actor_id: str, condition_id: str, text: str | None = None) -> bool:
    """granted, read from the operation given: the road write check's commit reads the one it verifies (c210)."""
    if op is None:
        return False
    return any(verdict is True and who == actor_id and condition == condition_id and (text is None or words == text)
               for (who, condition, words), verdict in op.relief.items())
