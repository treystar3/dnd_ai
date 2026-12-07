"""A follow-up in a diagnostic run requires the same visible prompt and the same actor's durable purchase terms."""
import sys

sys.path.insert(0, ".")
from tools import action_inference

quote = dict(actor="hera", place="village", seller="s1", kind="ware", key="chalk", count=2, unit_price=3)
text = "Buy two pieces of chalk from the scribe now for six copper? (y/n)"
prompt = dict(kind="clarify", question=text, data=dict(purchase_choice=quote, question=text))
state = dict(actor="hera", location="village", question=prompt)
instruction = dict(player="Yes.", when_page_contains=text, require_pending_choice=quote)
decline = dict(player="No.", when_page_contains="(y/n)", require_pending_choice={})
matches = action_inference.followup_matches
assert matches(instruction, [text], state) == [text]
assert not matches(instruction, ["Buy two quills? (y/n)"], state)
assert not matches(instruction, [text], dict(state, question=None))
assert not matches(instruction, [text], dict(state, actor="another"))
assert not matches(instruction, [text], dict(state, location="elsewhere"))
for key, value in [("kind", "mount"), ("count", 1), ("unit_price", 4), ("seller", "s2"), ("key", "chalk box")]:
    wrong = dict(quote, **{key:value})
    assert not matches(instruction, [text], dict(state, question=dict(prompt, data=dict(purchase_choice=wrong, question=text))))
assert matches(decline,[text],state) == [text]
assert not matches(decline, ["Something else? (y/n)"], state)
assert not matches(decline,[text],dict(state,question=dict(prompt, data={})))
assert not matches(instruction,[text],dict(state,question=dict(prompt, data=dict(purchase_choice=quote, payment_focus={"words":"a fee"}))))
assert matches({"player":"Yes.","when_page_contains":"Buy "}, [text], dict(state,question=None)) == [text]
print("PASS visible prompt corroborates the reopened actor, lot and price; old ungated fixture retains its semantics")

