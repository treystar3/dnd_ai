"""(f1125) A thing held out is held out to you, whatever somebody else in the sentence leans over; and a draft asked for again is taken when it is better,
or as good and as fresh, never when it only says again what was said before."""
from maren_day import check, finish
from types import SimpleNamespace as NS
import llm.gateway as gateway
from engine import mentor
from llm.contracts import NPCVoice
from llm.gateway import LLMError
from npc import passing, unasked, voiced

went = lambda t: passing.refused(passing.passed(voiced.action(t), said=voiced.words(t)))
for t in ("She holds out a ring and the boy leans over the fire.", "He holds out the key while the old smith bends over the coals."):
    check(f"1. held out to you: {t}", went(t) != [], went(t))
for t in ("She holds out the pan over the fire.", "He holds his hands and the wet sock out over the fire.", 'She holds a key over your palm. "Don\'t take it."', 'She holds the key over your palm. "I\'m waiting for you."'):
    check(f"...theirs still: {t}", went(t) == [], went(t))
COMES = []


def generate(task, system, ask, schema, **k):
    if not COMES:
        raise LLMError("the model server cannot be reached")
    return NPCVoice.model_construct(passage=COMES.pop(0))


gateway.generate = generate
npc = NS(id="maren", name="Maren Holt", said=["Good. I like being asked."], gender="female", tier="significant", traits=[], speech=None, concern="")
voice = lambda: voiced.Voice(label="Maren", head="Maren Holt.", own=mentor.M["npc"]["own"], pronoun="she")
IT = unasked.Moment("beside", "You have been sitting with Maren a good while.", around="a tree", tells=(unasked.Tell("one thing out of today", ("flask",)),), shape=("words_act",))


def said(*comes):
    COMES[:] = comes
    return unasked.passage(npc, IT, voice(), {})


FRESH, STALE, OTHER = '"You had the bottle out early." Maren turns the wood over.', '"Good. I like being asked." Maren turns the wood over.', '"Quick hands, you." Maren turns the wood over.'
check("2. three leave it out, and what comes back leaves it out as well and has been said before: the first stands", said(FRESH, FRESH, FRESH, STALE, STALE) == FRESH)
got = said(FRESH, FRESH, FRESH, OTHER, OTHER)
check("...as fresh, the later one is taken", got == OTHER, got)
finish()
