"""An innkeeper speaks from the addressed guest's own booking. Bystanders do not see the ledger."""
import sys
sys.path.insert(0, ".")

import config
import simlib
from engine import regard
from scenes import lodging_agreement, trade_narration
from ui import console

errors = []

def check(label, result):
    print(("PASS " if result else "FAIL ") + label)
    if not result:
        errors.append(label)


stub = simlib.Stub("warrior", 12)
simlib.install(stub)
game = simlib.campaign("lodging_speaker_c154_test", location="tilted_plough")
try:
    ws = game.scene
    ws.enter("tilted_plough")
    keeper = next(n for n in ws.present if n.role == "innkeeper")
    bystander = next(n for n in ws.present if n.id != keeper.id)
    actor = ws.acting
    regard.meet(keeper, actor, ws.minutes)
    ws.store.save_npc(keeper)
    def brief(speaker, who):
        request = ws.talk_request(speaker, who, "When is checkout?", convo=[], stance="", decide=False)
        return " ".join(request.args["extra"]).lower()

    config.LODGING_AGREEMENTS = True
    check("the keeper has affirmative evidence of an empty booking", "no current booking" in brief(keeper, actor))
    customer = ws.player_of(actor)
    customer.room, customer.room_until = customer.location, ws.minutes + 150
    ws.store.save_player(customer, actor)
    when = trade_narration.room_deadline(customer.room_until, ws.minutes).lower()
    check("the keeper receives the actual guest's deadline", when in brief(keeper, actor))
    check("a bystander cannot see the guest's checkout", when not in brief(bystander, actor))
    customer.room_until = ws.minutes
    check("the exact expiry minute no longer counts as a current booking", "no current booking" in brief(keeper, actor))
    config.LODGING_AGREEMENTS = False
    check("the trial's lodging evidence is absent in the control", "no current booking" not in brief(keeper, actor))
    config.LODGING_AGREEMENTS = True
    shown = simlib.quiet_console()
    for channel in ("dialogue", "npc_says", "say"):
        console.put(channel, lambda *args, channel=channel, **kw: shown.append((channel, " ".join(map(str, args)))))
    words_read = []
    stub.a_AgreementPlan = lambda request, kw: {"actions": words_read}

    def play(line, purpose, **fields):
        shown.clear()
        words_read[:] = [dict(source=line, kind="talk", purpose=purpose, target=keeper.id, **fields)]
        ws.play(line)
        return " ".join(line for _, line in shown)

    def writers():
        return {title: n for title, n in stub.calls.items() if title.startswith(("NPCReply", "SpokenReply", "Narration", "TradePassage"))}

    customer.room, customer.room_until = "", 0
    ws.store.save_player(customer, actor)
    play("I could carry firewood in exchange for a bed.", "offer", issuer=keeper.id, stance="own",
         task="carry firewood", performance="shift", reward="lodging", suitable=True)
    quote = lodging_agreement.candidates(ws, actor)[0]
    fake_key = "Your room is booked and the key is yours. You owe me nothing."
    stub.reply_extra = {"speech": fake_key, "intent": "small_talk", "journal_note": fake_key}
    stub.a_Narration = lambda request, kw: {"text": fake_key}
    before = writers()
    first = play("Has any payment been made yet?", "question", issuer=keeper.id, offer_ref=quote["ref"],
                 version=quote["version"], stance="question")
    check("an unpaid offer answers the original question from the worker's actual terms",
          "carry firewood" in first and "received no payment" in first and fake_key not in first)
    check("the invented key and settlement never reach the durable conversation or the speaker's memories",
          fake_key not in str(ws.store.load_talk()) and fake_key not in ws.store.load_npc(keeper.id).model_dump_json())
    first = play("Has a room been reserved here for me?", "inspect", issuer=keeper.id, stance="question")
    check("an empty booking cannot become a key or a room through the narrator", fake_key not in first
          and "room" in first.casefold() and ("none" in first.casefold() or "no booking" in first.casefold()))
    check("these two factual answers request no NPC or narrator draft", writers() == before)
    customer = ws.player_of(actor)
    customer.room, customer.room_until = customer.location, ws.minutes + 150
    ws.store.save_player(customer, actor)
    wrong = "There is no room in your name. You still owe the full price."
    stub.reply_extra = {"speech": wrong}
    first = play("Is there a place set aside for me tonight?", "ordinary", topic="booking", speech="Is there a place set aside for me tonight?")
    check("a status question classified as ordinary talk can still read the guest's paid booking and true checkout",
          trade_narration.room_deadline(customer.room_until, ws.minutes) in first and wrong not in first
          and wrong not in str(ws.store.load_talk()))
    customer.room_until = ws.minutes
    ws.store.save_player(customer, actor)
    first = play("What was my checkout time?", "inspect", issuer=keeper.id, stance="question")
    check("an expired booking reports its actual end and cannot issue another room",
          trade_narration.room_receipt(customer.room_until, ws.minutes) in first and wrong not in first)
    customer.room, customer.room_until = "", -1
    stub.reply_extra = {"speech": fake_key}
    for purpose, sentence in (("reported", "The cooper tells me that a room is mine."),
                              ("conditional", "If my aunt paid you already, would a bed be mine?")):
        answer = play(sentence, purpose, topic="booking", issuer=keeper.id, stance=purpose)
        check(purpose + " booking uses the actual ledger before speaking or remembering",
              "none" in answer.casefold() and fake_key not in answer and fake_key not in str(ws.store.load_talk()))
    customer.room, customer.room_until = "the_cinder_mug", ws.minutes + 199
    ws.store.save_player(customer, actor)
    first = play("Does my other reservation cover this inn?", "inspect", issuer=keeper.id, stance="question")
    check("a room at a different inn grants no booking here and its deadline stays private",
          "none" in first.casefold() and trade_narration.room_deadline(customer.room_until, ws.minutes) not in first)
    social = "My aunt's gone fishing again, rain or shine."
    stub.reply_extra = {"speech": social}
    first = play("How is the family?", "ordinary", topic="ordinary", speech="How is the family?")
    check("the same innkeeper still speaks in their own voice about unrelated matters",
          social in first and social in str(ws.store.load_talk()))
finally:
    game.close()

game = simlib.campaign("lodging_speaker_c154_test", location="tilted_plough", fresh=False)
try:
    saved = str(game.store.load_talk()) + game.store.load_npc(keeper.id).model_dump_json()
    check("reopening preserves only the speech that reached the player",
          social in saved and fake_key not in saved and wrong not in saved)
finally:
    game.close()

sys.exit(bool(errors))
