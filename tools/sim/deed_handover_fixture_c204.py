"""Seed ordinary guild work for comparisons. Read the actor's durable pack, jobs and transaction trail."""
from collections import Counter

from engine import inventory, quests


def stage(scene, *, with_second=False):
    scene.enter("guild_house")
    clerk = scene.clerk_here()
    assert clerk is not None, "expected a staffed guild hall for this seed and hour"
    record = scene.player_of(scene.acting)
    record.guild_rank = "F"
    jobs = [("salt", 2, "Bring two pinches of salt")]
    if with_second:
        jobs.append(("flour", 1, "Bring the miller's flour"))
    for good, count, title in jobs:
        record.quests.append(quests._quest("gather", "F", title, scene.minutes, good=good, count=count))
        record.character.inventory.append(inventory.make_good(good, count))
    scene.store.save_player(record, scene.acting)
    return clerk.id, record.quests[-len(jobs)]["id"]


def snapshot(scene, actor_id):
    record = scene.store.load_player(actor_id)
    goods = Counter()
    for held in record.character.inventory:
        if held.good:
            goods[held.good] += held.quantity
    return {"goods": dict(goods), "coins": record.character.coins, "xp": record.character.xp, "level": record.character.level,
            "quests": [q["id"] for q in record.quests],
            "receipts": [row for op in scene.store.load_operations()["ops"] for row in op["rows"]
                         if row.get("of") == actor_id and row["kind"] == "given" and row.get("contract")]}
