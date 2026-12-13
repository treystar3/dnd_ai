"""Measure kind-token confidence on a labelled reader bench."""
import hashlib
import json
import math


N_PROBS = 5
BOUNDS = ((.10, "[0,0.10)"), (.25, "[0.10,0.25)"), (.50, "[0.25,0.50)"), (math.inf, "[0.50,1]"))


def add_arguments(parser):
    parser.add_argument("--kind-probs", action="store_true", help="Measure the top-five token probabilities at action-kind decisions.")


def request_options(enabled):
    return {"n_probs": N_PROBS, "post_sampling_probs": True, "logprobs": True, "top_logprobs": N_PROBS} if enabled else {}


def _wire_bytes(entry):
    if isinstance(entry.get("bytes"), list):
        return bytes(entry["bytes"])
    for field in ("token", "tok_str", "content"):
        if isinstance(entry.get(field), str):
            return entry[field].encode("utf-8")
    raise ValueError("missing token bytes")


def _probability(entry):
    for field in ("prob", "p"):
        if entry.get(field) is not None:
            value = float(entry[field])
            break
    else:
        value = math.exp(float(entry["logprob"]))
    if not math.isfinite(value) or not 0 <= value <= 1:
        raise ValueError("invalid probability")
    return value


def _alternatives(token):
    for field in ("top_logprobs", "top_probs", "probs"):
        if isinstance(token.get(field), list):
            return token[field][:N_PROBS]
    return []


def _whitespace(text, i):
    while i < len(text) and text[i] in " \n\r\t":
        i += 1
    return i


DECODE = json.JSONDecoder().raw_decode


def _members(text, start):
    """Yield the key, decoded value and its exact half-open lexical span in this object."""
    i = _whitespace(text, start + 1)
    while text[i] != "}":
        key, end = DECODE(text, i)
        begin = _whitespace(text, _whitespace(text, end) + 1)
        value, end = DECODE(text, begin)
        yield key, value, begin, end
        i = _whitespace(text, end)
        if text[i] != ",":
            break
        i = _whitespace(text, i + 1)


def _positions(text):
    root = json.loads(text)
    if not isinstance(root, dict):
        raise ValueError("reader object expected")
    arrays = [(key, val, start) for key, val, start, _ in _members(text, _whitespace(text, 0)) if key in ("actions", "steps")]
    if len(arrays) != 1 or not isinstance(arrays[0][1], list):
        raise ValueError("expected exactly one action array")
    name, steps, start = arrays[0]
    i = _whitespace(text, start + 1)
    for index, step in enumerate(steps):
        if not isinstance(step, dict):
            raise ValueError("expected an action object")
        fields = [(v, a, b) for k, v, a, b in _members(text, i) if k == "kind"]
        if len(fields) != 1 or not isinstance(fields[0][0], str):
            raise ValueError("expected one kind")
        value, a, b = fields[0]
        if text[a + 1:b - 1] != value:
            raise ValueError("escaped kind spelling")
        yield index, value, len(text[:a + 1].encode()), len(text[:b - 1].encode()), name == "steps" and step.get("mode") in ("asks", "meta", "cancel")
        _, after = DECODE(text, i)
        i = _whitespace(text, _whitespace(text, after) + 1)


def _continuations(piece, lead, prefix, possible, wire_tail):
    if not piece.startswith(lead):
        if lead.startswith(piece):
            return possible, b"", False
        if lead and piece[:1] in (b'"', b":", b",", b"{", b"[", b" ", b"\n", b"\r", b"\t"):
            return None, b"", False                 # A different structural prefix has no grammar witness.
        return (), b"", False
    suffix, close, after = piece[len(lead):].partition(b'"')
    path = prefix + suffix
    matches = tuple(k for k in possible if (k == path if close else k.startswith(path)))
    if matches and close and after and not wire_tail.startswith(after):
        # (c311) A kind string is an object member, and the action object sits in an array. The actual reply witnesses its trailer.
        rest = after.lstrip(b" \t\n\r")
        if rest:
            following = rest[1:].lstrip(b" \t\n\r")[:1]
            if rest[:1] not in (b",", b"}") or (rest.startswith(b",") and following not in (b"", b'"')) or (
                    rest.startswith(b"}") and following not in (b"", b",", b"]")):
                return (), b"", False
        return None, suffix, True                   # This could be a different valid property; menu names alone cannot prove it.
    return matches, suffix, bool(close)


def _sampled_rank(options, selected):
    observed = [p for piece, p, _ in options if piece == selected and p > 0]
    if len(observed) != 1:
        return None, None
    probability = observed[0]
    return 1 + sum(p > probability for _, p, _ in options), probability


def _decision(index, value, begin, end, forced, data, tokens, legal):
    earlier = []
    item = {"index": index, "kind": value, "status": "censored", "gap": None, "top_two_token_gap": None,
            "sampled_token_rank": None, "sampled_kind_rank": None, "sampled_token_margin": None, "earlier_branches": earlier}
    if forced:
        return dict(item, status="forced", reason="constant_kind_for_mode")
    selected_kind = value.encode()
    if selected_kind not in legal:
        return dict(item, reason="kind_outside_menu")
    wire_tail = data[end + 1:]
    for position, start, stop, selected, alts in tokens:
        if start > end:
            break
        if stop <= begin and not any(len(_wire_bytes(alt)) > begin - start for alt in alts):
            continue
        prefix = data[begin:max(begin, start)]
        possible = tuple(k for k in legal if k.startswith(prefix))
        if len(possible) < 2:
            break
        lead = data[start:begin] if start < begin else b""
        matches, fragment, _ = _continuations(selected, lead, prefix, possible, wire_tail)
        options = [(_wire_bytes(alt), _probability(alt), alt) for alt in alts]
        sampled_rank, sampled_p = _sampled_rank(options, selected)
        if matches and len(matches) > 1:
            branches, other_reaches_kind = [], False
            for piece, p, _ in options:
                kinds, spelling, _ = _continuations(piece, lead, prefix, possible, wire_tail)
                branches.append({"probability": p, "possible_kinds": None if kinds is None else [k.decode() for k in kinds]})
                if p > 0 and spelling and kinds and len(kinds) < len(matches):
                    other_reaches_kind = True
                if p > 0 and kinds is None and b'"' in piece:
                    tail = piece.rstrip(b'"').rsplit(b'"', 1)[-1]
                    if tail and any(k.startswith(tail) for k in possible):
                        other_reaches_kind = True
            if fragment or other_reaches_kind:
                earlier.append({"token_index": position, "prefix_bytes": len(prefix), "prefix": (prefix + fragment).decode("ascii"),
                                "remaining_kinds": [name.decode() for name in matches], "sampled_token_rank": sampled_rank,
                                "sampled_token_probability": sampled_p, "alternatives": branches})
        if matches != (selected_kind,):
            continue

        # (c311) Once the chosen token distinguishes the kind, later forced letters cannot supply a missing runner-up.
        proof = dict(item, token_index=position, prefix_bytes=len(prefix), reported=len(alts), sampled_token_rank=sampled_rank,
                     sampled_token_probability=sampled_p)
        ranked = {}
        shared = []
        unverified = []
        ignored = 0
        mass = 0.0
        for piece, p, alt in options:
            mass += p
            kinds, fragment, closing = _continuations(piece, lead, prefix, possible, wire_tail)
            if kinds is None:
                unverified.append(p)
            elif len(kinds) > 1:
                shared.append(p)
            elif len(kinds) == 1 and p > 0:
                kind = kinds[0].decode()
                if kind not in ranked or p > ranked[kind]["probability"]:
                    ranked[kind] = {"kind": kind, "probability": p, "token_id": alt.get("id"),
                                    "kind_fragment": fragment.decode("ascii"), "closes_quote": closing,
                                    "token_sha256": hashlib.sha256(piece).hexdigest()}
            else:
                ignored += 1
        ordered = sorted(ranked.values(), key=lambda v: (-v["probability"], v["kind"]))
        if value in ranked:
            proof["sampled_kind_rank"] = 1 + sum(row["probability"] > ranked[value]["probability"] for row in ordered)
        proof.update(listed_mass=mass, ignored_tokens=ignored, shared_prefix_tokens=len(shared), unverified_tokens=len(unverified),
                     legal_choices=ordered, chosen_token_reported=sampled_rank is not None)
        if mass > 1.0001:
            return dict(proof, reason="inconsistent_probability_mass")
        if len(ordered) < 2:
            return dict(proof, reason="missing_distinct_legal_runner_up")
        first, second = ordered[0]["probability"], ordered[1]["probability"]
        if any(p >= second for p in unverified):
            return dict(proof, reason="unverified_grammar_continuation")
        if any(p >= second for p in shared):
            return dict(proof, reason="unresolved_shared_alternative")
        if len(alts) < N_PROBS and 1.0 - mass > second + .0001:
            return dict(proof, reason="incomplete_top_five")
        proof["top_two_token_gap"] = first - second
        if sampled_p is None:
            return dict(proof, reason="sampled_token_not_reported")
        best_other = max(row["probability"] for row in ordered if row["kind"] != value)
        proof["sampled_token_margin"] = sampled_p - best_other
        if earlier:
            return dict(proof, reason="earlier_ambiguous_kind_branch")
        if proof["sampled_token_margin"] < 0:
            return dict(proof, reason="sampled_token_below_competitor")
        return dict(proof, status="measured", gap=proof["sampled_token_margin"])
    return dict(item, reason="no_distinguishing_token")


def kind_read(response, legal_kinds):
    """gap is the weakest supported margin for a sampled token. top_two_token_gap is conditional on the distinguishing prefix."""
    out = {"gap": None, "top_two_token_gap": None, "sampled_token_margin": None, "decisions": [], "status": "unavailable",
           "wire": None, "token_count": 0, "tokens_with_alternatives": 0}
    try:
        if "choices" in response:
            choice = response["choices"][0]
            content = choice["message"]["content"]
            records = (choice.get("logprobs") or {}).get("content") or []
            out["wire"] = "chat"
        else:
            content = response["content"]
            records = response.get("completion_probabilities") or []
            out["wire"] = "native"
        data = content.encode("utf-8")
        tokens, parts, start = [], [], 0
        for position, entry in enumerate(records):
            piece = _wire_bytes(entry)
            alternatives = _alternatives(entry)
            tokens.append((position, start, start + len(piece), piece, alternatives))
            parts.append(piece)
            start += len(piece)
        out.update(token_count=len(tokens), tokens_with_alternatives=sum(bool(t[-1]) for t in tokens))
        if not tokens:
            return dict(out, reason="no_token_probabilities")
        if b"".join(parts) != data:
            return dict(out, status="unaligned", reason="token_bytes_disagree_with_content")
        legal = tuple(sorted({name.encode("ascii") for name in legal_kinds}))
        points = [_decision(i, k, a, b, force, data, tokens, legal) for i, k, a, b, force in _positions(content)]
        out["decisions"] = points
        eligible = [p for p in points if p["status"] != "forced"]
        if not eligible:
            return dict(out, status="forced", reason="no_optional_kind")
        if all(p["top_two_token_gap"] is not None for p in eligible):
            out["top_two_token_gap"] = min(p["top_two_token_gap"] for p in eligible)
        if all(p["sampled_token_margin"] is not None and not p["earlier_branches"] for p in eligible):
            out["sampled_token_margin"] = min(p["sampled_token_margin"] for p in eligible)
        if any(p["gap"] is None for p in eligible):
            return dict(out, status="censored", reason="incomplete_step_coverage")
        return dict(out, status="measured", gap=min(p["gap"] for p in eligible))
    except (AttributeError, IndexError, KeyError, TypeError, ValueError, OverflowError):
        return dict(out, status="unaligned", reason="unsupported_content_or_probability_shape")


def bin_counts(rows):
    bins = {label: {"n": 0, "kinds_right": 0, "kinds_wrong": 0, "meaning_right": 0, "meaning_wrong": 0}
            for label in [*(name for _, name in BOUNDS), "unmeasured"]}
    for row in rows:
        gap = row["gap"]
        label = next((name for upper, name in BOUNDS if gap < upper), "unmeasured") if gap is not None and 0 <= gap <= 1 else "unmeasured"
        counts = bins[label]
        counts["n"] += 1
        for field in ("kinds", "meaning"):
            counts[field + ("_right" if row[field + "_right"] else "_wrong")] += 1
    return bins
