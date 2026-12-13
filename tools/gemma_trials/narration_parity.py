"""Compare the two narration transports at temperature zero on exactly the same captured player requests."""
import argparse
import json
import sys
from pathlib import Path

import replay_measure as replay


def measure(args):
    sys.path.insert(0, str(args.repo.resolve()))
    from llm.contracts import Narration
    from llm import llama
    from tools.gemma_stream import stream_body

    manifest = json.loads(args.requests.with_name("prepare.json").read_bytes())
    if not manifest["complete"] or replay.digest(args.requests.read_bytes()) != manifest["request_file_sha"]:
        raise ValueError("The fixed recording must match its strict replay")
    chat, _ = replay.server_pair(args)
    args.out.mkdir(parents=True, exist_ok=False)
    rows = []
    for entry in replay.read_rows(args.requests):
        if entry["kind"] != "chat":
            continue
        common = dict(entry["wire"], temperature=0.0, lora=[{"id": args.reader_adapter_id, "scale": 0.0}])
        streaming = stream_body(entry["task"], common, enabled=True)
        if not streaming.get("stream"):
            continue
        row = {"call": entry["call"], "task": entry["task"], "seed": common.get("seed"),
               "common_request_sha256": replay.digest(llama.body_bytes(common)),
               "grammar_sha256": replay.digest(common["grammar"])}
        try:
            if args.transport == "whole":
                response = chat.request("POST", "/v1/chat/completions", common, args.timeout)
            else:
                response, clock = replay.stream_buffered(chat, streaming, args.timeout)
                row["first_private_word_ms"] = clock.get("first_private_word_ms")
            status, payload, wall, _ = response
            if status != 200:
                raise RuntimeError(f"HTTP {status}")
            choice = payload["choices"][0]
            raw = choice["message"]["content"]
            narration = Narration.model_validate_json(raw)
            row.update(raw_sha256=replay.digest(raw), text_sha256=replay.digest(narration.text),
                       finish=choice["finish_reason"], wall_ms=wall)
        except (RuntimeError, ValueError, KeyError, IndexError, TypeError, OSError) as error:
            row["error"] = type(error).__name__
        rows.append(row)
        replay.write_summary(args.out / "narration.json", {"source_sha256": manifest["request_file_sha"],
                             "transport": args.transport, "rows": rows})
    print(f"{len(rows)} eligible fixed narration requests, {sum('error' in r for r in rows)} failures")
    return int(not rows or any("error" in r for r in rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--requests", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--transport", choices=("whole", "buffered-sse"), required=True)
    parser.add_argument("--reader-adapter-id", type=int, required=True)
    replay.add_servers(parser)
    raise SystemExit(measure(parser.parse_args()))
