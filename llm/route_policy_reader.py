"""Bind a local journey decision to both original branches before the engine tests its condition."""
from dataclasses import dataclass
import json
import re
from typing import Literal

from pydantic import BaseModel, PrivateAttr

from llm import outcome_reader
from llm.gateway import generate
from scenes import journey_motion


class SourceRoutePolicy(BaseModel):
    test: Literal["person_here", "destination_in_area", "other"]
    subject: str
    when_true: str
    when_false: str


class RoutePolicy(SourceRoutePolicy):
    traveler: Literal["self", "other", "unknown"]


@dataclass(frozen=True, slots=True)
class Program:
    actor: str
    origin: str
    source: str
    destination: str
    condition: str
    subject: str
    object_words: str
    test: str
    area_words: str
    walk_if_true: bool


class Proposal(outcome_reader.OutcomeReading):
    _program: Program = PrivateAttr()


def norm(words):
    return " ".join(words.casefold().replace("\u2019", "'").split()).removeprefix("the ")


def names_person(words, person):
    # (c186) A role title is public; part of a stranger's personal name is not an identity.
    role = norm(person.get("role", ""))
    return norm(words) in {norm(person["name"]), role, role.rpartition(" ")[-1]} - {""}


def contract(subjects, outcomes, *, explicit_self=False):
    shape = SourceRoutePolicy if explicit_self else RoutePolicy
    class Shaped(shape):
        @classmethod
        def model_json_schema(cls, *args, **kwargs):
            schema = super().model_json_schema(*args, **kwargs)
            fields = schema["properties"]
            fields["subject"]["enum"] = ["", *subjects]
            for field in ("when_true", "when_false"):
                fields[field]["enum"] = list(outcomes)
            return schema
    Shaped.__name__ = Shaped.__qualname__ = shape.__name__
    return Shaped


def branches(text):
    return re.fullmatch(r"\s*((if|unless) ([^,.!?;:]+))\s*[,;]\s*([^.!?;]+)[.!;]\s*(?:otherwise|else)\s*,?\s*([^.!?;]+)[.!]?\s*",
                        text, re.I)


def offered(text, frame):
    match = branches(text)
    if not match:
        return False
    exits = {p["id"]: (p["name"], p["type"]) for p in frame.get("exits", [])}
    return any(journey_motion.chosen_destination(clause, exits) for clause in match.groups()[-2:])


def read(text, frame, *, bind_actor=False):
    _, refs = outcome_reader.menu(frame)
    nearby = {k:r for k,r in refs.items() if r["kind"] in {"place","person"}}
    places = {k:tuple(v for v in (r["name"], r.get("type")) if v) for k,r in nearby.items() if r["kind"] == "place"}
    choices = {"stay":"The acting character remains here.", "other":"Other, mixed or unrepresentable."}
    choices.update({"walk_"+k:"The acting character goes to "+labels[0]+"." for k,labels in places.items()})
    source = branches(text)
    explicit_self = bool(bind_actor and source and all(re.match(r"^i(?:['’]ll| will)?\s+", words, re.I)
                         for words in source.groups()[-2:]))
    payload = {"declaration":text, "subjects":{key:{k:v for k,v in ref.items() if k in {"kind","name","role","type"}}
                                          for key,ref in nearby.items()}, "choices":choices}
    model = generate("interpret_action", "Read the player's complete local journey policy. person_here tests a named person's "
                     "present membership in this scene. destination_in_area tests whether the destination lies in the region the player "
                     "named. For when_true and when_false choose what the PLAYER actually does in each of those worlds. Account for "
                     "negation, unless and who moves. A wish, quotation, prediction or instruction to someone else does not move "
                     "the player. Use other for an unsupported condition, missing alternative or any additional deed.",
                     json.dumps(payload,ensure_ascii=False), contract(nearby,choices, explicit_self=explicit_self),
                     temperature=0,retries=0,max_tokens=320)

    def reject(reason):
        raise outcome_reader.UnboundReading(reason, model)

    if not source or (not explicit_self and model.traveler != "self") or model.test == "other":
        reject("no complete present two-branch route owned by this actor")
    condition, connective, fact, first, second = source.groups()
    moves = [journey_motion.chosen_destination(branch,places) for branch in (first,second)]
    stays = [bool(re.fullmatch(r"(?:i|i'll|i will|we|we'll|we will) (?:stay|remain) (?:right here|here|put|where (?:i am|we are))",
                              " ".join(branch.casefold().replace("\u2019", "'").split()))) for branch in (first,second)]
    if (bool(moves[0]),bool(moves[1]),*stays) not in {(True,False,False,True),(False,True,True,False)}:
        reject("both arms must be fully accounted for by one self-chosen route and one stay")
    destination = moves[0] or moves[1]
    area = ""
    if model.test == "person_here":
        reading = re.fullmatch(r"(.+?) (?:is|stands) (here|present|absent|not here|not present)",fact,re.I)
        if not reading:
            reject("the stated test does not establish current presence")
        subject, predicate = reading.groups()
        hits = [k for k,v in nearby.items() if v["kind"]=="person" and names_person(subject,v)]
        positive = predicate.casefold() in {"here","present"}
    else:
        reading = re.fullmatch(r"(.+?) (?:is|lies) (not )?in (.+)",fact,re.I)
        if not reading:
            reject("the stated test does not establish map membership")
        subject, negative, area = reading.groups()
        hits = [k for k,labels in places.items() if norm(subject) in {norm(v) for v in labels}]
        if hits != [destination]:
            reject("the map test is not about the walk's own unique endpoint")
        positive = not negative
    if hits != [model.subject]:
        reject("the condition's subject is absent, ambiguous, or different")
    first_when_true = (connective.casefold() == "if") == positive
    walk_if_true = (moves[0] is not None) == first_when_true
    yes, no = ("walk_"+destination,"stay") if walk_if_true else ("stay","walk_"+destination)
    if (model.when_true,model.when_false) != (yes,no):
        reject("the two proposed outcomes disagree with the complete source")
    answer = Proposal(deeds=[outcome_reader.OutcomeDeed(words=text,effect="walk",timing="conditional",who="self",
                      target=destination,listener="",amount=0,condition=condition,price_words="")])
    answer._program = Program(frame["actor"],frame["place"]["id"],text,refs[destination]["id"],condition,
                              refs[model.subject]["id"],subject,model.test,area,walk_if_true)
    return answer,refs
