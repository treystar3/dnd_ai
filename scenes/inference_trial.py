"""Optional reading callbacks for one actor's exact submission in its current execution context."""
import asyncio
import contextvars
import threading
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass


@dataclass(slots=True)
class Trial:
    scene: object
    actor: str
    words: str
    primary: Callable
    checkout: Callable | None
    owner: object | None
    journey: Callable | None = None
    posted_checkout: Callable | None = None
    final_scope: Callable | None = None


_active = contextvars.ContextVar("meravia_inference_trial", default=None)


def _owner():
    try:
        return asyncio.current_task() or threading.current_thread()
    except RuntimeError:
        return threading.current_thread()


@contextmanager
def use(scene, words, primary, checkout=None, journey=None, posted_checkout=None, *, final_scope=None):
    trial = Trial(scene, scene.acting, words, primary, checkout, _owner(), journey, posted_checkout, final_scope)
    token = _active.set(trial)
    try:
        yield
    finally:
        trial.owner = None
        _active.reset(token)


def current(scene, words):
    # (c186) A task can inherit its parent's context and still play another character or line.
    trial = _active.get()
    if (trial is not None and trial.scene is scene and trial.actor == scene.acting and trial.words == words
            and trial.owner is _owner()):
        return trial
    return None
