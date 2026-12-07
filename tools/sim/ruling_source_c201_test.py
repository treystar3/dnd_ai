"""The ruling and reading benches check portable effects against the player's actual line (c201)."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
from engine import act
from tools import reading_eval, ruling_eval


with closing(ruling_eval.Bench(save="ruling_source_c201")) as bench:
    model = {"sense": "yes", "changes": [{"n": 1, "target": "@object:cane", "becomes": "broken", "because": "force"}]}
    for line, expected in (("I point out the hazel cane to {person:1}.", False), ("I break the hazel cane.", "broken")):
        case = {"at": "trading_square", "line": line, "expect": "yes", "objects": ["a hazel cane"],
                "situation": {"people": [{"stake": "harmed", "want": "safety"}]},
                "model": model, "moves": {"@object:cane": expected}}
        _, offline_moves = bench.offline(case, "new")
        bench.stub.act_ruling = bench.act_model(case, bench.targets()).model_dump()
        _, _, live_moves = bench.live(case, "new")
        with patch.object(act, "validate", wraps=act.validate) as validate:
            assert reading_eval.verdict(bench, case, None)
        checked_line = validate.call_args.kwargs.get("source")
        assert offline_moves and live_moves and checked_line == bench.line(case), (line, offline_moves, live_moves, checked_line)
print("Ruling and reading evaluators used the player's source for both treatments.")
