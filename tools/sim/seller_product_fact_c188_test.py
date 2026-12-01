"""A seller can answer a product question without ratifying their draft price or attached promises."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from engine import inventory, obligations, regard, voices
from ui import console
from ui.gui.handoff import AcceptedInput


def exercise(key, question, draft, expected, *, seller_role="chandler"):
    reader = simlib.Stub("warrior", 88)
    with patch.object(config, "SELLER_PRODUCT_FACTS", True, create=True), patch.dict(inventory.RULES, verify_purchase_authority=True), \
            simlib.install(reader), closing(simlib.campaign("seller_product_c188_" + key, seed=88, location="trading_square", minutes=120)) as game:
        ws = game.scene
        actor = ws.acting
        ws.enter("trading_square")
        seller = next(n for n in ws.present if n.role == seller_role)
        regard.meet(seller, actor, ws.minutes)
        ws.partner = seller
        game.store.save_npc(seller)
        read_words = "Some copper for your rope. How long is it?" if key == "fabricated" else question
        reader.plan = [dict(kind="talk", target=seller.id, speech=read_words)]
        reader.reply_extra = dict(speech=draft, intent="share", trust_change=-3, remember="The traveler ordered a copper token.",
                                  learned_player_name="Copper", gesture="hands over a copper token",
                                  journal_note="The traveler agreed to polish my gate.")
        if key == "unsolicited_job":
            reader.reply_extra["offers_work"] = dict(task="haul sacks", pay=30, minutes=60)
        if key == "invented":
            reader.reply_extra.update(gives=dict(name="a copper token", kind="quest"),
                                      offers_quest=dict(kind="gather", what="copper tokens"))
        shown = simlib.quiet_console()
        console.put("npc_says", lambda who, s, *_, **kw: shown.append(("speech", s)))
        console.put("dialogue", lambda *a, **kw: shown.extend(("speech", str(s)) for s in a))
        assert game.store.input_outcomes.reserve(actor, key, question) == "accepted"
        request = AcceptedInput(question, key, question)
        before = ws.player_of(actor).character
        balance, items, keys = before.coins, tuple(i.uid for i in before.inventory), tuple(i.id for i in before.key_items)
        initial_trust = regard.of(seller, actor).trust
        with patch.object(voices, "heard", wraps=voices.heard) as heard:
            ws.play(request)
        speech = " ".join(str(s) for kind, s in shown if kind == "speech")
        heard_speech = " ".join(str(c.args[-1]) for c in heard.call_args_list)
        convo = ws.convo[-1][1]
        assert draft not in speech and draft not in heard_speech and draft not in convo, key
        if expected:
            description = inventory.GOODS[expected].description
            assert all(description in output for output in (speech, heard_speech, convo)), (key, speech, heard_speech, convo)
            assert convo == description, (key, convo)
            assert not any(bad in (speech + heard_speech + convo).casefold()
                           for bad in ("ninety", "copper token", "moon silk", "wax it tomorrow", "seven silver")), (key, speech)
        else:
            assert not any(g.description in speech for g in inventory.GOODS.values()), (key, speech)
        game.reopen(opening=False)
        customer = game.store.load_player(actor).character
        assert (customer.coins, tuple(i.uid for i in customer.inventory), tuple(i.id for i in customer.key_items)) == (balance, items, keys)
        assert not obligations.open_ones(game.store, "shop_quote", who=actor)
        assert not obligations.open_ones(game.store, "work", who=actor)
        assert not any("copper token" in m.text or "polish my gate" in m.text for m in game.store.npc_memories(seller.id))
        if expected:
            assert regard.of(game.store.load_npc(seller.id), actor).knows_as.casefold() != "copper"
            assert regard.of(game.store.load_npc(seller.id), actor).trust >= initial_trust
        assert game.store.input_outcomes.reserve(actor, key, question) == "duplicate"
        minute = game.scene.minutes
        game.scene.play(request)
        assert game.scene.minutes == minute and not obligations.open_ones(game.store, "shop_quote", who=actor)


cases = [
    ("length", "I have twelve copper in mind for your rope. How long is it?",
     "The rope costs ninety copper. Its hemp line is fifty feet, and I'll wax it tomorrow.", "rope"),
    ("ingredients", "Fifteen copper for a trail ration? What goes into it?",
     "A trail ration goes for seven silver. There's dried meat in there. It never goes bad.", "trail_ration"),
    ("material", "Forty copper is what I have in mind, but I'm not ordering two bandages. What are they made of?",
     "Twenty copper per bandage. They're stitched from linen and will never tear.", "bandage"),
    ("invented", "I have six copper for the candles. What are they made of?",
     "My candles are ninety copper and they are spun from moon silk.", "candles"),
    ("directions", "I have twelve copper for rope. Where is the guild house?",
     "My rope is fifty feet of hemp and costs ninety copper.", None),
    ("fee", "I have twelve copper for the rope. Will you wax it tomorrow?",
     "My hemp rope costs ninety copper and I'll wax it tomorrow.", None),
    ("ambiguous", "I have twelve copper for some rope and candles. What are they made of?",
     "My candles are ninety copper and there's tallow in them.", None),
    ("nearer", "Ten copper for the lamp oil. I point to my brooch. What is it made of?",
     "My lamp oil is ninety copper and I pour it from a sealed flask.", None),
    ("no_measure", "I have ten copper for some lamp oil. How heavy is it?",
     "The lamp oil weighs two pounds and costs ninety copper.", None),
    ("container", "Ten copper for the lamp oil. Could you describe its container?",
     "My lamp oil is ninety copper and I pour it from a sealed flask.", "lamp_oil"),
    ("posted", "I noticed the posted price for your candles in the window. What are they made of?",
     "A bundle of candles costs ninety copper. It is tallow.", "candles"),
    ("unknown_material", "I have ten copper for lamp oil. What is it made from?",
     "My lamp oil is ninety copper and comes from whale fat.", None),
    ("wrong_draft_lot", "Twelve copper for rope. How long is it?",
     "Two bandages are yours for forty copper.", "rope"),
    ("unsolicited_job", "Twelve copper for rope. How long is it?",
     "I will pay you thirty copper to haul sacks. The rope is fifty feet.", "rope"),
    ("fabricated", "I have twelve copper and need the way to the guild house. Is the north road open?",
     "My hemp rope goes for ninety copper; it is a long line.", None),
]
errors = []
for key, words, draft, expected in cases:
    try:
        exercise(key, words, draft, expected)
    except AssertionError as error:
        errors.append((key, str(error)[:450]))
    else:
        print("PASS", key, file=sys.__stdout__)
assert not errors, errors
