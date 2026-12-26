"""At a stop with a pending need, a ruling on a step the reader aimed at its holder is told the need is here, in both arms; in the
conditions arm it is also offered the condition, in a shape that cannot be refused for carrying extras (c210 fix 3).

Live R1's conditions retry was read as a plain other aimed at the holder: the ruling was never offered the need, "succeeded" and
changed nothing about it. Here, on the snapped axle held by a farmer (not the beam that found it), a plain other aimed at the holder
with method words: the request names the need, the holder and (conditions) the condition; a relief settles once on a success and not
on a failure, rolled no easier than the need's own difficulty for its tier; a "yes" with a grateful change and no relief goes on as
an ordinary ruling; an attempt left waiting is re-asked with it offered. A step aimed elsewhere, untargeted or private, is offered
nothing and asks as before the fix. A private act's relief cannot pass unrolled. The shape with a condition has three answers.

Run: python tools/sim/road_offer_c210_test.py [--gbnf PATH] [--record]"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools.sim import road_holder_c210_test as axle  # noqa: E402
from llm import backend  # noqa: E402

WORDS = axle.METHOD
WORKS = "The axle comes up off the carter's leg."
UNSETTLED = "Your action could not be settled. Nothing was spent or moved."
UNRELATED = "I sharpen my sword on a whetstone."
PRIVATE = "I kneel."
FAILS = []
RECORD = {}

# The native arm's step aimed at the holder, as HEAD 1988593 built it: sha256 of the act_ruling request's user text and of its schema
# (json, sorted keys). Since round two the request gains the ROAD NEED HERE line; with that line taken out it must hash to HEAD's.
# (f993) These and the pins below were recorded again for the one word it renames in each text, committed to firmly_opposed.
PIN = dict(
    request="fd1ca6efdd3dd18bb381037562105811fe304a1cd6a5350587aa045e15d0fb2c",
    schema="9c36a9924a4299da220f10ca7d4e10e2da147621ad297e744d6206e2f942c42f",
)
# Steps not aimed at the holder, both arms, as HEAD built them but for that word (request, schema); recorded with --record.
_UNRELATED = ("c85fde1c5fc6e21ee056c5edfe06367990c3df350ed1c41c9c44726eae9c7cdb",
              "9c36a9924a4299da220f10ca7d4e10e2da147621ad297e744d6206e2f942c42f")
_OTHER = ("6df8873aedc56e1cd0345a8730a84e93d850cd3dc1694edaf7283ddbee08371a",
          "ddb33ec7cc868fd4a8ea2389463c2db8eff443a96ac6ea5cf4843bdf7d9d0b0d")
_PRIVATE = ("a9c91898c8c42412aeddf8e13223c24d9a8fbd217bf2fe19b89937c2f5e8875e",
            "9c36a9924a4299da220f10ca7d4e10e2da147621ad297e744d6206e2f942c42f")
UNAIMED = {"native unrelated": _UNRELATED, "native other person": _OTHER, "native private": _PRIVATE,
           "conditions unrelated": _UNRELATED, "conditions other person": _OTHER, "conditions private": _PRIVATE}


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def sha(value) -> str:
    text = value if isinstance(value, str) else json.dumps(value, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class OfferModel(axle.AxleModel):
    """The ruling scripted per row: relief (only when offered), always (relief whether offered or not), grateful (the live shape),
    both at once, or no ruling at all; with the row's fail and difficulty."""
    mode = "relief"
    fail = "time_lost"
    hard = "fair"

    def __init__(self):
        super().__init__()
        self.formats = []

    def chat(self, **kwargs):
        if backend.current_task() == "act_ruling":
            self.formats.append(deepcopy(kwargs["format"]))
        return super().chat(**kwargs)

    def a_ActRuling(self, request, args):
        from llm.gateway import LLMError
        mode = OfferModel.mode
        if mode == "down":
            raise LLMError("the model is down")
        result = dict(sense="cost", stakes=dict(check="strength", hard=OfferModel.hard), fail=OfferModel.fail, works=WORKS,
                      changes=[], needs=[])
        if (mode == "relief" and self.condition and self.condition in request) or (mode in ("both", "always") and self.condition):
            result["remove_condition"] = self.condition
        holder = re.search(r"^  (p\d+) .*; right now: ", request, re.M)
        if mode in ("grateful", "both") and holder:
            result["changes"] = [dict(target=holder[1], becomes="grateful", because="force")]
        return result


def script(mode, fail="time_lost", hard="fair"):
    OfferModel.mode, OfferModel.fail, OfferModel.hard = mode, fail, hard


def stop(arm, name):
    return (patch.object(controlled, "RescueModel", OfferModel), patch.object(controlled, "NEED", axle.NEED),
            patch.object(controlled, "TITLE", axle.TITLE), controlled.open_stop(arm, "offer_" + name))


def plain_step(game, words=WORDS):
    """A plain other aimed at the holder with method words: the reader selected no road option."""
    return dict(kind="other", target=controlled.state(game)["aid"]["who"], summary=words)


def selected_step(game, words):
    return dict(plain_step(game, words), road_option="attempt_aid", road_method="unusual", method_source=words)


def rulings(turn):
    return axle.user_text(turn, "act_ruling")


def holder_code(ws, request):
    from engine import road_rescue
    label = road_rescue.holder_label(ws, ws.acting, road_rescue.option(ws, ws.acting))
    code = re.search(rf"^  (p\d+) {re.escape(label)}\b.*?, here(?:; right now: .*)?$", request, re.M)
    return label, code[1] if code else ""


def here_line(ws, request):
    label, code = holder_code(ws, request)
    return code, (f"\nROAD NEED HERE: {axle.NEED} Holder: {code} ({label}). Rule the character's stated method with ordinary "
                  "available changes and prerequisites. The road's eventual settlement and rewards belong to the game.")


def offered_lines(ws, request, condition):
    code, line = here_line(ws, request)
    want = line + (f"\nReachable condition: {condition} ({axle.NEED}). Propose remove_condition with that id only if the character's "
                   "stated method now acts to relieve that need. Give the relevant check and difficulty. A full success can remove "
                   "it; possible payoff prose cannot.")
    return bool(code) and want in request and "SELECTED ROAD NEED" not in request, want


def offered(where, ws, turn, condition):
    asked = rulings(turn)
    ok, want = offered_lines(ws, asked[0], condition) if asked else (False, "")
    check(len(asked) == 1 and ok, f"{where}: one act_ruling call ({turn['tasks']}), its request names the need, the holder by code and "
                                  f"label and the condition {condition}")
    return asked


def unchanged(turn, *fields):
    return all(turn["before"][f] == turn["after"][f] for f in fields)


def attempts(calls):
    """Record what the road's attempt odds were asked with (the check and the difficulty), the roll left to the scene."""
    from engine import ruling
    real = ruling.odds

    def odds(ws, actor_id, effect, ruled):
        if effect == "attempt":
            calls.append(dict(ruled))
        return real(ws, actor_id, effect, ruled)
    return patch.object(ruling, "odds", odds)


def relief(arm=True):
    where = "conditions unselected relief, success"
    script("relief")
    a, b, c, d = stop(arm, "relief")
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        held = axle.held_doing()
        who = controlled.state(game)["aid"]["who"]
        turn = controlled.play(game, stub, shown, "offer_relief", WORDS, plain_step(game), "success")
        asked = offered(where, ws, turn, stub.condition)
        if asked:
            RECORD["conditions_request"] = asked[0]
        try:
            controlled.verify_settlement(turn, True)
            settled = ""
        except (AssertionError, KeyError, ValueError) as e:
            settled = repr(e)
        check(not settled, f"{where}: the need is removed and settled once: coins, standing, the witness, one reward row; the page "
                           f"tells the relief ({settled[:120]} {turn['tasks']} {[x['text'][:60] for x in turn['page']]})")
        now = ws.store.load_npc(who).activity
        check(now and now != held, f"{where}: the holder's doing is released: {now!r}")
        need_checks = [r for op in turn["receipt"]["operations"] for r in op["rows"] if r.get("activity") == "need_check"]
        check(not need_checks and turn["rolls"] and turn["rolls"][0]["degree"] in ("success", "strong success"),
              f"{where}: ruled on the ruling's die, not the need's own ({turn['rolls'][:1]})")


def relief_fails():
    where = "conditions unselected relief, failure"
    script("relief")
    a, b, c, d = stop(True, "relief_fails")
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        turn = controlled.play(game, stub, shown, "offer_relief_fails", WORDS, plain_step(game), "failure")
        offered(where, ws, turn, stub.condition)
        aid = turn["after"]["aid"]
        check(turn["rolls"] and turn["rolls"][0]["degree"] == "failure" and not aid.get("helped") and not aid["condition"].get("removed")
              and unchanged(turn, "coins", "reputation", "party")
              and "The attempt did not relieve the need." in controlled.messages(turn, "narrate"),
              f"{where}: the need stays, nothing settled, the attempt told as not relieving it ({turn['rolls']})")


def grateful():
    where = "conditions unselected, a yes with a grateful change and no relief"
    from engine import situation_parts
    script("grateful")
    a, b, c, d = stop(True, "grateful")
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        who = controlled.state(game)["aid"]["who"]
        turn = controlled.play(game, stub, shown, "offer_grateful", WORDS, plain_step(game), "success")
        offered(where, ws, turn, stub.condition)
        npc = ws.store.load_npc(who)
        aid = turn["after"]["aid"]
        moods = situation_parts.S["rulings"]["moods"]["grateful"]
        check(not any(line["text"] == UNSETTLED for line in turn["page"]) and npc.mood in moods and npc.mood_source == f"act:{ws.acting}",
              f"{where}: not refused; the holder is grateful by this act ({npc.mood!r}, {npc.mood_source!r})")
        check(not aid.get("helped") and not aid["condition"].get("removed") and unchanged(turn, "coins", "reputation"),
              f"{where}: the need stays pending, nothing settled")
        RECORD["grateful_minutes"] = turn["after"]["minute"] - turn["before"]["minute"]
        RECORD["grateful_tasks"] = turn["tasks"]


def both():
    """(pins) A stub is not grammar-bound: a relief with a change still reaches decide, which refuses it."""
    where = "conditions unselected, a relief with a grateful change"
    script("both")
    a, b, c, d = stop(True, "both")
    with a, b, c, d as (game, stub, shown):
        turn = controlled.play(game, stub, shown, "offer_both", WORDS, plain_step(game), "success")
        check(any(line["text"] == UNSETTLED for line in turn["page"]) and not turn["rolls"]
              and unchanged(turn, "aid", "coins", "reputation", "minute", "party"),
              f"{where}: refused with the unsettled line, nothing spent or moved ({turn['tasks']})")


def waiting():
    where = "conditions unselected, left waiting and taken up"
    from engine import act
    script("down")
    a, b, c, d = stop(True, "waiting")
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        who = controlled.state(game)["aid"]["who"]
        first = controlled.play(game, stub, shown, "offer_wait", WORDS, plain_step(game), allow_crash=True)
        pending = act.waiting(ws, ws.acting)
        check([w["text"] for w in pending] == [WORDS] and not first["rolls"], f"{where}: no ruling, the attempt waits ({first['tasks']})")
        check([w.get("holder") for w in pending] == [who], f"{where}: the waiting row says it was aimed at the holder ({pending})")
        script("relief")
        later = controlled.play(game, stub, shown, "offer_wait_look", controlled.LOOK, dict(kind="look", summary=controlled.LOOK), "success")
        asked = rulings(later)
        ok = bool(asked) and offered_lines(ws, asked[0], stub.condition)[0]
        check(len(asked) == 1 and ok, f"{where}: taken up by an untargeted Look, re-asked with the condition offered ({later['tasks']})")
        aid = later["after"]["aid"]
        check(aid.get("helped") and aid["condition"].get("removed") and not act.waiting(ws, ws.acting),
              f"{where}: the taken-up relief settles the need ({aid.get('helped')})")


def waiting_unaimed():
    where = "conditions, an untargeted act left waiting and taken up"
    from engine import act
    script("down")
    a, b, c, d = stop(True, "waiting_unaimed")
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        controlled.play(game, stub, shown, "offer_wait_unaimed", UNRELATED, dict(kind="other", target="", summary=UNRELATED),
                        allow_crash=True)
        pending = act.waiting(ws, ws.acting)
        check([w["text"] for w in pending] == [UNRELATED] and not any("holder" in w for w in pending),
              f"{where}: the waiting row is as before, with no holder ({pending})")
        script("always")
        holder = controlled.state(game)["aid"]["who"]
        later = controlled.play(game, stub, shown, "offer_wait_unaimed_talk", "I ask the farmer how she is.",
                                dict(kind="talk", target=holder, summary="I ask the farmer how she is."), "success")
        asked = rulings(later)
        aid = later["after"]["aid"]
        check(len(asked) == 1 and "ROAD NEED HERE" not in asked[0] and "Reachable condition" not in asked[0]
              and not aid.get("helped") and not aid["condition"].get("removed"),
              f"{where}: taken up by a step aimed at the holder, it is still not offered the need, and nothing moves ({later['tasks']})")


def keys():
    where = "kept rulings"
    from engine import act, road_rescue
    script("relief")
    for arm in (True, False):
        a, b, c, d = stop(arm, "keys")
        with a, b, c, d as (game, stub, shown):
            ws = game.scene
            option = road_rescue.option(ws, ws.acting)
            try:
                plain, offer = act.ruled_key(ws, ws.acting, WORDS), act.ruled_key(ws, ws.acting, WORDS, offered=option)
                selected = act.ruled_key(ws, ws.acting, WORDS, road=option)
                ok = len({plain, offer, selected}) == 3
            except TypeError:
                ok = False
            check(ok, f"{where} ({'conditions' if arm else 'native'}): a ruling made with the need offered keys apart from one made "
                      "without and from a selected one")
            ws.step = None
            check(act.present_need(ws, ws.acting) is None, f"{where} ({'conditions' if arm else 'native'}): with no step, nothing is offered")


def native():
    """(c210 round two) The native arm is told the need is here too, with no condition and no relief: the schema is HEAD's, the request
    HEAD's plus the one line, and the turn goes the ordinary way."""
    where = "native unselected, aimed at the holder"
    script("grateful")
    a, b, c, d = stop(False, "native")
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        turn = controlled.play(game, stub, shown, "offer_native", WORDS, plain_step(game), "success")
        asked = rulings(turn)
        request = asked[0] if asked else ""
        schema = stub.formats[0] if stub.formats else {}
        code, line = here_line(ws, request)
        RECORD["native_request"] = request
        check(len(asked) == 1 and bool(code) and request.count(line) == 1 and "Reachable condition" not in request
              and "SELECTED ROAD NEED" not in request,
              f"{where}: the request is told the need is here, by the holder's code and label, with no condition")
        check(sha(request.replace(line, "", 1)) == PIN["request"],
              f"(pins) {where}: the request less that line is HEAD's ({sha(request.replace(line, '', 1))[:16]} against {PIN['request'][:16]})")
        check(sha(schema) == PIN["schema"] and len(schema.get("anyOf", [])) == 2 and "remove_condition" not in json.dumps(schema),
              f"(pins) {where}: the schema is HEAD's, two answers ({sha(schema)[:16]} against {PIN['schema'][:16]})")
        before, after = turn["before"], turn["after"]
        check(after["aid"] == before["aid"] and not after["aid"].get("helped") and "condition" not in after["aid"]
              and unchanged(turn, "coins", "reputation")
              and after["minute"] - before["minute"] == RECORD.get("grateful_minutes")
              # (c210 S2) the conditions arm asks the relief check once before its ruling; native asks none
              and (RECORD.get("grateful_tasks") or {}).get("relief_check") == 1 and "relief_check" not in turn["tasks"]
              and turn["tasks"] == {k: v for k, v in (RECORD.get("grateful_tasks") or {}).items() if k != "relief_check"}
              and "remove_condition" not in json.dumps([c["answer"] for c in turn["calls"]]),
              f"{where}: the aid unchanged and pending, coins and standing as before, the clock and the model tasks as the conditions "
              f"arm's ordinary ruling ({turn['tasks']}, {after['minute'] - before['minute']} minutes)")


def twin(ws, who):
    """A second farmer here, not the holder."""
    holder = ws.store.load_npc(who)
    other = holder.model_copy(update={"id": who + "_2", "name": "Wren Hollis", "epithet": "the young farmer", "activity": "mending a sack"})
    ws.store.save_npc(other)
    place = ws.store.load_place(holder.location)
    place.residents.append(other.id)
    ws.store.save_place(place)
    ws.residents, ws.present = ws.residents + [other], ws.present + [other]
    return other.id


def unaimed(arm, case):
    """A step not aimed at the holder is offered nothing: its request and schema are HEAD's, and a relief proposed anyway moves nothing."""
    where = f"{'conditions' if arm else 'native'} {case}"
    script("always")
    a, b, c, d = stop(arm, "unaimed_" + case.replace(" ", "_"))
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        who = controlled.state(game)["aid"]["who"]
        if case == "unrelated":
            words, step = UNRELATED, dict(kind="other", target="", summary=UNRELATED)
        elif case == "other person":
            words = "I lift the sack off the young farmer's foot."
            step = dict(kind="other", target=twin(ws, who), summary=words)
        else:
            words, step = PRIVATE, dict(kind="other", target="", summary=PRIVATE)
        turn = controlled.play(game, stub, shown, "offer_unaimed", words, step, "success", allow_crash=True)
        asked = rulings(turn)
        request = asked[0] if asked else ""
        schema = stub.formats[0] if stub.formats else {}
        got = (sha(request), sha(schema))
        RECORD.setdefault("unaimed", {})[where] = got
        aid = turn["after"]["aid"]
        check(len(asked) == 1 and "ROAD NEED HERE" not in request and "Reachable condition" not in request
              and len(schema.get("anyOf", [])) == 2 and "remove_condition" not in json.dumps(schema),
              f"{where}: not offered the need: no ROAD NEED HERE, two answers ({turn['tasks']})")
        check(not aid.get("helped") and not (aid.get("condition") or {}).get("removed") and unchanged(turn, "coins", "reputation"),
              f"{where}: a relief proposed anyway moves nothing")
        pinned = UNAIMED.get(where, ("", ""))
        check(got == pinned, f"(pins) {where}: request and schema are HEAD's ({got[0][:12]}, {got[1][:12]} against "
                             f"{pinned[0][:12]}, {pinned[1][:12]})")


def private(selected, fail):
    """(round two, the hole) A private act's relief with a fail the c201 rewrite strips is never resolved unrolled."""
    where = f"{'selected' if selected else 'unselected'} private relief, fail {fail}"
    script("relief" if not selected else "always", fail=fail, hard="hard")
    a, b, c, d = stop(True, f"private_{int(selected)}_{fail}")
    with a, b, c, d as (game, stub, shown):
        step = selected_step(game, PRIVATE) if selected else plain_step(game, PRIVATE)
        turn = controlled.play(game, stub, shown, "offer_private", PRIVATE, step, "failure" if fail != "time_lost" else "success",
                               allow_crash=True)
        aid = turn["after"]["aid"]
        asked = rulings(turn)
        if fail == "time_lost":
            check(len(asked) == 1 and turn["rolls"] and aid.get("helped") and aid["condition"].get("removed"),
                  f"{where}: rolled, and the success relieves the need ({turn['rolls'][:1]}, {turn['tasks']})")
        else:
            check(len(asked) == 1 and any(line["text"] == UNSETTLED for line in turn["page"]) and not aid.get("helped")
                  and not aid["condition"].get("removed") and unchanged(turn, "coins", "reputation", "party"),
                  f"{where}: nothing removed, nothing paid, the unsettled line ({turn['rolls']}, "
                  f"{[x['text'][:50] for x in turn['page']][:3]})")


def difficulty(selected, tier, ruled):
    """(round two) An unselected relief is rolled no easier than the need's own difficulty for its tier; a selected one as ruled."""
    from engine import roads, ruling
    want_hard = roads.R["aid_weights"]["need"]["default_overcome"]["hard_by_tier"][tier]
    if not selected and ruling.HARD.get(ruled or "", 0) > ruling.HARD[want_hard]:
        want = want_hard
    else:
        want = ruled
    where = f"{'selected' if selected else 'unselected'} relief ruled {ruled or 'blank'!s} at a {tier} stop ({want_hard})"
    script("always" if selected else "relief", hard=ruled)
    a, b, c, d = stop(True, f"hard_{int(selected)}_{tier}_{ruled or 'blank'}")
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        me = ws.player_of(ws.acting)
        me.road["aid"]["tier"] = tier
        ws.store.save_player(me, ws.acting)
        step = selected_step(game, WORDS) if selected else plain_step(game)
        calls = []
        with attempts(calls):
            turn = controlled.play(game, stub, shown, "offer_hard", WORDS, step, "failure")
        check(calls == [dict(check="strength", hard=want)],
              f"{where}: the attempt's odds were asked at {want!r}, the ruling's check kept ({calls}, {turn['tasks']})")


def fits(x, sch) -> bool:
    """The grammar's subset, checked in Python (as act_grammar_606_test does): does this answer fit the shape?"""
    if "anyOf" in sch:
        return any(fits(x, alt) for alt in sch["anyOf"])
    if "enum" in sch:
        return x in sch["enum"]
    t = sch.get("type")
    if t == "object":
        P = sch.get("properties", {})
        return isinstance(x, dict) and all(k in x for k in sch.get("required", [])) and all(k in P and fits(v, P[k]) for k, v in x.items())
    if t == "array":
        return isinstance(x, list) and len(x) <= sch.get("maxItems", 10 ** 6) and all(fits(i, sch.get("items", {})) for i in x)
    if t == "string":
        return isinstance(x, str) and sch.get("minLength", 0) <= len(x) <= sch.get("maxLength", 10 ** 6)
    if t == "null":
        return x is None
    return True


def shape(gbnf_path):
    where = "the shape with a condition"
    from engine import act, road_rescue, targets
    from llm import gbnf
    a, b, c, d = stop(True, "shape")
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        T = targets.targets_for(ws, ws.acting)
        condition = road_rescue.option(ws, ws.acting)["condition"]
        s = act.shape(ws, T, condition=condition).model_json_schema()
        variants = s.get("anyOf", [])
        yes = next((v for v in variants if "yes" in v["properties"]["sense"]["enum"]), {})
        no = next((v for v in variants if v["properties"]["sense"]["enum"] == ["no"]), {})
        rel = next((v for v in variants if "remove_condition" in v["properties"]), {})
        props = rel.get("properties", {})
        check(len(variants) == 3 and yes and no and rel and "remove_condition" not in yes["properties"],
              f"{where}: three answers, and the yes has no remove_condition ({[list(v['properties']) for v in variants]})")
        stakes = props.get("stakes", {})
        check(props and props["sense"] == {"enum": ["cost"]} and props["remove_condition"] == {"enum": [condition]}
              and {"sense", "remove_condition", "stakes"} <= set(rel.get("required", [])) and stakes.get("required") == ["check"]
              and "" not in stakes["properties"]["check"]["enum"] and props["changes"].get("maxItems") == 0
              and props["needs"].get("maxItems") == 0 and "place_effect" not in props and list(props)[:2] == ["sense", "remove_condition"],
              f"{where}: the relief answer is a cost that requires the condition and a check, early, and carries no change, need or "
              f"place effect ({list(props)}, required {rel.get('required')})")
        holder = next(t.code for t in T.rows if t.kind == "person" and t.ref == road_rescue.option(ws, ws.acting)["holder"])
        relief_reply = dict(sense="cost", remove_condition=condition, stakes=dict(check="strength", hard="fair"), fail="time_lost",
                            works=WORKS)
        grateful_reply = dict(sense="cost", stakes=dict(check="strength", hard="fair"), fail="time_lost", works=WORKS,
                              changes=[dict(target=holder, becomes="grateful", because="force")])
        both_reply = dict(relief_reply, changes=grateful_reply["changes"])
        needed = dict(relief_reply, needs=[dict(kind="person", name="a helper")])
        check(fits(relief_reply, s) and fits(grateful_reply, s) and not fits(both_reply, s) and not fits(needed, s)
              and not fits(dict(relief_reply, sense="yes"), s) and not fits(dict(relief_reply, stakes=dict(check="", hard="fair")), s),
              f"{where}: a relief fits, a grateful yes fits; a relief with a change or a need, a yes relief or one without a check does not")
        try:
            text = gbnf.grammar(s)
        except gbnf.SchemaError as e:
            text = ""
            check(False, f"{where}: converts to a grammar ({e})")
        check(bool(text) and "remove_condition" in text, f"{where}: the shape converts to a grammar ({len(text)} characters)")
        if gbnf_path and text:
            gbnf_path.write_text(text, encoding="utf-8", newline="\n")
            print(f"  grammar written to {gbnf_path}")
        native = act.shape(ws, T).model_json_schema()
        check(len(native["anyOf"]) == 2 and "remove_condition" not in json.dumps(native),
              f"{where}: without a condition the shape is the two answers, no remove_condition")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gbnf", type=Path)
    parser.add_argument("--record", action="store_true", help="print the unaimed steps' digests (run against HEAD's act.py to pin them)")
    args = parser.parse_args()
    if args.gbnf and args.gbnf.resolve().is_relative_to(Path.cwd().resolve()):
        parser.error("write the grammar to a scratch path outside the worktree")
    controlled.verify_profile()
    axle.AxleModel.role = axle.role_here()
    controlled.prepare()
    for arm in (False, True):
        for case in ("unrelated", "other person", "private"):
            unaimed(arm, case)
    if args.record:
        print(json.dumps(RECORD["unaimed"], indent=2))
        return
    relief()
    relief_fails()
    grateful()
    native()
    both()
    waiting()
    waiting_unaimed()
    keys()
    for selected in (False, True):
        for fail in ("hurt", "object_breaks", "time_lost"):
            private(selected, fail)
    for selected, tier, ruled in ((False, "rare", "easy"), (False, "rare", ""), (False, "normal", "hard"), (False, "uncommon", "easy"),
                                  (True, "rare", "easy")):
        difficulty(selected, tier, ruled)
    shape(args.gbnf)
    for name in ("conditions_request", "native_request"):
        if name in RECORD:
            print(f"  {name}'s road lines:\n" + "\n".join("    " + line for line in RECORD[name].splitlines()
                                                         if line.startswith(("ROAD NEED HERE", "Reachable condition", "SELECTED"))))
    print("FAIL" if FAILS else "PASS", len(FAILS), "failed" if FAILS else "")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
