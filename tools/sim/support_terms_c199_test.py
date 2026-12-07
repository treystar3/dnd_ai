"""Permission for a projected cost depends on the whole qualification and the named stock."""
import sys

sys.path.insert(0, ".")
from llm.support_reader import Clause, Declaration, Proposal, Term
from scenes import support_terms


def run(words="", *, kind="retain_units", amount=2, quantity=3, units=1, observation=False,
        typed_good=None, quote=None, separate=True, omitted=False, extra=""):
    mode = "observe" if observation else "reinforce"
    good = "" if observation else "rope"
    method = "study" if observation else "lash"
    main = f"I {method} the shelf" + ("" if observation else " with my rope")
    typed = words if quote is None else quote
    limits = [typed] if words and not omitted else []
    terms = [Term(words=typed, kind=kind, amount=amount, good=good if typed_good is None else typed_good)] if limits else []
    deed = Clause(words=main, method=method, stance="attempt", target="the shelf",
                  means="" if observation else "rope", good=good, site="shelf", intent="act")
    clauses = [deed]
    if words and separate:
        clauses.append(Clause(words=words, method="", stance="prohibit" if observation else "condition",
                              target="", means="", intent="restrict", limitations=limits))
    else:
        deed.words += (" " + words if words else "") + extra
        deed.limitations = limits
    source = " ".join(c.words for c in clauses)
    proposal = Proposal(mode=mode, mechanism="test_capacity" if observation else "tension_binding",
                        target=deed.target, means=deed.means, site=deed.site, good=deed.good, terms=terms,
                        evidence=list(range(len(clauses))), limitations=limits)
    return support_terms.permits(source, Declaration(clauses=clauses), proposal, mode=mode,
                                 good=good, quantity=quantity, units=0 if observation else units)


assert run() and run(observation=True)
for sep in (False, True):
    assert run("if I can keep at least two units of rope", separate=sep)
    assert not run("if I can keep at least two units of rope", quantity=2, separate=sep)
    assert not run("if I can keep more than two units of rope", separate=sep)
    assert run("if I can use no more than two units of rope", kind="spend_at_most", units=2, separate=sep)
    assert not run("if I can use no more than two units of rope", kind="spend_at_most", units=3, separate=sep)
    assert not run("if I can use fewer than two units of rope", kind="spend_at_most", units=2, separate=sep)
    assert not run("if I can keep two units of rope", kind="spend_at_most", separate=sep)
    assert not run("if I can use at most two units of rope", kind="retain_units", separate=sep)
    assert not run("if I can keep no more than two units of rope", separate=sep)
    assert not run("if I can keep two units of grain", separate=sep)
    assert not run("if I can keep two units of rope", typed_good="grain", separate=sep)
    assert not run("if I can keep two units of rope", amount=1, separate=sep)
    assert not run("if I can keep two units of rope and Mira approves", quote="keep two units of rope", separate=sep)
    assert not run("if Mira agrees and I can keep two units of rope", quote="keep two units of rope", separate=sep)
    assert not run("with Mira's consent and I can keep two units of rope", quote="keep two units of rope", separate=sep)
    assert not run("if I can undo the lashing", omitted=True, separate=sep)
    assert not run("if I can keep two units of rope for three hours", quote="keep two units of rope", separate=sep)
    assert run("without moving anything", observation=True, kind="no_change", amount=0, separate=sep)
    assert run("but do not consume any material", observation=True, kind="no_material", amount=0, separate=sep)
    assert not run("without touching anything", observation=True, kind="no_change", amount=0, separate=sep)
    assert not run("without spending time", observation=True, kind="no_material", amount=0, separate=sep)
    assert not run("without changing anything until dark", observation=True, kind="no_change", amount=0, separate=sep)
    assert not run("without changing anything", kind="no_change", amount=0, separate=sep)
assert run("only if I can keep more than two units of rope", quantity=4)
assert not run("without spending any material", kind="no_material", amount=0)
assert not run(separate=False, extra=" unless the river recedes")
assert not run(separate=False, extra=" but only for a moment")
print("PASS exact guards, strict quantity direction and resource, observations and unsupported dependencies")
