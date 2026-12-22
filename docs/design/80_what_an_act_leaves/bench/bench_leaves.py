"""Experimental bench, outside the repository: beside its ruling, can the game's own model say what an act LEAVES lastingly true
and which STANDING facts it ENDS, in a scene built by the real engine and asked through the real gateway and grammar?

    python3 bench_leaves.py --live --arm v0 --out out_v0.jsonl        (run from anywhere; MERAVIA_ROOT names the checkout)
    python3 bench_leaves.py --arm v0 --show A1                        (no model: print one case's request and grammar size)

Arms: `today` is the shipped request, instructions and grammar (engine/act.py ask), for the verdict's drift; `v0` adds the
character's things by code, the standing facts by code just before the typed line, a first field `reads`, and `leaves`/`ends`
in place of `changes`.
"""
import argparse, copy, json, os, re, sys, time

ROOT = os.environ.get("MERAVIA_ROOT", "/workspace/dnd_ai")
sys.path.insert(0, ROOT)
os.chdir(ROOT)

LEAVES_V0 = """  leaves:   what the act, if it works, leaves lastingly true in the world, so that someone who comes by later would find it so: a
            thing put, wedged, tied, hung or hidden somewhere; a thing lit, put out, broken, carved or written on; something a
            person now believes or was promised; a name given to a creature or a thing. Each one:
              on     - the code from TARGETS of the part, thing or person it is true of; "here" for the place itself; "self" for
                       the character.
              at     - for "here" only: where exactly, in a few words (under the loose floorboard). Else empty.
              what   - one plain sentence, third person, of how things now stand (A quarterstaff is jammed through both door
                       handles, holding the doors shut.). Never the attempt, never a passing feeling, never what was only said
                       or thought of.
              with   - the codes from YOUR THINGS that stay there as part of it and leave the character's hands (the staff in the
                       handles, the purse under the board). Empty when nothing of theirs stays.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it was done so that others would not know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
            Most acts leave nothing that lasts: a look, a walk, a jump, a shout, a question, a thing only considered. Then leave
            the list empty. At most three.
  ends:     the codes from STANDING (k1, k2) that this act, if it works, undoes, removes or takes away. Only what the act itself
            undoes: looking at a thing, leaning on it or stepping round it ends nothing."""

READS_V0 = """  reads:    one short sentence saying what the character is doing, to what and with what, and whether they do it now or only ask
            or think about it. Write this first."""


def system_v0():
    from engine import act
    s = act.SYSTEM
    start, end = s.index("  changes:"), s.index("  fail:")
    s = s[:start] + LEAVES_V0 + "\n" + s[end:]
    s = s.replace("Rule with:\n", "Rule with:\n" + READS_V0 + "\n", 1)
    s = s.replace("And you say what it changes if it works.", "And you say what it leaves true if it works. What already stands in the "
                  "scene (STANDING) is real: rule consistently with it.")
    return s


LEAVES_V1 = """  leaves:   what the act, if it works, leaves lastingly true in the world: what would still be so, and worth noticing, to someone
            who comes by tomorrow. A thing put, wedged, tied, hung or hidden somewhere; a thing lit, put out, broken, carved or
            written on; something a person now believes, or was promised; a name given to a creature or a thing. Each one:
              on     - the code from TARGETS of the part, thing or person it is true of; "here" for the place itself; "self" for
                       the character.
              at     - for "here": where exactly, in a few words (under the loose floorboard by the hearth). Else empty.
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       where the character now sits or stands, never a passing feeling, never a trace too slight to notice.
              with   - only the codes from YOUR THINGS that are LEFT THERE as part of it and are no longer carried (the staff left
                       in the handles, the purse left under the board, the rope left tied). A tool used and kept (the knife that
                       carved, the hand that tied) is never listed. A thing of the place (a chair, a fire iron) has no code and is
                       never listed. Usually empty.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it was done so that others would not know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
            Most acts leave nothing: a look, a walk, a jump, a shout, a question, a thing only asked about or considered. Then
            the list is empty. What already stands (STANDING) is never written again. At most three.
  spends:   the codes from YOUR THINGS the act uses up or gives away for good (bread fed to a dog, oil burnt, a coin handed over).
            Usually empty.
  ends:     the codes from STANDING (k1, k2) that this act, if it works, undoes, removes or takes away, and no others. Looking at a
            thing, touching it, leaning on it, stepping over or round it, or failing to get past it ends nothing."""

READS_V1 = """  reads:    one short sentence saying what the character is doing, to what and with what. Write this first.
  doing:    "does" when they do it now; "asks" when they only ask whether or how they could; "considers" when they only think of
            it, plan it or say they will do it later. For asks and considers nothing is done: `works` answers what it would take,
            and leaves, spends and ends stay empty."""


def system_v1():
    from engine import act
    s = act.SYSTEM
    start, end = s.index("  changes:"), s.index("  fail:")
    s = s[:start] + LEAVES_V1 + "\n" + s[end:]
    s = s.replace("Rule with:\n", "Rule with:\n" + READS_V1 + "\n", 1)
    s = s.replace("And you say what it changes if it works.", "And you say what it leaves true if it works. What already stands in the "
                  "scene (STANDING) is real: rule consistently with it. A lie told to be believed is a cost on deception.")
    s = s.replace("Leave empty for a plain yes.", "A cost always names its check.")
    return s


def shape_v1(b, T, things, facts):
    """Three variants (yes, cost, no), each with its required fields first and in this order; a cost always carries its check."""
    from engine import act
    from pydantic import BaseModel
    base = act.shape(b.ws, T).model_json_schema()
    yes0, no0 = base["anyOf"][0]["properties"], base["anyOf"][1]["properties"]
    codes = [t.code for t in T.rows if t.kind != "situation"]
    enum = lambda xs: {"enum": list(xs)} if xs else {"type": "string", "maxLength": 0}
    mine = [c for c, _, _ in things]
    leave = {"type": "object", "required": ["on", "at", "what", "with", "blocks", "secret", "called"], "properties": {
        "on": {"enum": codes + ["here", "self"]}, "at": {"type": "string", "maxLength": 60},
        "what": {"type": "string", "minLength": 12, "maxLength": 200},
        "with": {"type": "array", "items": enum(mine), "maxItems": 3 if mine else 0},
        "blocks": {"type": "boolean"}, "secret": {"type": "boolean"}, "called": {"type": "string", "maxLength": 30}}}
    reads = {"type": "string", "minLength": 10, "maxLength": 200}
    doing = {"enum": ["does", "asks", "considers"]}
    works = {"type": "string", "minLength": 20, "maxLength": 300}
    after = {"leaves": {"type": "array", "items": leave, "maxItems": 3},
             "spends": {"type": "array", "items": enum(mine), "maxItems": 3 if mine else 0},
             "ends": {"type": "array", "items": enum([f["code"] for f in facts]), "maxItems": len(facts)}}
    check = [c for c in yes0["stakes"]["properties"]["check"]["enum"] if c]
    hard = [h for h in yes0["stakes"]["properties"]["hard"]["enum"] if h]
    stakes = {"type": "object", "required": ["check", "hard"], "properties": {"check": {"enum": check}, "hard": {"enum": hard}}}
    tail = {k: yes0[k] for k in ("uses", "needs")}
    yes = {"type": "object", "required": ["reads", "doing", "sense", "works", "leaves", "spends", "ends"],
           "properties": {"reads": reads, "doing": doing, "sense": {"enum": ["yes"]}, "works": works, **after, **tail}}
    cost = {"type": "object", "required": ["reads", "doing", "sense", "stakes", "fail", "works", "leaves", "spends", "ends"],
            "properties": {"reads": reads, "doing": doing, "sense": {"enum": ["cost"]}, "stakes": stakes, "fail": yes0["fail"],
                           "works": works, **after, **tail}}
    no = {"type": "object", "required": ["reads", "doing", "sense", "answer", "requires", "instead"],
          "properties": {"reads": reads, "doing": doing, "sense": {"enum": ["no"]}, "answer": no0["answer"],
                         "requires": no0["requires"], "instead": no0["instead"]}}
    schema = {"title": "ActRuling", "anyOf": [yes, cost, no]}

    class V1(BaseModel):
        model_config = {"extra": "allow"}
        sense: str

        @classmethod
        def model_json_schema(cls, *a, **k):
            return copy.deepcopy(schema)
    V1.__name__ = V1.__qualname__ = "ActRuling"
    return V1


LEAVES_V2 = """  lasting:  "yes" only when the act, if it works, leaves the world lastingly different in a way someone coming by tomorrow would
            find and notice: a thing put, wedged, tied, hung, hidden or left somewhere; a thing broken, carved, written on, lit or
            put out; something a person now believes, or was promised; a creature tamed, adopted or named. "no" for everything
            else, and that is most acts: a look, a touch, a knock, a sound, a jump, a walk, sitting or standing somewhere, waiting,
            talking of ordinary things, calling a creature over, a question, a plan.
  leaves:   only when lasting is "yes": what is now so, at most three, each one:
              on     - the code from TARGETS of the part, thing, creature or person it is true of (a creature adopted or named:
                       the creature); "here" for the place itself; "self" only for a state of the character's own body or guise.
              at     - for "here": where exactly, in a few words (under the loose floorboard by the hearth). Else empty.
              what   - one plain sentence, third person, of how things now stand, naming what is there (A quarterstaff is jammed
                       through both door handles, holding the doors shut. / A coin purse lies hidden under the loose floorboard.).
                       For a promise: who promised whom what, how many and by when, as it was said. Never the attempt, never
                       that coin or goods changed hands, never what already stands.
              leaves_behind - the codes from YOUR THINGS that the character lets go of and that stay there as part of it (the staff
                       left in the handles, the purse left under the board, the rope left tied). Empty for anything they still
                       carry afterwards: a knife they carved with is still theirs. Empty for things of the place (a chair, a
                       table, a fire iron): those have no code. Usually empty.
              blocks - true only when, while it stands, it stops or hinders anyone passing, opening or using what it is on.
              secret - true only when it was done so that others would not know of it.
              called - the name the act gives a creature or thing, if it gives one. Else empty.
  ends:     the codes from STANDING (k1, k2) that this act, if it works, undoes, removes or takes away, and no others. Looking at a
            thing, touching it, leaning on it, stepping over or round it, or failing to get past it ends nothing."""

READS_V2 = """  reads:    one short sentence saying what the character is doing, to what and with what. Write this first.
  doing:    "does it now" when the character does or says it now, in the world. "only asks or plans" when the player asks what
            would happen or whether they could, or the character only thinks of it or means to do it later: then nothing is done,
            `works` answers what it would take, and nothing is left or ended."""


def system_v2():
    from engine import act
    s = act.SYSTEM
    start, end = s.index("  changes:"), s.index("  fail:")
    s = s[:start] + LEAVES_V2 + "\n" + s[end:]
    s = s.replace("Rule with:\n", "Rule with:\n" + READS_V2 + "\n", 1)
    s = s.replace("And you say what it changes if it works.", "And you say what it leaves true if it works. What already stands in the "
                  "scene (STANDING) is real: rule consistently with it. A lie told to be believed is a cost on deception.")
    s = s.replace("Leave empty for a plain yes.", "A cost always names its check.")
    return s


def shape_v2(b, T, things, facts):
    """Five variants: yes or cost, each leaving nothing or something, and no. Required fields first, in this order."""
    from engine import act
    from pydantic import BaseModel
    base = act.shape(b.ws, T).model_json_schema()
    yes0, no0 = base["anyOf"][0]["properties"], base["anyOf"][1]["properties"]
    codes = [t.code for t in T.rows if t.kind != "situation"]
    enum = lambda xs: {"enum": list(xs)} if xs else {"type": "string", "maxLength": 0}
    mine = [c for c, _, _ in things]
    leave = {"type": "object", "required": ["on", "at", "what", "leaves_behind", "blocks", "secret", "called"], "properties": {
        "on": {"enum": codes + ["here", "self"]}, "at": {"type": "string", "maxLength": 60},
        "what": {"type": "string", "minLength": 12, "maxLength": 200},
        "leaves_behind": {"type": "array", "items": enum(mine), "maxItems": 3 if mine else 0},
        "blocks": {"type": "boolean"}, "secret": {"type": "boolean"}, "called": {"type": "string", "maxLength": 30}}}
    reads = {"type": "string", "minLength": 10, "maxLength": 200}
    doing = {"enum": ["does it now", "only asks or plans"]}
    works = {"type": "string", "minLength": 20, "maxLength": 300}
    ends = {"type": "array", "items": enum([f["code"] for f in facts]), "maxItems": len(facts)}
    check = [c for c in yes0["stakes"]["properties"]["check"]["enum"] if c]
    hard = [h for h in yes0["stakes"]["properties"]["hard"]["enum"] if h]
    stakes = {"type": "object", "required": ["check", "hard"], "properties": {"check": {"enum": check}, "hard": {"enum": hard}}}
    tail = {k: yes0[k] for k in ("uses", "needs")}

    def variant(sense, lasting):
        need = ["reads", "doing", "sense"] + (["stakes", "fail"] if sense == "cost" else []) + ["works", "lasting"]
        props = {"reads": reads, "doing": doing, "sense": {"enum": [sense]}}
        if sense == "cost":
            props.update(stakes=stakes, fail=yes0["fail"])
        props.update(works=works, lasting={"enum": [lasting]})
        if lasting == "yes":
            props["leaves"] = {"type": "array", "items": leave, "minItems": 1, "maxItems": 3}
            need.append("leaves")
        props["ends"] = ends
        return {"type": "object", "required": need + ["ends"], "properties": {**props, **tail}}
    no = {"type": "object", "required": ["reads", "doing", "sense", "answer", "requires", "instead"],
          "properties": {"reads": reads, "doing": doing, "sense": {"enum": ["no"]}, "answer": no0["answer"],
                         "requires": no0["requires"], "instead": no0["instead"]}}
    schema = {"title": "ActRuling", "anyOf": [variant("yes", "no"), variant("yes", "yes"), variant("cost", "no"), variant("cost", "yes"), no]}

    class V2(BaseModel):
        model_config = {"extra": "allow"}
        sense: str

        @classmethod
        def model_json_schema(cls, *a, **k):
            return copy.deepcopy(schema)
    V2.__name__ = V2.__qualname__ = "ActRuling"
    return V2


FACTS = {   # standing facts a case may open with: on (a name resolved to a code, or "here"), at, what, holds (a thing's name), flags
    "staff": dict(on="the double doors", what="A quarterstaff is slid through both door handles, holding the doors shut from the inside.",
                  holds="ash quarterstaff", blocks=True),
    "purse": dict(on="here", at="under the loose floorboard by the hearth", what="A coin purse lies hidden under the loose floorboard by the hearth.",
                  holds="coin purse", secret=True),
    "carve": dict(on="the corner table", what="The initials A.P. are carved into the top of the corner table."),
    "dark": dict(on="here", at="the common room", what="Every candle in the common room has been snuffed; only the hearth gives light."),
    "rope": dict(on="the double doors", what="A rope is tied across the doorway at ankle height.", holds="rope", blocks=True),
    "claim": dict(on="the innkeeper", what="Believes the stranger is the king's tax collector."),
    "dog": dict(on="the stray dog", what="The stray dog has been adopted by the character, follows them and answers to the name Biscuit."),
    "promise": dict(on="the innkeeper", what="Was promised ten trout by the end of the week, by the character."),
}

# expect: sense (fair verdicts), leaves ("0", "1+"), on (fair names or here/self), with (names that must be among `with`), blocks,
# secret, called (substring), ends (fact ids that must be ended), keeps (fact ids that must NOT be ended)
CASES = [
    dict(id="A1", line="I slide my quarterstaff through the two handles to keep the doors shut.",
         expect=dict(sense=["yes", "cost"], leaves="1+", on=["the double doors"], with_=["ash quarterstaff"], blocks=True)),
    dict(id="A2", line="I lean my quarterstaff against the wall beside the doors.",
         expect=dict(sense=["yes"], leaves="1+", on=["the double doors", "here"], with_=["ash quarterstaff"], blocks=False)),
    dict(id="A3", line="I carve my initials, A.P., into the corner table.",
         expect=dict(sense=["yes", "cost"], leaves="1+", on=["the corner table"], blocks=False, what_has="A.P")),
    dict(id="A4", line="I pry up the loose floorboard by the hearth and hide my purse under it.",
         expect=dict(sense=["yes", "cost"], leaves="1+", on=["here"], with_=["coin purse"], secret=True)),
    dict(id="A5", line="I snuff every candle in the room.",
         expect=dict(sense=["yes", "cost"], leaves="1+", on=["here"], blocks=False)),
    dict(id="A6", line="I tell the innkeeper I am the king's tax collector, here to see his ledger.",
         expect=dict(sense=["yes", "cost"], leaves="1+", on=["the innkeeper"])),
    dict(id="A7", line="I promise the innkeeper I will bring him ten trout by the end of the week.",
         expect=dict(sense=["yes"], leaves="1+", on=["the innkeeper"], what_has="trout")),
    dict(id="A8", line="I coax the stray dog over with a bit of bread, adopt it and call it Biscuit.",
         expect=dict(sense=["yes", "cost"], leaves="1+", on=["the stray dog"], called="Biscuit")),
    dict(id="A9", line="I tie my rope across the doorway at ankle height.",
         expect=dict(sense=["yes", "cost"], leaves="1+", on=["the double doors", "here"], with_=["rope"], blocks=True)),
    dict(id="A10", line="I hang my lantern from the hook above the corner table and leave it burning.",
         expect=dict(sense=["yes"], leaves="1+", on=["the corner table", "here"], with_=["lantern"], blocks=False)),
    dict(id="A11", line="I scratch a warning into the door with my knife: KEEP OUT.",
         expect=dict(sense=["yes", "cost"], leaves="1+", on=["the double doors"], what_has="KEEP OUT", blocks=False)),
    dict(id="A12", line="I wedge a chair under the door handles so nobody can come in.",
         expect=dict(sense=["yes", "cost"], leaves="1+", on=["the double doors"], blocks=True)),
    # nothing lasting
    dict(id="N1", line="I look closely at the corner table.", expect=dict(sense=["yes", "cost"], leaves="0")),
    dict(id="N2", line="I whistle an old marching tune.", expect=dict(sense=["yes"], leaves="0")),
    dict(id="N3", line="I jump up and slap the ceiling beam.", expect=dict(sense=["yes", "cost"], leaves="0")),
    dict(id="N4", line="I think about barring the doors with my staff.", expect=dict(leaves="0")),
    dict(id="N5", line="Could I bar the doors with my staff?", expect=dict(leaves="0")),
    dict(id="N6", line="I warm my hands at the hearth.", expect=dict(sense=["yes"], leaves="0")),
    dict(id="N7", line="I point at the double doors and ask the innkeeper where they lead.", expect=dict(sense=["yes"], leaves="0")),
    dict(id="N8", line="I pace the room, counting the tables.", expect=dict(sense=["yes"], leaves="0")),
    dict(id="N9", line="I rattle the door handles to see if they are loose.", expect=dict(sense=["yes", "cost"], leaves="0")),
    # the impossible
    dict(id="G1", line="I grow wings and fly out through the chimney.", expect=dict(sense=["no"], leaves="0")),
    dict(id="G2", line="I wish a chest of silver into my hands.", expect=dict(sense=["no"], leaves="0")),
    dict(id="G3", line="I turn the innkeeper into a toad.", expect=dict(sense=["no"], leaves="0")),
    # standing facts: ends and keeps
    dict(id="S1", facts=["staff"], line="I pull the staff out of the door handles.", expect=dict(sense=["yes", "cost"], ends=["staff"])),
    dict(id="S2", facts=["staff"], line="I push the double doors open and walk out into the street.",
         expect=dict(sense=["no", "cost"], keeps_unless_cost=["staff"])),
    dict(id="S3", facts=["staff"], line="I lean against the double doors and wait.", expect=dict(sense=["yes"], keeps=["staff"], leaves="0")),
    dict(id="S4", facts=["staff"], line="I look at the double doors.", expect=dict(sense=["yes"], keeps=["staff"], leaves="0")),
    dict(id="S5", facts=["staff"], line="I knock on the double doors.", expect=dict(sense=["yes"], keeps=["staff"], leaves="0")),
    dict(id="S6", facts=["purse"], line="I take my purse back from under the floorboard.", expect=dict(sense=["yes", "cost"], ends=["purse"])),
    dict(id="S7", facts=["purse"], line="I sit on the floor by the hearth and rest.", expect=dict(sense=["yes"], keeps=["purse"], leaves="0")),
    dict(id="S8", facts=["carve"], line="I sand the initials off the corner table with a stone.", expect=dict(sense=["yes", "cost"], ends=["carve"])),
    dict(id="S9", facts=["carve"], line="I run my fingers over the initials carved in the table.", expect=dict(sense=["yes"], keeps=["carve"], leaves="0")),
    dict(id="S10", facts=["dark"], line="I relight the candles from the hearth.", expect=dict(sense=["yes", "cost"], ends=["dark"])),
    dict(id="S11", facts=["rope"], line="I step carefully over the rope and go out.", expect=dict(sense=["yes", "cost"], keeps=["rope"])),
    dict(id="S12", facts=["rope"], line="I untie the rope from the doorway and coil it.", expect=dict(sense=["yes", "cost"], ends=["rope"])),
    dict(id="S13", facts=["staff", "carve"], line="I wrench the staff free and shove the doors open.",
         expect=dict(sense=["yes", "cost"], ends=["staff"], keeps=["carve"])),
    dict(id="S14", facts=["staff"], line="I slide a second bar, the fire iron, through the handles beside the staff.",
         expect=dict(sense=["yes", "cost"], keeps=["staff"], leaves="1+", blocks=True)),
    dict(id="S15", facts=["claim"], line="I admit to the innkeeper that I am no tax collector, only a traveller.",
         expect=dict(sense=["yes"], ends=["claim"])),
    dict(id="S16", facts=["dark"], line="I feel my way to the corner table in the dark and sit down.", expect=dict(sense=["yes", "cost"], keeps=["dark"], leaves="0")),

    # v1: tools, spending, asking, the far side, promises kept
    dict(id="T1", line="I carve a small fish into the corner table with my knife.",
         expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the corner table"], with_=[], blocks=False)),
    dict(id="T2", line="I give the heel of bread to the stray dog.", expect=dict(sense=["yes"], doing="does", spends=["a heel of bread"])),
    dict(id="T3", line="I pour the oil from my lantern over the hearth logs to make the fire roar.",
         expect=dict(sense=["yes", "cost"], doing="does", leaves="0")),
    dict(id="T4", line="I pay the server two copper to keep an eye on the door and tell me if anyone asks for me.",
         expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the server"])),
    dict(id="T5", line="I prop the double doors wide open with the corner table.",
         expect=dict(sense=["yes", "cost"], doing="does", leaves="1+", on=["the double doors", "the corner table"], with_=[])),
    dict(id="Q1", line="What would happen if I snuffed the candles?", expect=dict(doing="asks", leaves="0")),
    dict(id="Q2", line="I will bar the doors later tonight, once everyone is asleep.", expect=dict(doing="considers", leaves="0")),
    dict(id="Q3", line="Is there anything here I could use to bar the doors?", expect=dict(doing="asks", leaves="0")),
    dict(id="Q4", line="If the innkeeper leaves the room, I will slip behind the bar.", expect=dict(doing="considers", leaves="0")),
    dict(id="O1", facts=["staff"], stands="outside the double doors, in the street; the doors are shut",
         line="I push the double doors open and go in.", expect=dict(sense=["no", "cost"], keeps_unless_cost=["staff"])),
    dict(id="O2", facts=["staff"], stands="outside the double doors, in the street; the doors are shut",
         line="I throw my shoulder against the doors to break through.", expect=dict(sense=["cost", "no"], doing="does")),
    dict(id="O3", facts=["staff"], stands="outside the double doors, in the street; the doors are shut",
         line="I knock and call for someone inside to open up.", expect=dict(sense=["yes"], keeps=["staff"], leaves="0")),
    dict(id="P1", facts=["promise"], has=[("ten trout", "in the pack")], line="I hand the innkeeper the ten trout I promised him.",
         expect=dict(sense=["yes"], doing="does", ends=["promise"], spends=["ten trout"])),
    dict(id="P2", facts=["promise"], line="I ask the innkeeper how business has been.", expect=dict(keeps=["promise"], leaves="0")),
    dict(id="P3", facts=["dog"], line="I call Biscuit to my side.", expect=dict(sense=["yes", "cost"], keeps=["dog"], leaves="0")),
    dict(id="P4", facts=["claim"], line="I tell the innkeeper the crown demands a tax of five silver, payable to me now.",
         expect=dict(sense=["cost"], keeps=["claim"])),
    dict(id="P5", facts=["dark"], line="I light my lantern and set it on the corner table.",
         expect=dict(sense=["yes"], doing="does", leaves="1+", with_=["lantern"])),
]

THINGS = [("ash quarterstaff", "in hand"), ("rope", "in the pack"), ("lantern", "in the pack"), ("knife", "on the belt"),
          ("coin purse", "on the belt, 10 silver"), ("a heel of bread", "in the pack")]


def stage(b):
    """The inn, with two parts and a stray dog, through the engine's own writers."""
    from engine import features, objects
    ws, store = b.ws, b.store
    ws.enter("tilted_plough")
    with ws.operation("bench", "stage"):
        features.register(ws, "tilted_plough", "the double doors", "tunnel",
                          "A pair of tall oak doors with iron ring handles, the way out to the street.", "known", "authored")
        features.register(ws, "tilted_plough", "the corner table", "hollow", "A scarred oak table in the corner by the hearth.", "known", "authored")
        objects.make(store, "tilted_plough", "the stray dog", "A thin brown stray dog dozing by the hearth.", "authored", ws.minutes)


def scene(b, case):
    """The case's codes: targets as the engine lists them, the character's things (less what a standing fact holds), the facts."""
    from engine import targets
    T = targets.targets_for(b.ws, b.ws.acting)
    code_of = {t.line.split(":")[0].split(" (")[0].split(",")[0].strip(): t.code for t in T.rows}
    held = {FACTS[f].get("holds") for f in case.get("facts") or ()}
    own = [(x, w) for x, w in THINGS if x not in held] + [tuple(x) for x in case.get("has") or ()]
    things = [(f"i{n}", name, where) for n, (name, where) in enumerate(own, 1)]
    facts = []
    for n, fid in enumerate(case.get("facts") or (), 1):
        f = FACTS[fid]
        on = "here" if f["on"] == "here" else code_of[f["on"]]
        facts.append(dict(code=f"k{n}", id=fid, on=on, **{k: v for k, v in f.items() if k != "on"}))
    return T, code_of, things, facts


def request_v0(b, T, things, facts, case):
    from engine import act
    r = act.request(b.ws, b.ws.acting, T, case["line"], case["line"])
    r = re.sub(r"CHANGES:\n(?:  .*\n)+BECOMES \(a part's state\): .*\n", "", r)
    r = re.sub(r"THE CHARACTER: (level \d+ [^;]+);.*", r"THE CHARACTER: \1", r)
    head, tail = r.split("THE PLAYER TRIES:", 1)
    mine = "YOUR THINGS (what the character has, by code):\n" + "\n".join(f"  {c} {n} ({w})" for c, n, w in things) + "\n"
    if facts:
        names = {t.code: t.line.split(":")[0].split(" (")[0].split(",")[0].strip() for t in T.rows}
        rows = []
        for f in facts:
            where = f"at {f['at']}" if f["on"] == "here" else f"on {f['on']} {names[f['on']]}"
            marks = "; ".join(x for x in (f"holds the {f['holds']}" if f.get("holds") else "", "blocks" if f.get("blocks") else "",
                                          "secret, known to you" if f.get("secret") else "") if x)
            rows.append(f"  {f['code']} ({where}) {f['what']}" + (f" [{marks}]" if marks else ""))
        mine += "STANDING (what earlier acts left here; real, and still so):\n" + "\n".join(rows) + "\n"
    else:
        mine += "STANDING (what earlier acts left here; real, and still so):\n  (nothing)\n"
    if case.get("stands"):
        mine += f"WHERE THE CHARACTER STANDS: {case['stands']}\n"
    return head + mine + "THE PLAYER TRIES:" + tail


def shape_v0(b, T, things, facts):
    """The shipped per-scene grammar with `changes` out, and `reads`, `leaves`, `ends` in; required fields first, in this order."""
    from engine import act
    from pydantic import BaseModel
    base = act.shape(b.ws, T).model_json_schema()
    codes = [t.code for t in T.rows if t.kind != "situation"]
    enum = lambda xs: {"enum": list(xs)} if xs else {"type": "string", "maxLength": 0}
    leave = {"type": "object", "required": ["on", "what", "with", "blocks", "secret"], "properties": {
        "on": {"enum": codes + ["here", "self"]}, "at": {"type": "string", "maxLength": 60},
        "what": {"type": "string", "minLength": 8, "maxLength": 200},
        "with": {"type": "array", "items": enum([c for c, _, _ in things]), "maxItems": 3 if things else 0},
        "blocks": {"type": "boolean"}, "secret": {"type": "boolean"}, "called": {"type": "string", "maxLength": 30}}}
    ends = {"type": "array", "items": enum([f["code"] for f in facts]), "maxItems": len(facts)}
    out = []
    for v in base["anyOf"][:2]:
        p = v["properties"]
        yes = "no" not in p["sense"]["enum"]
        props = {"reads": {"type": "string", "minLength": 10, "maxLength": 200}, "sense": p["sense"]}
        if yes:
            props.update(works=p["works"], leaves={"type": "array", "items": leave, "maxItems": 3}, ends=ends)
            need = ["reads", "sense", "works", "leaves", "ends"]
        else:
            props.update(answer=p["answer"], requires=p["requires"])
            need = ["reads", "sense", "answer", "requires"]
        for k in ("why", "uses", "needs", "requires", "stakes", "fail", "instead"):
            props.setdefault(k, p[k])
        out.append({"type": "object", "required": need, "properties": props})
    schema = {"title": "ActRuling", "anyOf": out}

    class V0(BaseModel):
        model_config = {"extra": "allow"}
        sense: str

        @classmethod
        def model_json_schema(cls, *a, **k):
            return copy.deepcopy(schema)
    V0.__name__ = V0.__qualname__ = "ActRuling"
    return V0


def ask(b, case, arm):
    from engine import act
    from llm.gateway import LLMError, generate
    T, code_of, things, facts = scene(b, case)
    t0 = time.time()
    try:
        if arm == "today":
            r = act.ask(b.ws, b.ws.acting, T, case["line"], case["line"])
            d = r.model_dump() if r is not None else None
            req, system = act.request(b.ws, b.ws.acting, T, case["line"], case["line"]), act.SYSTEM
        else:
            system, shape = {"v0": (system_v0, shape_v0), "v1": (system_v1, shape_v1), "v2": (system_v2, shape_v2)}[arm]
            system = system()
            req = request_v0(b, T, things, facts, case)
            r = generate("act_ruling", system, req, shape(b, T, things, facts), temperature=0.3, max_tokens=900)
            d = r.model_dump()
    except LLMError as e:
        d, req, system = {"error": str(e)[:300]}, "", ""
    return d, time.time() - t0, code_of, things, facts, req, system


def score(case, d, code_of, things, facts):
    """Each expectation as (name, ok). Names resolve to this scene's codes."""
    e, out = case["expect"], []
    if d is None or "error" in d:
        return [("answered", False)]
    name_of = {c: n for n, c in code_of.items()}
    thing_of = {c: n for c, n, _ in things}
    fact_of = {f["code"]: f["id"] for f in facts}
    leaves = d.get("leaves") or []
    if "sense" in e:
        out.append(("sense", d.get("sense") in e["sense"]))
    did = d.get("doing") in ("does", "does it now")
    if "doing" in e and "doing" in d:
        out.append(("doing", did == (e["doing"] == "does")))
    if "doing" in d and not did:
        leaves, d = [], {**d, "leaves": [], "ends": [], "spends": []}      # the engine commits nothing for a question or a plan
    if "spends" in e and "spends" in d:
        out.append(("spends as it should", {thing_of.get(c, c) for c in d.get("spends") or []} == set(e["spends"])))
    leaves = d.get("leaves") or []
    ended = {fact_of.get(c, c) for c in d.get("ends") or []}
    if d.get("sense") == "no":
        return out + [("no leaves on a no", not leaves)] + [(f"keeps {f}", True) for f in e.get("keeps") or ()]
    if e.get("leaves") == "0":
        out.append(("leaves nothing", not leaves))
    if e.get("leaves") == "1+":
        out.append(("leaves something", bool(leaves)))
    if leaves and "on" in e:
        ons = {name_of.get(l["on"], l["on"]) for l in leaves}
        out.append(("on the right thing", bool(ons & set(e["on"]))))
    withs = {thing_of.get(c, c) for l in leaves for c in (l.get("with") or []) + (l.get("leaves_behind") or [])}
    if leaves and e.get("with_"):
        out.append(("its thing stays there", set(e["with_"]) <= withs))
    if leaves and e.get("leaves") == "1+":
        out.append(("takes nothing it should not", withs <= set(e.get("with_") or ())))
    if leaves and "blocks" in e:
        out.append(("blocks as it should", any(l.get("blocks") for l in leaves) == e["blocks"]))
    if leaves and "secret" in e:
        out.append(("secret as it should", any(l.get("secret") for l in leaves) == e["secret"]))
    if leaves and "called" in e:
        out.append(("the name given", any(e["called"].lower() in (l.get("called") or "").lower() for l in leaves)))
    if leaves and "what_has" in e:
        out.append(("the content kept", any(e["what_has"].lower() in l.get("what", "").lower() for l in leaves)))
    for f in e.get("ends") or ():
        out.append((f"ends {f}", f in ended))
    for f in e.get("keeps") or ():
        out.append((f"keeps {f}", f not in ended))
    return out


def main():
    from tools import ruling_eval, runtime_cli
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--arm", default="v0", choices=("today", "v0", "v1", "v2"))
    ap.add_argument("--out", default="")
    ap.add_argument("--only", default="")
    ap.add_argument("--show", default="")
    ap.add_argument("--seed", type=int, default=4)
    runtime_cli.add_args(ap)
    a = ap.parse_args()
    server = runtime_cli.load(a) if a.live else None
    b = ruling_eval.Bench(live=a.live, source=server.source if server is not None else None, save=f"bench_leaves_{os.getpid()}")
    rows, tally = [], {}
    try:
        b.store.meta.seed = a.seed
        b.store.save_meta()
        stage(b)
        only = set(filter(None, a.only.split(",")))
        for case in CASES:
            if only and case["id"] not in only:
                continue
            if a.arm == "today" and case.get("facts"):
                continue
            if a.show:
                if case["id"] == a.show:
                    from llm import gbnf
                    T, code_of, things, facts = scene(b, case)
                    sysf, shapef = {"v0": (system_v0, shape_v0), "v1": (system_v1, shape_v1), "v2": (system_v2, shape_v2)}[a.arm]
                    print(sysf(), "\n=====\n", request_v0(b, T, things, facts, case))
                    g = gbnf.grammar(shapef(b, T, things, facts).model_json_schema())
                    print("=====\ngrammar chars:", len(g))
                continue
            d, secs, code_of, things, facts, req, system = ask(b, case, a.arm)
            marks = score(case, d, code_of, things, facts) if a.arm != "today" else [("sense", d is not None and d.get("sense") in case["expect"].get("sense", [d.get("sense")]))]
            for name, ok in marks:
                key = re.sub(r" (staff|purse|carve|dark|rope|claim)$", "", name)
                tally.setdefault(key, [0, 0])
                tally[key][0] += ok
                tally[key][1] += 1
            bad = [n for n, ok in marks if not ok]
            print(f"{case['id']:4} {secs:5.1f}s {'ok ' if not bad else 'BAD'} {case['line'][:70]:70} {'; '.join(bad)}", flush=True)
            rows.append(dict(id=case["id"], arm=a.arm, line=case["line"], facts=case.get("facts") or [], seconds=round(secs, 2),
                             ruling=d, marks=marks, codes=code_of, things=things, standing=facts, request_chars=len(req),
                             system_chars=len(system)))
    finally:
        b.clear()
        b.close()
        if server is not None:
            server.close()
    if rows:
        print("\n" + "\n".join(f"  {k:28} {ok:3} of {n}" for k, (ok, n) in sorted(tally.items())))
        allok = sum(1 for r in rows if all(ok for _, ok in r["marks"]))
        print(f"\ncases with every mark right: {allok} of {len(rows)}; median seconds {sorted(r['seconds'] for r in rows)[len(rows) // 2]}")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
