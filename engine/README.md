# Dual-Gear Physics/Life-Sciences Epistemic & Lean 4 Unification Engine (`v2.6.0-dual-gear`)

Deterministic Python + SymPy + Lean 4 / Mathlib4 verification core powering `@local/dsh-lean4-scientific-discovery` and `SciDiscovery for Mac`, guarded by an **Immutable 13-File SHA-256 Trusted Computing Base (TCB)**.

## Included Engine Modules

| File | TCB Locked | Role |
| :--- | :---: | :--- |
| `discovery_cli.py` | — | 28-command stateless CLI driver for DSH Agent Teams & CLI scripts (`preflight`, `init-run`, `compass-probe/audit/promote`, `curate-raw-data`, `export-prompt`, `atlas-*`, `compile-and-lock-spec`, `physics-audit`, `compile-crucial-experiment`, `compile-derivation-guide`, `audit-lean`, `claim-audit`, `impact-check`, `commit-theory`, `rsi-status`, `run-astra-worker`) |
| `dual_gear_policy.py` | **SHA-256** | Dual-Gear (`explore` vs `strict-release`) governance engine: byte-pinned `ProofReceipt` chain-of-custody, 4-axis `Claim` (`formal` / `fidelity` / `empirical` / `novelty`) anti-overclaiming auditor, one-shot confirmation-split sealing, and dependency-graph `impact-check` |
| `research_problem_compass.py` | **SHA-256** | Stage -1 Experimental Physics & Quantitative Life-Sciences Research Problem Compass: multi-database probing (PubMed, EuropePMC, bioRxiv, arXiv, OpenAlex), 4 fault-line operators, SymPy ratiometric fold-change gain-invariance proof, lab-equipment conflict & correlated-error $3\sigma$ replicate SNR gate, 3-tier Pareto board + Grand-Challenge decomposed ladder, and `.vault/` double-blind handoff |
| `derivation_pedagogy_compiler.py` | **SHA-256** | Zero-skip bilingual (中文 + English) 3-layer expandable mathematical-physics derivation compiler (`sp.latex` 5-stage calculus/asymptotics) & line-by-line Lean 4 black-box tactic decompiler + anti-handwaving clarity auditor |
| `experimental_data_curator.py` | **SHA-256** | Stage 0.0 pre-seed chaotic laboratory data curator (`.csv`/`.tsv`/`.dat`/`.txt`), 7D SI unit normalizer, Lagrange quadratic error-bar estimator, EMI spike vs persistent phase-transition discriminator, and `H -> O` effective physical window extractor |
| `physics_epistemic_engine.py` | **SHA-256** | $(\mathcal{P}, \mathcal{T}, \mathrm{SO}(d), \mathrm{U}(1))$ & Onsager–Casimir symmetry gate, multi-start Levenberg–Marquardt `(x, y +/- sigma_y)` true-convergence likelihood / BIC / Laplace $\ln Z$ / Jacobi Fisher identifiability, essential singularities & singular limits, structured anomaly hidden-variable triggers, `IsLocalMin` variational Landau–Ginzburg compiler, Expressive fidelity auditor, and joint-calibration-error `CrucialExperiment.lean` theorem compiler |
| `hybrid_spec_enhancer.py` | — | Stage 1.5 tri-mode compiler (`Fast-Track` + `Variational IsLocalMin` + `Expressive-Track` Astra fallback) enforcing `Function.Surjective paramProj`, multi-regime `LockedMasterPostulate` coupling, `Real.rpow`, and curvature invariants |
| `phenomenon_unification_prompts_and_schemas.md` | **SHA-256** | Stage -1 extraction & master unification prompts and 5 strict Draft 2020-12 JSON Schemas |
| `phenomenon_atlas_unifier.py` | **SHA-256** | Persistent append-only Phenomenon Atlas, exact Buckingham-$\Pi$ nullspace solver, subsumption DAG, anomaly hidden-variable closure enforcement, and hybrid MDL + Laplace evidence scorer |
| `frontier_literature_prompts_and_schemas.md` | **SHA-256** | Stage 0 literature search boundary prompts and 4 strict Draft 2020-12 JSON Schemas |
| `literature_boundary_firewall.py` | **SHA-256** | 6-gate zero-token `<= 8,192`-byte double-blind firewall & scale-invariant clone quotienter |
| `lean4_triage_prompts_and_schemas.md` | **SHA-256** | Stage 1 double-blind triage prompts and 5 strict Draft 2020-12 JSON Schemas |
| `triage_gatekeeper.py` | **SHA-256** | Zero-token SymPy 7D SI, symmetry, witness, likelihood/Fisher, boundary-limit & Mathlib import checker + Decision Gate (separating scientific-merit ranking from Lean proof difficulty) |
| `lean4_spec_compiler.py` | **SHA-256** | Zero-token deterministic SymPy-to-Lean 4 specification compiler |
| `lean4_proof_gatekeeper.py` | **SHA-256** | 4-gate `0o444` lock, 14-pattern comment/string-stripped static exploit scanner, and multi-line out-of-band nonce-pinned `#print axioms` auditor |
| `harness2_rsi_manager.py` | — | Bounded `c3`/`c5`/`c6`/`c7` self-improving memory manager with **13-file SHA-256 TCB tripwire**, model-tier-isolated win-rate buckets (`astra | luna | carbon_low`), idempotent `attempt_outcome_ledger.json`, and epistemic neutrality guard |
| `scientific_lean_harness.py` | — | Structured `⊢` diagnostic parser and atomic `SciDiscovery` Lean 4 library committer (out-of-lock `lake build`, post-merge axiom re-audit, and transactional `CrucialExperiment` verification) |
| `superagent_orchestrator.py` | — | End-to-end Python orchestrator & repeated-goal anti-stall strategy switcher |
| `requirements.txt` | — | Minimal pure-Python dependencies (`sympy`, `jsonschema`) |

## Offline Verification Suite

```bash
PY=../.venv/bin/python
$PY ../tests/test_dual_gear_upgrade.py
$PY discovery_cli.py preflight
$PY discovery_cli.py rsi-status
$PY dual_gear_policy.py --self-test
$PY research_problem_compass.py --self-test
$PY derivation_pedagogy_compiler.py --self-test
$PY experimental_data_curator.py --self-test
$PY physics_epistemic_engine.py --self-test
$PY rsi_harness_tree/c7_helper_scripts/sympy_linear_combination_synthesizer.py --self-test
$PY harness2_rsi_manager.py --self-test
$PY hybrid_spec_enhancer.py --self-test
$PY phenomenon_atlas_unifier.py --self-test
$PY literature_boundary_firewall.py --self-test
$PY triage_gatekeeper.py --self-test
$PY lean4_spec_compiler.py --self-test
$PY lean4_proof_gatekeeper.py --self-test
$PY superagent_orchestrator.py --self-test
$PY scientific_lean_harness.py --self-test
$PY scientific_lean_harness.py --verify-library
```
