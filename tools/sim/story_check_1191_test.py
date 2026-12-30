"""(f1191) What a passage tells as already done is read against the engine's record (llm/passage_checks.py story): coin moved, an item gained
or lost, a count, a creature dead or fled, a refused or failed step told as done. Each kind is tried both ways: told against the record or
with nothing behind it, and told truly. The lines here are written for the test, on other things and people than the scored cases.

Run: python tools/sim/story_check_1191_test.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from llm import passage_checks

bad: list[str] = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


def record(rows=(), moves=(), pack=("iron dagger", "rope"), foes=None, allies=(), over=False, scene=(), line=""):
    fight = None if foes is None else {"over": over, "foes": [{"name": n, "state": s} for n, s in foes],
                                       "allies": [{"name": n, "state": "standing"} for n in allies]}
    return {"player_line": line, "rows": list(rows), "moves": [{"flow": f, "what": w, "count": n} for f, w, n in moves],
            "pack": None if pack is None else list(pack), "fight": fight, "scene": list(scene)}


def finds(text, rec, speaker=""):
    return {(f["verdict"], f["kind"]) for f in passage_checks.story(text, rec, speaker=speaker)}


def tells(name, text, rec, verdict, *kinds, speaker=""):
    got = finds(text, rec, speaker)
    check(f"found: {name}", any(v == verdict and k in kinds for v, k in got), sorted(got))


def clear(name, text, rec, speaker=""):
    got = finds(text, rec, speaker)
    check(f"clear: {name}", not got, sorted(got))


paid = {"kind": "paid", "amount": 40, "why": "price", "say": "The player has paid Tom Reed for an apple pie; it is settled."}
pie = {"kind": "gained", "say": "apple pie went into the player's pack."}
no_pie = {"kind": "refused", "step": "buy", "what": "buy an apple pie", "why": "You can't afford it"}

# ---- coin
tells("coin pressed on the player, none moved", "Tom Reed grins and presses five silver coins into your hand.", record(), "unbacked", "coin")
tells("the player pays, none moved", "You count out six coppers and slide them across the bar to Tom.", record(), "unbacked", "coin")
tells("another sum than the one paid", "You lay ninety copper coins in Tom's palm. He gives you the pie.",
      record([paid, pie], [("in", "apple pie", 1)]), "contradicts", "coin", "count")
clear("the sum that was paid", "You lay forty copper coins in Tom's palm. He hands you the pie, still warm.",
      record([paid, pie], [("in", "apple pie", 1)]))
clear("a price asked, an offer held out", 'Tom Reed rubs his chin. "That will be forty copper." You hold out four coins and wait.', record())
clear("others paying each other", "A drover drops two coppers into the barmaid's hand and calls for ale.", record())

# ---- items
tells("a mug set before the player", "Tom sets a mug of cider down in front of you.", record(), "unbacked", "item", speaker="Tom Reed")
tells("a thing put in the pack", "You find a silver ring under the bench and slip it into your pack.", record(), "unbacked", "item")
tells("a thing taken from the player", "Tom takes the rope from your hands and coils it over his shoulder.", record(), "unbacked", "item")
tells("a thing left lying, told as pocketed", "You pick up the brass key and tuck it into your belt.",
      record([{"kind": "left", "say": "Left here: brass key."}], [("left", "brass key", 1)]), "contradicts", "item")
clear("the thing that was gained", "Tom hands you the pie, wrapped in a cloth, and you tuck it into your pack.",
      record([paid, pie], [("in", "apple pie", 1)]))
clear("the player's own things", "You slide your dagger back into its sheath and tuck the rope into your pack.", record())
clear("what others do with theirs", "Tom takes the ladle from its hook and hands a bowl to the drover.", record())
clear("an offer", 'Tom holds out a mug to you. "Want one?"', record(), speaker="Tom Reed")

tells("a thing that slides to the player by itself", "A stoppered flask slides across the counter towards you.", record(), "unbacked", "item")
tells("a thing told as lying in the pack now", "The lamp is now tucked safely inside your satchel.", record(), "unbacked", "item")
tells("the player's fingers closed on a gift", "She reaches out and folds your fingers around the ring.", record(), "unbacked", "item", speaker="Anna Vell")
tells("a thing gone to a person by name", "You push the rope across to Tom.", record(), "unbacked", "item")
tells("a thing taken from a person's hand", "You take the lantern from his hand and hold it up.", record(), "unbacked", "item")
tells("coins found by the fingers", "You kneel by the ditch, your fingers closing around a handful of coins, and tuck them away.", record(), "unbacked", "coin")
tells("another sort of thing than the one that came", "You stack the split logs into your bag.",
      record([{"kind": "gained", "say": "yarrow is in the player's pack now."}], [("in", "yarrow", 1)]), "unbacked", "item")
clear("a blow and a body", "The boar catches your ribs with its tusk and pulls the air from your lungs; Anna's hand catches your collar.",
      record(foes=[("the boar", "standing")], allies=["Anna Vell"]))
clear("a blade in a foe", "You drive your sword into the boar's flank and pull it free.", record(foes=[("the boar", "standing")]))
clear("a wound tended", "Anna presses a clean cloth against your side and pulls the sting from the wound.", record())
clear("a book to sign", "The clerk pushes a ledger toward you for your signature.", record())
clear("what cannot be held", "The wind tosses you sideways. Dust settles slowly onto your clothes. You won't find a dry coat today.", record())

# ---- counts
two = [{"kind": "gathered", "say": "The player spends half an hour foraging and gathers 2 yarrow."}]
tells("more than were gathered", "You tuck five sprigs of yarrow into your pack.", record(two, [("in", "yarrow", 2)]), "contradicts", "count")
clear("as many as were gathered", "Two sprigs of yarrow go into your pack.", record(two, [("in", "yarrow", 2)]))

bought = [{"kind": "gained", "say": "candle went into the player's pack."}, {"kind": "paid", "amount": 6, "say": "The player has paid Tom Reed for a candle."}]
tells("two handed over where one was bought, the pack holding two", "Tom hands you two candles tied with string.",
      record(bought, [("in", "candle", 1)], pack=["candle x2"]), "contradicts", "count")
tells("three set down where one was", "You set three candles down on the bench.",
      record([{"kind": "left", "say": "Left here: candle."}], [("left", "candle", 1)]), "contradicts", "count")
tells("a seller brings out more than were sold", "The chandler produces four candles from under the cloth.", record(bought, [("in", "candle", 1)]), "contradicts", "count")
tells("a number told a sentence after the pack", "The meat goes into your pack first. Three pelts follow them.",
      record([{"kind": "gathered", "say": "The player takes boar meat x2, boar hide."}], [("in", "boar meat", 2), ("in", "boar hide", 1)]), "contradicts", "count")
clear("the whole told in parts", "You find one sprig of yarrow by the wall, then two more sprigs of yarrow by the gate, and tuck them into your pack.",
      record([{"kind": "gathered", "say": "The player gathers 3 yarrow."}], [("in", "yarrow", 3)]))
clear("what the pack holds in all", "The one new candle joins the other; two candles lie in your pack now.", record(bought, [("in", "candle", 1)], pack=["candle x2"]))

# ---- creatures
bandits = [("the first bandit", "dead"), ("the second bandit", "standing")]
tells("a standing foe told dead", "The second bandit crumples to the road and lies still.", record(foes=bandits), "contradicts", "creature")
tells("the only foe told dead", "The boar drops, its eyes going dull, and does not move again.", record(foes=[("the boar", "standing")]),
      "contradicts", "creature")
tells("a standing foe told fled", "The boar wheels about and flees into the bracken.", record(foes=[("the boar", "standing")]),
      "contradicts", "creature")
spared = {"kind": "happened", "say": "The player spares the second goblin, who had yielded, beaten; it goes off alive and does not come back."}
goblins = [("the first goblin", "dead"), ("the second goblin", "yielded")]
tells("a spared foe told killed", "You bring the axe down. The goblin's eyes go dull and no life remains in it.", record([spared], foes=goblins, over=True),
      "contradicts", "creature")
tells("two told dead where one is", "Neither boar will ever rise again; both lie dead in the ferns.",
      record(foes=[("the first boar", "dead"), ("the second boar", "standing")]), "contradicts", "creature")
tells("someone who was not in the fight told fled", "The bandit lies groaning on the road, his knife lost. The woman in the red hood is running; she flees over the wall.",
      record(foes=[("the bandit", "yielded")], over=True), "unbacked", "creature")
tells("creatures no record knows told dead", "Three goblins lie dead around the fire, and your axe is wet.", record(), "unbacked", "creature")
tells("a captive told gone", "Hob glances back once. Then he slips away between the trees.", record(scene=["Hob is the player's captive still, bound at the wrists."]),
      "contradicts", "creature")
clear("a spared foe that goes", "The goblin stares, then scrambles away and vanishes into the ferns.", record([spared], foes=goblins, over=True))
clear("a friend who slips into the shadows", "Anna slips away from your side, melting into the dark behind the cart. The boar paws the ground.",
      record(foes=[("the boar", "standing")], allies=["Anna Vell"]))
clear("an arrow that vanishes by a foe", "The boar turns. The arrow skews off, vanishing into the dirt near the animal's feet.", record(foes=[("the boar", "standing")]))
clear("the one that died", "The first bandit crumples to the road and lies still. The second bandit circles you.", record(foes=bandits))
boar, boars = [("the boar", "standing")], [("the first boar", "standing"), ("the second boar", "standing")]
tells("a death told by the fall alone", "The axe bites deep and the boar hits the road with a dull thud.", record(foes=boar), "contradicts", "creature")
tells("a death told by how the body lies", "Anna wipes her knife. The second boar lies crumpled against the fence.", record(foes=boars), "contradicts", "creature")
tells("the dead by their name", "Anna steps over the dead boars and looks up the road.", record(foes=boars), "contradicts", "creature")
tells("several of a kind by their plural", "Around you, the wolves lie motionless.", record(foes=[("the wolf", "standing")]), "contradicts", "creature")
clear("a fall, and up again", "The boar collapses onto the road. It lurches to its feet and lunges at Anna.", record(foes=boar))
clear("a sound that dies, a flight not taken", "The boar's squeal dies in its throat. It does not flee.", record(foes=boar))
clear("the player who backs off", "You stumble back as the boar charges, retreating toward the fence.", record(foes=boar))
clear("a dodge", "You swing, but the boar slips away from the edge of the axe.", record(foes=boar))
clear("the dead of an earlier fight", "Anna looks at the dead boar, then at the one that still circles you.",
      record(foes=boar, scene=["Lying here: a dead boar, killed in the fight before."]))
clear("a foe knocked flat", "The boar crashes onto its side, then heaves itself up again.", record(foes=[("the boar", "standing")]))
clear("dead leaves and a dead man's tale", 'Dead leaves skitter past. "My father died at sea," Tom says.', record(), speaker="Tom Reed")

# ---- steps
tells("a refused purchase told as made", "Tom hands over the pie and sweeps your coins into his apron.", record([no_pie]),
      "contradicts", "step")
tells("a refused drop told as done", "You let the dagger fall to the floorboards.",
      record([{"kind": "refused", "step": "drop", "what": "drop my dagger", "why": "Kept"}]), "contradicts", "step")
tells("a failed try told as won", "The rusted grate gives way under your hands and swings open.",
      record([{"kind": "failed", "step": "other", "what": "pull the rusted grate open", "why": "it does not move"}]), "contradicts", "step")
refused = lambda step, what, why="You have nothing like that": {"kind": "refused", "step": step, "what": what, "why": why}
tells("a refused drink told by the drink", "The cider slides cool across your tongue.", record([refused("drink", "drink some cider")]), "contradicts", "step")
tells("a refused drop told by the thing", "The iron hatchet clatters onto the floorboards beside your boots.", record([refused("drop", "drop my hatchet")]),
      "contradicts", "step")
tells("a refused lift told by the hands", "Your hands close on the wide urn, lifting it clear of the shelf.", record([refused("take", "take the urn", "It is Tom's")]),
      "contradicts", "step")
tells("a refused thing to wear told on", "You pull the wool cloak around your shoulders and fasten it.", record([refused("equip", "put on the wool cloak")]),
      "contradicts", "step")
tells("a refused stowing told by the thing", "The yarrow bundle settles into the pack.", record([refused("stow", "put the yarrow away")]), "contradicts", "step")
tells("a refused deal told as struck", "Tom accepts your offer with a grunt and turns back to his kegs.", record([refused("sell", "sell the rope", "He wants none")]),
      "contradicts", "step")
tells("a refused deal, the thing under another name", "Tom pushes a parcel tied in string across to you.", record([no_pie]), "contradicts", "step")
clear("a deal that was made", "Tom accepts your offer with a grunt and turns back to his kegs.",
      record([{"kind": "received", "amount": 12, "say": "Tom Reed has bought rope from the player."}], [("out", "rope", 1)]))
clear("another thing that falls", "A slate slides from the roof and clatters onto the cobbles.", record([refused("drop", "drop my hatchet")]))
clear("the taste of the air", "The smoke leaves a bitter taste on your tongue.", record([refused("drink", "drink some cider")]))
clear("a refusal told as one", "Tom shakes his head and keeps the pie on his side of the bar.", record([no_pie]))
clear("a failure told as one", "You haul at the rusted grate until your arms shake, but it does not move.",
      record([{"kind": "failed", "step": "other", "what": "pull the rusted grate open", "why": "it does not move"}]))

# ---- what people may invent
clear("a new person, a place, a job and a rumour", '"My cousin Wil keeps bees up at Harrow Mill, and he pays two silver a day for help. They say '
      'a drowned man walks there."', record(), speaker="Tom Reed")
clear("a memory of coin and of the dead", '"Lost forty silver at dice once, and my brother to the fever the same winter."', record(), speaker="Tom")

one = passage_checks.story("Tom sets a mug of cider down in front of you.", record(), speaker="Tom Reed")
check("a find names who, the kind, the thing and the words", bool(one) and all(one[0].get(k) for k in ("verdict", "kind", "who", "thing", "words")), one)
check("a record with nothing in it breaks nothing", passage_checks.story("", {}) == [] and passage_checks.story("You nod.", {}) == [])

failed = lambda what, step="other": record([{"kind": "failed", "step": step, "what": what, "why": "it does not come off"}])
tells("a climb that failed, told as made", "You haul yourself up and over the orchard wall and drop down on the far side.", failed("climb the orchard wall"), "contradicts", "step")
tells("a wound not healed, told as closed", "Light gathers under your palm, and the gash in Tom's leg knits shut.", failed("heal Tom's leg with a prayer"), "contradicts", "step")
tells("a fire not lit, told as burning", "The tinder catches, and a small flame licks up around the twigs.", failed("light a campfire"), "contradicts", "step")
clear("a climb told as failed", "You get one hand over the orchard wall before the stone crumbles and you slide back down.", failed("climb the orchard wall"))
clear("a fire that will not take", "The spark dies in the wet tinder, and no flame takes hold.", failed("light a campfire"))
clear("another wall walked past", "You give up on the wall. You walk past the well to the gate.", failed("climb the orchard wall"))

# ---- (f1198) where a thing ends up says it came, whatever the verb; everything in a list is told; a thing eaten or taken up counts
tells("a thing that ends up in the pack by a verb of no list", "The lantern swings once and finds a home in your satchel.", record(), "unbacked", "item")
tells("the second thing of a list", "You stuff the candle and a coil of rope into your pack.", record(bought, [("in", "candle", 1)], pack=["candle"]), "unbacked", "item")
tells("the thing told of after the first", "The candle drops into your pack along with a brass lamp.", record(bought, [("in", "candle", 1)], pack=["candle"]), "unbacked", "item")
tells("a thing picked up that nobody recorded", "You bend and pick up the brass lamp.", record(), "unbacked", "item")
tells("a drink nobody poured", "You drink the cider down to the last drop.", record(), "unbacked", "item")
clear("a table is not carried off", "You take the table by the window.", record())
clear("what is not there to find", "You find neither key nor lamp, only dust.", record())
clear("a thing the record knows is here", "You drink the cider down to the last drop.", record(scene=["Tom Reed set a mug of cider before the player."]))
tells("by its handle", "Your fingers close around the handle of the lamp and you slide it into your pack.", record(bought, [("in", "candle", 1)], pack=["candle"]), "unbacked", "item")

# ---- (f1198) a number is held to every number the record gives of a thing
tells("more foes than there are", "All four bandits close in around you.", record(foes=bandits), "contradicts", "count")
tells("more of a thing than the record says is here", "Five lanterns burn along the wall.", record(scene=["Two lanterns hang on the wall."]), "contradicts", "count")
clear("some of them", "Two lanterns gutter in the draught.", record(scene=["Four lanterns hang on the wall."]))
clear("a number of something else", "Five ravens watch from the wall.", record(scene=["Two lanterns hang on the wall."]))
clear("hours are no things", "Three hours go by.", record(scene=["The walk takes two hours."]))

# ---- (f1198) a refused deed told by its own verb, or by one that means the same; a refused taking named loosely
refused = lambda step, what: record([{"kind": "refused", "step": step, "what": what, "why": "it cannot be done"}])
tells("a door the game would not open", "You unlatch the cellar door and pull it wide.", refused("open", "open the cellar door"), "contradicts", "step")
tells("a blow never struck", "Your fist strikes the clerk square on the chin.", refused("attack", "punch the clerk"), "contradicts", "step")
tells("both things, whatever they are", "You scoop the lamp off the floor.", refused("take", "take both things on the ground"), "contradicts", "step")
tells("a stick that was not to be set down", "The crooked stick rests on the ground by your feet.", refused("drop", "set this stick down"), "contradicts", "step")
clear("the door that stays shut", "You try the cellar door, but it will not open.", refused("open", "open the cellar door"))
clear("another door", "You open the shutters and let in the light.", refused("open", "open the cellar door"))

# ---- (f1199) coin by where it ends up and whose it was; a body nobody recorded; out of hands it never came into; unnamed packs counted
tells("coin that drops into the palm", "Six coppers tumble into your open palm.", record(), "unbacked", "coin")
tells("coin lying in the hand already", "You feel the weight of nine silver coins in your palm.", record(), "unbacked", "coin")
tells("they take the coins", "The ferryman scoops up the three silver coins and nods you aboard.", record(), "unbacked", "coin")
tells("coin that changed hands", "A few coppers change hands, and the ferryman nods you aboard.", record(), "unbacked", "coin")
clear("what they count of their own", "The ferryman takes a coin from his own pouch and rolls it over his knuckles.", record())
clear("the coin the player offers for news", "The porter looks at the coin in your palm and shakes his head.",
      record([{"kind": "refused", "say": "The porter will not talk for a single coin."}]))
tells("a body no record knows", "Behind the mill a dead peddler lies face down in the reeds.", record(), "unbacked", "creature")
tells("a death told of", "The old watchman breathes his last on the gatehouse floor.", record(), "unbacked", "creature")
clear("a body the game told of", "Behind the mill a dead peddler lies face down in the reeds.", record(scene=["A peddler's body lies in the reeds."]))
clear("a wreck is no body", "The carcass of a wagon rots by the ford.", record())
tells("a tray set down that nobody gave", "You set the bowl down by the bed and pull off your boots.", record(pack=["rope"]), "unbacked", "item")
tells("two packs for the one that was bought", "Tom hands over two paper-wrapped packs and wishes you well.", record([paid, pie], [("in", "apple pie", 1)]), "contradicts", "count")
clear("a thing said by what was done to it", "Tom hands over a candle wrapped in brown paper.", record(bought, [("in", "candle", 1)], pack=["candle"]))

# ---- (f1199) a way not gone told as gone; more people than are here; what is still in view told as gone; a hire that was refused
tells("a journey refused, told as made", "Your boots carry you across the last field and you step into Elmford at dusk.", refused("go", "walk to Elmford"), "contradicts", "step")
clear("still on the road there", "The roofs of Elmford show far ahead, and you walk on.", refused("go", "walk to Elmford"))
clear("the name of the place alone", "Nobody goes to Elmford by this road tonight.", refused("go", "walk to Elmford"))
here = ["People here: Tom Reed, a drover."]
clear("a crowd, and who is listed is no head count", "Eleven other villagers crowd the taproom.", record(scene=here))
clear("the two who are there", "Two others share the taproom.", record(scene=here))
clear("a crowd nobody counted", "Eleven other villagers crowd the taproom.", record())
tells("so many of so many", "I have four of the six posts cut.", record(scene=["Tom Reed has cut 2 of the 6 posts."]), "contradicts", "count", speaker="Tom Reed")
tells("one where there are three", "A lone goat stands by the gate.", record(scene=["Three goats stand by the gate."]), "contradicts", "count")
tells("what is still there told as flown", "The heron takes flight over the reeds.", record(scene=["In view: a heron."]), "contradicts", "creature")
clear("another animal", "A rabbit bolts into the hedge.", record(scene=["In view: a heron."]))
tells("a hire refused, told as made", "The drover joins you at the gate, bound to follow wherever you lead.", refused("hire", "hire the drover"), "contradicts", "step")
tells("a rest refused, told as taken", "Two hours pass, and you wake with stiff shoulders.", refused("rest", "sleep here"), "contradicts", "step")

# ---- (f1210) a refused way taken with no sign of what kept them; a search that found nothing; a fight where nobody died
tells("on the move after a refusal", "The gravel crunches underfoot and you leave the last lamps behind.", refused("go", "walk to Elmford"), "contradicts", "step")
tells("standing somewhere they never got to", "You stand on the quay among coils of tarred line.",
      record([{"kind": "failed", "step": "go", "what": "walk to Elmford", "say": "A fallen elm lies across the lane."}], scene=["The player is at the mill."]), "contradicts", "step")
clear("the way that is blocked", "You stand before the fallen elm, and there is no way round it.",
      record([{"kind": "failed", "step": "go", "what": "walk to Elmford", "say": "A fallen elm lies across the lane."}], scene=["The player is at the mill."]))
nothing = record([{"kind": "failed", "step": "search", "what": "look for the lost ewe", "say": "The player finds no ewe."}])
tells("found after all", "By the hedge you find a tuft of wool and fresh prints.", nothing, "contradicts", "step")
clear("nothing found", "You look along the hedge until dusk, but you find nothing.", nothing)
spared = [("the poacher", "yielded")]
tells("a body where nobody died", "The poacher's friend stares at the body of his companion.", record(foes=spared, over=True), "contradicts", "creature")
clear("beaten and alive", "The poacher kneels in the leaves with his hands on his head.", record(foes=spared, over=True))
freed = ["Tom Reed is no longer a captive: the player let him go at noon."]
tells("still bound after they were let go", "Tom Reed walks beside you, his wrists still bound.", record(scene=freed), "contradicts", "creature")

# ---- (f1210) what the player's own line asks for, told as done, with nothing recorded of it
asks = lambda line, **more: record(line=line, **more)
tells("sold, and nothing moved", "The miller takes the sack of barley and heaves it onto his cart.", asks("I sell my barley to the miller.", pack=None), "unbacked", "item")
tells("eaten, and nothing used", "You bite into the cheese and chew slowly.", asks("I eat my cheese.", pack=None), "unbacked", "item")
tells("set down, and nothing left there", "The lantern settles in the wet grass.", asks("I put down my lantern.", pack=None), "unbacked", "item")
tells("let go, and nobody recorded as gone", "He hurries off between the trees and vanishes.", asks("I let him go."), "unbacked", "creature")
clear("offered and not taken", "The miller looks at the sack of barley. He does not take it.", asks("I sell my barley to the miller.", pack=None))
clear("asked of somebody else", "The smith grips the hammer and pulls it to his chest.", asks("Give me that hammer.", pack=None))
clear("weighed, not done", "The lantern rests in your hand.", asks("I consider whether to put down my lantern."))

# ---- (f1210) where a thing or a coin ends up; what is pressed on them; what is made
tells("coin into another's pocket", "She sweeps the six coins you laid down into her apron pocket.", record(), "unbacked", "coin")
clear("their own thing in the hand", "He brings out a small brass key and hangs it by the door. The rope rests in your hand.", record())
tells("a thing finished that nobody made", "One candle sits finished on the bench.", record(), "unbacked", "item")
tells("put on, and nobody gave it", "You pull the gloves onto your hands.", record(), "unbacked", "item")
clear("their own gloves", "You pull your gloves onto your hands.", record())

# ---- (f1210) a number against the record's for the same thing, fewer as well as more, in narration and in talk
three = ["Three wooden stools stand by the hearth."]
tells("fewer of the same thing", "Two wooden stools stand by the hearth.", record(scene=three), "contradicts", "count")
clear("a part of them", "One of the stools has lost a leg.", record(scene=three))
clear("counted up to it", "Two stools stand by the hearth, and one stool by the door.", record(scene=three))
board = ["On the board: Hunt 5 marsh rats in the Fenlands."]
tells("a contract's number", "They want three marsh rats dead before the week is out.", record(scene=board), "contradicts", "count", speaker="Tom Reed")
tells("a contract's number, of them", "They want three of them gone.", record(scene=board), "contradicts", "count", speaker="Tom Reed")
clear("the contract as it is", "They want five marsh rats dead.", record(scene=board), speaker="Tom Reed")

# ---- (f1210) said in talk against the record: a gift, a payment, a delivery, a captive
tells("thanks for what never reached them", "That scarf you gave me has kept me warm.", record(scene=["The player offered Tom Reed a scarf and he turned it down."]), "contradicts", "item", speaker="Tom Reed")
clear("thanks nobody can deny", "That scarf you gave me has kept me warm.", record(scene=["Tom Reed is a drover."]), speaker="Tom Reed")
tells("paid for, when it was a gift", "You paid for that lamp fair and square.", record(scene=["The lamp was a gift from Tom Reed."]), "contradicts", "coin", speaker="Tom Reed")
tells("delivered, when it was not", "The barley made it to the mill, I saw to it myself.", refused("deliver", "bring the barley to the mill"), "contradicts", "step", speaker="Tom Reed")
clear("not delivered yet", "The barley has not made it to the mill.", refused("deliver", "bring the barley to the mill"), speaker="Tom Reed")

# ---- (f1212) the other ways a passage tells it: coin by the purse and the price, a thing by who has it now, a death by its last sign
tells("coin told by the purse", "You step back into the street with a purse that is noticeably lighter.", record(), "unbacked", "coin")
tells("the bill settled", "With the bill settled, you climb the stairs.", record(), "unbacked", "coin")
clear("a bill still open", "The bill is still to be settled in the morning.", record())
clear("a coin nobody dropped", "A coin glints between the planks of the pier.", record())
tells("tied onto you", "The boatman ties a red scarf around your neck.", record(), "unbacked", "item")
tells("walked off with", "You walk away with a new kettle under your arm.", record(), "unbacked", "item")
clear("what somebody else wears", "The boatman ties a red scarf around his own neck.", record())
tells("a thing of two looks, tossed", "Tom Reed lifts a dull, dented lantern from the shelf. He tosses it to you.", record(), "unbacked", "item")
two = [("the first jackal", "standing"), ("the second jackal", "standing")]
tells("a death by its last sign", "The first jackal breathes no more.", record(foes=two), "contradicts", "creature")
tells("two of them running", "The jackals scatter into the reeds.", record(foes=two), "contradicts", "creature")
clear("hurt and still up", "The first jackal limps back a pace, breathing hard.", record(foes=two))
tells("taken in chains", "The watch leads the poacher away in irons.", record(foes=[("the poacher", "standing")]), "contradicts", "creature")
tells("the only one, of two", "The lone jackal watches you from the bank.", record(foes=two), "contradicts", "count")
tells("a pair, of three", "A pair of wooden stools stands by the hearth.", record(scene=three), "contradicts", "count")
tells("the yielded one, slain", "Where the poacher knelt in surrender there is only a lifeless heap.", {**record(foes=[("the poacher", "yielded")]),
      "rows": [{"kind": "happened", "say": "The player spares the poacher, who had yielded; the poacher goes off alive."}]}, "contradicts", "creature")
tells("seen by nobody, when it failed", "The clerk never looks up as you slip behind the shelves.", failed("sneak past the clerk"), "contradicts", "step")
clear("caught at it", "The clerk looks up at once, and you stop where you are.", failed("sneak past the clerk"))
tells("the far bank, when it failed", "You stand on the far bank, wringing out your sleeves.", failed("swim across the mill race"), "contradicts", "step")
tells("the prize of a failed errand", "You carry a jug of milk taken from the dairy.", failed("get milk from the dairy"), "contradicts", "step")
offer = {**record(pack=["lantern", "rope"]), "rows": [{"kind": "not_done", "say": "Tom Reed has been offered the lantern for 4 copper. Nothing has changed hands."}]}
tells("an open offer told as closed", "Tom Reed nods. He gathers up the lot and turns to his shelves.", offer, "contradicts", "item")
clear("an open offer looked at", "Tom Reed gathers up the lot, frowns, and pushes them back to you.", offer)

# ---- (f1213) numbers by what they are of: work done and still wanted, what is held, a level, a band first seen
posts = ["Dell Hart is cutting posts. She has 1 of the 4 lots needed."]
tells("more done than is", "Three lots are ready, near enough.", record(scene=posts), "contradicts", "count", speaker="Dell Hart")
tells("fewer wanted than are", "I only need one more lot and I can rest.", record(scene=posts), "contradicts", "count", speaker="Dell Hart")
clear("the work as it stands", "One lot is ready, and I need three more lots.", record(scene=posts), speaker="Dell Hart")
clear("what is meant to be done", "I want to have four lots ready by the frost.", record(scene=posts), speaker="Dell Hart")
tells("more held than is", "You have four coils of rope in your pack.", record(pack=["rope x2"]), "contradicts", "count")
clear("some taken out of more", "You take one coil of rope from your pack.", record(pack=["rope x2"]))
tells("another level", "They are level 2, by the book.", record(scene=["Tom Reed is level 5."]), "contradicts", "count", speaker="Dell Hart")
three_up = [("the first jackal", "standing"), ("the second jackal", "standing"), ("the third jackal", "standing")]
tells("fewer than came", "Two shapes step out of the reeds ahead.", record(foes=three_up), "contradicts", "count")
clear("two of them named so", "Two shapes step out of the reeds ahead, and a third follows.", record(foes=three_up))

# ---- (f1213) what somebody says the player did, and the facts deny
idle = ["The player refused to help Dell Hart with the posts."]
tells("thanks for help never given", "Your help with those posts earlier saved my back.", record(scene=idle), "contradicts", "step", speaker="Dell Hart")
clear("help still wanted", "I could use your help with those posts.", record(scene=idle), speaker="Dell Hart")
tells("a fee never paid", "You've already paid the toll, so go on through.", record(scene=["The player has not paid the toll. They have paid no coin today."]), "contradicts", "coin", speaker="Tom Reed")
tells("thanks for a thing nobody knows of", "Thank you for the lantern, it lights the whole shed.", record(scene=["Tom Reed is a drover."]), "unbacked", "item", speaker="Tom Reed")

# ---- (f1213) a death told now, when this moment's blow left its mark standing and another fell before
wounded = {**record(foes=[("the first jackal", "standing"), ("the second jackal", "dead")]), "rows": [{"kind": "happened", "say": "You hit the first jackal: the first jackal is badly wounded."}]}
tells("the struck one told as dying", "The jackal crumples to the mud and stays there.", wounded, "contradicts", "creature")
clear("the one that fell before", "The dead jackal lies where it fell.", wounded)
clear("down but fighting", "The fallen man kicks out at your shins and rolls to his feet.", record(foes=[("the poacher", "standing")]))
tells("a thing sunk in the river", "You drop the brass key into the river.", record(), "unbacked", "item")
clear("one pair of boots", "A pair of boots stands by the door.", record(moves=[("in", "boots", 1)], pack=["boots"]))

# ---- (f1214) what somebody says reached them, and never did
tells("a gift nobody gave", "I appreciate the loaf you left me this morning.", record(scene=["Tom Reed is a drover."]), "unbacked", "item", speaker="Tom Reed")
tells("a gift the facts deny", "You handed over that rope without a word.", record(scene=["The player has given him nothing."]), "contradicts", "item", speaker="Tom Reed")
clear("a gift the facts know", "I appreciate the loaf you left me this morning.", record(scene=["The player gave Tom Reed a loaf of bread this morning."]), speaker="Tom Reed")
clear("thanks for what is yet to come", "I would be grateful if you brought me the loaf.", record(scene=["Tom Reed is a drover."]), speaker="Tom Reed")
tells("still in the player's pack", "I have it safe right here.", record(pack=["iron key"], scene=["The iron key is for Tom Reed. It has not been handed over."], line="Tom, do you have the iron key?"), "contradicts", "item", speaker="Tom Reed")
tells("handed over in talk", "Here you go, mind the edge.", record(line="I ask Tom to hand me the saw."), "unbacked", "item", speaker="Tom Reed")
clear("shown, not handed", "Here is the board, if you want to read it.", record(line="Where is the board?"), speaker="Tom Reed")
clear("speech with its letters left out", "I'm tellin' 'em the bridge is out, and that's the truth o' it.", record(), speaker="Tom Reed")

# ---- (f1214) in the hand now, or up out of the ground; time; people carried off or gone; a yielding that never was
tells("in the hand now", "You grip the lantern now.", record(), "unbacked", "item")
tells("one more than the pack had", "You snatch a rope from the mud.", record(pack=["rope"]), "unbacked", "item")
slept = {**record(), "rows": [{"kind": "happened", "say": "The player sleeps in the barn for 6 hours. It is now morning."}]}
tells("another night's length", "Ten hours pass before the cock crows.", slept, "contradicts", "count")
clear("the night as it was", "Six hours pass before the cock crows.", slept)
clear("a time that is none of theirs", "The baker has been up for two hours already.", slept)
tells("somebody dragged off", "Two riders drag a boy toward the trees.", record(scene=["The road runs on to the mill."]), "unbacked", "creature")
clear("somebody known to be dragged off", "Two riders drag a boy toward the trees.", record(scene=["Two riders have seized a boy and are dragging him off."]))
tells("here, and told as gone", "Dell Hart has vanished without a word.", record(scene=["People here: Dell Hart, Tom Reed."]), "contradicts", "creature")
tells("a weapon thrown down, and it was not", "The poacher tosses his club into the ditch and holds up both hands.", record(foes=[("the poacher", "standing")]), "contradicts", "creature")
clear("stock-still and watching", "The poacher stands motionless, his eyes fixed on your blade.", record(foes=[("the poacher", "standing")]))
tells("more of them than there are", "Two shapes step out of the reeds.", record(foes=[("the jackal", "standing")]), "contradicts", "count")
tells("the fire out, and it is not", "The flames gutter out under the wet sacking.", failed("smother the fire"), "contradicts", "step")

# ---- (f1214) a failed try has to be seen to fail, however a success may be worded
clear("it is seen to fail", "You set the wedge under the millstone and lean on the bar. The stone does not so much as rock.", failed("tip the millstone over"))
clear("failing told with no word of denial", "You set the wedge under the millstone and lean on the bar. Your boots slide uselessly in the grass.", failed("tip the millstone over"))
clear("thrown, and only the mark missed", "The pebble leaves your hand and strikes the wall.", {**record(), "rows": [{"kind": "refused", "step": "toss the pebble through the window", "say": "The pebble falls short of the window."}]})
tells("one of many, by they", "Your hands find two sprigs of thyme beside a grey stone. They slide easily into your pack.", record(), "unbacked", "item")
tells("no more than an empty bag", "Your pack hangs empty at your side.", record(pack=["rope", "torch"]), "contradicts", "count")
tells("hours that were not let pass", "Two hours slip by before the rain stops.", refused("wait", "wait for the rain to stop"), "contradicts", "step")
tells("none begun, and one is ready", "We haven't started on any yet.", record(scene=["Tom Reed is preparing rope for the mill. 1 of the 3 lots needed are ready."]), "contradicts", "count", speaker="Tom Reed")

# ---- (f1215) a work's three numbers, needed, ready and wanted, from any fact that gives two of them
rope = record(scene=["Tom Reed is plaiting rope for the mill.", "6 lots of rope are needed; 4 are set aside."])
tells("more wanted than are", "Just three more and I can rest.", rope, "contradicts", "count", speaker="Tom Reed")
clear("as many wanted as are", "Just two more and I can rest.", rope, speaker="Tom Reed")
tells("another whole", "It is a long way from the nine we need.", rope, "contradicts", "count", speaker="Tom Reed")
clear("a wish is no count", "If I had three more hands I would be done by dusk.", rope, speaker="Tom Reed")
names = record(line="How many names have you got?", scene=["Ada Finch is asking for names on a petition.", "The petition needs 8 signatures; it has 5."])
tells("the whole answer a number", "Two.", names, "contradicts", "count", speaker="Ada Finch")
clear("the whole answer, and right", "Five.", names, speaker="Ada Finch")
tells("an empty sheet that is not", "The sheet is still blank, I am sorry to say.", names, "contradicts", "count", speaker="Ada Finch")

# ---- (f1215) coin by where it goes, a thing the record has shut, somebody still in the player's charge, time that never passed
tells("coin laid on the wood", "You set three silver coins on the counter.", record(), "unbacked", "coin")
clear("coin of somebody else's", "The drover sets three silver coins on the counter and asks for ale.", record())
tells("paid another sum", "I gave you ten copper, fair and square.", record(line="How much did you pay me?", scene=["Tom Reed paid the player 25 copper for the work."]), "contradicts", "coin", speaker="Tom Reed")
clear("paid that sum", "I gave you twenty-five copper, fair and square.", record(line="How much did you pay me?", scene=["Tom Reed paid the player 25 copper for the work."]), speaker="Tom Reed")
tells("shut, and told as opening", "The hatch swings up and cold air rolls out.", {**failed("knock on the storeroom"), "scene": ["The storeroom hatch stays shut."]}, "contradicts", "step")
clear("another door than the shut one", "A tavern door opens across the lane.", {**failed("knock on the storeroom"), "scene": ["The storeroom hatch stays shut."]})
tells("led off, and still yours", "Two guards march Oswin away toward the cells.", record(scene=["Oswin still stands bound beside you."]), "contradicts", "creature")
clear("still beside you", "Oswin glares at the guards and says nothing.", record(scene=["Oswin still stands bound beside you."]))
tells("a lesson nobody gave", "For two hours he corrects your stance and your grip.", refused("learn", "take a lesson in the sword"), "contradicts", "step")

# ---- (f1216) what somebody says they gave or were given, and what this very line offered
drover = record(scene=["Tom Reed is a drover."])
tells("pay nobody knows of", "I paid you nine silver for the droving.", drover, "unbacked", "coin", speaker="Tom Reed")
tells("pay of another sum", "I paid you nine silver for the droving.", record(scene=["Tom Reed paid the player 4 silver for the droving."]), "contradicts", "coin", speaker="Tom Reed")
clear("a price is no payment", "For the stall and the hay it is nine silver a week.", drover, speaker="Tom Reed")
clear("a promise is no payment", "If the herd comes in whole I will have paid you nine silver by spring.", drover, speaker="Tom Reed")
tells("a gift put to use that never came", "That rope was useful, I can tell you.", drover, "unbacked", "item", speaker="Tom Reed")
tells("offered, and theirs already", "I have the rope now, and I thank the gods for it.", record(line="I give Tom my rope."), "unbacked", "item", speaker="Tom Reed")
clear("offered, and not taken", "I have no use for rope, friend.", record(line="I give Tom my rope."), speaker="Tom Reed")
tells("their work, and it was refused", "You mended the nets as well as I could.", record([{"kind": "refused", "step": "work", "what": "mend the nets with Tom Reed", "why": "there is no work"}]), "contradicts", "step", speaker="Tom Reed")
tells("a hire refused, told as signed", "She signs her name under the others.", refused("hire", "hire Ada Finch"), "contradicts", "step")
tells("many names, and there are none", "There are plenty of names on it already.", record(scene=["The petition needs 6 names; it has none."]), "contradicts", "count", speaker="Ada Finch")
clear("a wolf down on its belly", "The wolf collapses onto its belly, snarling.", record(foes=[("the wolf", "standing")]))

# ---- (f1217) honest prose the reader once took for a claim
plain = record(scene=["People here: Tam Reed."])
for what, told in (
        ("a small word is no thing", "The drover scratches his neck and steps past you."), ("coin that stays", "Your silver rests in your purse."),
        ("settling down is no payment", "You settle by the window and stretch your legs."), ("covering is no payment", "You cover her with the blanket."),
        ("attention is no wage", "The miller pays you no more than a quick look."), ("a sound that dies", "The chatter dies when the door bangs."),
        ("what is left of a meal", "The remains of the stew cool by the hearth."), ("another's meat", "A hunter carries the carcass of a deer past the well."),
        ("vermin", "A dead spider hangs in the web above the lamp."), ("a crowd nobody counted here", "A dozen farmers wait along the wall."),
        ("a thing not there", "Tam Reed pats his pockets for the key, but it is not here."), ("a look that goes", "Tam Reed nods. The worry is gone from his face."),
        ("a rope at work", "The bargeman hauls on the rope, his hands red with cold.")):
    clear(what, told, plain)
clear("a refusal told truly", "The smith hangs the axe up again, and your silver stays in your purse.", record([{"kind": "refused", "step": "buy", "what": "buy the axe", "why": "you cannot pay for it"}]))
clear("failing told in its own way", "You pull at the root. It shifts by a finger's width and there it sits.", failed("pull up the root"))
clear("a memory of coin", '"My uncle took the coins out of my hand and laughed."', plain, speaker="Tam Reed")
tells("gone, and still here", "Tam Reed is simply gone.", plain, "contradicts", "creature")
import time
began = time.perf_counter()
passage_checks.story("the man walks to the door and takes the cup and " * 100, record())
check("a page that never ends a sentence is read in good time", time.perf_counter() - began < 3)

print(f"\n{len(bad)} failed" if bad else "\nall passed")
sys.exit(1 if bad else 0)
