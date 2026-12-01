"""Check the source evidence distinguishing supported outcomes of the same paid method (c200)."""
import re

from core import paths, yamlio


RULES = yamlio.safe_load((paths.BUNDLE / "data" / "rules" / "declaration_effects.yaml").read_text(encoding="utf-8"))


def _pattern(pattern):
    expanded = re.sub(r"\{([a-z_]+)\}", lambda m: RULES["terms"][m[1]], pattern)
    return re.compile(expanded, re.I)


WITNESSES = {key: [_pattern(p) for p in patterns] for key, patterns in RULES["witnesses"].items()}
QUALIFICATION = _pattern(RULES["qualification"])


def _supported_words(text, options):
    return {key for key in options if any(p.search(text) for p in WITNESSES[key])}


def assess(node, offers):
    """Return supported only for a single affirmative effect on this class's actual options."""
    options = set(offers)
    if options not in (set(group) for group in RULES["groups"].values()):
        return "unrepresented"
    quote = node.effect_words
    if (getattr(node, "limits", []) or QUALIFICATION.search(node.words)
            or re.search(r'''["“”‘]|(?<!\w)['’]|['’](?!\w)''', node.words)):
        return "unrepresented"
    if not quote.strip() or node.words.count(quote) != 1:
        return "disputed"
    expected = {node.property}
    if _supported_words(quote, options) != expected or _supported_words(node.words, options) != expected:
        return "disputed"
    if _supported_words(node.purpose, options) - expected:
        return "disputed"
    return "supported"
