"""GodSpeed CEP-0008 profile validation (reference implementation).

Schema validation uses the generated profile schemas under
``schemas/profiles/godspeed``. The checks here cover what a schema cannot:
recomputing the DomainForge identity digest, keeping a lineage in one pinned
world, and rejecting a world transition that does not move anywhere.

The ``world_ref`` grammar is defined by DomainForge. This module never parses
it; it only compares the digest suffix against a recomputed identity digest.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable
from pathlib import Path
from typing import TYPE_CHECKING

from cep.io import load_json
from cep.json_types import JsonObject
from cep.paths import SCHEMAS_DIR
from cep.schema_profile import SchemaProfile, as_object, as_string
from cep.schema_value import validate_value

if TYPE_CHECKING:
    from pydantic import JsonValue

PROFILE_DIR = SCHEMAS_DIR / "profiles" / "godspeed"
PROFILES = (
    "semantic_snapshot",
    "context_bundle",
    "authority_request",
    "authority_decision",
    "execution_trace",
    "evidence_packet",
    "settlement_packet",
    "semantic_trace",
)
IDENTITY_NS = "domainforge.identity"
CHAIN_NS = "godspeed.work_chain"
# The order of the stages, and whose definitions each one is read by.
STAGES = (
    ("goal", "domainforge"),
    ("rules", "sea-forge"),
    ("work", "realitytrace"),
    ("evidence", "cep"),
    ("kept", "cognate"),
)


def _canonical_json(value: JsonValue) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def identity_digest(identity: JsonObject) -> str:
    """sha256 over canonical JSON of the DomainModelIdentity fields."""
    return "sha256:" + hashlib.sha256(_canonical_json(identity).encode("utf-8")).hexdigest()


def profile_schema_path(profile: str) -> Path:
    if profile not in PROFILES:
        msg = f"unknown GodSpeed profile: {profile}"
        raise ValueError(msg)
    return PROFILE_DIR / f"{profile}.v1.schema.json"


def validate_profile(envelope: JsonValue, profile: str) -> list[str]:
    """Schema errors for `envelope` against one profile (empty means valid)."""
    path = profile_schema_path(profile)
    return validate_value(envelope, SchemaProfile(schema=load_json(path), root=path.parent), "$")


def world_ref_of(envelope: JsonObject) -> str | None:
    scope = as_object(envelope.get("scope"))
    return as_string(scope.get("world_ref")) if scope else None


def verify_semantics(envelope: JsonObject, profile: str) -> list[str]:
    """Checks beyond the schema. Empty means the envelope's claims hold."""
    errors: list[str] = []
    declared = _profile_declared(envelope)
    if declared != f"godspeed.{profile}":
        errors.append(f"declared profile {declared!r} does not match {profile!r}")
    if profile == "semantic_snapshot":
        errors.extend(_verify_snapshot(envelope))
    if profile == "semantic_trace":
        errors.extend(_verify_work_chain(envelope))
    return errors


def _profile_declared(envelope: JsonObject) -> str | None:
    ext = as_object(envelope.get("extensions"))
    decl = as_object(ext.get("cep.profile")) if ext else None
    return as_string(decl.get("profile_id")) if decl else None


def _model_flagged_invalid(envelope: JsonObject) -> bool:
    ext = as_object(envelope.get("extensions"))
    block = as_object(ext.get("domainforge")) if ext else None
    return block is not None and block.get("model_validation_status") == "invalid"


def _verify_snapshot(envelope: JsonObject) -> list[str]:
    world_ref = world_ref_of(envelope)
    if _model_flagged_invalid(envelope):
        if world_ref is not None:
            return ["an invalid semantic world must not carry a world_ref"]
        return []
    if world_ref is None:
        return ["a valid semantic snapshot must pin a world_ref"]

    ext = as_object(envelope.get("extensions"))
    block = as_object(ext.get(IDENTITY_NS)) if ext else None
    if block is None:
        return [f"missing extensions[{IDENTITY_NS!r}]"]
    identity = as_object(block.get("domain_model_identity"))
    if identity is None:
        return ["missing domain_model_identity"]

    errors: list[str] = []
    recomputed = identity_digest(identity)
    if not world_ref.endswith("@" + recomputed):
        errors.append(
            f"world_ref digest does not match the recomputed identity digest {recomputed}"
        )
    closure = identity.get("semantic_closure_hash")
    if block.get("semantic_closure_hash") != closure:
        errors.append(
            "semantic_closure_hash differs from domain_model_identity.semantic_closure_hash"
        )
    integrity = as_object(envelope.get("integrity"))
    if integrity is not None and integrity.get("semantic_hash") != closure:
        errors.append(
            "integrity.semantic_hash differs from domain_model_identity.semantic_closure_hash"
        )
    return errors


def stage_digest(previous: str, stage: JsonObject) -> str:
    """Covers a stage and, through `previous`, every stage before it."""
    body: JsonObject = {k: v for k, v in stage.items() if k != "digest"}
    return identity_digest({"previous": previous, "stage": body})


def work_digest(work_ref: str) -> str:
    """What the first stage is chained to."""
    return identity_digest({"work_ref": work_ref})


def _objects(value: JsonValue) -> list[JsonObject]:
    return (
        [o for o in (as_object(v) for v in value) if o is not None]
        if isinstance(value, list)
        else []
    )


def _verify_work_chain(envelope: JsonObject) -> list[str]:
    ext = as_object(envelope.get("extensions"))
    chain = as_object(ext.get(CHAIN_NS)) if ext else None
    if chain is None:
        return [f"missing extensions[{CHAIN_NS!r}]"]
    stages = _objects(chain.get("stages"))
    if tuple((s.get("stage"), s.get("meaning_owner")) for s in stages) != STAGES:
        return ["the stages must be goal, rules, work, evidence, kept, each with its owner"]
    return [
        *_chain_digests(chain, stages),
        *_chain_states(chain, stages),
        *_chain_authority(chain, stages),
        *_chain_kept(stages),
    ]


def _chain_digests(chain: JsonObject, stages: list[JsonObject]) -> list[str]:
    errors: list[str] = []
    above = work_digest(str(chain.get("work_ref")))
    for stage in stages:
        if stage.get("digest") != stage_digest(above, stage):
            errors.append(f"stage {stage.get('stage')}: digest does not cover what it says")
        above = str(stage.get("digest"))
    return errors


def _chain_states(chain: JsonObject, stages: list[JsonObject]) -> list[str]:
    errors: list[str] = []
    for stage in stages:
        name = stage.get("stage")
        if stage.get("state") != "holds":
            continue
        if stage.get("missing"):
            errors.append(f"stage {name}: holds while something is missing")
        if name != "kept" and not _objects(stage.get("refs")):
            errors.append(f"stage {name}: holds without naming a record")
        if any("withheld" in ref for ref in _objects(stage.get("refs"))):
            errors.append(f"stage {name}: holds on a withheld record")
    first = next(
        (s for state in ("broken", "open") for s in stages if s.get("state") == state),
        None,
    )
    if chain.get("state") != (first.get("state") if first else "holds"):
        errors.append("the overall state is not that of the stages")
    if chain.get("stops_at") != (first.get("stage") if first else None):
        errors.append("stops_at is not the first stage that does not hold")
    return errors


def _chain_authority(chain: JsonObject, stages: list[JsonObject]) -> list[str]:
    known = {str(a.get("authority_ref")): a for a in _objects(chain.get("authorities"))}
    ended = {k for k, a in known.items() if a.get("state") in ("revoked", "expired")}
    errors = [
        f"authority {k}: ended without saying when"
        for k in sorted(ended)
        if "ended_at" not in known[k]
    ]
    for listed, key in (("authorities", "authority_ref"), ("effects", "effect_ref")):
        names = [str(o.get(key)) for o in _objects(chain.get(listed))]
        errors.extend(
            f"{listed}: {n} is listed twice" for n in sorted(set(names)) if names.count(n) > 1
        )
    for ref in (r for stage in stages for r in _objects(stage.get("refs"))):
        under = as_string(ref.get("authority_ref"))
        if under is None:
            continue
        if under not in known:
            errors.append(f"record {ref.get('ref')}: unknown authority")
        elif under in ended and "withheld" not in ref:
            errors.append(f"record {ref.get('ref')}: still visible under ended authority")
    effects = _objects(chain.get("effects"))
    for effect in effects:
        under = str(effect.get("authority_ref"))
        errors.extend(
            f"effect {effect.get('effect_ref')}: {problem}"
            for problem in _effect_problems(effect, known.get(under), ended=under in ended)
        )
    unsettled = any(e.get("state") in ("pending", "unknown") for e in effects)
    if unsettled and stages[2].get("state") == "holds":
        errors.append("stage work: holds while an effect is not settled")
    return errors


def _effect_problems(effect: JsonObject, authority: JsonObject | None, *, ended: bool) -> list[str]:
    if authority is None:
        return ["unknown authority"]
    problems: list[str] = []
    committed = effect.get("state") == "committed"
    at, end = as_string(effect.get("committed_at")), as_string(authority.get("ended_at"))
    if committed and at is None:
        problems.append("committed without saying when")
    if ended and effect.get("state") == "pending":
        problems.append("still pending under ended authority")
    if ended and committed and at is not None and end is not None and at >= end:
        problems.append("committed after its authority ended")
    return problems


def _chain_kept(stages: list[JsonObject]) -> list[str]:
    evidence, kept = stages[3], stages[4]
    if kept.get("state") != "holds":
        return []
    refs = _objects(kept.get("refs"))
    if not refs:
        return ["stage kept: holds with nothing kept"]
    errors: list[str] = []
    if any(ref.get("rests_on") != evidence.get("digest") for ref in refs):
        errors.append("stage kept: rests on other evidence")
    if any(s.get("state") != "holds" for s in stages[:4]):
        errors.append("stage kept: holds on a chain that does not")
    return errors


def check_world_consistency(envelopes: Iterable[JsonObject]) -> list[str]:
    """A lineage must stay in one pinned world; a move needs an explicit transition."""
    pinned: dict[str, str] = {}
    for env in envelopes:
        ref = world_ref_of(env)
        if ref is None:
            return [f"envelope {env.get('envelope_id')!r} pins no world_ref"]
        pinned[str(env.get("envelope_id"))] = ref
    if len(set(pinned.values())) > 1:
        detail = ", ".join(f"{k}={v}" for k, v in pinned.items())
        return [f"lineage spans more than one world without an explicit transition: {detail}"]
    return []


def validate_world_transition(record: JsonValue) -> list[str]:
    path = PROFILE_DIR / "world-transition.v1.schema.json"
    errors = validate_value(record, SchemaProfile(schema=load_json(path), root=path.parent), "$")
    obj = as_object(record)
    if (
        not errors
        and obj is not None
        and obj.get("source_world_ref") == obj.get("target_world_ref")
    ):
        errors.append("source_world_ref and target_world_ref must differ")
    return errors
