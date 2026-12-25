---
type: CEP Profile Specification
id: GODSPEED-PROFILES-v1
title: GodSpeed CEP-0008 Profiles v1
description: The CEP-0008 envelope profiles and the world_ref scope pin used where meaning, authority, observation, evidence and settlement cross a GodSpeed subsystem boundary.
status: Draft
version: 1.0.0
tags:
- cep
- profile
- world_ref
timestamp: '2026-10-04T00:00:00Z'
protocol: Canonical Evaluation Protocol
category: Profile
document_type: Profile Specification
depends_on:
- CEP-0008
---

# GodSpeed CEP-0008 Profiles v1

These profiles are CEP-0008 §18 profiles. They add requirements to the full semantic-envelope schema and never new top-level fields. They do not change CEP meaning and do not replace any subsystem's native representation: a component keeps its own internal types and speaks these profiles only where meaning, authority, observation, evidence or settlement must survive a subsystem boundary. CEP is not the transport.

## 1. Declaration

An envelope claiming a profile MUST declare it at `extensions["cep.profile"]` with `profile_id` (`godspeed.<envelope_kind>`) and `profile_version` (`1.0.0`). A tool that assumes a profile the envelope does not declare is interpreting it invalidly (CEP-0008 §18.3).

## 2. world_ref

`scope.world_ref` pins exactly one immutable semantic-world revision. Every profile requires it, except a `semantic_snapshot` of an invalid world (§3).

- DomainForge owns the grammar and the identity: `world:<name>@sha256:<digest>`, where the digest is `DomainModelIdentity::canonical_digest()`. The authoritative definition is `docs/reference/sea-application-contract.md` §14.1 in DomainForge. The schema patterns in this repository mirror it and are pinned to DomainForge's golden vectors (`schemas/vendored/world_ref/`).
- `scope.world_alias` (`world:<name>`) is a mutable selector. It is informational only and MUST NOT be the only world reference on a durable or consequential record.
- `scope.world_label` is presentation only and is never identity.
- Historical `world_ref` values are never retargeted. Every envelope in one lineage stays in one pinned world unless an explicit world transition (§5) joins two worlds.
- An unknown or unverifiable `world_ref` at a protected boundary MUST fail closed or escalate. This is a receiver obligation; a schema cannot decide it.

## 3. Profiles

| Profile | Envelope kind | Added requirements |
| --- | --- | --- |
| `godspeed.semantic_snapshot` | `semantic_snapshot` | Valid world: `scope.world_ref`, `integrity`, `representations`, `references`, `provenance`, and `extensions["domainforge.identity"]` carrying the 11-field `domain_model_identity` and `semantic_closure_hash`. Invalid world: the producer flags it with `extensions["domainforge"].model_validation_status = "invalid"` (with its diagnostics and omissions), and no `world_ref` is carried, so it cannot masquerade as a valid world. |
| `godspeed.context_bundle` | `context_bundle` | `provenance`, `completeness_status`; `extensions["godspeed.context_bundle"]` with `work_request_ref` and `retrieval_completeness` (`complete`, `partial`, `none`). `complete` requires `references` and status `complete_for_context`. `partial` requires `references`, a marked `omissions` section and status `partial`, `minimal` or `unknown`. `none` requires the unanswered `questions` entry, `omissions` and status `minimal` or `unknown`. Partial or empty retrieval is never presented as complete. |
| `godspeed.authority_request` | `authority_request` | `transformations`, `authority` (each with `subject_actor_ref`), `references`, `provenance`; `extensions["godspeed.authority_request"]` with `operation_id` and `correlation_id`. |
| `godspeed.authority_decision` | `authority_decision` | `transformations`, `authority`, `provenance`; non-empty `lineage_refs` naming the request; `extensions["godspeed.authority_decision"]` with `decision`, `operation_id`, `request_ref`. |
| `godspeed.execution_trace` | `execution_trace` | `transformations`, `provenance`; non-empty `lineage_refs` naming the authority decision; `extensions["godspeed.execution_trace"]` with `operation_id`, `authority_decision_ref`, `correlation_id`. |
| `godspeed.evidence_packet` | `evidence_packet` | `evidence`, `questions`, `provenance`; non-empty `lineage_refs`; `extensions["godspeed.evidence_packet"]` with `operation_id`. |
| `godspeed.semantic_trace` | `semantic_trace` | `questions`, `provenance`; `extensions["godspeed.work_chain"]` as in §3.3. |
| `godspeed.settlement_packet` | `settlement_packet` | `settlements`, `evidence`, `questions`, `provenance`; non-empty `lineage_refs`; `extensions["godspeed.settlement_packet"]` with `operation_id`. |

### 3.1 Authority dispositions

`decision` is one of `allow`, `deny`, `escalate`, `unknown`, `constrained_allow`, `boundary`, `degraded`. It is never a boolean.

- `constrained_allow` and `boundary` MUST carry at least one envelope `constraints` record and a `policy_basis`. A `boundary` decision is not an unrestricted allow.
- `degraded` MUST also carry `compensating_controls`. It keeps its controls and policy basis.

### 3.2 Distinctions this profile set preserves

A `context_bundle` is what was retrieved, with what was left out, not a claim that nothing else exists: absence is not falsehood (CEP-0008 §34). An `execution_trace` is observation of what was done, not settlement. An `evidence_packet` is evidence relative to a question, not raw data and not settlement. Only a `settlement_packet` settles, and only from evidence. Authority is not capability: a decision permits one transformation and implies nothing about what the actor can do generally.

### 3.3 The work chain (`godspeed.semantic_trace`)

A `semantic_trace` follows one piece of work from what was wanted to what was kept, in `extensions["godspeed.work_chain"]`. It is the one form in which GodSpeed systems pass that chain to each other. It MUST carry `questions` and `provenance`.

**Stages.** There are exactly five, in this order. `meaning_owner` names the system whose definitions the stage is read by. It says nothing about where a record lies: each reference names that in `held_by`.

| Stage | Asks | Meaning owner |
| --- | --- | --- |
| `goal` | What was wanted, and how to tell that it is done? | DomainForge (`domainforge`) |
| `rules` | What was the work under, and what did the rules say? | SEA-Forge (`sea-forge`) |
| `work` | What was observed to be done? | RealityTrace (`realitytrace`) |
| `evidence` | What shows that it holds? | CEP (`cep`) |
| `kept` | What stays behind for next time, and on what evidence? | Cognate (`cognate`) |

**References only.** A stage names records and never contains them. The chain is not a ledger, an authority store or a settlement: it is worked out again from the records whenever it is asked for, and holds nothing a system would have to read back. A producer that cannot name a stage's records reports the stage as `open`; it does not fill the gap.

**Authority, in two places.** `authority_ref` on an effect names what the effect happens under. On a reference it names what the record can be seen through, and is given only when that is less than the reader's own access. A reader who may open a record themselves needs no other authority for it.

**States.** `holds`: the records show it. `broken`: the records speak against it. `open`: the records do not say yet. The chain's own `state` is that of its first `broken` stage, else of its first `open` one, else `holds`; `stops_at` names that stage and is absent when all hold. A stage that holds misses nothing and names at least one record. `kept` holds only when every earlier stage does and each kept record `rests_on` the digest of the evidence stage as it is now.

**Digests.** Hashes are SHA-256 over canonical JSON (sorted keys, no whitespace, UTF-8). The first stage is chained to `{"work_ref": …}`, and each `digest` covers `{"previous": <digest before it>, "stage": <the stage without its digest>}`. A change shows in its own stage and in every later one. A digest shows that a chain was altered. It does not show who made it: that needs a signature.

**Authority that ended.** `authorities` lists what the work was under, and `effects` what was, or still is, to happen because of it. Each is listed once, so no later entry can hide that one has ended. Times are UTC with milliseconds, so they compare as text. When an authority is `revoked` or `expired`:

1. An effect that took place before it ended stays `committed`. History is not rewritten.
2. An effect that had not taken place is `void`, whenever it was started. None is left `pending`, and none is `committed` at or after `ended_at`.
3. A record that was visible through it is `withheld`, also when it is older than the end. A withheld reference carries no digest, because a digest of something short can give it away. The stage's `words` and `missing` MUST NOT repeat it.
4. A stage with a withheld record does not hold: what may not be looked at cannot be confirmed. So a chain can hold for one reader and be open for another.
5. What was kept on evidence that is now withheld no longer rests on the evidence stage as it is, and MUST NOT be reused until it is looked at again.

An effect whose outcome nobody knows is `unknown`, never `void`, and the `work` stage does not hold while one is `pending` or `unknown`. A producer that cannot tell whether an authority is in force says `unknown`; a receiver at a protected boundary treats that as not in force.

**What it does not say.** A chain that holds is not a proof, a certification or a permission, and no system may act on one in place of asking the authority.

## 4. Checks a schema cannot make

Conforming validators MUST also check:

1. For a valid `semantic_snapshot`, the digest recomputed from `domain_model_identity` equals the digest in `scope.world_ref`, and `semantic_closure_hash` agrees across the identity, the extension and `integrity.semantic_hash`.
2. An invalid-world snapshot carries no `world_ref`.
3. The declared profile matches the envelope kind.
4. All envelopes of a lineage pin the same `world_ref` unless an explicit transition (§5) is present.
5. For a `semantic_trace`, everything §3.3 says about order, states, digests, ended authority, unsettled effects and kept records. Whether `words` repeat something withheld is for the producer to ensure.

## 5. World transition

A world transition record moves work from `source_world_ref` to a different `target_world_ref`. It requires `transition_kind` (`semantic_change`, `source_edit_only`, `compiler_upgrade`, `migration`), `reason`, `compatibility` and `semantic_closure_equal`; it may reference a semantic diff, a migration, an authority decision and evidence. A transition is never implied by retargeting an alias. Source and target MUST differ. The schema is `schemas/profiles/godspeed/world-transition.v1.schema.json`; the envelope kind that carries it (`semantic_diff`) is profiled later.

## 6. Generated artifacts

Profile schemas are generated by `tools/generate_godspeed_profiles.py` and the conformance corpus by `tools/generate_godspeed_fixtures.py`; both have `--check` modes enforced by tests. The corpus under `schemas/fixtures/godspeed/` is shared by the Python (`src/cep/godspeed.py`), Rust (`contracts/rust`) and TypeScript (`contracts/typescript`) validators, which must reach identical verdicts. The TypeScript types are generated from the schemas (`contracts/typescript/scripts/generate-types.ts`); the Rust crate embeds the schema files directly.
