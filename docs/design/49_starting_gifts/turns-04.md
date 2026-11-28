# Timing, reactions and interrupted actions

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Ordinary fight intents, actor IDs, saved fight state and deterministic preview.

**First delivery.** Start with a pending attack and one consenting interruption. Keep the interrupted action, remaining movement, actor and cost. Test two reactions to the same event and a save before answering. World triggers also need a verifiable event.

<a id="pick-196"></a>

## 196. The Splendid Miss

Paladin · Oath of Glory · Active ability · Once per fight

When you miss with a melee attack, you can carry your swing into something nearby. Break an ordinary wooden object or knock a loose obstacle three paces.

**Registration.** `set-paladin-oath-of-glory.03` · families paladin, leader · tags miss, terrain, breaking.

**Shared system.** The engine recognizes a missed melee blow. World objects can be broken and combat ground has named areas. Make specific scene objects reachable from the fight and distinguish mundane wood from a loose obstacle. Offer the post-miss choice, persist the break or measured three-pace displacement, and spend once a fight.

**Acceptance test.** Miss beside a wooden door and choose to break it. On leaving battle it is still broken, while the metal gate beside it is intact.

[engine/combat.py:1855](../../../engine/combat.py#L1855) · [engine/objects.py:65](../../../engine/objects.py#L65) · [engine/objects.py:176](../../../engine/objects.py#L176) · [engine/battlefield.py:27](../../../engine/battlefield.py#L27)
