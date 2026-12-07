"""(c209) Discover a native writer from its future consequence and exact public evidence."""
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from engine.action_planner import Authority, Registry, Rule, SearchBudget, Value, Var, pred


actor = Value("actor", "player:17")
other = Value("actor", "player:22")
item = Value("item", "object:8@3")
twin = Value("item", "object:9@1")
support = Value("support", "feature:17@2")
old_support = Value("support", "feature:17@1")
between = Value("relation", "pinched")
on = Value("relation", "moving")
a, i, s, r = (Var("actor", "a"), Var("item", "i"), Var("support", "s"), Var("relation", "r"))
goal = pred("FallsOnOpening", item, support)
authority = Authority("position", {"actor": actor, "item": item, "support": support}, frozenset({"relation"}))
fall = Rule("drop", 2, pred("FallsOnOpening", i, s), (pred("Closed", s), pred("Placed", i, s, between)),
            consumer="native.motion")
place = Rule("place", 4, pred("Placed", i, s, r), (pred("Reach", a, i, s), pred("Surface", s, r)),
             family="position", roles=(("actor", a), ("item", i), ("support", s), ("relation", r)),
             consumer="native.place")
facts = (pred("Closed", support), pred("Reach", actor, item, support), pred("Surface", support, between))


def discovery():
    registry = Registry([place, fall])
    ready = registry.solve(goal, facts, authority)
    assert ready.status == "ready", ready
    offer, = ready.offers
    assert offer.authorized and offer.writer.rule_id == "place"
    assert dict(offer.writer.roles) == dict(authority.bound, relation=between)
    assert {(s.rule_id, s.version, s.consumer) for s in offer.links} == {
        ("drop", 2, "native.motion"), ("place", 4, "native.place")}
    assert registry.solve(goal, facts, authority, indexed=False).status == "unresolved"
    assert registry.solve(pred("FallsImmediately", item, support), facts, authority).status == "unresolved"
    for invalid in (pred("Reach", other, item, support), pred("Reach", actor, twin, support),
                    pred("Reach", actor, item, old_support), pred("Reach", actor, item, Value("item", support.ref))):
        assert registry.solve(goal, (facts[0], invalid, facts[2]), authority).status == "unresolved", invalid
    for restricted in (Authority("inspect", authority.bound, authority.delegated),
                       Authority("position", authority.bound, frozenset()),
                       Authority("", {}, frozenset())):
        proposed = registry.solve(goal, facts, restricted)
        assert proposed.status == "choice" and not any(o.authorized for o in proposed.offers), proposed
    wrong_relation = Authority("position", dict(authority.bound, relation=on))
    assert registry.solve(goal, facts, wrong_relation).status == "unresolved"
    assert registry.solve(goal, (facts[0], pred("Placed", item, support, between)), authority).status == "unresolved"
    loose = Authority("position", {}, frozenset({"actor", "item", "support", "relation"}))
    assert registry.solve(goal, facts, loose).status == "choice"
    extra = Rule("walk", 1, pred("Reach", a, i, s), family="travel",
                 roles=(("actor", a), ("item", i), ("support", s)), consumer="travel.walk")
    assert Registry([extra, fall, place]).solve(goal, (facts[0], facts[2]), authority).status == "unresolved"


def multiple_producers():
    second = replace(fall, rule_id="release", requires=(pred("Placed", i, s, on),))
    alternative_facts = (*facts, pred("Surface", support, on))
    rules = [second, place, fall]
    both = Registry(rules).solve(goal, alternative_facts, authority)
    assert both.status == "choice", both
    assert {dict(offer.writer.roles)["relation"] for offer in both.offers} == {between, on}
    assert Registry(reversed(rules)).solve(goal, reversed(alternative_facts), authority) == both
    limited = Registry(rules).solve(goal, alternative_facts, authority, max_choices=1)
    assert limited.status == "incomplete" and len(limited.offers) == 1
    same = replace(fall, rule_id="another_expression_of_drop")
    only = Registry([same, place, fall]).solve(goal, facts, authority)
    assert only.status == "ready" and len(only.offers) == 1, only
    noisy = replace(same, terms=("heard at the next station",))
    assert Registry([noisy, place, fall]).solve(goal, facts, authority).status == "choice"
    different = replace(place, rule_id="borrow-another-tool", family="borrowing")
    scoped = Registry([different, fall, place]).solve(goal, facts, authority)
    assert scoped.status == "ready" and [o.writer.rule_id for o in scoped.offers] == ["place"]

    # (c209) Independently declared types and predicates protect against a placement recipe.
    sheet, bobbin, direction = Value("sheet", "pattern23"), Value("bobbin", "b8"), Value("weave", "cross")
    h, b, d = Var("sheet", "s"), Var("bobbin", "b"), Var("weave", "d")
    mark = Rule("pattern_on_advance", 3, pred("RibOnAdvance", h), (pred("Threaded", h, b, direction),),
                consumer="loom.advance")
    thread = Rule("thread", 1, pred("Threaded", h, b, d), (pred("AtLoom", a, h, b),),
                  family="threading", roles=(("operator", a), ("bobbin", b), ("pattern", h), ("weave", d)),
                  consumer="loom.thread", principal="operator")
    allowed = Authority("threading", {"operator": actor, "bobbin": bobbin, "pattern": sheet}, frozenset({"weave"}))
    result = Registry([mark, thread]).solve(pred("RibOnAdvance", sheet), (pred("AtLoom", actor, sheet, bobbin),), allowed)
    assert result.status == "ready" and dict(result.offers[0].writer.roles)["weave"] == direction


def bounds_and_joins():
    registry = Registry([fall, place])
    assert registry.solve(goal, facts, authority, max_bindings=1).status == "incomplete"
    assert registry.solve(goal, facts, authority, max_depth=1).status == "incomplete"
    assert registry.solve(goal, facts, authority, max_depth=2).status == "ready"
    exact = registry.solve(goal, facts, authority).examined
    shared = SearchBudget(exact + 1)
    assert registry.solve(goal, facts, authority, budget=shared).status == "ready"
    exhausted = registry.solve(goal, facts, authority, budget=shared)
    assert exhausted.status == "incomplete" and exhausted.examined == 1 and shared.remaining == 0
    assert not registry.solve(goal, facts, authority, budget=shared).offers
    bad_facts = tuple(pred("Reach", other, Value("item", str(n)), support) for n in range(200))
    bounded = registry.solve(goal, (facts[0], *bad_facts, *facts[1:]), authority, max_bindings=8)
    assert bounded.status == "incomplete" and bounded.examined == 8, bounded
    cycle = Rule("loop", 1, pred("Placed", i, s, r), (pred("Placed", i, s, r),), consumer="loop")
    assert Registry([fall, cycle, place]).solve(goal, facts, authority).status == "ready"
    assert Registry([fall, cycle]).solve(goal, facts, authority).status == "unresolved"

    # (c209) A repeated rule variable joins both slots to the same observer.
    notice = Rule("notice", 1, pred("Known", i), (pred("SawAndRecorded", a, a, i),),
                  family="inspect", roles=(("actor", a), ("item", i)), consumer="log")
    view = Registry([notice])
    allowed = Authority("inspect", {"actor": actor, "item": item})
    assert view.solve(pred("Known", item), (pred("SawAndRecorded", actor, other, item),), allowed).status == "unresolved"
    assert view.solve(pred("Known", item), (pred("SawAndRecorded", actor, actor, item),), allowed).status == "ready"


if __name__ == "__main__":
    discovery()
    multiple_producers()
    bounds_and_joins()
    print("c209 planner: typed discovery, authority, independent producers, ambiguity and bounds passed")
