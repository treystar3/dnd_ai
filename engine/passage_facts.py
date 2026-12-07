"""Carry the checks for a particular telling through its deferred narration."""

from typing import Literal

from pydantic import BaseModel


class AccountAnswer(BaseModel):
    question_words: str
    status: Literal["established", "open", "unsupported", "omitted"]
    page_words: str
    source_quote: str


ACCOUNT_ANSWER_CHECK = (
    "Review each distinct point the player wanted to learn. In answers copy question_words from the request and "
    "page_words from the passage. Use established only for an answer entailed by the relevant source, including "
    "any claim of absence, motive or cause; copy the specific supporting source_quote exactly. A quote about "
    "the same subject alone does not establish the answer. Use open if the passage leaves the point genuinely "
    "unsettled, unsupported if it gives an ungrounded answer, omitted if it skips the point. Use an empty source_quote "
    "for an open point. For a general inspection the observed result can answer the request. Set covers_questions "
    "only when every distinct point is represented and all available answers are conveyed. Ordinary sensory staging "
    "does not by itself answer a question or add a finding."
)


def answers_supported(answers, declaration, page, sources):
    """(c164) A judgment about a discovery must point back to what the actor asked, saw and could know."""
    if not answers:
        return False
    for answer in answers:
        if (not answer.question_words.strip() or answer.question_words not in declaration
                or not answer.page_words.strip() or answer.page_words not in page):
            return False
        if answer.status == "open" and not answer.source_quote.strip():
            continue
        if (answer.status != "established" or not answer.source_quote.strip()
                or not any(answer.source_quote in source for source in sources)):
            return False
    return True


class Passage(str):
    def __new__(cls, text, checks, when=""):
        passage = super().__new__(cls, text)
        passage.checks = tuple(checks)
        passage.when = when
        return passage


def bind(event, *checks, detail="", when=""):
    """(c152) A second source of evidence keeps the first one's checks."""
    result = Passage(str(event) + detail, (*getattr(event, "checks", ()), *checks), when or getattr(event, "when", ""))
    if observation := getattr(event, "observation", None):
        result.observation = observation
    return result


def observation(subject, appearance, clue):
    passage = Passage(f"The character examines {subject}. What is visible there: {clue}", ())
    passage.observation = {"subject": subject, "appearance": appearance, "observed": clue}
    return passage


def turn_account(*, declaration, authorized=(), observed=(), changed=(), limits=()):
    """(c164) The owning rule supplies only evidence this recipient can use for this telling."""
    return {"declaration": declaration, "authorized": list(authorized), "observed": list(observed),
            "changed": list(changed), "limits": list(limits)}
