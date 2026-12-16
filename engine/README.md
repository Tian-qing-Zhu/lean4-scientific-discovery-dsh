# Physics-Epistemic, Frontier-Grounded & Incremental Atlas Unification Engine (`v2.5.0-physics`)

Deterministic Python + SymPy + Lean 4 / Mathlib4 verification core powering `@local/dsh-lean4-scientific-discovery`.

## Included Engine Modules

| File | TCB Locked | Role |
| :--- | :---: | :--- |
| `discovery_cli.py` | — | 21-command stateless CLI driver for DSH Agent Teams (`preflight`, `init-run`, `export-prompt`, `atlas-*`, `compile-and-lock-spec`, `physics-audit`, `compile-crucial-experiment`, `audit-lean`, `commit-theory`, `rsi-status`, `run-astra-worker`) |
| `physics_epistemic_engine.py` | **SHA-256** | `v2.5.0-physics` gatekeeper: $(\mathcal{P}, \mathcal{T}, \mathrm{SO}(d), \mathrm{U}(1))$ & Onsager–Casimir symmetry, multi-start Levenberg–Marquardt `(x, y +/- sigma_y)` likelihood / BIC / Laplace $\ln Z$ / Jacobi Fisher identifiability, essential singularities & singular limits, structured anomaly hidden-variable triggers, `IsLocalMin` variational Landau–Ginzburg compiler, Expressive fidelity auditor, and `CrucialExperiment.lean` disjointness theorem compiler |
| `hybrid_spec_enhancer.py` | — | Stage 1.5 tri-mode compiler (`Fast-Track` + `Variational IsLocalMin` + `Expressive-Track` Astra fallback) enforcing `Function.Surjective paramProj`, multi-regime `LockedMasterPostulate` coupling, `Real.rpow`, and curvature invariants |
| `phenomenon_unification_prompts_and_schemas.md` | **SHA-256** | Stage -1 extraction & master unification prompts and 5 strict Draft 2020-12 JSON Schemas |
| `phenomenon_atlas_unifier.py` | **SHA-256** | Persistent append-only Phenomenon Atlas, exact Buckingham-$\Pi$ nullspace solver, subsumption DAG, anomaly hidden-variable triggers, and hybrid MDL + Laplace evidence scorer |
| `frontier_literature_prompts_and_schemas.md` | **SHA-256** | Stage 0 literature search boundary prompts and 4 strict Draft 2020-12 JSON Schemas |
| `literature_boundary_firewall.py` | **SHA-256** | 6-gate zero-token `<= 8,192`-byte double-blind firewall & scale-invariant clone quotienter |
| `lean4_triage_prompts_and_schemas.md` | **SHA-256** | Stage 1 double-blind triage prompts and 5 strict Draft 2020-12 JSON Schemas |
| `triage_gatekeeper.py` | **SHA-256** | Zero-token SymPy 7D SI, symmetry, witness, likelihood/Fisher, boundary-limit & Mathlib import checker + Decision Gate |
| `lean4_spec_compiler.py` | **SHA-256** | Zero-token deterministic SymPy-to-Lean 4 specification compiler |
| `lean4_proof_gatekeeper.py` | **SHA-256** | 4-gate `0o444` lock, 14-pattern static exploit scanner, and out-of-band nonce-pinned `#print axioms` auditor |
| `harness2_rsi_manager.py` | — | Bounded `c3`/`c5`/`c6`/`c7` self-improving memory manager with 9-file SHA-256 TCB tripwire & epistemic neutrality guard |
| `scientific_lean_harness.py` | — | Structured `⊢` diagnostic parser and atomic `SciDiscovery` Lean 4 library committer with `lake build` rollback |
| `superagent_orchestrator.py` | — | End-to-end Python orchestrator & self-test harness |
| `requirements.txt` | — | Minimal pure-Python dependencies (`sympy`, `jsonschema`) |

## Offline Verification Suite

```bash
PY=../.venv/bin/python
$PY discovery_cli.py preflight
$PY discovery_cli.py rsi-status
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
