"""Carry the checks for a particular telling through its deferred narration."""

class Passage(str):
    def __new__(cls, text, checks, when=""):
        passage = super().__new__(cls, text)
        passage.checks = tuple(checks)
        passage.when = when
        return passage


def bind(event, *checks, detail="", when=""):
    """(c152) A second source of evidence keeps the first one's checks."""
    return Passage(str(event) + detail, (*getattr(event, "checks", ()), *checks), when or getattr(event, "when", ""))
