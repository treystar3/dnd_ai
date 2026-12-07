"""Opt in to three source-bound local travel contracts without rerouting ordinary movement."""
from dataclasses import dataclass

from engine import clock
from llm import route_policy_reader
from llm.gateway import LLMError
from scenes import inference_frame, journey_motion, journey_sequence, local_journey, route_policy, spoken_destination


@dataclass(frozen=True)
class Scope:
    actor: str
    origin: str
    submission: int
    revision: int

    def current(self, scene):
        if scene.acting != self.actor or not scene.input_count or scene.input_count[0] != self.submission:
            return False
        loaded = scene.store.load_player(self.actor)
        if loaded.location != self.origin or loaded.road or scene.player_of(self.actor).location != self.origin:
            return False
        history = scene.store.load_operations()
        changes = [op for op in history["ops"] if op.get("revision", 0) > self.revision]
        # (c183) The wait and the speaker's reply can advance this input's revision. A different input cannot.
        return (len(changes) == history["revision"] - self.revision and
                all((op.get("actor"), op.get("steps")) == (self.actor, self.submission) for op in changes))


@dataclass(frozen=True)
class ScopedGuard:
    scope: Scope
    guard: object
    alternative: object

    def holds(self, scene):
        return self.scope.current(scene) and (self.guard is None or self.guard.holds(scene))

    def settle(self, scene):
        return self.scope.current(scene) and self.alternative(scene)


def checked(scope, steps):
    for step in steps or ():
        alternate = getattr(step, "_settle_alternative", None)
        step._route_guard = ScopedGuard(scope, getattr(step, "_route_guard", None), alternate)
        if alternate:
            step._settle_alternative = step._route_guard.settle
    return steps


def prepare(scene, declaration, plan, trial=None):
    if not scene.input_count:
        return None
    actor = scene.acting
    me = scene.player_of(actor)
    if me.road or me.location not in scene.world.places:
        return None
    branches = route_policy_reader.branches(declaration)
    if not branches and not any(step.kind in {"wait", "move"} for step in plan):
        return None
    scope = Scope(actor, me.location, scene.input_count[0], scene.store.revision())
    if branches:
        frame = inference_frame.build(scene)
        if route_policy_reader.offered(declaration, frame):
            if trial and trial.journey:
                return checked(scope, trial.journey(scene, declaration, plan) or [])
            from llm import outcome_reader
            try:
                reading, _ = route_policy_reader.read(declaration, frame, bind_actor=True)
            except (outcome_reader.UnboundReading, LLMError):
                return []
            nominate, bind = route_policy.callbacks(scene, declaration)
            nominate(reading, {})
            return checked(scope, bind(scene, declaration, plan) or [])

    parts = journey_motion._pieces(declaration)
    if len(parts) == 2 and journey_sequence.follows(parts[1]):
        duration = clock.sourced_wait(parts[0], parts[0], scene.minutes)
        if duration or [s.kind for s in plan] == ["wait", "move"]:
            if [s.kind for s in plan] != ["wait", "move"]:
                return []
            clauses = [local_journey.RouteClause(words=parts[0], use="wait"),
                       local_journey.RouteClause(words=parts[1], use="travel", destination=plan[1].destination)]
            steps = journey_sequence.prepare(scene, declaration, plan, clauses, local_journey.movement_places(scene))
            return checked(scope, steps or [])

    steps = spoken_destination.prepare(scene, declaration, plan)
    return checked(scope, steps)

