#!/usr/bin/env python3
"""Generate the shared GodSpeed profile conformance corpus.

The corpus under schemas/fixtures/godspeed/ is consumed by the Python, Rust
and TypeScript validators, so all three are tested against the same bytes.
Digests come from the vendored DomainForge reference implementation.

    python tools/generate_godspeed_fixtures.py          # write corpus
    python tools/generate_godspeed_fixtures.py --check  # fail on drift
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import sys
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "schemas" / "fixtures" / "godspeed"
REF_PATH = ROOT / "schemas" / "vendored" / "world_ref" / "world_ref_reference.py"
VECTORS_PATH = ROOT / "schemas" / "vendored" / "world_ref" / "golden-vectors.json"

spec = importlib.util.spec_from_file_location("world_ref_reference", REF_PATH)
ref = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
spec.loader.exec_module(ref)  # type: ignore[union-attr]

VECTORS = {v["case"]: v for v in json.loads(VECTORS_PATH.read_text(encoding="utf-8"))["valid"]}
WORLD_A = VECTORS["minimal"]  # name godspeed-corporate
WORLD_B = VECTORS["semantic-change"]
NOW = "2026-10-04T12:00:00Z"
PROFILE_VERSION = "1.0.0"
HASH_X = "sha256:" + "ab" * 32


def envelope(kind: str, world: dict | None, **sections: object) -> dict:
    scope: dict = {"evaluation_context": f"godspeed-{kind}"}
    if world is not None:
        scope["world_ref"] = world["world_ref"]
        scope["world_alias"] = "world:corporate"
        scope["world_label"] = "GodSpeed Corporate World"
    env: dict = {
        "envelope_id": f"env-{kind}-0001",
        "cep_version": "1.0.0",
        "envelope_version": "1.0",
        "envelope_kind": kind,
        "created_at": NOW,
        "created_by": "godspeed-fixture-writer",
        "scope": scope,
        "boundary_record": {
            "scope": f"{kind} fixture",
            "included_sections": sorted(sections),
            "excluded_sections": [],
            "known_omissions": ["fixture content is illustrative"],
            "unknowns": [],
            "redactions": [],
            "compression_notes": [],
            "out_of_scope_entities": [],
            "classification": "test",
            "limitations": [],
        },
        "completeness_status": "partial",
        "omission_status": "marked",
        "provenance_refs": [f"prov-{kind}-0001"],
        "validation_status": "valid",
        "lineage_refs": [],
        "provenance": [
            {
                "provenance_id": f"prov-{kind}-0001",
                "source_system_refs": ["godspeed-fixtures"],
                "producer_refs": ["godspeed-fixture-writer"],
                "production_method": "fixture",
                "created_at": NOW,
            }
        ],
    }
    env.update(sections)
    return env


def profile_ext(kind: str, **extra: object) -> dict:
    ext: dict = {
        "cep.profile": {
            "profile_id": f"godspeed.{kind}",
            "profile_version": PROFILE_VERSION,
        }
    }
    ext.update(extra)
    return ext


def references() -> list[dict]:
    return [
        {
            "ref_id": "ref-resource-0001",
            "ref_type": "artifact_id",
            "target_uri_or_id": "artifact:report-0001",
            "availability_status": "available",
            "integrity_status": "verifiable",
        }
    ]


def transformation() -> list[dict]:
    return [
        {
            "transformation_id": "tr-op-0001",
            "transformation_type": "capability_invocation",
        }
    ]


def context_bundle(world: dict, level: str = "complete") -> dict:
    sections: dict = {}
    if level != "none":
        sections["references"] = references()
    else:
        sections["questions"] = [
            {"question_id": "q-ctx-0001", "question_form": "What context applies to wr-0001?"}
        ]
    env = envelope("context_bundle", world, **sections)
    env["completeness_status"] = {
        "complete": "complete_for_context",
        "partial": "partial",
        "none": "minimal",
    }[level]
    if level != "complete":
        env["omissions"] = [
            {
                "omission_id": "om-0001",
                "omission_type": "retrieval_limit",
                "description": "results beyond the retrieval limit were not returned",
                "reason": "retrieval_limit",
            }
        ]
    env["extensions"] = profile_ext(
        "context_bundle",
        **{
            "godspeed.context_bundle": {
                "work_request_ref": "wr-0001",
                "retrieval_completeness": level,
            }
        },
    )
    return env


def authority_ctx() -> list[dict]:
    return [{"authority_id": "auth-0001", "subject_actor_ref": "actor:agent-7"}]


def snapshot_valid(world: dict) -> dict:
    ident = world["identity"]
    env = envelope(
        "semantic_snapshot",
        world,
        references=references(),
        representations=[
            {
                "representation_id": "rep-d-0001",
                "representation_kind": "canonical_semantic_representation",
                "representation_type": "domainforge-semantic-envelope/v1",
                "content_hash": ident["content_hash"],
            }
        ],
        integrity={
            "content_hash": ident["content_hash"],
            "semantic_hash": ident["semantic_closure_hash"],
        },
    )
    env["extensions"] = profile_ext(
        "semantic_snapshot",
        **{
            "domainforge.identity": {
                "domain_model_identity": ident,
                "semantic_closure_hash": ident["semantic_closure_hash"],
            }
        },
    )
    return env


def snapshot_invalid_world() -> dict:
    env = envelope(
        "semantic_snapshot",
        None,
        references=references(),
        omissions=[
            {
                "omission_id": "om-0001",
                "omission_type": "canonical_representation_D",
                "reason": "model failed validation; no canonical representation exists",
            }
        ],
    )
    env["completeness_status"] = "incomplete_for_declared_state"
    env["extensions"] = profile_ext(
        "semantic_snapshot",
        domainforge={
            "model_validation_status": "invalid",
            "diagnostics": ["APP001: declared model failed validation"],
        },
    )
    return env


def authority_request(world: dict) -> dict:
    env = envelope(
        "authority_request",
        world,
        transformations=transformation(),
        authority=authority_ctx(),
        references=references(),
        states=[{"state_id": "st-0001", "state_type": "declared_state", "subject_ref": "run:0001"}],
    )
    env["extensions"] = profile_ext(
        "authority_request",
        **{
            "godspeed.authority_request": {
                "operation_id": "op-0001",
                "correlation_id": "corr-0001",
                "causation_id": "cause-0001",
            }
        },
    )
    return env


def authority_decision(world: dict, decision: str, **ext: object) -> dict:
    sections: dict = {
        "transformations": transformation(),
        "authority": authority_ctx(),
    }
    if decision in ("constrained_allow", "boundary", "degraded"):
        sections["constraints"] = [
            {"constraint_id": "con-0001", "constraint_type": "rate_limit", "description": "10/min"}
        ]
    env = envelope("authority_decision", world, **sections)
    env["lineage_refs"] = ["env-authority_request-0001"]
    body: dict = {
        "decision": decision,
        "operation_id": "op-0001",
        "request_ref": "env-authority_request-0001",
    }
    body.update(ext)
    env["extensions"] = profile_ext("authority_decision", **{"godspeed.authority_decision": body})
    return env


def execution_trace(world: dict) -> dict:
    env = envelope(
        "execution_trace",
        world,
        transformations=transformation(),
        observations=[{"observation_id": "obs-0001", "method": "process-exit-code"}],
    )
    env["lineage_refs"] = ["env-authority_decision-0001"]
    env["extensions"] = profile_ext(
        "execution_trace",
        **{
            "godspeed.execution_trace": {
                "operation_id": "op-0001",
                "authority_decision_ref": "env-authority_decision-0001",
                "correlation_id": "corr-0001",
            }
        },
    )
    return env


def evidence_packet(world: dict) -> dict:
    env = envelope(
        "evidence_packet",
        world,
        questions=[
            {"question_id": "q-0001", "question_form": "Did the artifact reach the expected state?"}
        ],
        evidence=[
            {
                "evidence_id": "ev-0001",
                "evidence_type": "observed_state_comparison",
                "question_ref": "q-0001",
                "target_entity_ref": "artifact:report-0001",
            }
        ],
    )
    env["lineage_refs"] = ["env-execution_trace-0001"]
    env["extensions"] = profile_ext(
        "evidence_packet", **{"godspeed.evidence_packet": {"operation_id": "op-0001"}}
    )
    return env


def settlement_packet(world: dict) -> dict:
    env = envelope(
        "settlement_packet",
        world,
        questions=[
            {"question_id": "q-0001", "question_form": "Did the artifact reach the expected state?"}
        ],
        evidence=[
            {
                "evidence_id": "ev-0001",
                "evidence_type": "observed_state_comparison",
                "question_ref": "q-0001",
                "target_entity_ref": "artifact:report-0001",
            }
        ],
        settlements=[
            {
                "settlement_id": "set-0001",
                "settlement_status": "settled",
                "transformation_ref": "tr-op-0001",
                "question_ref": "q-0001",
                "threshold_basis": "expected state equals observed state",
            }
        ],
    )
    env["lineage_refs"] = ["env-evidence_packet-0001"]
    env["extensions"] = profile_ext(
        "settlement_packet", **{"godspeed.settlement_packet": {"operation_id": "op-0001"}}
    )
    return env


# ---- five-stage work chain (semantic_trace) ----
CHAIN_NS = "godspeed.work_chain"
RUN = "authority:run-0001"
STAGES = [
    ("goal", "domainforge", "cognate-workbench", "One way to tell that it is done."),
    ("rules", "sea-forge", "sea-forge", "Both steps were put to the rules."),
    ("work", "realitytrace", "realitytrace", "Two steps on record, each with how it ended."),
    ("evidence", "cep", "cognate-workbench", "What was asked for is borne out by the record."),
    ("kept", "cognate", "cognate-workbench", "One thing was kept, on exactly this evidence."),
]


def sha(value: object) -> str:
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def seal(chain: dict) -> dict:
    """Chain every stage to the ones before it. A kept record rests on the evidence stage."""
    above = sha({"work_ref": chain["work_ref"]})
    for stage in chain["stages"]:
        for r in stage["refs"]:
            if r.get("rests_on") == "evidence":
                r["rests_on"] = above
        body = {k: v for k, v in stage.items() if k != "digest"}
        above = stage["digest"] = sha({"previous": above, "stage": body})
    return chain


def work_chain() -> dict:
    stages = []
    for name, owner, holder, words in STAGES:
        record = {"ref": f"record:{name}-0001", "held_by": holder, "record_digest": HASH_X}
        if name in ("work", "evidence"):
            record["authority_ref"] = RUN
        if name == "kept":
            record["rests_on"] = "evidence"
        stages.append(
            {
                "stage": name,
                "meaning_owner": owner,
                "state": "holds",
                "words": words,
                "missing": [],
                "refs": [record],
            }
        )
    return {
        "work_ref": "assignment:0001",
        "judged_at": "2026-10-04T12:00:00.000Z",
        "state": "holds",
        "stages": stages,
        "authorities": [{"authority_ref": RUN, "held_by": "sea-forge", "state": "in_force"}],
        "effects": [
            {
                "effect_ref": "effect:edit-0001",
                "authority_ref": RUN,
                "state": "committed",
                "committed_at": "2026-10-04T11:00:00.000Z",
            }
        ],
    }


def open_chain() -> dict:
    """Work that is still going on: one effect waits, so nothing after it can hold either."""
    c = work_chain()
    waits = {"effect_ref": "effect:edit-0002", "authority_ref": RUN, "state": "pending"}
    c["effects"].append(waits)
    c["state"], c["stops_at"] = "open", "work"
    for name, words in (
        ("work", "It is still going on."),
        ("evidence", "Nothing on record shows that it holds."),
        ("kept", "Nothing has been kept from it for next time."),
    ):
        stage = next(s for s in c["stages"] if s["stage"] == name)
        stage["state"], stage["words"] = "open", words
        if name != "work":
            stage["refs"] = []
    return c


def revoked_chain() -> dict:
    """The run lost its authority at 11:30. What it did before stays on record as done; what
    waited will not happen; and what was visible through it no longer is, also from before."""
    c = open_chain()
    ends = "2026-10-04T11:30:00.000Z"
    c["authorities"][0].update(state="revoked", ended_at=ends)
    c["effects"][1]["state"] = "void"
    work = c["stages"][2]
    work["state"], work["words"] = "broken", "It was stopped before it ended."
    work["refs"] = [
        {
            "ref": "record:work-0001",
            "held_by": "realitytrace",
            "authority_ref": RUN,
            "withheld": "authority_revoked",
        }
    ]
    c["state"] = "broken"
    return c


def semantic_trace(chain: dict, *, sealed: bool = False) -> dict:
    env = envelope(
        "semantic_trace",
        WORLD_A,
        questions=[
            {
                "question_id": "q-chain-0001",
                "question_form": "Does this work hold from its goal to what was kept?",
            }
        ],
    )
    chain = chain if sealed else seal(chain)
    env["extensions"] = profile_ext("semantic_trace", **{CHAIN_NS: chain})
    return env


def chain_mutation(make: Callable[[], dict], fn: Callable[[dict], None]) -> dict:
    """A chain that says something it may not, with digests that do match what it says."""
    c = make()
    fn(c)
    return semantic_trace(c)


def after_sealing(fn: Callable[[dict], None]) -> dict:
    c = seal(work_chain())
    fn(c)
    return semantic_trace(c, sealed=True)


CHAIN_INVALID: list[tuple[str, dict, str | None]] = [
    ("four-stages", chain_mutation(work_chain, lambda c: c["stages"].pop()), None),
    (
        "withheld-with-digest",
        chain_mutation(
            revoked_chain,
            lambda c: c["stages"][2]["refs"][0].update(record_digest=HASH_X),
        ),
        None,
    ),
    (
        "copies-a-record",
        chain_mutation(work_chain, lambda c: c["stages"][2]["refs"][0].update(content="text")),
        None,
    ),
    (
        "impossible-time",
        chain_mutation(
            work_chain,
            lambda c: c["effects"][0].update(committed_at="2026-10-04T10:99:00.000Z"),
        ),
        None,
    ),
    (
        "time-without-milliseconds",
        chain_mutation(work_chain, lambda c: c.update(judged_at="2026-10-04T12:00:00Z")),
        None,
    ),
]


def names_nothing(c: dict) -> None:
    c["stages"][1]["refs"] = []


def in_force_as_well(c: dict) -> None:
    over = {**c["authorities"][0], "state": "revoked", "ended_at": "2026-10-04T11:00:00.000Z"}
    c["authorities"].insert(0, over)


def swap_owner(c: dict) -> None:
    c["stages"][1]["meaning_owner"] = "cognate"


def swap_order(c: dict) -> None:
    c["stages"][0], c["stages"][1] = c["stages"][1], c["stages"][0]


def other_evidence(c: dict) -> None:
    c["stages"][4]["refs"][0]["rests_on"] = HASH_X


def late_commit(c: dict) -> None:
    c["effects"][0]["committed_at"] = "2026-10-04T11:30:00.000Z"


def visible_again(c: dict) -> None:
    ref = c["stages"][2]["refs"][0]
    del ref["withheld"]


def holds_withheld(c: dict) -> None:
    c["stages"][2].update(state="holds", words="Every step is on record.")
    c["effects"] = []
    c.update(state="open", stops_at="evidence")


def pending_holds(c: dict) -> None:
    c["stages"][2].update(state="holds")
    c.update(state="open", stops_at="evidence")


def kept_too_early(c: dict) -> None:
    c["stages"][4].update(state="holds")
    c["stages"][4]["refs"] = [
        {"ref": "record:kept-0001", "held_by": "cognate-workbench", "rests_on": "evidence"}
    ]


CHAIN_INVALID_SEMANTIC: list[tuple[str, dict, str]] = [
    ("holds-naming-nothing", chain_mutation(work_chain, names_nothing), "without naming a record"),
    ("authority-listed-twice", chain_mutation(work_chain, in_force_as_well), "listed twice"),
    ("words-changed", after_sealing(lambda c: c["stages"][1].update(words="x")), "digest"),
    ("wrong-owner", chain_mutation(work_chain, swap_owner), "each with its owner"),
    ("wrong-order", chain_mutation(work_chain, swap_order), "each with its owner"),
    (
        "says-it-holds",
        chain_mutation(open_chain, lambda c: (c.update(state="holds"), c.pop("stops_at"))[0]),
        "overall state",
    ),
    (
        "stops-elsewhere",
        chain_mutation(open_chain, lambda c: c.update(stops_at="kept")),
        "stops_at",
    ),
    (
        "holds-while-missing",
        chain_mutation(work_chain, lambda c: c["stages"][2]["missing"].append("A step")),
        "something is missing",
    ),
    ("holds-on-withheld", chain_mutation(revoked_chain, holds_withheld), "withheld record"),
    ("visible-after-revocation", chain_mutation(revoked_chain, visible_again), "still visible"),
    (
        "pending-after-revocation",
        chain_mutation(revoked_chain, lambda c: c["effects"][1].update(state="pending")),
        "still pending",
    ),
    ("committed-after-revocation", chain_mutation(revoked_chain, late_commit), "after its"),
    (
        "revoked-without-a-time",
        chain_mutation(revoked_chain, lambda c: c["authorities"][0].pop("ended_at")),
        "without saying when",
    ),
    (
        "unknown-authority",
        chain_mutation(work_chain, lambda c: c.update(authorities=[])),
        "unknown authority",
    ),
    ("holds-while-pending", chain_mutation(open_chain, pending_holds), "not settled"),
    ("kept-on-other-evidence", chain_mutation(work_chain, other_evidence), "other evidence"),
    ("kept-before-it-holds", chain_mutation(open_chain, kept_too_early), "does not"),
    (
        "kept-nothing",
        chain_mutation(work_chain, lambda c: c["stages"][4].update(refs=[])),
        "nothing kept",
    ),
]


def mutate(env: dict, fn: Callable[[dict], None]) -> dict:
    out = copy.deepcopy(env)
    fn(out)
    return out


def build() -> tuple[dict[str, dict], list[dict]]:  # noqa: PLR0915 - one case list, kept flat
    """Return (files by relative name, manifest entries)."""
    files: dict[str, dict] = {}
    manifest: list[dict] = []

    def add(  # noqa: PLR0913 - keyword-only case descriptor
        name: str,
        profile: str,
        env: dict,
        *,
        schema: str,
        semantic: str = "ok",
        schema_error: str | None = None,
        semantic_error: str | None = None,
    ) -> None:
        files[name] = env
        entry: dict = {"file": name, "profile": profile, "schema": schema, "semantic": semantic}
        if schema_error:
            entry["schema_error_contains"] = schema_error
        if semantic_error:
            entry["semantic_error_contains"] = semantic_error
        manifest.append(entry)

    snap = snapshot_valid(WORLD_A)
    add("valid/semantic_snapshot.json", "semantic_snapshot", snap, schema="valid")
    add(
        "valid/semantic_snapshot-invalid-world.json",
        "semantic_snapshot",
        snapshot_invalid_world(),
        schema="valid",
    )
    req = authority_request(WORLD_A)
    add("valid/authority_request.json", "authority_request", req, schema="valid")
    add(
        "valid/authority_decision-allow.json",
        "authority_decision",
        authority_decision(WORLD_A, "allow"),
        schema="valid",
    )
    add(
        "valid/authority_decision-deny.json",
        "authority_decision",
        authority_decision(WORLD_A, "deny"),
        schema="valid",
    )
    add(
        "valid/authority_decision-escalate.json",
        "authority_decision",
        authority_decision(WORLD_A, "escalate"),
        schema="valid",
    )
    add(
        "valid/authority_decision-unknown.json",
        "authority_decision",
        authority_decision(WORLD_A, "unknown"),
        schema="valid",
    )
    add(
        "valid/authority_decision-constrained_allow.json",
        "authority_decision",
        authority_decision(WORLD_A, "constrained_allow", policy_basis=["policy:rate-limit-v2"]),
        schema="valid",
    )
    add(
        "valid/authority_decision-boundary.json",
        "authority_decision",
        authority_decision(WORLD_A, "boundary", policy_basis=["policy:boundary-v1"]),
        schema="valid",
    )
    add(
        "valid/authority_decision-degraded.json",
        "authority_decision",
        authority_decision(
            WORLD_A,
            "degraded",
            policy_basis=["policy:degraded-v1"],
            compensating_controls=["control:human-review"],
        ),
        schema="valid",
    )
    add("valid/context_bundle.json", "context_bundle", context_bundle(WORLD_A), schema="valid")
    add(
        "valid/context_bundle-partial.json",
        "context_bundle",
        context_bundle(WORLD_A, "partial"),
        schema="valid",
    )
    add(
        "valid/context_bundle-none.json",
        "context_bundle",
        context_bundle(WORLD_A, "none"),
        schema="valid",
    )
    add("valid/execution_trace.json", "execution_trace", execution_trace(WORLD_A), schema="valid")
    add("valid/evidence_packet.json", "evidence_packet", evidence_packet(WORLD_A), schema="valid")
    add(
        "valid/settlement_packet.json",
        "settlement_packet",
        settlement_packet(WORLD_A),
        schema="valid",
    )

    # ---- schema-invalid ----
    def drop_world(e: dict) -> None:
        del e["scope"]["world_ref"]

    add(
        "invalid/semantic_snapshot-missing-world_ref.json",
        "semantic_snapshot",
        mutate(snap, drop_world),
        schema="invalid",
        schema_error="anyOf",
    )
    add(
        "invalid/semantic_snapshot-alias-as-world_ref.json",
        "semantic_snapshot",
        mutate(snap, lambda e: e["scope"].__setitem__("world_ref", "world:godspeed-corporate")),
        schema="invalid",
        schema_error="anyOf",
    )
    add(
        "invalid/semantic_snapshot-uppercase-digest.json",
        "semantic_snapshot",
        mutate(
            snap,
            lambda e: e["scope"].__setitem__(
                "world_ref", "world:godspeed-corporate@sha256:" + "A" * 64
            ),
        ),
        schema="invalid",
        schema_error="anyOf",
    )
    add(
        "invalid/semantic_snapshot-missing-identity.json",
        "semantic_snapshot",
        mutate(snap, lambda e: e["extensions"].pop("domainforge.identity")),
        schema="invalid",
        schema_error="anyOf",
    )
    add(
        "invalid/semantic_snapshot-invalid-world-unflagged.json",
        "semantic_snapshot",
        mutate(snapshot_invalid_world(), lambda e: e["extensions"].pop("domainforge")),
        schema="invalid",
        schema_error="anyOf",
    )
    add(
        "invalid/semantic_snapshot-valid-claim-with-bogus-flag.json",
        "semantic_snapshot",
        mutate(
            snap,
            lambda e: e["extensions"].__setitem__(
                "domainforge", {"model_validation_status": "bogus"}
            ),
        ),
        schema="invalid",
        schema_error="anyOf",
    )
    add(
        "invalid/authority_request-missing-world_ref.json",
        "authority_request",
        mutate(req, drop_world),
        schema="invalid",
        schema_error="world_ref",
    )
    add(
        "invalid/authority_request-missing-profile-declaration.json",
        "authority_request",
        mutate(req, lambda e: e["extensions"].pop("cep.profile")),
        schema="invalid",
        schema_error="cep.profile",
    )
    add(
        "invalid/authority_request-wrong-profile-declared.json",
        "authority_request",
        mutate(
            req,
            lambda e: e["extensions"]["cep.profile"].__setitem__(
                "profile_id", "godspeed.authority_decision"
            ),
        ),
        schema="invalid",
        schema_error="must equal",
    )
    add(
        "invalid/authority_request-missing-correlation.json",
        "authority_request",
        mutate(req, lambda e: e["extensions"]["godspeed.authority_request"].pop("correlation_id")),
        schema="invalid",
        schema_error="correlation_id",
    )
    add(
        "invalid/authority_request-unlabelled-actor.json",
        "authority_request",
        mutate(req, lambda e: e["authority"][0].pop("subject_actor_ref")),
        schema="invalid",
        schema_error="subject_actor_ref",
    )

    boundary = authority_decision(WORLD_A, "boundary", policy_basis=["policy:boundary-v1"])
    add(
        "invalid/authority_decision-boundary-without-constraints.json",
        "authority_decision",
        mutate(boundary, lambda e: e.pop("constraints")),
        schema="invalid",
        schema_error="anyOf",
    )
    degraded = authority_decision(
        WORLD_A,
        "degraded",
        policy_basis=["policy:degraded-v1"],
        compensating_controls=["control:human-review"],
    )
    add(
        "invalid/authority_decision-degraded-without-controls.json",
        "authority_decision",
        mutate(
            degraded,
            lambda e: e["extensions"]["godspeed.authority_decision"].pop("compensating_controls"),
        ),
        schema="invalid",
        schema_error="anyOf",
    )
    add(
        "invalid/authority_decision-boolean-flattened.json",
        "authority_decision",
        mutate(
            authority_decision(WORLD_A, "allow"),
            lambda e: e["extensions"]["godspeed.authority_decision"].__setitem__("decision", True),
        ),
        schema="invalid",
        schema_error="anyOf",
    )
    add(
        "invalid/authority_decision-unrecognised-disposition.json",
        "authority_decision",
        authority_decision(WORLD_A, "maybe"),
        schema="invalid",
        schema_error="anyOf",
    )
    add(
        "invalid/authority_decision-no-request-lineage.json",
        "authority_decision",
        mutate(authority_decision(WORLD_A, "allow"), lambda e: e.__setitem__("lineage_refs", [])),
        schema="invalid",
        schema_error="at least 1 items",
    )
    add(
        "invalid/execution_trace-no-decision-lineage.json",
        "execution_trace",
        mutate(execution_trace(WORLD_A), lambda e: e.__setitem__("lineage_refs", [])),
        schema="invalid",
        schema_error="at least 1 items",
    )
    add(
        "invalid/context_bundle-partial-claimed-complete.json",
        "context_bundle",
        mutate(
            context_bundle(WORLD_A, "partial"),
            lambda e: e.__setitem__("completeness_status", "complete_for_context"),
        ),
        schema="invalid",
        schema_error="anyOf",
    )
    add(
        "invalid/context_bundle-partial-without-omissions.json",
        "context_bundle",
        mutate(context_bundle(WORLD_A, "partial"), lambda e: e.pop("omissions")),
        schema="invalid",
        schema_error="anyOf",
    )
    add(
        "invalid/context_bundle-missing-world_ref.json",
        "context_bundle",
        mutate(context_bundle(WORLD_A), drop_world),
        schema="invalid",
        schema_error="world_ref",
    )
    add(
        "invalid/evidence_packet-data-without-question.json",
        "evidence_packet",
        mutate(evidence_packet(WORLD_A), lambda e: e.pop("questions")),
        schema="invalid",
        schema_error="questions",
    )
    add(
        "invalid/settlement_packet-without-evidence.json",
        "settlement_packet",
        mutate(settlement_packet(WORLD_A), lambda e: e.pop("evidence")),
        schema="invalid",
        schema_error="evidence",
    )

    # ---- schema-valid, semantically invalid (checked by the typed validators) ----
    def forge_identity(e: dict) -> None:
        e["extensions"]["domainforge.identity"]["domain_model_identity"][
            "semantic_closure_hash"
        ] = "sha256:" + "0" * 64

    add(
        "invalid-semantic/semantic_snapshot-tampered-identity.json",
        "semantic_snapshot",
        mutate(snap, forge_identity),
        schema="valid",
        semantic="error",
        semantic_error="digest",
    )
    add(
        "invalid-semantic/semantic_snapshot-closure-hash-mismatch.json",
        "semantic_snapshot",
        mutate(
            snap,
            lambda e: e["extensions"]["domainforge.identity"].__setitem__(
                "semantic_closure_hash", HASH_X
            ),
        ),
        schema="valid",
        semantic="error",
        semantic_error="semantic_closure_hash",
    )
    add(
        "invalid-semantic/semantic_snapshot-invalid-world-with-world_ref.json",
        "semantic_snapshot",
        mutate(
            snapshot_invalid_world(),
            lambda e: e["scope"].__setitem__("world_ref", WORLD_A["world_ref"]),
        ),
        schema="valid",
        semantic="error",
        semantic_error="invalid",
    )
    for name, make in (("holds", work_chain), ("open", open_chain), ("revoked", revoked_chain)):
        add(
            f"valid/semantic_trace-{name}.json",
            "semantic_trace",
            semantic_trace(make()),
            schema="valid",
        )
    for name, env, why in CHAIN_INVALID:
        add(
            f"invalid/semantic_trace-{name}.json",
            "semantic_trace",
            env,
            schema="invalid",
            schema_error=why,
        )
    for name, env, wording in CHAIN_INVALID_SEMANTIC:
        add(
            f"invalid-semantic/semantic_trace-{name}.json",
            "semantic_trace",
            env,
            schema="valid",
            semantic="error",
            semantic_error=wording,
        )
    return files, manifest


def chain_cases() -> list[dict]:
    """World-consistency cases across a lineage chain (typed validators)."""
    chain = [
        ("valid/authority_request.json", WORLD_A["world_ref"]),
        ("valid/authority_decision-allow.json", WORLD_A["world_ref"]),
        ("valid/execution_trace.json", WORLD_A["world_ref"]),
        ("valid/evidence_packet.json", WORLD_A["world_ref"]),
        ("valid/settlement_packet.json", WORLD_A["world_ref"]),
    ]
    return [
        {
            "case": "same-world-throughout",
            "files": [c[0] for c in chain],
            "expect": "consistent",
            "world_ref": WORLD_A["world_ref"],
        },
        {
            "case": "world-changes-mid-chain",
            "files": [c[0] for c in chain],
            "override": {"valid/execution_trace.json": WORLD_B["world_ref"]},
            "expect": "inconsistent",
            "world_ref": WORLD_A["world_ref"],
        },
    ]


def outputs() -> dict[Path, str]:
    files, manifest = build()
    out: dict[Path, str] = {}
    for name, env in files.items():
        out[OUT / name] = json.dumps(env, indent=2, ensure_ascii=False) + "\n"
    index = {
        "corpus": "godspeed-profile-conformance",
        "profile_version": PROFILE_VERSION,
        "worlds": {
            "A": {"world_ref": WORLD_A["world_ref"], "identity": WORLD_A["identity"]},
            "B": {"world_ref": WORLD_B["world_ref"], "identity": WORLD_B["identity"]},
        },
        "cases": manifest,
        "chains": chain_cases(),
    }
    out[OUT / "manifest.json"] = json.dumps(index, indent=2, ensure_ascii=False) + "\n"
    return out


def main() -> int:
    check = "--check" in sys.argv[1:]
    expected = outputs()
    orphans = sorted(p for p in OUT.rglob("*.json") if p not in expected) if OUT.exists() else []
    stale = []
    for path, text in expected.items():
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    stale.extend(f"{p.relative_to(ROOT)} (orphan)" for p in orphans)
    if check:
        if stale:
            print("stale godspeed fixtures (run tools/generate_godspeed_fixtures.py):")
            print("\n".join(f"  {s}" for s in stale))
            return 1
        print("godspeed fixtures are up to date")
        return 0
    for orphan in orphans:
        orphan.unlink()
    print(
        f"wrote {len(expected)} files to {OUT.relative_to(ROOT)}; removed {len(orphans)} orphan(s)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
