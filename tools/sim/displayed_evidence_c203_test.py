"""An optional comparison reads the two offers a character saw without acting on either one."""
import sys
sys.path.insert(0, ".")

from tools import evidence_comparison as ev


def run():
    wares = [
        {"key": "twine", "name": "Twine", "price": 16, "price_text": "16 copper"},
        {"key": "pins", "name": "Pins", "price": 9, "price_text": "9 copper"},
    ]
    def shelf(offers):
        return ev.snapshot("shop", {"sellers": [{"id": "s", "name": "Lida", "wares": offers}]}, "nera", "yard")

    first = shelf(wares)
    labels = first.menu()
    assert all("value" not in row and "price" not in row for row in labels)
    def asked(page, actor="nera", place="yard", reading=None, words="Which costs less, Twine or Pins?"):
        chosen = reading or ev.Reading(intent="comparison", measure="posted_price", order="lower",
                                       left=1, right=2)
        return ev.resolve(page, actor, place, words, chosen)

    assert asked(first)["preferred"] == 2
    assert asked(first)["difference"] == 7
    assert asked(shelf([{**wares[0], "price": 3, "price_text": "3 copper"}, wares[1]]))["preferred"] == 1
    assert asked(shelf([{**wares[0], "price": 9, "price_text": "9 copper"}, wares[1]]))["preferred"] is None
    assert asked(first, actor="orin")["status"] == "unavailable"
    assert asked(first, place="dock")["status"] == "unavailable"
    assert asked(first, words="Which costs less, Twine or shoes?")["status"] == "unbound"
    other = ev.Reading(intent="other", measure="unavailable", order="compare", left=0, right=0)
    assert asked(first, reading=other)["status"] == "pass"
    assert asked(first, reading=other.model_copy(update={"intent": "comparison"}))["status"] == "unavailable"
    duplicated = shelf([*wares, {**wares[1], "quantity": 12, "quote_ref": "q"}])
    assert asked(duplicated)["status"] == "unbound"
    similar = shelf([*wares, {**wares[0], "name": "Waxed Twine"}])
    assert asked(similar, words="Which costs less, Waxed Twine or Pins?")["status"] == "unbound"
    assert asked(similar, words="Compare plain Twine and Pins.")["status"] == "answered"
    assert asked(first, reading=other.model_copy(update={"intent":"comparison", "measure":"map_duration",
                                                        "left":1, "right":2}))["status"] == "unavailable"
    assert first == shelf(wares)
    observe = ev.EvidenceReading.model_validate({"decision": {"kind": "read_displayed_values",
                                                "measure": "posted_price", "left": 1, "right": 2}})
    evidence = ev.evidence(first, "nera", "yard", "Which costs less, Twine or Pins?", observe)
    assert (evidence["lower"], evidence["higher"], evidence["difference"]) == (2, 1, 7)
    assert "preferred" not in evidence
    assert "read_displayed_values" in ev.evidence_messages(first, "Compare.")[0]["content"]
    for kind, status in (("ordinary_deed", "pass"), ("needs_other_evidence", "unavailable")):
        selection = ev.EvidenceReading.model_validate({"decision": {"kind": kind}})
        assert ev.evidence(first, "nera", "yard", "", selection) == {"status": status}
    print("PASS displayed comparison, reversal, tie, source, viewer, place, lot ambiguity and abstention")


if __name__ == "__main__":
    run()
