"""A selected road option is shown to the audit and the ruling as the scene names it, and its holder is never made twice (c210).

A second case beside the beam: a snapped axle traps the carter's leg, held by someone whose trade is not carter and whose name is
not their id, so a match by name or trade cannot stand in for the match by id."""
import re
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
    code = re.search(rf"^  (p\d+) {re.escape(run['label'])}\b.*, here$", ruling[0], re.M) if ruling else None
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

    print("FAIL" if FAILS else "PASS", len(FAILS), "failed" if FAILS else "")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
