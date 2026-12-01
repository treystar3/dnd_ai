"""A selected road option is shown to the audit and the ruling as the scene names it, and its holder is never made twice (c210).

A second case beside the beam: a snapped axle traps the carter's leg, held by someone whose trade is not carter and whose name is
not their id, so a match by name or trade cannot stand in for the match by id."""
import re
from contextlib import closing
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402

NEED = "A snapped axle traps the carter's leg."
METHOD = "I jam the wagon jack under the axle and crank it until the carter can drag his leg out."
TITLE = "A snapped axle"
NAME = "Tobin Ashe"
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


class AxleModel(controlled.RescueModel):
    role = ""
    needs = []                  # one list of needs per act_ruling call, the last repeated

    def a_RoadEvent(self, request, args):
        reply = super().a_RoadEvent(request, args)
        reply.update(scene="A cart lies tipped on a snapped axle with someone caught beneath it.", meets_role=self.role)
        return reply

    def a_ActRuling(self, request, args):
        result = super().a_ActRuling(request, args)
        result.pop("remove_condition", None)
        result["changes"] = []
        earlier = sum(1 for x in self.exchanges if x["task"] == "act_ruling")      # this call is recorded after its answer
        result["needs"] = AxleModel.needs[min(earlier, len(AxleModel.needs) - 1)] if AxleModel.needs else []
        return result


def role_here():
    from world.loader import load_world
    roles = load_world().invented_roles()
    return next(r for r in ("farmer", "pilgrim", "herbalist", "fisher", "woodcutter") if r in roles)


def rename(ws, who):
    """The holder's name made unlike their id, everywhere the scene holds them."""
    npc = ws.store.load_npc(who)
    npc.name = NAME
    ws.store.save_npc(npc)
    for n in [*ws.present, *ws.residents]:
        if n.id == who:
            n.name = NAME


def people(ws):
    return sorted((n.id, n.epithet) for n in ws.present if not n.gone)


def user_text(turn, task):
    return ["\n".join(m["content"] for m in call["messages"] if m["role"] == "user") for call in turn["calls"] if call["task"] == task]


def attempt(arm, case, needs):
    AxleModel.needs = needs
    with (patch.object(controlled, "RescueModel", AxleModel), patch.object(controlled, "NEED", NEED),
          patch.object(controlled, "TITLE", TITLE), controlled.open_stop(arm, "axle_" + case) as (game, stub, shown)):
        ws = game.scene
        who = controlled.state(game)["aid"]["who"]
        rename(ws, who)
        label = ws.store.load_npc(who).label(ws.acting)
        before = people(ws)
        step = dict(kind="other", target=who, road_option="attempt_aid", road_method="unusual", summary=METHOD, method_source=METHOD)
        turn = controlled.play(game, stub, shown, "axle_" + case, METHOD, step)
        objects = [e.name for e in ws.store.find_entities(kind="object", place=ws.player_of(ws.acting).location)]
        return dict(who=who, label=label, role=ws.store.load_npc(who).role, turn=turn, before=before, after=people(ws), objects=objects)


def plan_line(run, where):
    compare = user_text(run["turn"], "audit_compare")
    line = compare[0].rpartition("PLAN:\n")[2].splitlines()[0] if compare else ""
    check(line == f'1. attempt to relieve {run["label"]}\'s need ("{NEED}") by: "{METHOD}"',
          f"{where}: the audit's plan line names the holder's label, the need and the method: {line!r}")
    check(run["who"] not in line, f"{where}: the plan line carries no raw id")


def holder_line(run, where, *, no_id=True):
    ruling = user_text(run["turn"], "act_ruling")
    code = re.search(rf"^  (p\d+) {re.escape(run['label'])}\b.*?, here(?:; right now: .*)?$", ruling[0], re.M) if ruling else None
    check(bool(code) and f"Holder: {code[1]} ({run['label']})." in ruling[0],
          f"{where}: the ruling names the holder by TARGETS code and label ({code and code[1]}, {run['label']})")
    if no_id:
        check(all(run["who"] not in r for r in ruling), f"{where}: no ruling prompt holds the raw id {run['who']}")


def twins():
    """Two people here who share a name: the name still decides (no one), and only an id no name matches is identity."""
    from engine import ruling
    AxleModel.needs = [[]]
    with (patch.object(controlled, "RescueModel", AxleModel), patch.object(controlled, "NEED", NEED),
          patch.object(controlled, "TITLE", TITLE), controlled.open_stop(False, "axle_twins") as (game, stub, shown)):
        ws = game.scene
        first = ws.store.load_npc(controlled.state(game)["aid"]["who"])
        twin = first.model_copy(update={"id": first.id + "_2"})
        ws.store.save_npc(twin)
        place = ws.store.load_place(first.location)
        place.residents.append(twin.id)
        ws.store.save_place(place)
        ws.residents, ws.present = ws.residents + [twin], ws.present + [twin]
        spaced = first.name.casefold()
        check(spaced == first.id.replace("_", " "), f"the twins share the name {first.name!r}; ids {first.id}, {twin.id}")
        for label, want in ((spaced, ("unavailable", "")), (twin.id, ("here", twin.id)), (first.id, ("here", first.id))):
            got = ruling._person_status(ws, ws.acting, label)
            check(got == want, f"twins: the label {label!r} is {want}, got {got}")


def held_doing():
    from engine import roads
    return roads.R["aid_doing"].format(need=NEED)


def refresh_later(ws, minutes, where):
    """A doings refresh in an operation of its own, the clock moved on so an ordinary doing would turn with the period."""
    from engine import actor
    with actor.bind(ws.actor), ws.operation("action:wait", "I wait.") as op:
        actor.actor_of(ws).clock.advance(minutes)
        ws.refresh_present()
    check(op.state == "committed", f"{where}: the refresh committed ({op.state}, {ws.last_crash})")


def row_of(ws, who):
    from engine import targets
    return next((t.line for t in targets.targets_for(ws, ws.acting).rows if t.ref == who), None)


def plain_row(npc, actor_id):
    """A person's TARGETS row as it read before fix 2b."""
    label, role = npc.label(actor_id), npc.role.replace("_", " ")
    return f"{label}{'' if role in label else f' ({role})'}, here"


def doing_case(arm):
    """(fix 2b) The holder's stored doing is the need while it is pending, per person, kept and given back."""
    where = "conditions" if arm else "native"
    held = held_doing()
    with (patch.object(controlled, "RescueModel", AxleModel), patch.object(controlled, "NEED", NEED),
          patch.object(controlled, "TITLE", TITLE), controlled.open_stop(arm, "axle_doing") as (game, stub, shown)):
        ws = game.scene
        who = controlled.state(game)["aid"]["who"]
        holder = ws.store.load_npc(who)
        check(holder.activity == held, f"{where}: from the stop's creation the {holder.role}'s doing is the need: {holder.activity!r}")
        twin = holder.model_copy(update={"id": who + "_2", "name": "Wren Hollis", "epithet": "the young farmer", "activity": ""})
        ws.store.save_npc(twin)
        place = ws.store.load_place(holder.location)
        place.residents.append(twin.id)
        ws.store.save_place(place)
        ws.residents = ws.residents + [twin]
        refresh_later(ws, 360, where)
        mine = next((n.activity for n in ws.present if n.id == who), None)
        other = ws.store.load_npc(twin.id)
        check(ws.store.load_npc(who).activity == held and mine == held,
              f"{where}: a doings refresh a period later keeps the holder's doing ({mine!r})")
        check(other.role == holder.role and other.activity and other.activity != held and NEED not in other.activity,
              f"{where}: a second {other.role} here keeps an ordinary doing: {other.activity!r}")
        label = holder.label(ws.acting)
        check(row_of(ws, who) == f"{plain_row(holder, ws.acting)}; right now: {held}",
              f"{where}: the holder's TARGETS row carries the need: {row_of(ws, who)!r}")
        check(row_of(ws, twin.id) == plain_row(other, ws.acting),
              f"{where}: anyone else's TARGETS row is as before: {row_of(ws, twin.id)!r}")

        # The second farmer walks on, so "the farmer" names the holder alone for the native help shortcut below.
        place = ws.store.load_place(holder.location)
        place.residents.remove(twin.id)
        ws.store.save_place(place)
        ws = game.reopen(opening=True)
        mine = next((n.activity for n in ws.present if n.id == who), None)
        check(ws.store.load_npc(who).activity == held and mine == held, f"{where}: reopened, the holder's doing is still the need ({mine!r})")

        ask = "I ask what happened here."
        turn = controlled.play(game, stub, shown, "axle_doing_talk", ask, dict(kind="talk", target=who, summary=ask))
        spoken = [c for c in turn["calls"] if any(f"RIGHT NOW: {held}" in m["content"] for m in c["messages"])]
        check(bool(spoken), f"{where}: the holder's own dialogue prompt shows the need ({sorted({c['task'] for c in turn['calls']})})")

        if arm:
            words = "I lift the axle off the carter."
            step = dict(kind="other", target=who, road_option="attempt_aid", road_method="plain", summary=words, method_source=words)
        else:
            words = f"I help {label}."
            step = dict(kind="other", target=who, summary=words)
        turn = controlled.play(game, stub, shown, "axle_doing_help", words, step, "success")
        now = ws.store.load_npc(who).activity
        check(turn["after"]["aid"].get("helped") and now and now != held,
              f"{where}: settled ({turn['after']['aid'].get('helped')}), the holder is given an ordinary doing: {now!r} "
              f"{[line['text'][:60] for line in turn['page']][:3]}")
        refresh_later(ws, 360, where)
        now = ws.store.load_npc(who).activity
        check(now and now != held, f"{where}: the next refresh gives an ordinary doing: {now!r}")
        check(row_of(ws, who) == plain_row(ws.store.load_npc(who), ws.acting),
              f"{where}: once helped, the holder's TARGETS row is as before: {row_of(ws, who)!r}")


def walk_on(arm):
    """(fix 2b) Walking on past the need without helping gives the holder an ordinary doing again."""
    where = ("conditions" if arm else "native") + " walking on"
    held = held_doing()
    with (patch.object(controlled, "RescueModel", AxleModel), patch.object(controlled, "NEED", NEED),
          patch.object(controlled, "TITLE", TITLE), controlled.open_stop(arm, "axle_walk_on") as (game, stub, shown)):
        ws = game.scene
        start = controlled.state(game)
        who = start["aid"]["who"]
        check(ws.store.load_npc(who).activity == held, f"{where}: before setting off, the holder's doing is the need")
        from engine import actor, roads
        stop = ws.player_of(ws.acting).road
        ahead = roads.stop_ends(ws.world, stop)[1]
        with actor.bind(ws.actor), ws.operation("action:go", "I walk on.") as op:   # the stop's leaving step, as a walk on takes it
            ws.leaving_stop([stop["id"], ahead], "I walk on.")
            ws.leave_road(ahead)                                                    # and on along the road, the stop tidied away
            ws.enter(ahead)
        me = ws.player_of(ws.acting)
        now = ws.store.load_npc(who).activity if ws.store.npc_exists(who) else None
        check(op.state == "committed" and me.location == ahead and not (me.road or {}).get("aid"), f"{where}: walked on past the need ({op.state}, {ws.last_failure})")
        check(now is not None and now != held, f"{where}: the holder's doing is no longer the need: {now!r}")


def across_period(arm):
    """(fix 2b) The help's time charge crosses into the next period, so a refresh in the same operation turns everyone's doing: the
    settlement still stands, and the holder's doing is an ordinary one, not the one the release first picked."""
    from engine import actor, clock
    from engine import doings
    from world.loader import load_world
    where = ("conditions" if arm else "native") + " across a period"
    held = held_doing()
    roles = load_world().invented_roles()
    other_role = next(r for r in ("pilgrim", "herbalist", "fisher", "woodcutter", "farmer") if r in roles and r != AxleModel.role)
    with (patch.object(controlled, "RescueModel", AxleModel), patch.object(controlled, "NEED", NEED),
          patch.object(controlled, "TITLE", TITLE), controlled.open_stop(arm, "axle_across") as (game, stub, shown)):
        ws = game.scene
        who = controlled.state(game)["aid"]["who"]
        holder = ws.store.load_npc(who)
        second = holder.model_copy(update={"id": "a_" + who, "name": "Wren Hollis", "role": other_role,
                                           "epithet": f"the {other_role}", "activity": ""})
        ws.store.save_npc(second)
        place = ws.store.load_place(holder.location)
        place.residents.append(second.id)
        ws.store.save_place(place)
        ws.residents = ws.residents + [second]
        now, seed = ws.minutes, ws.store.meta.seed
        kind = ws.world.places[holder.location].type
        # The next edge of a period where the holder's own ordinary doing turns, so the release's pick and the refresh's differ.
        step = next(m for m in range(3, 3 * 24 * 60) if clock.period(now + m) != clock.period(now + m - 1)
                    and doings.doing_for(holder, seed, now + m, place_type=kind) != doings.doing_for(holder, seed, now + m - 3, place_type=kind))
        with actor.bind(ws.actor), ws.operation("action:wait", "I wait.") as op:          # to 2 minutes before that edge
            actor.actor_of(ws).clock.advance(step - 2)
            ws.refresh_present()
        check(op.state == "committed", f"{where}: waited to the edge of the period ({op.state})")
        period, before = clock.period(ws.minutes), ws.store.load_npc(second.id).activity
        if arm:
            words = "I lift the axle off the carter."
            act = dict(kind="other", target=who, road_option="attempt_aid", road_method="plain", summary=words, method_source=words)
        else:
            words = f"I help {holder.label(ws.acting)}."
            act = dict(kind="other", target=who, summary=words)
        turn = controlled.play(game, stub, shown, "axle_across", words, act, "success", allow_crash=True)
        mine, theirs = ws.store.load_npc(who).activity, ws.store.load_npc(second.id).activity
        check(clock.period(ws.minutes) != period, f"{where}: the help's time crossed from {period} to {clock.period(ws.minutes)}")
        check(not turn["crash"] and turn["after"]["aid"].get("helped"),
              f"{where}: the settlement stands ({turn['crash'][:80]!r}, helped {turn['after']['aid'].get('helped')})")
        check(mine and mine != held, f"{where}: the holder's doing is an ordinary one: {mine!r}")
        check(theirs and theirs != before, f"{where}: the {other_role}'s doing turned with the period too: {before!r} -> {theirs!r}")


def second_never_held(arm):
    """(fix 2b) Only the holder ever has the need as their doing: a second farmer here, sorted before the holder, takes an ordinary
    doing on every refresh, period after period and across a reopen."""
    where = ("conditions" if arm else "native") + " second farmer"
    held = held_doing()
    with (patch.object(controlled, "RescueModel", AxleModel), patch.object(controlled, "NEED", NEED),
          patch.object(controlled, "TITLE", TITLE), controlled.open_stop(arm, "axle_second") as (game, stub, shown)):
        ws = game.scene
        who = controlled.state(game)["aid"]["who"]
        holder = ws.store.load_npc(who)
        second = holder.model_copy(update={"id": "a_" + who, "name": "Wren Hollis", "epithet": "the young farmer", "activity": held})
        ws.store.save_npc(second)                       # even arriving with the held text, a refresh gives them their own doing
        place = ws.store.load_place(holder.location)
        place.residents.append(second.id)
        ws.store.save_place(place)
        ws.residents = ws.residents + [second]
        seen = []
        for i in range(6):
            if i == 3:
                ws = game.reopen(opening=True)
            refresh_later(ws, 240, where)
            here = {n.id: n.activity for n in ws.present}
            seen.append((ws.store.load_npc(second.id).activity, here.get(second.id), ws.store.load_npc(who).activity, here.get(who)))
        check(all(s and s != held and p and p != held for s, p, _, _ in seen),
              f"{where}: after every refresh the second farmer's doing is never the need: {[s for s, *_ in seen]}")
        check(all(h == held and p == held for *_, h, p in seen), f"{where}: and the holder's always is")


def hold_and_release(arm):
    """(fix 2b) Held and released in one operation: the stop is met and walked on from in the same walk, which commits, and the
    holder is left with an ordinary doing."""
    from engine import actor, road_rescue, roads
    import shutil
    import simlib
    from storage.campaign import DB_NAME
    where = ("conditions" if arm else "native") + " one walk"
    held = held_doing()
    slug = "road_rescue_c210_" + ("conditions_" if arm else "native_") + "axle_one_walk"
    dest = simlib.saves_path(slug, DB_NAME)
    dest.parent.mkdir(exist_ok=True)
    shutil.copyfile(simlib.saves_path(controlled.SOURCE, DB_NAME), dest)
    holds = []
    real_hold = road_rescue.hold_doing
    with (patch.object(simlib, "NAME_COUNTER", [0]), patch.object(simlib, "NARR_COUNTER", [0]),
          patch.object(simlib, "MOMENT_COUNTER", [0]), patch.object(controlled, "NEED", NEED), patch.object(controlled, "TITLE", TITLE),
          simlib.install(AxleModel()), patch.dict(roads.R, kinds={"aid": 1}, hostile=0, condition_needs=arm),
          patch.object(road_rescue, "hold_doing", lambda ws, a, npc, aid: (holds.append(npc.id), real_hold(ws, a, npc, aid))),
          closing(simlib.campaign(slug, fresh=False)) as game):
        controlled.capture_page()
        ws = game.scene
        route = next(r for r in ws.world.roads.values() if ws.world.travel_minutes(r.from_, r.to) >= 180)
        ws.enter(route.from_)
        with actor.bind(ws.actor), ws.operation("action:go", "I walk on.") as op:
            result = ws.road_event([route.from_, route.to], route.from_, route.to, ws.world.travel_minutes(route.from_, route.to),
                                   0.5, "I walk on.", [], walked=120)
            stop = ws.player_of(ws.acting).road
            ahead = roads.stop_ends(ws.world, stop)[1]
            ws.leaving_stop([stop["id"], ahead], "I walk on.")
            ws.leave_road(ahead)
            ws.enter(ahead)
        now = ws.store.load_npc(holds[0]).activity if holds and ws.store.npc_exists(holds[0]) else None
        check(result == "stopped" and len(holds) == 1 and op.state == "committed",
              f"{where}: the need was held and walked past in one operation, which committed ({result}, {holds}, {op.state}, {ws.last_failure})")
        check(now and now != held, f"{where}: the holder is left with an ordinary doing: {now!r}")


def main():
    controlled.verify_profile()
    AxleModel.role = role_here()
    controlled.prepare()

    # The id as the model wrote it, with underscores (live R1's "nenn_locke"): the person here, nobody made.
    run = attempt(False, "id", [[]])
    who = run["who"]
    check(run["role"] == AxleModel.role and AxleModel.role not in NEED and "carter" not in run["label"],
          f"the holder is a {run['role']}, labelled {run['label']!r}, and the need names a carter")
    check(NAME.lower().replace(" ", "_") != who, f"the holder's name {NAME!r} is not their id {who!r}")
    plan_line(run, "native")
    holder_line(run, "native")

    for case, name in (("underscored", who), ("spaced", who.replace("_", " ")), ("cased", who.replace("_", " ").title())):
        run = attempt(False, case, [[dict(kind="person", name=name, role="wanderer", what="someone to help")]])
        made = [e for _, e in run["after"] if e and who.replace("_", " ") in e.lower().replace("_", " ")]
        check(run["after"] == run["before"] and not made and len(user_text(run["turn"], "act_ruling")) == 1,
              f"a needed person named {name!r} is the holder here: nobody made ({run['before']} -> {run['after']})")

    twins()

    # The conditions arm shows the same option line and holder.
    run = attempt(True, "conditions", [[]])
    plan_line(run, "conditions")
    holder_line(run, "conditions", no_id=False)

    for arm in (False, True):
        doing_case(arm)
        walk_on(arm)
        across_period(arm)
        second_never_held(arm)
    # (fix 2b) Native only: in the conditions arm the road's condition check refuses a need made and walked past in one operation.
    hold_and_release(False)

    print("FAIL" if FAILS else "PASS", len(FAILS), "failed" if FAILS else "")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
