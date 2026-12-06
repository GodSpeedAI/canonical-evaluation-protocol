---
type: "CEP Guide"
id: "cep-agent-state"
title: "Agent State"
description: "Agent state and completion checklist for the Canonical Evaluation Protocol."
status: "Draft"
version: "0.1.0"
tags:
  - cep
  - agent
  - metadata
timestamp: "2026-06-27T00:00:00Z"
---

# Agent State

## Capability calibration implementation handoff — 2026-11-30, ChatGPT

- **Current outcome:** Validate the initial executable RFC-0001 reference implementation in draft PR #5.
- **Last completed work:** Optional local binary logistic estimator; Pydantic contracts, explicit operational/benchmark adapters, four difficulty modes, identification and separation checks, conditional uncertainty, fixed-scale progression and scoped prediction, example data, separate BBS/Ed25519 package, lock files and CI.
- **Current repo state:** Draft implementation on `rfc/capability-calibration`; no change to main or existing normative specs. Existing CEP Capability and authority semantics remain unchanged.
- **Next affordable move:** Inspect final PR CI and review limitations against RFC-0001. Exercise a real producer export and add supported held-out diagnostics, independent scale linking and anchor uncertainty if required for adoption.
- **Why:** Establishes an executable, portable mathematical measurement instrument without a new runtime or database.
- **Validation / evidence:** See EV-CAPABILITY-CALIBRATION-IMPLEMENTATION in `.agents/EVIDENCE.md`. CI on commit `10d6ba826524235004275ea89f89942e0c032f32` passed; final lock/prediction commit requires its own CI result.
- **Files recently modified:** `src/cep/calibration/`, `src/cep/cli.py`, `tests/test_calibration.py`, `attestation/`, `examples/calibration/`, `docs/calibration.md`, `pyproject.toml`, `uv.lock`, CI and handoff records.
- **Cautions:** Reference slice is not a full conformance claim. Estimates are qualified; in-sample diagnostics, fixed difficulty uncertainty conditional, no general independent-scale linking or held-out assessment, no predicate/computation proofs. BBS uses a pinned draft-family suite; not W3C VC conformance. Producer mapping and truthful predictor timing remain application responsibilities.

## Last Updated

2026-10-04 — Claude (GodSpeed profiles, branch `profiles/godspeed-v1`)

## Current Outcome Being Pursued

GodSpeed migration Stage 3: one machine-readable CEP-0008 contract with six profiles and `world_ref` (this branch, off `slice-0a-cep-semantic-envelope`, which is not yet on `main`). Rust and TypeScript validators and the DomainForge emitter follow. Earlier outcome, still open: Expand the executable benchmark corpus breadth, starting with additional reviewed RealityGapBench cases across the declared gap types.

## Last Completed Work

- Conformance against real DomainForge emissions: `tests/test_domainforge_snapshot_conformance.py`, `contracts/rust/tests/emitted.rs`, `contracts/typescript/tests/emitted.test.ts`, gated by `CEP_TEST_DOMAINFORGE_BIN` (a build from DomainForge `feat/cep-snapshot-world-ref`); a valid world, an invalid world (flagged, not pinned) and a snapshot without `--world-name` (does not claim the profile) all behave correctly under all validators.
- Typed validators: Rust crate `contracts/rust` (jsonschema 0.58.5, typed `Decision`) and TypeScript package `contracts/typescript` (Ajv 8.20, generated types), both passing the shared corpus; `just contracts` runs them. Four validators (CEP Python, standard jsonschema, Rust, Ajv) agree on all 34 cases.
- GodSpeed profiles v1 (DEC-0005..0007): `allOf` support in the validator (`tests/test_all_of.py`); generated profile schemas `schemas/profiles/godspeed/` (six profiles plus `world-transition.v1`) from `tools/generate_godspeed_profiles.py`; shared conformance corpus `schemas/fixtures/godspeed/` (34 cases, manifest, lineage chains) from `tools/generate_godspeed_fixtures.py`; `src/cep/godspeed.py` (schema validation, identity-digest recomputation, world consistency, transition check); normative `spec/profiles/GODSPEED-PROFILES-v1.md`; DomainForge golden vectors vendored and hash-pinned in `schemas/vendored/world_ref/`.
- Added OKF frontmatter to `AGENTS.md` and `CLAUDE.md`.
- Updated root `index.md` to link to `.agents/CURRENT_STATUS.md`, `.agents/EVIDENCE.md`, and `.agents/OPEN_QUESTIONS.md`.
- Removed all obsolete handoff-file references.
- Added `uv`-portable Python package metadata, CLI, inventory helpers, schema-profile validation, schemas, tests, `justfile`, and `uv.lock`.
- Tightened schema contracts, registry validation, OKF link handling, portable root discovery, and the `doctor` runtime probe per `.tmp/cr.md`.
- Validated the current RealityGapBench corpus and review fixes without rewriting existing corpus artifacts.
- Added RealityGapBench scoring, anti-collapse conformance, JSON report generation, CLI run commands, `just all`, and CI.
- Ran phase-specific tests and the full local proof command.
- Verified all 18 `.tmp/cr.md` review prompts against current code, fixed the remaining schema-validation gaps, and struck completed review text.
- Added AuthorityBench, SettlementBench, and CapabilityBench benchmark definitions, smoke cases, valid/invalid answers, typed scorers, tests, and CLI corpus runners.
- Extended `just all` smoke coverage to run RealityGapBench, AuthorityBench, SettlementBench, and CapabilityBench corpora.
- Validated the new slices with phase-specific tests, direct CLI runs, full pytest, basedpyright, focused Ruff, and `just all`.
- Added a standard `dev` optional extra to `pyproject.toml` so the Phase 11 `python -m pip install -e ".[dev]"` command installs cleanly.
- Completed Phase 11 end-to-end verification with the explicit command sequence, report inspection, and aggregate `just all` proof command.

## Current Repo State

Phases 0 through 11 of `.agents/plans/full-cep.md` are complete and the `.tmp/cr.md` review pass is complete. The `cep` CLI supports `doctor`, `validate`, `conformance anti-collapse`, `run reality-gap`, `run reality-gap-corpus`, `run authority-corpus`, `run settlement-corpus`, and `run capability-corpus`. `just all` validates OKF docs, schemas, the current RealityGapBench corpus, anti-collapse conformance, tests, and smoke report generation for all four executable benchmark families. Phase 11 confirmed generated JSON reports for RealityGapBench, AuthorityBench, SettlementBench, and CapabilityBench.

## Next Affordable Move

Expand the executable benchmark corpus breadth, starting with additional reviewed RealityGapBench cases across the declared gap types.

## Why This Next Move Matters

The repo now has end-to-end local executable proof. More reviewed cases will reduce overfitting risk and test whether the current schemas and scorers preserve CEP distinctions beyond the smoke corpus.

## Validation / Evidence

- 2026-10-04 gap patch: `psycopg` declared and tests skip cleanly (DEBT-0009 resolved); `basedpyright src` 0 errors, `ruff check src tests` clean (DEBT-0010 partly resolved; `tests` strict typing and `validate_okf.py` ruff remain).
- 2026-10-04 contracts: `cargo test --locked` 7 passed, clippy `-D warnings` and fmt clean; `bun test` 57 passed, `tsc --noEmit` clean, generated types up to date.
- 2026-10-04: `uv run pytest --ignore=tests/test_ledger_exporter.py` 133 passed; `tools/validate_okf.py` passes; `cep conformance anti-collapse` and the four corpora pass; the standard `jsonschema` library agrees with the CEP validator on all 34 corpus cases; `basedpyright src/cep/godspeed.py` 0 errors. `tests/test_ledger_exporter.py` cannot be collected here (no `psycopg`), identical at baseline.
See `.agents/EVIDENCE.md` entries `EV-OKF-REPAIR`, `EV-CR-REVIEW-FIXES`, `EV-REALITY-GAP-PROOF`, `EV-CR-PHASE4-7-REVIEW`, `EV-MULTI-BENCH-PHASE8-10`, and `EV-END-TO-END-PHASE11`.

## Files Recently Modified

- `AGENTS.md`
- `CLAUDE.md`
- `index.md`
- `tools/validate_okf.py`
- `.tmp/cr.md`
- `pyproject.toml`
- `uv.lock`
- `justfile`
- `src/cep/`
- `schemas/`
- `tests/`
- `.github/workflows/ci.yml`
- `README.md`
- `.agents/plans/full-cep.md`
- `.agents/EVIDENCE.md`
- `.agents/DEBT.md`
- `.gitignore`
- `benchmarks/authority/`
- `benchmarks/settlement/`
- `benchmarks/capability/`
- `src/cep/benchmarks/authority.py`
- `src/cep/benchmarks/settlement.py`
- `src/cep/benchmarks/capability.py`
- `src/cep/cli.py`
- `src/cep/inventory.py`
- `src/cep/paths.py`
- `tests/test_authority_bench.py`
- `tests/test_settlement_bench.py`
- `tests/test_capability_bench.py`

## Cautions for Next Agent

- Preserve current RealityGapBench corpus shapes; schemas intentionally reflect fields like `case_ref` and `evidence_id`.
- `uv` is the expected command runner for portability.
- `.tmp/cr.md` has all verified review prompts struck through after implementation.
- Generated reports are ignored via `reports/`; rerun `just all` to regenerate current benchmark reports.
- `uv run ruff check .` still reports pre-existing lint debt in `tools/validate_okf.py`; touched code passes `uv run ruff check src tests`.
- Do not convert the Phase 11 local proof into a production-readiness claim; the plan still lists full dataset breadth, formal conformance classes, Semantic Envelope execution, external model evaluation, docs site, release process, and production claims as future work.
- **Final Protocol Audit (2026-06-27)** completed, then **remediated**. Post-fix verdict: **PASS** for a `v0.1.0` initial-benchmark release. See `.agents/reports/final_protocol_audit.md` (audit body + Remediation Log). All audit findings (F-01…F-11 / DEBT-0002…0008) are resolved. Key change: anti-collapse conformance now runs a real content-based detector (`src/cep/detect.py`) on each fixture's `submitted_answer`, and `cep conformance anti-collapse` covers all four families (`src/cep/conformance/benchmark_invariants.py`). RealityGap scoring rejects ungrounded reasoning; SettlementBench consults `expected_settlement_status`. Verified by `just all` (33 tests), `ruff`, `basedpyright` (0 errors), fully portable (no absolute paths; all paths via `REPO_ROOT`). Remaining non-blocking item: corpus breadth (F-09) — roadmap, needs human-reviewed cases (OQ-0005).

## GodSpeed glossary consolidation (2026-11-20)

Reconciled `GLOSSARY.md` against its owner contracts and source. Cross-checked glossary targets, source links and the eleven semantic scenarios. Runtime and proof behavior are outside this change.


## 2026-12-06 — Semantic Least Privilege RFC handoff (ChatGPT)
- **Last Updated:** 2026-12-06, ChatGPT.
- **Current Outcome Being Pursued:** Review RFC-0002 and establish a bounded SLP benchmark corpus.
- **Last Completed Work:** Created draft RFC-0002 on a branch based on RFC-0001 calibration; indexed proposal.
- **Current Repo State:** Proposal only; no normative or executable changes for SLP.
- **Next Affordable Move:** Review family/profile choice and freeze paired cases and effect oracle.
- **Why This Next Move Matters:** Prevents metric gaming and unsupported security claims before implementation.
- **Validation / Evidence:** GitHub content readback; local CI not executed in this session.
- **Files Recently Modified:** rfc/RFC-0002-semantic-least-privilege.md, rfc/index.md, rfc/log.md, .agents/CURRENT_STATUS.md.
- **Cautions for Next Agent:** Calibration does not override critical security gates; preserve existing CEP distinctions and producer authority.


## SLP experimental slice — 2026-12-06
- **Last Updated:** 2026-12-06, ChatGPT
- **Current Outcome Being Pursued:** Validate SLP synthetic controls before real-agent evaluation.
- **Last Completed Work:** Eight scripted cases, six modes, simulated effects, pytest regression tests and CLI.
- **Current Repo State:** Experimental implementation committed; no real model adapters or production claims.
- **Next Affordable Move:** Run CI, repair lint/type failures, then freeze independent fixture data and evidence contracts.
- **Why This Next Move Matters:** Establish measurement validity before integrating runtime systems.
- **Validation / Evidence:** GitHub writes confirmed; execution not verified in this session.
- **Files Recently Modified:** src/cep/benchmarks/slp.py, tests/test_slp.py, src/cep/cli.py.
- **Cautions for Next Agent:** Scripted modes are controls; prompt-only and validation are not actual defenses. Missing evidence simulation is not production instrumentation.
