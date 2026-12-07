"""Choose among consequences the rules have already prepared for this actor (c205)."""
import json
from dataclasses import dataclass
from functools import lru_cache
from typing import Literal

from pydantic import ConfigDict, Field, create_model

from llm import gateway


SYSTEM = """You interpret the player's declaration in a sandbox RPG. Each numbered option is a complete
action the engine can perform. Select the option that carries out the actor's chosen deed now. Match the
object, method, destination, constraints, expense and who acts. A reason for acting is not a separate deed.
An unstated purpose adds no extra property. Distinguish instructions to others and conditions from choosing
to act now. If a group is offered, choose the group that contains the deed.

Return ordinary for an ordinary independent action or conversation outside these options, including talking
about a possible transaction. Return unsupported for a related method or required effect the available
options cannot carry out. Return clarify if different feasible consequences fit the player's words and
the difference matters to the player. A convenient option that only partly matches the request is insufficient.
Select exactly one choice from the answer schema."""


@dataclass(frozen=True)
class Pick:
    outcome: str
    card: object = None
    alternatives: tuple = ()


# (c205) Each call fits a local-model menu; larger catalogs are narrowed by public properties or offered to the player.
MENU_LIMIT = 32
MENU_CHARACTERS = 6000
ROUTES = {
    "ordinary": "Continue ordinary play using the original words. Speak to someone, ask them a question, show something, travel normally, or try a different independent action.",
    "unsupported": "The requested method needs a missing object, a different effect, or different terms. None of the offered actions meets that requirement.",
    "clarify": "Two or more concrete offered outcomes could each carry out what this actor is requesting now, with materially different consequences.",
}


@lru_cache(maxsize=MENU_LIMIT)
def contract(count):
    if not 1 <= count <= MENU_LIMIT:
        raise ValueError("selection menu outside supported size")
    choices = ("ordinary", "unsupported", "clarify", *(str(i) for i in range(1, count + 1)))
    return create_model("PreparedOfferSelection", __config__=ConfigDict(extra="forbid"),
                        choice=(Literal[choices], ...))


def _fits(labels):
    return len(labels) <= MENU_LIMIT and sum(len(label) for label in labels) <= MENU_CHARACTERS


@lru_cache(maxsize=MENU_LIMIT)
def _alternatives_contract(count):
    keys = tuple(str(i) for i in range(1, count + 1))
    return create_model("PreparedOfferAlternatives", __config__=ConfigDict(extra="forbid"),
                        choices=(list[Literal[keys]], Field(max_length=3)))


def _pick(words, public, labels, groups=False, review=None):
    offers = {str(i): label for i, label in enumerate(labels, 1)}
    request = {"declaration":words, "actor_sees":public, "offers":{**ROUTES, **offers}, "groups":groups}
    system = SYSTEM
    if review is not None:
        request["review"] = review
        system += (" An independent reader flagged a possible conflict and provided two quotations. "
                   "Consider those quotations while making your own fresh choice from the available options.")
    prompt = json.dumps(request, ensure_ascii=False)
    answer = gateway.generate("interpret_action", system, prompt,
                              contract(len(labels)), temperature=0, retries=0, max_tokens=64)
    if answer.choice != "clarify":
        return answer.choice, offers.get(answer.choice), ()
    if review is not None or groups or len(offers) < 2:
        return "unspecified", None, ()
    # (c205) A request for clarification needs competing, relevant offers before the game can put them to a player.
    scope = gateway.generate("interpret_action",
                             "Which numbered offers independently satisfy what the actor could have meant? "
                             "Include only materially distinct readings supported by the actual words and terms. "
                             "A different price, ingredient, purpose, person or condition can disqualify an option. "
                             "Return an empty list if there are fewer than two such readings.",
                             prompt, _alternatives_contract(len(offers)), temperature=0, retries=0, max_tokens=80)
    choices = tuple(dict.fromkeys(offers[key] for key in scope.choices))
    return ("clarify" if len(choices) > 1 else "unspecified"), None, choices


def choose(words, public, cards, *, review=None):
    if not cards:
        return Pick("ordinary" if review is None else "unspecified")
    remaining = list(cards)
    depth = 0
    while True:
        by_label = {}
        for card in remaining:
            by_label.setdefault(card.label, []).append(card)
        if _fits(by_label):
            status, label, alternatives = _pick(words, public, by_label, review=review)
            if label is None:
                return Pick(status, alternatives=tuple(card for name in alternatives for card in by_label[name]))
            matches = by_label[label]
            if len(matches) != 1:
                return Pick("clarify", alternatives=tuple(matches))
            return Pick("matched", matches[0])

        if review is not None:
            return Pick("unspecified")
        if depth >= max(len(card.facets) for card in remaining):
            return Pick("browse")
        groups = {}
        for card in remaining:
            name = card.facets[depth] if len(card.facets) > depth else card.label
            groups.setdefault(name, []).append(card)
        depth += 1
        if len(groups) == 1 or not _fits(groups):
            continue
        status, label, _ = _pick(words, public, groups, groups=True)
        if label is None:
            return Pick(status)
        remaining = groups[label]
