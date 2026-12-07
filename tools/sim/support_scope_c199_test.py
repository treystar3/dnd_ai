"""A site name, timeword or question mark in another deed must leave that deed with its owner."""
import sys
from types import SimpleNamespace

sys.path.insert(0, ".")
from llm import support_reader
from scenes import support_inference, support_terms
from tools.sim.support_authority_c199_test import clause as read_clause, submit


def run():
    line = "I wedge my sawn planks under the shelf"
    clause = support_reader.Clause(words=line, stance="attempt", agent="self", actor_words="I",
                                  method="wedge", target="the shelf", means="sawn planks", site="shelf",
                                  good="sawn_planks", intent="bear more weight")
    declaration = support_reader.Declaration(clauses=[clause])
    work = support_reader.Proposal(mode="reinforce", mechanism="structural_brace", evidence=[0], target="the shelf",
                                   means="sawn planks", site="shelf", good="sawn_planks", goal="improve", limitations=[])
    terms = dict(mode="reinforce", good="sawn_planks", quantity=1, units=1)
    assert support_terms.permits(line, declaration, work, **terms)
    for joined in ("I fold my cloak. " + line, line + ". I fold my cloak."):
        assert not support_terms.permits(joined, declaration, work, **terms), joined
    site = SimpleNamespace(name="shelf")
    question = line + "?"
    clause.words = question
    assert support_inference._project(question, declaration, work, site, []).reason == "no_permission_for_work"
    independent = "Where did I leave my pack?"
    pack = read_clause(independent, "inquiry", "leave", target="my pack", intent="ask where I left my pack")
    ordinary = support_reader.Proposal(mode="unrelated", mechanism="other", evidence=[0], target="my pack",
                                       means="", goal="other", limitations=[])
    assert support_inference._project(independent, support_reader.Declaration(clauses=[pack]), ordinary,
                                      site, []).mode == "unrelated"
    bank = SimpleNamespace(name="damaged crossing", data={"aliases": ["crossing", "support"]})
    assert support_inference._mentions_site("the crossing", bank)
    assert not support_inference._mentions_site("the supporter", bank)

    errors = []
    line = "I drop my sawn planks beside the crossing."
    _, work_rows, page = submit("outage-drop", line, None, None, dict(kind="drop", item="sawn planks", count=1,
                                                                       summary=line), planks=2)
    if work_rows or not any("Left here:" in text and "plank" in text for _, text in page):
        errors.append(("the support stole an inventory action with an item slot", work_rows, page))
    line = "I search for badger tracks beside the crossing."
    elapsed, work_rows, page = submit("outage-search", line, None, None, dict(kind="search", seek="badger tracks",
                                                                            summary=line))
    if work_rows or not page:
        errors.append(("the support stole a search with a separate sought subject", elapsed, work_rows, page))
    line = "I linger for ten minutes beside the crossing."
    elapsed, work_rows, page = submit("outage-duration", line, None, None, dict(kind="wait", wait_minutes=10,
                                                                               summary=line))
    if elapsed or any(row.get("quantity_spent") for row in work_rows):
        errors.append(("a duration alone authorized an unverified wait during an outage", elapsed, work_rows, page))
    line = "I will not wait ten minutes. I wedge my sawn planks beneath the crossing."
    elapsed, work_rows, page = submit("outage-negation", line, None, None, dict(kind="wait", wait_minutes=10,
                                                                               summary=line), planks=2)
    if elapsed or any(row.get("quantity_spent") for row in work_rows):
        errors.append(("a declined wait was charged during a reader outage", elapsed, work_rows, page))
    line = "I drop my sawn planks."
    _, work_rows, page = submit("outage-ordinary", line, None, None, dict(kind="drop", item="sawn planks", count=1,
                                                                         summary=line), planks=2)
    if work_rows or not any("Left here:" in text and "plank" in text for _, text in page):
        errors.append(("an ordinary inventory command lost ownership near a support", work_rows, page))
    unbound = "I chock it with my sawn planks."
    chock = [read_clause(unbound, "attempt", "chock", target="it", means="sawn planks", good="sawn_planks",
                         intent="use the wood to carry the load")]
    for key, line, clauses in [
            ("uncertain", "I might tamp it down with my sawn planks.", None),
            ("unbound", unbound, chock)]:
        elapsed, work_rows, page = submit("outage-" + key, line, clauses, None,
                                          dict(kind="other", target="it", summary=line), planks=2)
        if (elapsed or not work_rows or any(row.get("quantity_spent") or row.get("capacity_after")
                                            or row["status"] == "achieved" for row in work_rows)):
            errors.append(("an unknown physical subject reached a generic ruling", line, elapsed, work_rows, page))
    _, work_rows, page = submit("outage-conflicting-slot", unbound, chock, None,
                                dict(kind="drop", item="sawn planks", count=1, summary=unbound), planks=2)
    if not work_rows or any("Left here:" in text for _, text in page):
        errors.append(("a grounding material was dropped on a conflicting ordinary reading", work_rows, page))
    assert not errors, errors


if __name__ == "__main__":
    run()
    print("PASS support scope, whole source, questions and ordinary actions in a reader outage")
