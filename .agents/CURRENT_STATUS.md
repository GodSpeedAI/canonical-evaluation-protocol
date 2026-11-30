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

## Capability calibration RFC handoff — 2026-11-30, ChatGPT

- **Current outcome:** Review and adopt the revised optional empirical capability calibration profile on `rfc/capability-calibration`.
- **Last completed work:** Revised RFC-0001 from v0.1.0 to v0.2.0 after independent adversarial review of blob `2f8c844c3db549909caf75b3fad6c18f72e33c51`. Addressed findings F-01 through F-12: preserve CEP Capability semantics, separate operational and evaluative responses, use one binary logistic estimator with multiple difficulty representations, require identification and validity checks, preserve population and lineage, establish longitudinal scale identity, and retain BBS as the recommended optional genuine ZKP path.
- **Current repo state:** Documentation-only proposal; no normative specification, schema, scorer, execution or authority changes. Main remains unchanged by this task.
- **Next affordable move:** Review and approve v0.2.0, then implement the three logical contracts and optional local binary logistic estimator with synthetic and operational fixtures. Keep attestation implementation separate from statistical acceptance.
- **Why:** Reuses existing operational evidence and domain representations to support generalizable, difficulty-adjusted proficiency measurement without new operational infrastructure.
- **Validation / evidence:** See EV-CAPABILITY-CALIBRATION-RFC-REVISION in `.agents/EVIDENCE.md`. Read-back verified version, eight internal links, all twelve findings' corresponding text, required metadata keys and mathematical examples. Repository-wide validation was not run.
- **Files recently modified:** `rfc/RFC-0001-capability-calibration.md`, `rfc/index.md`, `.agents/CURRENT_STATUS.md`, `.agents/EVIDENCE.md`.
- **Cautions:** Draft only. Schema IDs, exact dependency versions, implementation diagnostics and cryptographic suite versions remain implementation decisions. No statistical estimator or proof feature is implemented. Historical handoff below retained for continuity.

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
