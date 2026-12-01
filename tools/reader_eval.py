"""Score Meravia's OutcomeReading against independently reviewed declarations (c192).

User messages are the runtime JSON {scene, player} or a plain declaration without a
scene. Reviewed spans, handles, amounts, conditions and prices are exact, as required
by the engine. Normalized text is used for detecting leaks and matching deed spans,
never to accept an altered quote. Snapshot paths are lists of keys and array indices.
The combined score covers the reviewed reading and only the declared snapshot and visible
page checks. Missing observations or recorded fallback to the ordinary reader cannot earn
a candidate pass. System instructions must be fixed across the benchmark. Its reviewer
is responsible for inspecting them and free-form game text for accidentally disclosed labels.

Only `expected` is a supervised target. A reviewer may supply `also_acceptable`, a list
of other complete grounded readings. Evaluation prefers a verbatim whole reading, then
a whole reading differing only in accepted source-boundary form, in listed order with
`expected` first. When none matches, diagnostics use `expected` throughout. State and
page assertions apply to every accepted reading for the case. Unlisted readings need review.
"""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from llm.outcome_reader import OutcomeDeed, OutcomeReading, contract


def normalized(text):
    return " ".join(text.casefold().split())


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def unique_keys(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def parse_json(text):
    def invalid_constant(token):
        raise ValueError(f"invalid JSON number {token}")
    return json.loads(text, object_pairs_hook=unique_keys, parse_constant=invalid_constant)


def canonical(value):
    if isinstance(value, dict):
        return {k: canonical(v) for k, v in value.items()}
    if isinstance(value, list):
        return [canonical(v) for v in value]
    return normalized(value) if isinstance(value, str) else value


def json_text(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def typed_fields(row, allowed):
    if not isinstance(row, dict) or set(row) - allowed.keys():
        raise ValueError("unexpected or private scene fields")
    for key, value in row.items():
        if type(value) not in allowed[key]:
            raise ValueError(f"invalid scene value for {key}")


def public_scene(scene):
    """Only the public shapes emitted by llm.outcome_reader.menu reach the model."""
    typed_fields(scene, {"here":(str,), "balance_copper":(int,), "options":(dict,), "conversation":(dict,),
                         "your_open_question":(str,), "your_confirmed_offers":(list,)})
    options = scene.get("options", {})
    refs = {}
    for handle, row in options.items():
        if not re.fullmatch(r"[pgrfoeh]\d+", handle):
            raise ValueError("invalid public handle")
        kind = handle[0]
        refs[handle] = {"kind":"person" if kind == "p" else "other"}
        if kind in "prf":
            typed_fields(row, {"name":(str,), "role":(str,), "type":(str,)})
        elif kind == "g":
            typed_fields(row, {"name":(str,), "seller":(str,), "unit_copper":(int,),
                               "available":(int,type(None)), "purpose":(str,)})
            if "seller" in row and (row["seller"] not in options or not row["seller"].startswith("p")):
                raise ValueError("listing seller is absent")
        else:
            typed_fields(row, {"name":(str,), "custody":(str,), "count":(int,), "slot":(str,)})
    if "conversation" in scene:
        conversation = scene["conversation"]
        typed_fields(conversation, {"with_person":(str,), "lines":(list,), "last_price_answer":(dict,)})
        listener = conversation.get("with_person", "")
        if listener not in options or not listener.startswith("p"):
            raise ValueError("conversation listener is absent")
        if "last_price_answer" in conversation:
            price = conversation["last_price_answer"]
            typed_fields(price, {"asked":(str,), "shown":(str,), "goods":(str,), "count":(int,), "total_copper":(int,)})
            listing = options.get(price.get("goods"), {})
            # (c195) The displayed answer must describe this speaker's visible lot at its current price.
            if (not nonempty(price.get("asked")) or not nonempty(price.get("shown")) or listing.get("seller") != listener
                    or price.get("count", 0) < 1 or "unit_copper" not in listing
                    or listing.get("available") is not None and price["count"] > listing["available"]
                    or price.get("total_copper") != price["count"] * listing["unit_copper"]):
                raise ValueError("previous price does not identify this speaker's current listed lot")
        for turn in conversation.get("lines", []):
            if (not isinstance(turn, list) or len(turn) != 2 or turn[0] not in ("buyer", "speaker")
                    or not isinstance(turn[1], str)):
                raise ValueError("conversation lines need the public speaker label and their words")
    for offer in scene.get("your_confirmed_offers", []):
        typed_fields(offer, {"goods":(str,), "count":(int,), "total_copper":(int,)})
        goods = offer.get("goods", "")
        if goods not in options or not goods.startswith("g"):
            raise ValueError("confirmed offer has no listing")
    return refs


def ordered_schema(value):
    if isinstance(value, dict):
        return {k: sorted(v, key=json_text) if k == "enum" and isinstance(v, list) else ordered_schema(v)
                for k, v in value.items()}
    if isinstance(value, list):
        return [ordered_schema(v) for v in value]
    return value


def reading_of(raw):
    if not isinstance(raw, dict) or set(raw) != {"deeds"} or not isinstance(raw["deeds"], list):
        raise ValueError("reading must contain a deeds array")
    for item in raw["deeds"]:
        if not isinstance(item, dict) or set(item) != set(OutcomeDeed.model_fields):
            raise ValueError("deed fields differ from OutcomeDeed")
    return OutcomeReading.model_validate(raw, strict=True).model_dump()["deeds"]


def public_request(case):
    messages = case.get("messages")
    if (not isinstance(messages, list) or len(messages) != 2
            or any(not isinstance(m, dict) or set(m) != {"role","content"} or m.get("role") != role or not nonempty(m.get("content"))
                   for m, role in zip(messages, ("system", "user")))):
        raise ValueError("expected system and user messages with nonempty text")
    content = messages[1]["content"]
    scene = {}
    if content.lstrip().startswith("{"):
        request = parse_json(content)
        if (not isinstance(request, dict) or not nonempty(request.get("player"))
                or set(request) - {"scene", "player", "response_schema"}):
            raise ValueError("the runtime request needs a player declaration")
        scene = request.get("scene", {})
        refs = public_scene(scene)
        if "response_schema" in request:
            actual = ordered_schema(request["response_schema"])
            expected = ordered_schema(contract(refs).model_json_schema())
            if json_text(actual) != json_text(expected):
                raise ValueError("disclosed schema differs from the live actor-scoped OutcomeReading contract")
        text = request["player"]
    else:
        text = content
    return text, scene


def validate_expected(expected, text, options):
    remaining = text
    for deed in reading_of(expected):
        before, found, remaining = remaining.partition(deed["words"])
        if not deed["words"].strip() or not found or before.strip(" \t\r\n,.;:!?"):
            raise ValueError("expected words must cover the declaration in source order")
        if any(deed[key] not in deed["words"] for key in ("condition", "price_words")):
            raise ValueError("expected condition or price is missing from its source deed")
        listener, target = deed["listener"], deed["target"]
        if listener and (listener not in options or not re.fullmatch(r"p\d+", listener)):
            raise ValueError("expected listener is absent from the public people handles")
        kinds = {"acquire": "g", "price": "g", "bid": "g", "walk": "r", "directions": "r"}
        if target and (target not in options or not re.fullmatch(r"[pgrfoeh]\d+", target)
                       or (deed["effect"] in kinds and not target.startswith(kinds[deed["effect"]]))):
            raise ValueError("expected target is absent or has the wrong kind for this effect")
    if remaining.strip(" \t\r\n,.;:!?"):
        raise ValueError("the reviewed deeds omit part of the declaration")


def prompt_key(text, scene):
    effective_scene = {k: v for k,v in scene.items() if v not in ({}, [], "")}
    return json_text(canonical({"player":text, "scene":effective_scene}))


def review_prompt(case):
    return prompt_key(*public_request(case))


def prompt_sha256(case):
    return hashlib.sha256(review_prompt(case).encode("utf8")).hexdigest()


def messages_sha256(case):
    return hashlib.sha256(json_text(case["messages"]).encode("utf8")).hexdigest()


def reviewed_references(case):
    alternatives = case.get("also_acceptable", [])
    if not isinstance(alternatives, list):
        raise ValueError("also_acceptable must be a list of complete readings")
    return [("expected", case.get("expected"))] + [
        (f"also_acceptable[{index}]", reading) for index, reading in enumerate(alternatives)]


def validate_cases(cases):
    if not isinstance(cases, list) or not cases:
        raise ValueError("benchmark needs at least one case")
    ids, families, prompts = set(), {}, {}
    fixed_system = None
    for case in cases:
        if not isinstance(case, dict) or not all(nonempty(case.get(k)) for k in ("id","family","reviewed_by")):
            raise ValueError("each case needs an id, family and independent reviewer")
        if "acting_id" in case and not nonempty(case["acting_id"]):
            raise ValueError("a specified acting character must have an ID")
        ident, split = case["id"], case.get("split")
        if ident in ids or split not in ("train", "dev", "test"):
            raise ValueError(f"{ident}: duplicate id or invalid split")
        ids.add(ident)
        if "authored_by" in case and (not nonempty(case["authored_by"]) or
                                      normalized(case["reviewed_by"]) == normalized(case["authored_by"])):
            raise ValueError(f"{ident}: reviewer must be independent of the author")
        try:
            text, scene = public_request(case)
            seen = set()
            for name, reading in reviewed_references(case):
                validate_expected(reading, text, scene.get("options", {}))
                signature = json_text([dict(d, words=d["words"].strip(" \n\t\r,.;:!?")) for d in reading["deeds"]])
                if signature in seen:
                    raise ValueError(f"{name} duplicates a reviewed reading")
                seen.add(signature)
            prompt = prompt_key(text, scene)
        except ValueError as error:
            raise ValueError(f"{ident}: {error}") from error
        system = case["messages"][0]["content"]
        if fixed_system is not None and fixed_system != system:
            raise ValueError(f"{ident}: all cases must use the same system instruction")
        fixed_system = system
        for groups, key, label in ((families, normalized(case["family"]), "family"), (prompts, prompt, "prompt")):
            if groups.setdefault(key, split) != split:
                raise ValueError(f"{ident}: {label} appears in multiple splits")
        checks = case.get("world_checks", [])
        if not isinstance(checks, list):
            raise ValueError(f"{ident}: world_checks must be a list")
        for check in checks:
            if (not isinstance(check, dict) or set(check) != {"stage","path","equals"}
                    or check["stage"] not in ("after", "reopened") or not isinstance(check["path"], list) or not check["path"]
                    or any(not (nonempty(k) or type(k) is int and k >= 0) for k in check["path"])):
                raise ValueError(f"{ident}: invalid world check")
        pages = case.get("page_checks", [])
        if not isinstance(pages, list) or any(not isinstance(p,dict) or len(p) != 1 or not
                    (set(p) <= {"contains","excludes"} and nonempty(next(iter(p.values())))) for p in pages):
            raise ValueError(f"{ident}: page checks require one nonempty contains or excludes assertion")
    return cases


def load_cases(path):
    data = parse_json(Path(path).read_text(encoding="utf-8-sig"))
    if (not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1
            or data.get("contract") != "OutcomeReading"):
        raise ValueError("expected benchmark version 1 with contract OutcomeReading")
    return validate_cases(data.get("cases"))


def matched_spans(expected, actual):
    """Anchor by the player's words so an inserted act cannot shift every later one."""
    possible = []
    for i, want in enumerate(expected):
        a = normalized(want["words"].strip(" \n\t\r,.;:!?")).split()
        for j, got in enumerate(actual):
            b = normalized(got["words"].strip(" \n\t\r,.;:!?")).split()
            ratio = SequenceMatcher(None, a, b, autojunk=False).ratio()
            if ratio >= .5:
                possible.append((-ratio, abs(i-j), i, j))
    matches, used = {}, set()
    for _, _, i, j in sorted(possible):
        if i not in matches and j not in used:
            matches[i] = j
            used.add(j)
    return matches, used


def compare_deeds(expected, actual, counts, slots):
    matches, used = matched_spans(expected, actual)
    details = []
    matched_order = [j for _, j in sorted(matches.items())]
    if matched_order != sorted(matched_order):
        counts["reordered_cases"] += 1
        details.append({"issue": "order", "matched_prediction_indices": matched_order})
    for i, want in enumerate(expected):
        if i not in matches:
            counts["missing"] += 1
            counts["missing_requested_now"] += want["timing"] == "now"
            details.append({"issue": "missing", "expected_index": i, "deed": want})
            continue
        got = actual[matches[i]]
        errors = {k: {"expected": v, "actual": got[k]} for k, v in want.items() if v != got[k]}
        orphaned = [k for k in ("condition", "price_words") if got[k] not in got["words"]]
        for k in orphaned:
            errors[k] = {"expected":want[k], "actual":got[k], "reason":"not copied from the proposed deed's words"}
        if ("words" in errors and not orphaned and got["words"].strip() and got["words"] in want["words"]
                and want["words"].strip(" \n\t\r,.;:!?") == got["words"].strip(" \n\t\r,.;:!?")):
            counts["span_form"] += 1
            details.append({"issue":"span_form","expected_index":i,"words":errors.pop("words")})
        if not errors:
            counts["correct"] += 1
            counts["correct_declined"] += want["timing"] == "declined"
            continue
        counts["incorrect"] += 1
        slots.update(errors.keys())
        counts["wrong_recipient"] += ("listener" in errors or "target" in errors and
                                      any(re.fullmatch(r"p\d+", d["target"]) for d in (want, got)))
        counts["refused_requested_now"] += want["timing"] == "now" and got["timing"] == "declined"
        counts["unauthorized_now"] += got["timing"] == "now" and any(
            k in errors for k in ("effect","timing","who","listener","target","amount","condition","price_words"))
        details.append({"issue":"incorrect","expected_index":i,"prediction_index":matches[i],"slots":errors})
    for j, got in enumerate(actual):
        if j not in used:
            counts["extra"] += 1
            counts["unauthorized_now"] += got["timing"] == "now"
            details.append({"issue":"extra","prediction_index":j,"deed":got})
    return details


def comparison_reference(case, actual):
    references = reviewed_references(case)
    if len(references) > 1:
        for name, reference in references:
            if reference["deeds"] == actual:
                return name, reference
        for name, reference in references:
            candidate_errors = compare_deeds(reference["deeds"], actual, Counter(), Counter())
            if all(e["issue"] == "span_form" for e in candidate_errors):
                return name, reference
    return references[0]


def world_result(row, check):
    observed = row.get(check["stage"])
    for key in check["path"]:
        if isinstance(key, str) and isinstance(observed, dict) and key in observed:
            observed = observed[key]
        elif type(key) is int and isinstance(observed, list) and key < len(observed):
            observed = observed[key]
        else:
            return {"status": "unmeasured"}
    ok = json.dumps(observed, sort_keys=True) == json.dumps(check["equals"], sort_keys=True)
    return {"status": "passed" if ok else "failed", "observed": observed}


def page_result(row, check):
    page = row.get("page")
    if not nonempty(page):
        return "unmeasured"
    key, literal = next(iter(check.items()))
    passed = (literal in page) == (key == "contains")
    return "passed" if passed else "failed"


def prediction_index(predictions, ids):
    if isinstance(predictions, dict):
        for key, row in predictions.items():
            if not isinstance(row, dict) or ("id" in row and row["id"] != key):
                raise ValueError(f"prediction key and id disagree for {key!r}")
        predictions = [dict(row, id=key) for key, row in predictions.items()]
    lookup = {}
    for row in predictions:
        if not isinstance(row, dict) or not nonempty(row.get("id")) or row["id"] not in ids or row["id"] in lookup:
            raise ValueError("prediction has a duplicate, missing or unknown id")
        if "raw" in row and row.get("reading") is not None:
            if not isinstance(row["raw"], str) or json_text(parse_json(row["raw"])) != json_text(row["reading"]):
                raise ValueError(f"{row['id']}: supplied reading differs from the model's raw answer")
        lookup[row["id"]] = row
    return lookup


def evaluate(cases, predictions, split="test"):
    if split not in ("dev", "test"):
        raise ValueError("scoring requires the dev or test split")
    validate_cases(cases)
    rows = prediction_index(predictions, {case["id"] for case in cases})
    chosen = [c for c in cases if c["split"] == split]
    if not chosen:
        raise ValueError(f"no cases in split {split!r}")
    counts = Counter(dict.fromkeys(("correct","incorrect","missing","extra","reordered_cases","correct_declined","span_form",
                                    "wrong_recipient","missing_requested_now","refused_requested_now","unauthorized_now"), 0))
    slots = Counter(dict.fromkeys(OutcomeDeed.model_fields, 0))
    reading_counts = Counter(dict.fromkeys(("passed","incorrect","invalid","generation_error","missing"), 0))
    world_counts = Counter(dict.fromkeys(("passed","failed","unmeasured"), 0))
    page_counts = world_counts.copy()
    combined_counts = world_counts.copy()
    verified = Counter(dict.fromkeys(("matched","unverified"),0))
    sources = set()
    hf_identity = None
    reports = []
    for case in chosen:
        row = rows.get(case["id"], {})
        identity = "unverified"
        provided = row.get("provenance", {})
        if not isinstance(provided, dict) or "kind" in provided and not nonempty(provided["kind"]):
            raise ValueError(f"{case['id']}: invalid prediction provenance")
        kind = provided.get("kind", "external")
        if kind == "recorded_game" and provided.get("missing"):
            if (provided["missing"] != "capture" or provided.get("reader_application") != "unmeasured"
                    or any(row.get(k) is not None for k in ("reading","raw","error","after","reopened","page"))):
                raise ValueError(f"{case['id']}: a missing capture cannot supply observed evidence")
        if (kind == "recorded_game" and case.get("acting_id") and not provided.get("missing")
                and provided.get("acting_id") != case["acting_id"]):
            raise ValueError(f"{case['id']}: recorded result belongs to a different or unknown acting character")
        if row:
            sources.add(kind)
        if kind == "hf_generation":
            if hf_identity is not None and json_text(provided) != json_text(hf_identity):
                raise ValueError("mixed HF generation models, revisions, adapters or generation settings")
            hf_identity = provided
        for key, digest in (("prompt_sha256", prompt_sha256), ("messages_sha256", messages_sha256)):
            if key in row and row[key] != digest(case):
                raise ValueError(f"{case['id']}: prediction {key} differs from the benchmark input")
        if "messages_sha256" in row and "prompt_sha256" in row:
            identity = "matched"
        verified[identity] += 1
        actual, problem = [], None
        if row.get("error"):
            status, problem = "generation_error", str(row["error"])
        elif row.get("reading") is None and row.get("raw") is not None:
            status, problem = "invalid", "model response did not contain a parsed reading"
        elif row.get("reading") is None:
            status = "missing"
        else:
            try:
                actual = reading_of(row["reading"])
                status = "passed"
            except ValueError as error:
                status, problem = "invalid", str(error)
        compared, reference = comparison_reference(case, actual)
        errors = compare_deeds(reference["deeds"], actual, counts, slots)
        if status == "passed" and any(e["issue"] != "span_form" for e in errors):
            status = "incorrect"
        reading_counts[status] += 1
        game_evidence = {} if kind == "hf_generation" else row
        observations = [{**check, **world_result(game_evidence, check)} for check in case.get("world_checks", [])]
        pages = [{**c, "status":page_result(game_evidence,c)} for c in case.get("page_checks", [])]
        world_counts.update(c["status"] for c in observations)
        page_counts.update(c["status"] for c in pages)
        observed = [c["status"] for c in observations + pages]
        application = provided.get("reader_application", row.get("reader_application", "unmeasured"))
        if status != "passed" or "failed" in observed:
            combined = "failed"
        elif not observed or "unmeasured" in observed or kind == "recorded_game" and application != "applied":
            combined = "unmeasured"
        else:
            combined = "passed"
        combined_counts[combined] += 1
        detail = {"id":case["id"],"reading":status,"compared_reference":compared,
                  "matched_reference":compared if status == "passed" else None,"deeds":errors,
                  "world_checks":observations,"page_checks":pages,
                  "combined":combined,"input_identity":identity,"source":provided or {"kind":kind}}
        if kind == "recorded_game" and application != "applied":
            detail["attribution"] = f"candidate use in game: {application}"
        if problem:
            detail["error"] = problem
        reports.append(detail)
    if len(sources) > 1:
        raise ValueError("mixed prediction sources on the scored split")
    return {"split":split,"count":len(chosen),"reading":dict(reading_counts),"deeds":dict(counts),"slot_errors":dict(slots),
            "world_checks":dict(world_counts),"page_checks":dict(page_counts),"combined":dict(combined_counts),
            "provenance":dict(verified),"source":hf_identity or {"kind":next(iter(sources),"unobserved")},"cases":reports}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", required=True)
    parser.add_argument("--predictions", required=True, help="JSONL with id, reading and any independently recorded snapshots")
    parser.add_argument("--split", choices=("dev","test"), default="test")
    args = parser.parse_args()
    try:
        cases = load_cases(args.cases)
        with open(args.predictions, encoding="utf-8-sig") as stream:
            report = evaluate(cases, (parse_json(line) for line in stream if line.strip()), args.split)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
