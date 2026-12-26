"""(c273) A correct single-step inventory reading acts only when its own words commit to the deed."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import simlib
from engine import inventory, pools

CASES = (
    ("I don't feel great. I drink the healing draught.", "use", "healing_draught", True),
    ("I don't need this torch anymore, so I drop it.", "drop", "torch", True),
    ("I don't want to carry the torch, so I store it.", "store", "torch", True),
    ("Considering how hungry I am, I eat the hearty meal.", "use", "hearty_meal", True),
    ("I won't starve tonight: I eat the hearty meal.", "use", "hearty_meal", True),
    ("Never mind the cold, I eat my hearty meal.", "use", "hearty_meal", True),
    ("We never get a quiet moment, so I eat the hearty meal now.", "use", "hearty_meal", True),
    ("Don't mind me, I eat the hearty meal.", "use", "hearty_meal", True),
    ("I don't wait, I eat the hearty meal.", "use", "hearty_meal", True),
    ("I don't want to fight on an empty stomach, so I eat the hearty meal.", "use", "hearty_meal", True),
    ("I eat the hearty meal, then eat another.", "use", "hearty_meal", True),
    ("I don't eat the boar meal.", "use", "hearty_meal", False),
    ("If Rowan returns, I eat the boar meal.", "use", "hearty_meal", False),
    ("If I'm hungry enough, sure, I eat the hearty meal.", "use", "hearty_meal", False),
    ("If Rowan returns, I wait. I eat the boar meal.", "use", "hearty_meal", True),
    ("I eat the boar meal if Rowan returns.", "use", "hearty_meal", False),
    ("I wait, then don't eat the boar meal.", "use", "hearty_meal", False),
    ("I don't feel well so I drink the healing draught.", "use", "healing_draught", True),
    ("I don't want to fight on an empty stomach, so I eat.", "use", "hearty_meal", True),
    ("I drop a torch to see if it floats.", "drop", "torch", True),
    ("I drink the healing draught even if it tastes awful.", "use", "healing_draught", True),
    ("I won't drink the draught, nor will I eat the hearty meal.", "use", "hearty_meal", False),
    ("I don't want to drink the healing draught and eat the hearty meal.", "use", "hearty_meal", False),
    ("I don't want to do either of these things: drink the healing draught or eat the hearty meal.", "use", "hearty_meal", False),
    ("I might as well drink my healing draught now.", "use", "healing_draught", True),
    ("I eat the hearty meal, if only to keep my strength up.", "use", "hearty_meal", True),
    ("I eat the hearty meal, if for no other reason than to keep my strength up.", "use", "hearty_meal", True),
    ("I drop a torch, if anything, to free a hand.", "drop", "torch", True),
    ("I drop a torch, if anything to free a hand.", "drop", "torch", True),
    ("I eat the hearty meal, if Rowan returns.", "use", "hearty_meal", False),
)

stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
failures = 0
for number, (line, kind, good, act) in enumerate(CASES, 1):
    game = simlib.campaign("withheld_lot_c273", seed=7, location="willowmead")
    try:
        ws = game.scene
        simlib.notes_seen(ws)
        player = ws.player_of(ws.acting)
        lot = inventory.make_good(good, 2)
        if good == "hearty_meal":
            lot.origin = "brute_beast"
        player.character.inventory = [lot]
        player.character.health = pools.maximum(player.character, "health") / 2      # (f890) hurt: a use that would mend nothing is refused
        game.store.save_player(player)
        stub.plan = [{"kind": kind, "item": lot.name, "count": 1}]
        ws.turn(line)
        reopened = game.reopen(opening=False)
        player = reopened.player_of(reopened.acting)
        ground = inventory.ground_items(game.store.load_place(player.location), reopened.minutes)
        def units(bag):
            return sum(it.quantity for it in bag if it.good == good)
        actual = units(player.character.inventory), units(ground), units(player.stash)
        expected = 2 - int(act), int(act and kind == "drop"), int(act and kind == "store")
        ok = actual == expected
        print(f"{'PASS' if ok else 'FAIL'} {number:02} {line} | pack,ground,box={actual} expected={expected}")
        failures += not ok
    finally:
        game.close()
# Different foods and different families must also leave the unrequested lot intact.
for line, kind, good, other in (
        ("Rather than eat the hearty meal, I eat the venison.", "use", "venison", "hearty_meal"),
        ("I could eat the hearty meal, but I eat the venison instead.", "use", "venison", "hearty_meal"),
        ("I don't eat the venison, nor do I eat the hearty meal. I eat the boar meat.", "use", "boar_meat", "hearty_meal"),
        ("Rather than drop the boar meal, I drop the deer meal.", "drop", "hearty_meal", "hearty_meal"),
        ("Rather than store the boar meal, I store the deer meal.", "store", "hearty_meal", "hearty_meal"),
        ("Rather than retrieve the boar meal, I retrieve the deer meal.", "retrieve", "hearty_meal", "hearty_meal"),
        ("Rather than eat the boar meal, I eat the deer meal.", "use", "hearty_meal", "hearty_meal")):
    game = simlib.campaign("withheld_lot_c273", seed=7, location="willowmead")
    try:
        ws = game.scene
        simlib.notes_seen(ws)
        player = ws.player_of(ws.acting)
        wanted = inventory.make_good(good).model_copy(update={"uid": "wanted", "origin": "prey_animal"})
        kept = inventory.make_good(other).model_copy(update={"uid": "kept", "origin": "brute_beast"})
        if kind == "retrieve":
            player.stash = [kept, wanted]
            player.character.inventory = []
        else:
            player.character.inventory = [kept, wanted]
        game.store.save_player(player)
        stub.plan = [{"kind": kind, "item": wanted.name, "count": 1}]
        ws.turn(line)
        reopened = game.reopen(opening=False)
        player = reopened.player_of(reopened.acting)
        ground = inventory.ground_items(game.store.load_place(player.location), reopened.minutes)
        source = player.stash if kind == "retrieve" else player.character.inventory
        destination = {"use": [], "drop": ground, "store": player.stash, "retrieve": player.character.inventory}[kind]
        actual = [it.uid for it in source], [(it.good, it.origin, it.quantity) for it in destination]
        expected = ["kept"], [] if kind == "use" else [(good, "prey_animal", 1)]
        ok = actual == expected
        number += 1
        print(f"{'PASS' if ok else 'FAIL'} {number:02} {line} | source,destination={actual} expected={expected}")
        failures += not ok
    finally:
        game.close()

print(f"{number - failures}/{number} cases passed")
sys.exit(bool(failures))
