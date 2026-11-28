"""(c156) An interpretation can bind only the actor, terms and words the game actually offered it."""
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scenes import agreement_reader as reader
from llm.contracts import ActionIntent, ActionPlan

bad = []


def check(label, value):
    print(("PASS " if value else "FAIL ") + label)
    if not value:
        bad.append(label)


keeper = {"id": "h", "name": "Mae Harker", "role": "innkeeper", "eligible": True}
inn = reader.ReadingScene(actor="traveler", place="lodge", revision=22, partner="h", people=(keeper,), jobs=(), objects=())
job = {"ref": "off:11", "version": 3, "state": "offered", "issuer": "h", "task": "stack the firewood", "performance": "shift", "object_ref": ""}
open_ = replace(inn, jobs=(job,))
crate = {"ref": "object:lodge:packing_crate", "name": "the packing crate", "state": "broken", "incarnation": 0}


def step(source, purpose, **kw):
    return dict(kind="work", source=source, purpose=purpose, **kw)


def verified(purpose, terms, deed, quote):
    if purpose == "perform":
        current = deed == "guest_acts_now"
        return reader.PhysicalAttempt(reading="player_attempts_now" if current else "report_or_recollection",
                                      subject_words="I" if current else "", governing_words=quote)
    return reader.AgreementConsent(terms=terms, governing_words=quote)


def prepare(ctx, line, *steps):
    judgments = {
        "Count me in.": ("accepts_shown", "no_present_work", "Count me"),
        "I tell Mae yes.": ("accepts_shown", "no_present_work", "I tell"),
        "I accept the job to stack the firewood.": ("accepts_shown", "no_present_work", "I accept"),
        "I accept the keeper's offer to brace the packing crate in exchange for my bed.": ("accepts_shown", "no_present_work", "I accept"),
        "Yes, I agree to the crate repairs.": ("accepts_shown", "no_present_work", "Yes, I agree"),
        "I cinch the packing crate with leather.": ("no_assent", "guest_acts_now", "I cinch"),
        "I bend the warped strut straight and seat its peg with my boot.": ("no_assent", "guest_acts_now", "I bend"),
    }
    def verify(ctx, decision, source):
        if source in judgments:
            t, d, words = judgments[source]
            return verified(decision.purpose, t, d, words)
    has_judgment = any(s in line for s in judgments)
    return reader.prepare(ctx, line, reader.AgreementPlan.model_validate({"actions": list(steps)}), confirm=verify if has_judgment else None)


def read(ctx, line, purpose, **kw):
    return prepare(ctx, line, step(line, purpose, **kw))[0]._agreement


same = dict(issuer="h", offer_ref="off:11", version=3, stance="own")
yes = read(open_, "Count me in.", "accept", **same)
check("a plain assent addresses the current speaker and the exact terms", (yes.actor, yes.place, yes.issuer, yes.offer_ref, yes.version, yes.purpose) ==
      ("traveler", "lodge", "h", "off:11", 3, "accept"))
for line, stance in (("Do I agree to start now?", "own"), ("Mae says I agreed.", "reported"), ("Only if my sister gets a bed too.", "conditional")):
    got = read(open_, line, "accept_perform", **{**same, "stance": stance})
    check("no work or assent for " + line, got.purpose in {"question", "reported", "conditional", "unclear"})

forged = read(open_, "Count me in.", "accept", **{**same, "offer_ref": "off:19"})
check("a fabricated ref is not silently replaced by the only live offer", forged.purpose == "unclear")
stale = read(open_, "Count me in.", "accept", **{**same, "version": 4})
check("a fabricated version is not upgraded", stale.purpose == "unclear")
another = dict(job, ref="off:17", task="scrub the benches")
crowded = replace(open_, jobs=(job, another))
check("a model picking one of two indistinguishable jobs is not consent", read(crowded, "Count me in.", "accept", **same).purpose == "unclear")
line = "I accept the job to stack the firewood."
check("naming a distinct job can select it", read(crowded, line, "accept", reference_words="stack the firewood", **same).purpose == "accept")

line = "I could shore up the packing crate in return for a bed."
proposal = dict(issuer="h", task="shore up the packing crate", performance="mend", stance="own", suitable=True,
                reward="lodging", object_ref=crate["ref"], object_words="packing crate")
creative = read(replace(inn, objects=(crate,)), line, "offer", **proposal)
check("the physical proposal carries the original target observation and unaltered source",
      (creative.purpose, creative.object_ref, creative.incarnation, creative.revision, creative.raw, creative.clause) ==
      ("offer", crate["ref"], 0, 22, line, line))
for ctx, changed in ((inn, {}), (replace(inn, objects=(dict(crate, state="here"),)), {}),
                     (replace(inn, objects=(crate, dict(crate, ref="other:crate"))), {}),
                     (replace(inn, objects=(crate,)), {"object_words": "the chain"}),
                     (replace(inn, objects=(crate,)), {"suitable": False}),
                     (replace(inn, objects=(crate,)), {"reward": "other"})):
    check("an unsupported task, reward or target cannot be quoted", read(ctx, line, "offer", **{**proposal, **changed}).purpose == "unclear")

question, remark = "When do we start?", "I tell Nell that the ford is icebound."
mixed = prepare(open_, question + " " + remark, step(question, "question", **same), dict(kind="talk", target="nell", speech="The ford is icebound.", source=remark, purpose="ordinary"))
check("the separate remark survives with its exact words", len(mixed) == 2 and mixed[0]._agreement.purpose == "question"
      and not getattr(mixed[1], "_agreement", None) and reader.clause(mixed[1], "unrelated text") == remark)
doctored = prepare(open_, "If you pay extra, count me in.", step("count me in.", "accept", **same))
check("omitting a condition from the prepared clause removes its authority", len(doctored) == 1 and doctored[0]._agreement.purpose == "unclear")
plain = prepare(inn, "I look at the rafters.", dict(kind="look", source="I look at the rafters.", purpose="ordinary"))
check("ordinary exploration stays on its normal path", not reader.protected(plain) and plain[0].kind == "look")
missing = reader.prepare(open_, "I ask about the job.", ActionPlan(actions=[ActionIntent(kind="work")]))
check("a stand-in without source clauses does not revive legacy work", missing[0]._agreement.purpose == "unclear")

split = prepare(open_, "I accept, provided the loft is private.", step("I accept,", "accept", **same),
                step("provided the loft is private.", "conditional", **same))
check("splitting a qualification into a separate step cannot manufacture unconditional assent",
      all(x._agreement.purpose not in {"accept", "accept_perform", "perform"} for x in split))
mixed = prepare(open_, "I tell Nell yes. I tell Mae yes.",
                dict(kind="talk", source="I tell Nell yes.", purpose="ordinary", target="nell", speech="Yes"),
                dict(kind="talk", source="I tell Mae yes.", purpose="accept", speech="Yes", **same))
check("the general plan's repeated speech filter cannot eat a separate addressed agreement",
      len(mixed) == 2 and mixed[0].target == "nell" and mixed[1]._agreement.purpose == "accept")
active = dict(job, ref="active:13", state="active", task="haul the sacks")
check("one open offer is distinguishable from already accepted work",
      read(replace(open_, jobs=(job, active)), "Count me in.", "accept", **same).purpose == "accept")
wire_room = dict(crate, incarnation=17)
repair = dict(active, performance="mend", object_ref=crate["ref"], incarnation=17)
method = "I cinch the packing crate with leather."
attempt = read(replace(open_, objects=(wire_room,), jobs=(repair,)), method, "perform",
               **{**same, "offer_ref": repair["ref"]}, method=method)
check("doing the creative task carries the actor's exact method and bound instance",
      (attempt.performance, attempt.incarnation, attempt.clause) == ("mend", 17, method))

from llm import backend, llama, sampling
schema = reader.AgreementPlan.model_json_schema()
wire = llama.llama_body(backend.ChatRequest(messages=[], schema=reader.AgreementPlan,
                        sampling=sampling.resolve("interpret_action", 0.2).at(0), max_tokens=700))
arms = [schema["$defs"][arm["$ref"].split("/")[-1]] for arm in schema["properties"]["actions"]["items"]["oneOf"]]
check("the grammar actually sent to llama requires source and purpose on every action and the material slots on proposals",
      wire["grammar"].startswith("# Meravia AgreementPlan ") and all({"kind", "source", "purpose"} <= set(s["required"]) for s in arms)
      and {"issuer", "suitable", "reward", "task", "performance", "stance"} <= set(schema["$defs"]["ProposalAction"]["required"])
      and all(f'\\"{name}\\"' in wire["grammar"] for name in ("source", "purpose", "offer_ref", "version", "object_ref", "stance")))
wrapped = prepare(open_, "Count me in.", step('"Count me in."', "accept", **same))
check("decoding presentation quotes never changes the words in the saved authorization",
      wrapped[0]._agreement.purpose == "accept" and wrapped[0]._agreement.clause == "Count me in.")
actual_quotes = prepare(open_, '"Count me in."', step('"Count me in."', "reported", **same))
check("the player's own quotes are retained", actual_quotes[0]._agreement.clause == '"Count me in."')
check("the last input shown to the model is the original unwrapped text", reader.instructions(inn, 'I ask "Why?"').endswith('CURRENT INPUT\nI ask "Why?"'))
stacking = dict(job, task="stacking the firewood")
stack_job = replace(inn, jobs=(stacking,))
suffix = "start stacking the firewood now."
whole = "I accept your offer and " + suffix
accepted = step('"' + whole + '"', "accept_perform", **same)
repeated = step(suffix, "perform", method="stacking", **same)
once = prepare(stack_job, whole, accepted, repeated)
check("the reading's nested start of the same exact shift executes once",
      len(once) == 1 and once[0]._agreement.purpose == "accept_perform" and once[0]._agreement.clause == whole)
separate = dict(kind="talk", purpose="ordinary", target="nell", source=remark, speech="The ford is icebound.")
follow = prepare(stack_job, whole + " " + remark, accepted, repeated, separate)
check("a separate utterance following a redundant performance still reaches its addressee",
      len(follow) == 2 and follow[0]._agreement.purpose == "accept_perform" and follow[1].target == "nell")
for words, expected in (("I accept the job.", "accept"), ("I accept your offer.", "accept"),
                        ("She says I accept the job.", "unclear"), ("If the room is private I accept your offer.", "unclear"),
                        ("I accept your offer provided nobody else takes the loft.", "unclear"),
                        ("I did not accept your offer and start stacking the firewood now.", "unclear"),
                        ("I heard Mae say I accept your offer and start stacking the firewood now.", "unclear"),
                        ("I accept your offer and start hauling the feed now.", "unclear"),
                        ("I accept your offer and start stacking the firewood now.", "accept_perform")):
    d = read(stack_job, words, "accept_perform", **same)
    check("a combined guess needs independent evidence of present work or clear assent: " + words, d.purpose == expected)
second = "I could sort the trays for a bed."
fresh = dict(issuer="h", stance="own", task="sort the trays", performance="shift", reward="lodging", suitable=True, relationship="independent")
new = read(stack_job, second, "offer", **fresh)
check("a second distinct performance can be offered with no authority to replace a prior offer",
      new.purpose == "offer" and not new.offer_ref)
check("the new offer and a reference to replace a different standing job conflict",
      read(stack_job, second, "offer", **{**fresh, "offer_ref": job["ref"], "version": job["version"]}).purpose == "unclear")
replacement = "Could I sort the trays instead for the same room?"
check("an ungrounded relation to existing terms cannot authorize another new offer",
      read(stack_job, replacement, "offer", **{**fresh,"relationship":"unknown"}).purpose == "unclear")
conditional = "If I sorted the trays tomorrow, would that get me a bed? I am only asking."
check("a hypothetical past-tense task cannot create terms on a forced positive read",
      read(inn, conditional, "offer", **{**fresh,"task":"sorted the trays tomorrow"}).purpose in {"question","conditional","unclear"})
check("an affirmative bare reference downgraded from combined consent preserves acceptance only",
      read(stack_job, "I accept that job.", "accept_perform", **same).purpose == "accept")
check("qualified time of performance cannot be charged on acceptance",
      read(stack_job, "I accept those terms, but I will start separately.", "accept_perform", **same).purpose != "accept_perform")
spoke = "I could fix the crate for a bed."
inferred = read(replace(inn,objects=(crate,)), spoke, "offer", **{**proposal,"task":"fix the crate","object_ref":"","object_words":""})
check("the new proposal may ground an omitted physical ref from one actual object named in its task",
      inferred.purpose == "offer" and inferred.object_ref == crate["ref"])
check("a supplied wrong ref is never repaired using an otherwise unambiguous object",
      read(replace(inn,objects=(crate,)), spoke, "offer", **{**proposal,"task":"fix the crate","object_ref":"fake","object_words":""}).purpose == "unclear")
a, b = "I accept the job.", "I start stacking the firewood right now."
joint = prepare(stack_job, a + " " + b, step(a, "accept", **same), step(b, "perform", **same))
check("separate assent and present work against the same offered terms form one authorized exact shift",
      len(joint) == 1 and joint[0]._agreement.purpose == "accept_perform" and joint[0]._agreement.offer_ref == job["ref"])
changed_order = prepare(stack_job, b + " " + a, step(b, "perform", **same), step(a, "accept", **same))
check("a later assent cannot retroactively perform an earlier unrelated attempt",
      all(st._agreement.purpose != "accept_perform" for st in changed_order))
term, qualifier = "I accept the job.", "But only if my cousin gets a bed too."
qualified = prepare(stack_job, term + " " + qualifier, step(term, "accept", **same),
                    step(qualifier, "conditional", **{**same, "stance":"conditional"}))
check("a separate sentence qualifying those same terms cannot be severed into unconditional assent",
      all(st._agreement.purpose not in {"accept", "accept_perform", "perform"} for st in qualified))
for source in ("The cook did all the work. I did none of it.", "Nobody else helped: the cook did the work.",
               "My sister will do the work.", "If the weather holds I start hauling the sacks.", "I did not do the job."):
    result = read(replace(inn, jobs=(active,)), source, "perform", **{**same,"offer_ref":active["ref"]})
    check("another person's, conditional or denied work cannot settle an active shift: " + source,
          result.purpose not in {"perform", "accept_perform", "accept"})
immediate = replace(stack_job, jobs=(dict(stacking, start_now=True),))
for source in ("The cook accepted the job.", "Yes. But only if my sister gets a bed too.", "I did not accept the job."):
    check("consent to a start-now quote is independently grounded: " + source,
          read(immediate, source, "accept", **same).purpose not in {"perform", "accept_perform", "accept"})
for topic, purpose in (("booking", "inspect"), ("agreement_status", "question")):
    source = "What does your register say about my stay?"
    ask = prepare(stack_job, source, dict(kind="talk", source=source, purpose="ordinary", topic=topic, target="h"))
    d = getattr(ask[0], "_agreement", None)
    check("an explicit guest-record topic reaches its addressed speaker as an inquiry",
          bool(d and d.issuer == "h" and d.purpose == purpose and d.topic == topic))
bystander = {"id":"b","name":"Nell Green","role":"cook","eligible":False}
private = replace(stack_job, partner="b", people=(keeper,bystander))
q = "Nell, which night is mine?"
misread = prepare(private, q, dict(kind="talk",source=q,purpose="ordinary",topic="booking",target="h",addressee_words="Nell"))
check("an explicit bystander address cannot be redirected to the booking holder", misread[0]._agreement.issuer == "b")
q = "Which night is mine?"
misread = prepare(private, q, dict(kind="talk",source=q,purpose="ordinary",topic="booking",target="h"))
check("an unaddressed private inquiry stays with the current interlocutor", misread[0]._agreement.issuer == "b")
shaped = reader.schema_for(replace(stack_job, objects=(crate,)))
request = backend.ChatRequest(messages=[], schema=shaped, sampling=sampling.resolve("interpret_action",0.2).at(0), max_tokens=700)
grammar = llama.llama_body(request)["grammar"]
defs = shaped.model_json_schema()["$defs"]
check("the actual backend grammar supplies exact offer, issuer, and target selections per clause",
      grammar.startswith("# Meravia AgreementPlan ") and job["ref"] in grammar and crate["ref"] in grammar
      and defs["Existing0"]["properties"]["offer_ref"] == {"enum":[job["ref"]]}
      and {"object_ref","object_words"} <= set(defs["New0mend"]["required"])
      and defs["Counter0"]["properties"]["version"] == {"enum":[job["version"]]})
offered_repair = dict(repair, state="offered", ref=job["ref"], task="brace the packing crate")
physical = replace(inn, jobs=(offered_repair,), objects=(wire_room,))
for words in ("I accept the keeper's offer to brace the packing crate in exchange for my bed.", "Yes, I agree to the crate repairs."):
    d = read(physical, words, "accept_perform", **same, assent_words=words)
    check("direct assent to a physical objective cannot claim performance or be lost to a combined guess", d.purpose == "accept")
words = "I accept the keeper's offer to brace the packing crate in exchange for my bed."
child = "to brace the packing crate"
joined = prepare(physical, words, step(words, "accept_perform", **same), step(child, "perform", **same, method="brace the packing crate"))
check("an infinitive naming the contracted repair inside assent remains description of the objective",
      len(joined) == 1 and joined[0]._agreement.purpose == "accept")
doing = read(replace(inn, jobs=(active,)), "I start the agreed shift now.", "perform", **{**same, "offer_ref":active["ref"]})
check("starting the uniquely bound active shift does not require reciting the original task", doing.purpose == "perform")
for source in ("The cook says that I agreed.", "The porter says the offer is accepted.", "I heard Mae accept the job."):
    bad_accept = read(open_, source, "accept", **same, assent_words=source)
    check("a correct ref and mistaken own stance cannot turn another person's words into a deferred acceptance",
          bad_accept.purpose not in {"accept", "perform", "accept_perform"})
third = 'I quote the cooper: "I cinch the packing crate with leather."'
for method in ("I cinch the packing crate with leather.", third):
    reported = read(replace(physical,jobs=(repair,)), third, "perform", **{**same,"offer_ref":repair["ref"]}, method=method)
    check("neither a quoted method nor its enclosing attribution can be performed by the acting guest", reported.purpose != "perform")
omitted = "I watch Nell work. I cinch the packing crate with leather."
d = read(replace(physical,jobs=(repair,)), omitted, "perform", **{**same,"offer_ref":repair["ref"]}, method="cinch the packing crate with leather")
check("extracting a physical action cannot discard the rest of its alleged source", d.purpose != "perform")
counters = [s for s in defs.values() if s.get("properties",{}).get("purpose",{}).get("enum") == ["counter"]]
check("the grammar can counter a time shift with actual restoration of a visible object",
      any(s["properties"]["performance"] == {"enum":["mend"]} and "object_ref" in s["required"] for s in counters))
for changed in ({"version": 2}, {"issuer": "z"}, {"offer_ref": "off:other"}, {"stance": "conditional"}, {"stance": "reported"},
                {"purpose": "decline"}, {"purpose": "ordinary"}):
    unsafe = prepare(stack_job, whole, accepted, {**repeated, **changed})
    check("overlapping contradictory or independent actions cannot authorize the paid shift",
          all(not getattr(s, "_agreement", None) or s._agreement.purpose != "accept_perform" for s in unsafe))
for intro in ("I will not ", "If the weather holds, I ", "May I "):
    raw = intro + suffix
    unsafe = prepare(stack_job, raw, step(raw, "accept_perform", **same), repeated)
    check("a negative, hypothetical or question cannot become a shift by repeating its tail",
          all(s._agreement.purpose != "accept_perform" for s in unsafe))
for wording, items, expected in (
        ("the broken crate", (crate,), "offer"),
        ("the broken crate", (crate, dict(crate, ref="other:crate", state="here")), "offer"),
        ("the red crate", (crate,), "unclear"),
        ("the cracked crate", (dict(crate, name="the crate"),), "unclear"),
        ("the broken crate", (dict(crate, state="here"),), "unclear"),
        ("the broken crate", (crate, dict(crate, ref="other:crate")), "unclear"),
        ("the broken trough", (crate,), "unclear")):
    task = "brace " + wording
    raw = "I could " + task + " for a bed."
    d = read(replace(inn, objects=items), raw, "offer", **{**proposal, "task":task, "object_words":wording})
    check("the target's spoken description must identify one actual object in the required state: " + wording, d.purpose == expected)
method = "I bend the warped strut straight and seat its peg with my boot."
job_context = replace(physical, jobs=(dict(offered_repair, state="active"),))
result = read(job_context, method, "perform", **same)
check("an entire grounded physical deed remains the method even when the reader omits its redundant copy",
      result.purpose == "perform" and result.clause == method)
for text in ("I agree that the porter accepted your offer.", "I agree with Nell that the repair is dangerous.",
             "I accept the job, says the cook."):
    plan = reader.AgreementPlan(actions=[step(text, "accept", **same)])
    denied = reader.prepare(physical, text, plan)
    check("an opening of assent does not authorize the rest of an unconfirmed proposition",
          denied[0]._agreement.purpose == "unclear")
separate = "I accept those terms, but I will start separately."
parts = dict(assent_words="I accept those terms",method="I will start separately.")
st = reader.AgreementPlan(actions=[step(separate, "accept_perform", **same, **parts)])
recorded = []
def confirmed_as(terms, deed, quote):
    def confirm(context, decision, source):
        recorded.append((decision.raw, source, decision.offer_ref))
        return verified(decision.purpose, terms, deed, quote)
    return confirm
authorized = reader.prepare(open_, separate, st, confirm=confirmed_as("accepts_shown", "no_present_work", "I accept"))
check("a qualified only-as-to-start, independently confirmed assent accepts a deferred offer and spends no work",
      authorized[0]._agreement.purpose == "accept" and recorded[-1] == (separate,separate,job["ref"]))
for words, meaning, expected in (
        ("I accept that job, though I intend to begin after breakfast.", "accepts_shown", "accept"),
        ("I accept that job, provided you feed my guests after breakfast.", "changes_or_queries", "unclear")):
    partial = reader.AgreementPlan(actions=[step(words, "accept_perform", **same, assent_words="I accept that job", method="after breakfast")])
    judgment = reader.AgreementConsent(terms=meaning, governing_words="I accept",
                                       qualification="start_only" if expected == "accept" else "other_or_unclear")
    outcome = reader.prepare(open_, words, partial, confirm=lambda *_: judgment)
    check("a partial method can neither spend time nor erase the full decision: " + words,
          outcome[0]._agreement.purpose == expected)
    if expected == "unclear":
        bare = reader.AgreementConsent(terms="accepts_shown", governing_words="I accept")
        check("plain approval cannot discard an unresolved condition on a proposed payment",
              reader.prepare(open_, words, partial, confirm=lambda *_: bare)[0]._agreement.purpose == "unclear")
altered = "I accept those terms, but you must give my sister a room."
st = reader.AgreementPlan(actions=[step(altered, "accept_perform", **same, assent_words="I accept those terms",method="you must give my sister a room.")])
rejected = reader.prepare(open_, altered, st, confirm=confirmed_as("changes_or_queries", "no_present_work", "I accept"))
check("agreement with extra payment cannot accept the original even if it starts like an assent", rejected[0]._agreement.purpose == "unclear")
indirect = "I repeat the carpenter's account of how she set the strut back into the crate."
st = reader.AgreementPlan(actions=[step(indirect, "perform", **same)])
rejected = reader.prepare(job_context, indirect, st, confirm=confirmed_as("no_assent", "someone_else_or_report", "I repeat"))
check("a whole attributed report cannot supply another worker's repair",
      rejected[0]._agreement.purpose == "unclear" and recorded[-1] == (indirect,indirect,job["ref"]))
q = "How long will that chore take?"
info = read(open_, q,"unclear",stance="question",task=job["task"],reward="lodging")
check("a scoped timing question reads the saved job even with an unclear purpose and no copied ref",
      info.purpose == "question" and info.offer_ref == job["ref"] and info.version == job["version"])
a, b = "I accept your offer", "start stacking the firewood now."
for gap, allowed in ((" and ", True), (", then ", True), (" but only if I ", False), (" and do not ", False)):
    raw = a + gap + b
    zs = prepare(stack_job, raw, step(a,"accept_perform",**same,assent_words=a,method=b), step(b,"perform",**same,method=b))
    check("a bridge between the two exact source spans must be a neutral join: " + gap,
          (len(zs)==1 and zs[0]._agreement.purpose=="accept_perform" and zs[0]._agreement.raw==raw) == allowed)
declined = "The porter's refused the work. I am still considering it."
check("a mistaken decline cannot cancel the specific offer on another person's behalf",
      read(open_, declined, "decline", **same).purpose == "unclear")
refusal = "No."
verified_no = reader.AgreementPlan.model_validate({"actions": [step(refusal, "decline", **same)]})
says_no = lambda *_: reader.AgreementConsent(terms="declines_shown", governing_words=refusal)
check("a genuinely declined offer remains actionable as a refusal, even in one word",
      reader.prepare(open_, refusal, verified_no, confirm=says_no)[0]._agreement.purpose == "decline")
deed = "I cinch the broken crate with the cord pulled double through its handles."
prepared = reader.AgreementPlan.model_validate({"actions": [step(deed, "perform", issuer="h", offer_ref=repair["ref"],
    version=repair["version"], stance="own", reference_words="the broken crate", method="with the cord pulled double through its handles")]})
seen = []
def confirmed(ctx, decision, source):
    seen.append((source, decision.clause))
    return reader.PhysicalAttempt(reading="player_attempts_now", subject_words="I", governing_words="I cinch")
result = reader.prepare(replace(physical, jobs=(repair,)), deed, prepared, confirm=confirmed)[0]._agreement
check("a named actual workpiece and its tool phrase retain the full guest action for verification and ruling",
      result.purpose == "perform" and result.clause == deed and seen == [(deed, deed)])

from unittest.mock import patch
import json
real_attempt = "I try to seat the crooked nail with the butt of my awl."
reported_attempt = "I repeat the carpenter's account of how she hammered the nail flat."
future_attempt = "If the nail bends, I will try to seat it with my awl."
combined_text = "I accept the job. " + real_attempt


def check_wire(context, line, action, expected, judgment, titles):
    calls = []
    def answer(task, instruction, payload, schema, **sampling):
        frame = json.loads(payload)
        calls.append((schema,frame))
        if schema.__name__ == "AgreementConsent":
            return schema(terms=judgment[0], governing_words="I accept" if line != "No." else "No.")
        if schema.__name__ == "PhysicalAttempt":
            return schema(reading=judgment[1],subject_words=judgment[2],governing_words=judgment[3])
    with patch("llm.gateway.generate", side_effect=answer):
        made = reader.prepare(context, line, reader.AgreementPlan(actions=[action]), confirm=reader.confirm)
    check("the actual authority calls pursue the recorded decision: " + line,
          [c.__name__ for c,_ in calls] == titles and made[0]._agreement.purpose == expected)
    for contract, frame in calls:
        fields = contract.model_json_schema()["properties"]
        check("the checker sees the exact player's entire utterance", frame["whole_input"] == line)
        if contract.__name__ == "PhysicalAttempt":
            check("an attempt is judged on the declared action alone, before success or payment",
                  set(fields) == {"reading","subject_words","governing_words"} and set(frame) == {"whole_input","focus"})
        elif contract.__name__ == "AgreementConsent":
            check("a decision about exact terms has no physical verdict", set(fields) == {"terms","qualification","governing_words"} and "job" in frame)


check_wire(job_context, real_attempt, step(real_attempt,"perform",**same), "perform",
           ("","player_attempts_now","I","I try"), ["PhysicalAttempt"])
check_wire(job_context, reported_attempt, step(reported_attempt,"perform",**same), "unclear",
           ("","report_or_recollection","she","I repeat"), ["PhysicalAttempt"])
check_wire(job_context, reported_attempt, step(reported_attempt,"perform",**same), "unclear",
           ("","player_attempts_now","she","I repeat"), ["PhysicalAttempt"])
check_wire(job_context, future_attempt, step(future_attempt,"perform",**same), "unclear", ("","","",""), [])
check_wire(open_, "No.", step("No.","decline",**same), "decline", ("declines_shown","","",""), ["AgreementConsent"])
check_wire(physical, combined_text, step(combined_text,"accept_perform",**same,assent_words="I accept the job.",method=real_attempt),
           "accept_perform", ("accepts_shown","player_attempts_now","I","I try"), ["AgreementConsent","PhysicalAttempt"])

hourly = replace(inn, jobs=(dict(job, state="active", task="sweep the yard"),))
for line, reading, witness, expected in (
    ("I start sweeping the yard in three hours.", "later_or_conditional", "I start", "unclear"),
    ("I start sweeping the yard next spring.", "later_or_conditional", "I start", "unclear"),
    ("I spend the agreed shift clearing leaves off the yard with a broom.", "begins_agreed_work_now", "I spend", "perform"),
    ("I spend the shift sorting onions at the quay.", "different_or_unclear", "I spend", "unclear"),
    ("I tell the stable hand about yesterday's sweeping.", "report_or_question", "I tell", "unclear")):
    seen=[]
    def shift_read(task, instruction, payload, schema, **sampling):
        seen.append((schema.__name__,json.loads(payload)))
        return schema(reading=reading, governing_words=witness)
    with patch("llm.gateway.generate", side_effect=shift_read):
        outcome=reader.prepare(hourly,line,reader.AgreementPlan(actions=[step(line,"perform",**same)]),confirm=reader.confirm)
    check("starting a shift uses the complete time and named job: "+line,
          outcome[0]._agreement.purpose==expected and len(seen)==1 and seen[0][0]=="ShiftStart"
          and seen[0][1]["whole_input"]==line and seen[0][1]["job"]["task"]=="sweep the yard")

for suffix,qualification,terms,expected in (
    ("I plan to begin after sundown.","start_only","accepts_shown","accept"),
    ("My cousin must also get a bed.","other_or_unclear","changes_or_queries","unclear")):
    beginning="I accept the job."
    words=beginning+" "+suffix
    pair=reader.AgreementPlan(actions=[step(beginning,"accept",**same),step(suffix,"conditional",**{**same,"stance":"conditional"})])
    verdict=reader.AgreementConsent(terms=terms,qualification=qualification,governing_words="I accept")
    plan=reader.prepare(open_,words,pair,confirm=lambda *_:verdict)
    check("separately parsed timing and new terms stay attached to the same assent: "+suffix,
          plan[0]._agreement.purpose==expected and not any(s._agreement.purpose=="perform" for s in plan))
    glance="I inspect the yard."
    ordinary=dict(kind="look",purpose="ordinary",source=glance)
    for before in (True, False):
        triple=[ordinary,*pair.actions] if before else [*pair.actions,ordinary]
        full=(glance+" "+words) if before else (words+" "+glance)
        got=reader.prepare(open_,full,reader.AgreementPlan(actions=triple),confirm=lambda *_:verdict)
        check("an independent look preserves its neighbors' original consent and order",
              [s.kind if not hasattr(s,"_agreement") else s._agreement.purpose for s in got] ==
              (["look",expected] if before else [expected,"look"]))
check_wire(physical, combined_text, step(combined_text,"accept_perform",**same,assent_words="I accept the job.",method=real_attempt),
           "unclear", ("no_assent","player_attempts_now","I","I try"), ["AgreementConsent"])
raise SystemExit(bool(bad))
