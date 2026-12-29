"""Carry qualified clauses from the player's current declaration to their engine owners (c162)."""
from engine import operation
from scenes import investigation
from scenes.part_actions import _has_inspection_condition


def physical_words(text):
    return [words for manner, words in investigation.speech_segments(text) if manner != "speech"]


def conditional(text):
    return _has_inspection_condition(physical_words(text))


def blocked(scene, step):
    if delivery := getattr(step, "_private_delivery", None):
        if not investigation.private_here(scene, scene.acting, delivery):
            return "The intended private listener is no longer available"
    return ""


def withhold(scene, reason):
    from engine import failures
    from ui import console
    operation.not_done(reason)
    scene.refuse_for(scene.acting, reason, shown=False, needed_by_rest=True)
    console.note(failures.not_taken(scene.rng))
