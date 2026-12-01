"""Bounded discovery of one chosen native act from typed facts and consequences (c209)."""
from __future__ import annotations

from collections import defaultdict, deque
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from itertools import chain
from types import MappingProxyType

from engine.contract_limits import LIMITS


@dataclass(frozen=True, order=True)
class Value:
    kind: str
    ref: str

    def __post_init__(self):
        if not isinstance(self.kind, str) or not self.kind or not isinstance(self.ref, str) or not self.ref:
            raise ValueError("A concrete operand requires a type and an identity.")


@dataclass(frozen=True)
class Var:
    kind: str
    name: str
    scope: int = field(default=0, repr=False)

    def __post_init__(self):
        if not isinstance(self.kind, str) or not self.kind or not isinstance(self.name, str) or not self.name:
            raise ValueError("A variable requires a type and a name.")


type Term = Value | Var
type Roles = tuple[tuple[str, Term], ...]


@dataclass(frozen=True)
class Predicate:
    name: str
    args: tuple[Term, ...]

    @property
    def signature(self):
        return self.name, tuple(arg.kind for arg in self.args)

    @property
    def ground(self):
        return all(isinstance(arg, Value) for arg in self.args)

    def map(self, fn):
        return Predicate(self.name, tuple(fn(arg) for arg in self.args))


def pred(name, *args):
    if not isinstance(name, str) or not name or not all(isinstance(arg, (Value, Var)) for arg in args):
        raise ValueError("A named predicate requires typed operands.")
    return Predicate(name, args)


@dataclass(frozen=True)
class Rule:
    rule_id: str
    version: int
    produces: Predicate
    requires: tuple[Predicate, ...] = ()
    family: str = field(default="", kw_only=True)
    roles: Roles = field(default=(), kw_only=True)
    consumer: str = field(default="", kw_only=True)
    terms: tuple[str, ...] = field(default=(), kw_only=True)
    principal: str = field(default="actor", kw_only=True)

    def __post_init__(self):
        if not self.rule_id or type(self.version) is not int or self.version < 1 or not self.consumer:
            raise ValueError("Each rule needs its native identity, version and consumer.")
        names = dict(self.roles)
        if len(names) != len(self.roles) or self.family and self.principal not in names:
            raise ValueError("Native writer slots must be unique and include the acting role.")


@dataclass(frozen=True)
class Authority:
    family: str
    bound: Mapping[str, Value]
    delegated: frozenset[str] = frozenset()

    def __post_init__(self):
        if not all(isinstance(value, Value) for value in self.bound.values()) or self.bound.keys() & self.delegated:
            raise ValueError("A slot must be concretely bound or delegated.")
        object.__setattr__(self, "bound", MappingProxyType(dict(self.bound)))
        object.__setattr__(self, "delegated", frozenset(self.delegated))


@dataclass(frozen=True)
class Step:
    rule_id: str
    version: int
    family: str
    roles: Roles
    consumer: str
    produces: Predicate
    requires: tuple[Predicate, ...]
    terms: tuple[str, ...]

    @classmethod
    def scoped(cls, rule, scope):
        def fresh(term):
            return replace(term, scope=scope) if isinstance(term, Var) else term

        return cls(rule.rule_id, rule.version, rule.family, tuple((name, fresh(term)) for name, term in rule.roles),
                   rule.consumer, rule.produces.map(fresh), tuple(p.map(fresh) for p in rule.requires), rule.terms)

    def resolved(self, bindings):
        def bound(term):
            return _resolve(term, bindings)

        return replace(self, roles=tuple((n, bound(t)) for n, t in self.roles), produces=self.produces.map(bound),
                       requires=tuple(p.map(bound) for p in self.requires))


@dataclass(frozen=True)
class Offer:
    writer: Step
    links: tuple[Step, ...]
    authorized: bool


@dataclass(frozen=True)
class Result:
    status: str
    offers: tuple[Offer, ...]
    examined: int

    @classmethod
    def collect(cls, offers, examined, truncated, max_choices):
        allowed = tuple(o for o in offers if o.authorized)
        choices = allowed or tuple(offers)
        if truncated or len(choices) > max_choices:
            status = "incomplete"
        elif len(allowed) == 1:
            status = "ready"
        elif choices:
            status = "choice"
        else:
            status = "unresolved"
        return cls(status, choices[:max_choices], examined)


@dataclass
class SearchBudget:
    limit: int
    used: int = field(default=0, init=False)

    def __post_init__(self):
        if type(self.limit) is not int or self.limit < 0:
            raise ValueError("The shared discovery budget must be a nonnegative integer.")

    @property
    def remaining(self):
        return self.limit - self.used

    def take(self):
        if self.remaining <= 0:
            return False
        self.used += 1
        return True


def _resolve(term, bindings):
    while isinstance(term, Var) and term in bindings:
        term = bindings[term]
    return term


def _join(left, right, bindings):
    for first, second in zip(left, right, strict=True):
        first, second = _resolve(first, bindings), _resolve(second, bindings)
        if first == second:
            continue
        if first.kind != second.kind:
            return False
        if isinstance(first, Var):
            bindings[first] = second
        elif isinstance(second, Var):
            bindings[second] = first
        else:
            return False
    return True


@dataclass(frozen=True)
class _Need:
    predicate: Predicate
    ancestors: tuple[Predicate, ...] = ()


def _variant(predicate):
    names = {}
    return predicate.map(lambda t: Var(t.kind, str(names.setdefault(t, len(names)))) if isinstance(t, Var) else t)


class Registry:
    def __init__(self, rules: Iterable[Rule]):
        self._producers = defaultdict(list)
        self._rules = {}
        for rule in sorted(rules, key=lambda row: row.rule_id):
            if rule.rule_id in self._rules:
                raise ValueError(f"Duplicate native rule {rule.rule_id}")
            self._rules[rule.rule_id] = rule
            self._producers[rule.produces.signature].append(rule)

    def _offer(self, raw_steps, bindings, authority):
        steps = tuple(step.resolved(bindings) for step in raw_steps)
        for step in steps:
            if (not step.produces.ground or not all(p.ground for p in step.requires)
                    or not all(isinstance(term, Value) for _, term in step.roles)):
                return None
        writer = next((step for step in steps if step.family), None)
        if writer is None:
            return None
        names = dict(writer.roles).keys()
        authorized = (writer.family == authority.family and self._rules[writer.rule_id].principal in authority.bound
                      and authority.bound.keys() <= names and names <= authority.bound.keys() | authority.delegated)
        return Offer(writer, steps, authorized)

    def verify(self, goal, facts, authority, *, writer_id, consequence_id):
        """Check a named writer and consequence with all writer roles fixed, without producer discovery."""
        writer, consequence = self._rules.get(writer_id), self._rules.get(consequence_id)
        held = Result("unresolved", (), 0)
        if (not goal.ground or not writer or not consequence or consequence.family or not writer.family
                or writer.family != authority.family or authority.delegated
                or dict(writer.roles).keys() != authority.bound.keys() or consequence.produces.signature != goal.signature):
            return held
        evidence = set(facts)
        if not all(fact.ground for fact in evidence):
            raise ValueError("Only concrete evidence is admissible.")
        act = Step.scoped(writer, 1)
        subst = {}
        if not _join((t for _, t in act.roles), (authority.bound[n] for n, _ in act.roles), subst):
            return held
        act = act.resolved(subst)
        if not act.produces.ground or not evidence.issuperset(act.requires):
            return held
        consequence = Step.scoped(consequence, 2)
        if not _join(consequence.produces.args, goal.args, subst):
            return held
        for premise in consequence.requires:
            if premise.signature != act.produces.signature:
                continue
            joined = dict(subst)
            if not _join(premise.args, act.produces.args, joined):
                continue
            link = consequence.resolved(joined)
            if all(p == act.produces or p in evidence for p in link.requires):
                if offer := self._offer((link, act), joined, authority):
                    return Result("ready", (offer,), 0)
        return held

    def solve(self, goal: Predicate, facts: Iterable[Predicate], authority: Authority, *,
              indexed=True, max_depth=LIMITS["search_depth"], max_bindings=LIMITS["bindings"],
              max_choices=LIMITS["choices"], budget: SearchBudget | None = None):
        """Search one grounded occurrence. Only the writer on a ready result is executable."""
        if not goal.ground or any(type(n) is not int or n < 0 for n in (max_depth, max_bindings, max_choices)):
            raise ValueError("Discovery needs a concrete goal and nonnegative integer search limits.")
        if not indexed:
            return Result("unresolved", (), 0)
        if budget is None:
            budget = SearchBudget(max_bindings)
        evidence = defaultdict(set)
        for fact in facts:
            if not fact.ground:
                raise ValueError("Only concrete evidence is admissible.")
            evidence[fact.signature].add(fact)
        evidence = {signature: sorted(rows, key=lambda fact: fact.args) for signature, rows in evidence.items()}

        frontier = deque([((_Need(goal),), {}, ())])
        seen, offers = set(), {}
        examined, truncated = 0, False
        while frontier:
            needs, bindings, steps = frontier.popleft()
            if not needs:
                if offer := self._offer(steps, bindings, authority):
                    writer = offer.writer
                    material_terms = tuple(sorted(t for s in offer.links for t in s.terms))
                    offers.setdefault((writer.rule_id, writer.version, writer.roles, material_terms), offer)
                continue
            head, rest = needs[0], needs[1:]
            resolved = lambda t: _resolve(t, bindings)
            wanted = head.predicate.map(resolved)
            cyclic = _variant(wanted) in (_variant(p.map(resolved)) for p in head.ancestors)
            # (c209) Keep the other obligations and the chosen occurrence when joining converging proofs.
            state = (tuple((n.predicate.map(resolved), tuple(p.map(resolved) for p in n.ancestors)) for n in needs),
                     tuple(s.resolved(bindings) for s in steps))
            if state in seen:
                continue
            seen.add(state)
            signature = wanted.signature
            producers = () if cyclic else self._producers.get(signature, ())
            candidates = chain(evidence.get(signature, ()), producers)
            for candidate in candidates:
                if examined >= max_bindings or not budget.take():
                    return Result.collect(offers.values(), examined, True, max_choices)
                examined += 1
                next_bindings = dict(bindings)
                if isinstance(candidate, Predicate):
                    if _join(wanted.args, candidate.args, next_bindings):
                        frontier.append((rest, next_bindings, steps))
                    continue
                step = Step.scoped(candidate, len(steps) + 1)
                if not _join(wanted.args, step.produces.args, next_bindings):
                    continue
                if step.family:
                    if any(prior.family for prior in steps):
                        continue
                    slots = dict(step.roles)
                    common = [name for name in authority.bound if name in slots]
                    if not _join((slots[n] for n in common), (authority.bound[n] for n in common), next_bindings):
                        continue
                if len(head.ancestors) >= max_depth:
                    truncated = True
                    continue
                ancestors = (*head.ancestors, wanted)
                prerequisites = tuple(_Need(p, ancestors) for p in step.requires)
                frontier.append((prerequisites + rest, next_bindings, (*steps, step)))

        return Result.collect(offers.values(), examined, truncated, max_choices)
