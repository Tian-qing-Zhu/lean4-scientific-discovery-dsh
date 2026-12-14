# Frontier-Grounded & Incremental Atlas Unification Engine for Lean 4 Scientific Discovery (v2.2)

End-to-end neuro-symbolic toolkit supporting both:
1. **Incremental Multi-Phenomenon Theory Unification (`phenomenon_atlas_unifier.py`)**: Collects an arbitrary number of local phenomena across a **shared physical state space** in an append-only persistent atlas (`phenomenon_atlas.jsonl`), compresses them in 0 tokens into a `<= 6 KB` `SufficientPhenomenonBasis` (with exact Buckingham-Pi dimensionless groups and a directed Subsumption Lattice), selects the most parsimonious master formulation via Minimum Description Length (`UnificationGain`), and verifies joint multi-regime entailment in Lean 4.
2. **Single-Phenomenon Air-Gapped Literature Firewall & Triage (`literature_boundary_firewall.py` + `triage_gatekeeper.py`)**: Enforces an `O(N papers) -> O(1 tokens, <= 8 KB)` double-blind compression boundary ahead of two-round Abductive Triage and SHA-256 statement-locked Lean 4 verification.

## Included Files

| File | Role |
| :--- | :--- |
| `phenomenon_unification_prompts_and_schemas.md` | Stage -1 incremental extraction & master unification prompts and 5 strict Draft 2020-12 JSON Schemas (`StateSpaceRegistry`, `LocalPhenomenonRecord`, `SufficientPhenomenonBasis`, `MasterUnificationProposalBatch`, `UnifiedTheoryDecisionPacket`) |
| `phenomenon_atlas_unifier.py` | Persistent append-only Phenomenon Atlas (`init-atlas`, `add-phenomenon`, `compile-basis`, `evaluate-unification`), exact SymPy Buckingham-Pi nullspace analyzer, subsumption DAG builder, anomaly quarantine, and zero-token MDL scorer |
| `frontier_literature_prompts_and_schemas.md` | Stage 0 literature search boundary prompts and 4 strict Draft 2020-12 JSON Schemas |
| `literature_boundary_firewall.py` | 6-gate zero-token Stage 0 search restriction & compression firewall (`<= 8,192` bytes, double-blind citation stripping, scale-invariant clone quotienting) |
| `lean4_triage_prompts_and_schemas.md` | Stage 1 production prompts (`SketchProposer`, `SuperagentCritic`) and 5 role-partitioned Draft 2020-12 JSON Schemas |
| `triage_gatekeeper.py` | Zero-token SymPy SI-unit, numeric non-vacuity, role-safe symbolic boundary-limit, Mathlib import checker, and deterministic Decision Gate |
| `lean4_proof_gatekeeper.py` | Single-phenomenon & Joint Multi-Regime SHA-256 `LockedSpec.lean` manager (auditing `#print axioms` on every per-regime `Nonempty` witness), exploit scanner, and Lake `.olean` compiler |
| `superagent_orchestrator.py` | Unified CLI & Python orchestrator connecting Persistent Atlas Unification, Stage 0 Frontier Firewall, Stage 1 Triage, and Stage 2 Lean 4 verification |
| `unified_kinetics_reference_workspace.lean` | Complete `sorry`-free 4-regime Lean 4 unification proof (1 master kinetic-Arrhenius flow proving relaxation stability, monolayer saturation, Henry onset, and exothermic cooling) |
| `langmuir_reference_workspace.lean` | Complete `sorry`-free single-phenomenon reference Lean 4 workspace |
| `requirements.txt` | Python dependencies (`sympy`, `jsonschema`) |

## Quickstart & Offline Verification

Install Python dependencies and run all five adversarial self-test suites:

```bash
pip install -r requirements.txt
python3 phenomenon_atlas_unifier.py --self-test
python3 literature_boundary_firewall.py --self-test
python3 triage_gatekeeper.py --self-test
python3 lean4_proof_gatekeeper.py --self-test
python3 superagent_orchestrator.py --self-test
```

## Incremental Multi-Phenomenon Atlas Workflow (Persistent Across Sessions)

```bash
export OPENAI_API_KEY="sk-..."

# 1. Initialize the shared physical state-space registry once
python3 superagent_orchestrator.py \
  --atlas-dir ./my_phenomenon_atlas \
  --init-atlas-registry ./state_space_registry.json

# 2. Incrementally ingest new papers/experiments over days or weeks (O(1) tokens/paper)
python3 superagent_orchestrator.py \
  --atlas-dir ./my_phenomenon_atlas \
  --ingest-atlas-paper ./papers/batch1_paper1.md \
  --ingest-atlas-paper ./papers/batch1_paper2.md

# 3. Compile <= 6 KB basis (0 tokens), select MDL-optimal master formulation, and verify jointly in Lean 4
python3 superagent_orchestrator.py \
  --atlas-dir ./my_phenomenon_atlas \
  --unify-atlas \
  --lean-project-root /path/to/your/mathlib_lake_project \
  --workspace ./unified_lean_runs
```
