"""(c311) The offline reader bench measures the gap at an actual action-kind choice."""
import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
assert importlib.util.find_spec("tools.gemma_confidence") is not None, "the bench cannot yet measure a legal kind-token gap"
from tools import gemma_confidence as confidence


KINDS = ("move", "look", "search", "sell", "wait", "leave_conversation", "leave_dungeon", "none")


def token(piece, choices=()):
    def item(text, p):
        return {"token": text, "bytes": list(text.encode()), "logprob": math.log(p)}
    selected = next((p for text, p in choices if text == piece), 1.0)
    return dict(item(piece, selected), top_logprobs=[item(text, p) for text, p in choices])


def response(tokens):
    content = b"".join(bytes(t["bytes"]) for t in tokens).decode()
    return {"choices": [{"message": {"content": content}, "logprobs": {"content": tokens}}]}


def action(*tokens):
    return response([token('{"actions":[{"kind":"'), *tokens, token('"}]}')])


def close(value, expected):
    assert value is not None and math.isclose(value, expected, abs_tol=1e-8), (value, expected)


parser = argparse.ArgumentParser()
confidence.add_arguments(parser)
assert confidence.request_options(parser.parse_args([]).kind_probs) == {}
on = confidence.request_options(parser.parse_args(["--kind-probs"]).kind_probs)
assert on.get("n_probs") == 5 and on.get("post_sampling_probs") is True
assert on.get("logprobs") is True and on.get("top_logprobs") == 5

from tools.gemma_trials.reader_measure import probability_options
assert probability_options(confidence, "post-sampling") == on
assert probability_options(confidence, "target") == {**on, "post_sampling_probs": False}
assert confidence.request_options(True) == on

# Five probabilities on the original scale leave 0.04 unreported. A close call stays close.
choices = [("move", .43), ("look", .26), ("sell", .14), ("search", .08), ("wait", .05)]
first = confidence.kind_read(action(token("move", choices)), KINDS)
close(first["gap"], .17)
assert len(first["decisions"]) == 1
point = first["decisions"][0]
assert point["index"] == 0 and point["status"] == "measured"
close(point["gap"], .17)
close(point["listed_mass"], .96)

# Legacy native /completion supplies probabilities directly. Its content/probs and chat wire report the same choice.
native = {"content": '{"actions":[{"kind":"move"}]}', "completion_probabilities": [
    {"content": '{"actions":[{"kind":"', "probs": []},
    {"content": "move", "probs": [{"tok_str": text, "prob": p} for text, p in choices]},
    {"content": '"}]}', "probs": []}]}
close(confidence.kind_read(native, KINDS)["gap"], .17)

# "leave" already competes with "look". Its suffix margin is conditional on passing that earlier branch.
prefix = token("leave", [("leave", .55), ("look", .25), ("move", .10), ("sell", .05), ("wait", .03)])
suffix = token("_dungeon", [("_dungeon", .54), ("_conversation", .46)])
shared = confidence.kind_read(action(prefix, suffix), KINDS)
assert shared["gap"] is None and shared["decisions"][0]["reason"] == "earlier_ambiguous_kind_branch"
close(shared["top_two_token_gap"], .08)
close(shared["decisions"][0]["top_two_token_gap"], .08)
branch = shared["decisions"][0]["earlier_branches"][0]
assert branch["token_index"] == 1 and set(branch["remaining_kinds"]) == {"leave_dungeon", "leave_conversation"}
assert branch["sampled_token_rank"] == 1

near_tie = confidence.kind_read(action(token("leave", [("leave", .51), ("look", .49)]),
                                       token("_dungeon", [("_dungeon", .98), ("_conversation", .02)])), KINDS)
close(near_tie["top_two_token_gap"], .96)
assert near_tie["gap"] is None

nested_kinds = ("walk_river_east", "walk_river_west", "walk_road", "wait", "buy")
nested = confidence.kind_read(action(token("walk", [("walk", .51), ("wait", .49)]),
                                     token("_river", [("_river", .51), ("_road", .49)]),
                                     token("_east", [("_east", .99), ("_west", .01)])), nested_kinds)
assert [b["token_index"] for b in nested["decisions"][0]["earlier_branches"]] == [1, 2]
assert nested["gap"] is None

# A competing token can include both the opening quote and a kind while the sampled token emits only the quote.
opening = response([token('{"actions":[{"kind":'), token('"', [('"', .51), ('"look', .49)]),
                    token("move", [("move", .98), ("look", .02)]), token('"}]}')])
before_kind = confidence.kind_read(opening, KINDS)
assert before_kind["gap"] is None and before_kind["decisions"][0]["earlier_branches"][0]["token_index"] == 1
close(before_kind["top_two_token_gap"], .96)
absent_suffix = confidence.kind_read(action(prefix, token("_dungeon", [("_dungeon", .91)])), KINDS)
assert absent_suffix["gap"] is None and absent_suffix["decisions"][0]["status"] == "censored"

# Several token spellings for one legal value, an illegal word, or a missing list cannot invent a runner-up.
for alternatives in ([("move", .57), ("mo", .13), ("mov", .10), ("m", .07), ('move"', .05)],
                     [("move", .51), ("not_a_kind", .48)], [], [("move", 1.0)]):
    measured = confidence.kind_read(action(token("move", alternatives)), KINDS)
    assert measured["gap"] is None and measured["decisions"][0]["status"] == "censored"

# Filter an illegal alternative above both valid choices. The top two may tie and the chosen token can rank second.
foreign = confidence.kind_read(action(token("look", [("glide", .40), ("move", .30), ("look", .30)])), KINDS)
close(foreign["gap"], 0.0)
drawn_second = confidence.kind_read(action(token("look", [("move", .57), ("look", .35), ("sell", .08)])), KINDS)
second = drawn_second["decisions"][0]
close(second["top_two_token_gap"], .22)
close(second["sampled_token_margin"], -.22)
assert drawn_second["gap"] is None and second["sampled_kind_rank"] == 2 and second["sampled_token_rank"] == 2

outside = confidence.kind_read(action(token("look", [("move", .69), ("wait", .15), ("sell", .08),
                                                      ("search", .04), ("leave_dungeon", .03)])), KINDS)
off = outside["decisions"][0]
close(off["top_two_token_gap"], .54)
assert outside["gap"] is None and off["reason"] == "sampled_token_not_reported"
assert off["sampled_kind_rank"] is None and off["sampled_token_rank"] is None and off["sampled_token_margin"] is None

# A kind is a member of a JSON object. Neither a bare ] nor arbitrary bytes following its comma form a legal token.
for follower in ('look"]', 'look",not_a_key', 'look","unproved_property":'):
    invalid = confidence.kind_read(action(token("move", [("move", .55), (follower, .45)])), KINDS)
    assert invalid["gap"] is None and all(c["kind"] != "look" for c in invalid["decisions"][0]["legal_choices"])
known_tail = confidence.kind_read(action(token("move", [("move", .55), ('look"}]', .45)])), KINDS)
close(known_tail["gap"], .10)

# Token offsets use the byte stream. A quoted fake field, its syntax and a nested namesake never become action choices.
utterance = json.dumps('Désirée says "kind":"sell"', ensure_ascii=False)
tokens = [token('{"steps":[{"words":' + utterance + ',"mode":"does","kind":'),
          token('"', [('"', .51), (' "', .49)]), token("move", choices),
          token('","extra":{"kind":"'), token("sell", [("sell", .501), ("look", .499)]),
          token('"}},{"words":"watch","mode":"does","kind":"'),
          token('look"', [('look"', .53), ('wait"', .47)]), token('}]}')]
tokens[0]["token"] = "[byte display]"
two = confidence.kind_read(response(tokens), KINDS)
assert [d["index"] for d in two["decisions"]] == [0, 1]
close(two["decisions"][0]["gap"], .17)
close(two["decisions"][1]["gap"], .06)
close(two["gap"], .06)
two_missing = list(tokens)
two_missing[-2] = token('look"', [('look"', .93)])
assert confidence.kind_read(response(two_missing), KINDS)["gap"] is None

# A non-action mode requires "none". A perfect forced token carries no evidence about the reading.
forced = response([token('{"steps":[{"mode":"asks","kind":"'), token("none", [("none", 1.0)]), token('"}]}')])
probe = confidence.kind_read(forced, KINDS)
assert probe["gap"] is None and probe["decisions"][0]["status"] == "forced"
unaligned = action(token("move", choices))
unaligned["choices"][0]["message"]["content"] = '{"actions":[{"kind":"look"}]}'
assert confidence.kind_read(unaligned, KINDS)["gap"] is None

# Each scored line counts once. Kind-sequence agreement is distinct from agreement on the entire reading.
rows = [{"gap": 0.0, "kinds_right": False, "meaning_right": False},
        {"gap": .10, "kinds_right": True, "meaning_right": False},
        {"gap": .25, "kinds_right": True, "meaning_right": True},
        {"gap": .50, "kinds_right": True, "meaning_right": False},
        {"gap": None, "kinds_right": False, "meaning_right": False}]
bins = confidence.bin_counts(rows)
labels = ("[0,0.10)", "[0.10,0.25)", "[0.25,0.50)", "[0.50,1]", "unmeasured")
assert set(bins) == set(labels)
for label, row in zip(labels, rows):
    item = bins[label]
    assert item["n"] == 1
    assert (item["kinds_right"], item["kinds_wrong"]) == (int(row["kinds_right"]), 1 - int(row["kinds_right"]))
    assert (item["meaning_right"], item["meaning_wrong"]) == (int(row["meaning_right"]), 1 - int(row["meaning_right"]))
print("c311 legal kind-token gaps and owner-graded bins passed")
