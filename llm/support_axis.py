"""Read a support declaration and check a public, engine-priced action independently (c199)."""
import json
import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, ValidationInfo, model_validator

from engine import asked, operation
from llm.gateway import LLMError, generate, tagged
from llm.preview_reader import sections


# (c199) Preserve syntax and separators while letting a reader cite evidence by position.
_TOKENS = re.compile(r"\s*(?:\w+(?:['’]\w+)*|[^\w\s])|\s+\Z")


def spans(source):
    return [[i, match[0]] for i, match in enumerate(_TOKENS.finditer(source))]


def units(source):
    # (c199) The independent check accounts for meaningful slices without retranscribing tokens.
    starts = [start for start, _, _ in sections(source)]
    if not starts:
        return []
    starts[0] = 0
    return [[i, source[start:end]] for i, (start, end) in enumerate(zip(starts, starts[1:] + [len(source)]))]


_READ = """Read the entire player's declaration. Identify the physical intention and the player's commitment independently.
Mechanism is the desired direct causal effect on the visible support. rigid_load_path means a rigid component would bear its load;
tension_binding means tension would secure its load-bearing parts; load_probe means examining or testing its existing capacity.
A physical action serving a different purpose is other even when material is placed or attached. Use none when no physical act is described.
Identify who would perform the physical act: self for the player, other for another person, unspecified if the source leaves that open.
Commitment concerns what the player declares now. act_now is their current deed; ask is a request for information or permission;
quoted_or_delegated reports speech or assigns the act to someone else; conditional depends on unresolved permission, conditions or a later decision;
decline is a refusal or prohibition; unclear leaves the commitment undecided. A purpose is distinct from an unresolved condition.
Means is the personal material chosen for the described method. The pack is only a list of available things.
Independently identify the load the player wants the site to bear: light for a traveler or unloaded carrier,
laden for a heavy load or loaded carrier, unspecified if no load class is requested. Do not infer a load requirement
from the material, mechanism or a passing mention of a carrier.
Describe the intended consequence in your own sentence. Cite zero-based numbered source spans for authority (actor and commitment),
method (operation and purpose), and guard (any relevant restriction). Quotation, negation and timing apply only within their scope.
Give numbers, without copying text. Empty method or guard lists are suitable when there is no corresponding evidence."""

_CHECK = """Decide whether the player's entire original declaration authorizes the projected action now. The projection is
a possibility, not evidence of permission. Identify the actual actor, target or part, intended physical use and purpose.
Check that the possible effects can meet that purpose. Testing, mentioning a method or working on a different object need not
license a lasting change. Consider speech, quotation, delegation, prerequisites, timing, separate deeds and the most plausible
materially less committing reading. Ordinary costs and possible failure can belong to a chosen attempt.
Expense is no_spend if the projection consumes nothing. Use licensed only if the player chose this material for this lasting use
and the proposed debit fits all stated terms. Deliberately installing an owned component may license its ordinary unit without
quoting the price. Availability, temporary use, dismantling another possession or taking extra stock grant no such permission.
A question may authorize repeating previously observed information for free but need not license a fresh paid examination.
Return exactly one coverage value per numbered unit in its original order. Mark chosen for the player's own selected act, including a unit
containing both the act and its lawful purpose. compatible is a supporting purpose or satisfied limit. If ANY part of that unit has
an unmet restriction, another unfulfilled act or disputed meaning, mark unmet, other_deed or disputed respectively.
Only authorize if actor is self, the material expense is permitted, all units fit and the less committing rival is ruled out.
Use withhold for absent authority, unsupported for an incompatible effect or method, unclear for material uncertainty."""


def _field_titles(shape):
    for prop in shape.get("properties", {}).values():
        prop.pop("title", None)


class _Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


Index = Annotated[int, Field(ge=0)]


def _indices(groups, info):
    parts = (info.context or {}).get("spans")
    for group in groups:
        if len(set(group)) != len(group):
            raise ValueError("repeated source index")
        if parts is not None and any(i >= len(parts) or not parts[i][1].strip() for i in group):
            raise ValueError("invalid source evidence")


class Reading(_Contract):
    model_config = ConfigDict(title="SupportAxisReading", populate_by_name=True, json_schema_extra=_field_titles)
    mechanism: Literal["rigid_load_path", "tension_binding", "load_probe", "other", "none"]
    actor: Literal["self", "other", "unspecified"]
    commitment: Literal["act_now", "ask", "quoted_or_delegated", "conditional", "decline", "unclear"]
    means: Literal["planks", "rope", "none"]
    required_load: Literal["unspecified", "light", "laden"]
    consequence: str = Field(alias="intended_consequence", min_length=1)
    authority: list[Index]
    method: list[Index]
    guard: list[Index]

    @model_validator(mode="after")
    def checked(self, info: ValidationInfo):
        if not self.authority or not self.consequence.strip():
            raise ValueError("missing authority evidence or intended consequence")
        _indices((self.authority, self.method, self.guard), info)
        return self


Coverage = Literal["chosen", "compatible", "unmet", "other_deed", "disputed"]


class Authorization(_Contract):
    model_config = ConfigDict(title="SupportAxisAuthorization")
    verdict: Literal["authorize", "withhold", "unsupported", "unclear"]
    actor: Literal["self", "other", "unclear"]
    expense: Literal["licensed", "no_spend", "unlicensed", "unclear"]
    rival: Literal["ruled_out", "plausible", "unclear"]
    coverage: list[Coverage]

    @model_validator(mode="after")
    def checked(self, info: ValidationInfo):
        if self.verdict == "authorize":
            roles = set(self.coverage)
            cost = (info.context or {}).get("quantity")
            if (cost is None or self.expense != ("licensed" if cost else "no_spend") or self.actor != "self"
                    or self.rival != "ruled_out" or "chosen" not in roles or not roles <= {"chosen", "compatible"}):
                raise ValueError("the charge, actor, rival or source unit remains unsettled")
        return self


def _authorization_contract(count):
    # (c199) Source position gives each unit one assessment, including a chosen deed that states its purpose.
    class CompleteAuthorization(Authorization):
        coverage: list[Coverage] = Field(min_length=count, max_length=count)

    return CompleteAuthorization


def _request(stage, system, payload, schema):
    if operation.current() and not asked.wanted("interpret_action"):
        return None
    try:
        with tagged(support_reader=stage):
            return generate("interpret_action", system, json.dumps(payload, ensure_ascii=False, separators=(",", ":")), schema,
                            temperature=0, retries=0, max_tokens=512,
                            validation_context={"spans": payload.get("spans"), "quantity": payload.get("projection", {}).get("quantity")},
                            outside=True)
    except (LLMError, ValidationError):
        return None


def _public_scene(scene):
    name, aliases, materials = scene.get("name"), scene.get("aliases"), scene.get("materials")
    if (not isinstance(name, str) or not name.strip() or not isinstance(aliases, (tuple, list))
            or not all(isinstance(a, str) for a in aliases) or not isinstance(materials, (tuple, list))
            or not all(isinstance(row, dict) and isinstance(row.get("name"), str) for row in materials)):
        return None
    return {"visible_subject": name, "also_called": list(aliases), "materials_in_your_pack": [row["name"] for row in materials]}


def read(source, scene) -> Reading | None:
    public = _public_scene(scene)
    if not public or not source.strip():
        return None
    return _request("axis_declaration", _READ, {"scene": public, "source": source, "spans": spans(source)}, Reading)


def _public_projection(scene, proposal):
    keys = ("actor", "site", "material", "quantity", "minutes", "effects", "risk")
    if not isinstance(proposal, dict) or not all(key in proposal for key in keys):
        return None
    public = {key: proposal[key] for key in keys}
    if (not all(isinstance(public[k], str) for k in ("actor", "site", "material", "risk"))
            or not public["actor"].strip() or public["site"] != scene["name"]):
        return None
    if "available" in proposal:
        public["available"] = proposal["available"]
    if any(type(public[k]) != int or public[k] < 0 for k in ("quantity", "minutes", "available") if k in public):
        return None
    material = public["material"]
    if ((material and material not in {row["name"] for row in scene["materials"]})
            or (public["quantity"] and not material) or ("available" in public and public["quantity"] > public["available"])):
        return None
    effects = public["effects"]
    return public if isinstance(effects, list) and effects and all(isinstance(e, str) and e.strip() for e in effects) else None


def authorize(source, scene, projection) -> bool | None:
    public = _public_projection(scene, projection)
    if not source.strip() or public is None:
        return None
    pieces = units(source)
    answer = _request("axis_authority", _CHECK, {"source": source, "units": pieces, "projection": public},
                      _authorization_contract(len(pieces)))
    if answer is None or answer.verdict == "unclear":
        return None
    return answer.verdict == "authorize"
