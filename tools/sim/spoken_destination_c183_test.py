"""A character can follow a place a speaker actually named to them on their preceding page."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_AuditMeaning(self, prompt, schema):
        return {"meaning": "The primary reading stands."}

    def a_AuditVerdict(self, prompt, schema):
        return {"matches": True}


SQUARE, TOWER, INN = "trading_square", "watch_tower", "tilted_plough"
reader = Reader("warrior", 88)
simlib.install(reader)
simlib.quiet_console()
config.LOCAL_JOURNEY_AUTHORITY = True
go = "I walk to the place you mentioned."
gratitude = "Thanks for pointing it out."


def submit(ws, key, line):
    assert ws.store.input_outcomes.reserve(ws.acting, key, line) == "accepted"
    request = AcceptedInput(line, key, line)
    ws.play(request)
    return request


def exercise(key, destination=TOWER, move=go, *, draft="You will find the watch tower by the road.", expected=SQUARE,
             origin=SQUARE, role="baker", extra="", enabled=True, reopen=False, stale=False, wrong_speaker=False,
             foreign=False, concealed=False, forged_author=False, prelude="Which place did you mean?"):
    with closing(simlib.campaign("spoken_destination_" + key, seed=88, minutes=120, location=origin)) as game:
        ws = game.scene
        ws.opening()
        who = ws.acting
        partner = next(n for n in ws.present if n.role == role)
        ws.partner = partner
        reader.reply_extra = {"speech": draft}
        reader.plan = [dict(kind="talk", target=partner.id, speech=prelude)]
        with patch.object(config, "SPOKEN_DESTINATIONS", enabled, create=True):
            submit(ws, "conversation", prelude)
            history = game.store.recent_inputs(who, None)
            assert history and any(draft in row["text"] for row in history[-1]["shown"] if row["kind"] == "speech"), (key, history)
            if reopen:
                ws = game.reopen()
            if stale:
                reader.plan = [dict(kind="look")]
                submit(ws, "intervening", "I look around.")
            if foreign:
                second = ws.player_of(who).model_copy(deep=True)
                who = second.character.id = "gale"
                game.store.save_player(second, who)
                ws = game.session.scene(game.catalog, second)
                ws.opening()
                ws.partner = next(n for n in ws.present if n.id == partner.id)
            interlocutor = ws.partner
            if wrong_speaker:
                interlocutor = ws.partner = next(n for n in ws.present if n.id != partner.id)
            reader.reply_extra = {"speech": "You are welcome."}
            reader.plan = ([dict(kind="talk", target=interlocutor.id, speech=extra)] if extra else []) + [
                dict(kind="move", destination=destination)]
            line = " ".join(x for x in (extra, move) if x)
            if concealed or forged_author:
                # A missing delivered line or a different operation's published remark cannot prove this speaker answered.
                record = game.store.load_operations()
                turn = record["recent_inputs"][who][-1]
                op, kind, words = next(row for row in reversed(turn["page"]) if row[1] == "speech")
                game.store.remember_publication(who, turn["steps"], op, [("narration", "The reply was interrupted.")], replace=True)
                if forged_author:
                    passage = next(o["id"] for o in record["ops"] if o["steps"] == turn["steps"] and o["kind"] == "tail")
                    game.store.remember_publication(who, turn["steps"], passage, [(kind, words)])
            request = submit(ws, "follow", line)
            receipt = game.store.input_outcomes.get(who, request.request_id)
            traveled = game.store.load_player(who).location
            assert traveled == expected, (key, traveled, expected, receipt)
            if expected != origin:
                assert not game.store.load_question(who)
                if extra:
                    assert any(op["kind"] == "action:talk" and op["stood"] for op in receipt["operations"]), receipt
            ws = game.reopen(opening=False)
            assert game.store.load_player(who).location == expected
            if not foreign:
                assert game.store.input_outcomes.reserve(who, request.request_id, line) == "duplicate"
                ws.play(request)
                assert game.store.load_player(who).location == expected


cases = [
    ("ordinary", {}),
    ("tower_after_reopen", dict(expected=TOWER, reopen=True)),
    ("inn", dict(destination=INN, draft="They gather at the Tilted Plough.", move="I head there.", expected=INN)),
    ("recommendation", dict(destination=INN, draft="Visit the Tilted Plough for a fresh meal.", move="I head there.", expected=INN)),
    ("thanked", dict(origin="riverhaven_inn", role="innkeeper", destination="riverhaven_chandlery",
                     draft="The chandlery is on the main stretch.", extra=gratitude,
                     move="I set off for the place you just named.", expected="riverhaven_chandlery")),
    ("two_targets", dict(draft="There is the watch tower, or the Tilted Plough.")),
    ("known_or_unmapped", dict(draft="Try the watch tower or the runic well.")),
    ("creative_extension", dict(draft="Try the watch tower of the fireflies.")),
    ("different_name", dict(draft="Try the paper watch tower.")),
    ("qualified_alternative", dict(draft="Try the watch tower for supplies or the runic well for water.")),
    ("landmark", dict(draft="Meet me at the bell yard beside the watch tower.", move="I head there.")),
    ("replaced", dict(draft="The watch tower is closed. Walk to the bell yard instead.", move="I head there.")),
    ("two_sentences", dict(draft="Cross to the wool shed. It stands opposite the watch tower.", move="I head there.")),
    ("player_only", dict(draft="There are several places to meet.", prelude="Did you mean the watch tower?")),
    ("unknown", dict(draft="Try the Palace of Glass.")),
    ("wrong_listener", dict(wrong_speaker=True)),
    ("overhearing", dict(foreign=True)),
    ("not_published", dict(concealed=True)),
    ("overheard_remark", dict(forged_author=True)),
    ("intervening", dict(stale=True)),
    ("wrong_pick", dict(destination=INN)),
    ("another_walker", dict(move="My sister goes to the place you mentioned.")),
    ("condition", dict(move="If it is open, I walk to the place you mentioned.")),
    ("reported", dict(move="I said I would walk to the place you mentioned.")),
    ("future_aim", dict(move="I want to visit the place you mentioned eventually.")),
    ("additional_goal", dict(move="I walk to the place you mentioned to pay for a room.")),
]
failed = []
for key, options in cases:
    try:
        exercise(key, **(dict(enabled=False) if key == "ordinary" else options))
        print("PASS", key)
    except AssertionError as error:
        failed.append(key)
        print("FAIL", key, error)
assert not failed, failed
