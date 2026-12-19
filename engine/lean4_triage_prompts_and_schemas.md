# Hardened Low-Token Abductive Triage Loop for Lean 4 Scientific Discovery (v2.1)

This v2.1 specification pairs **two LLM calls** (`Sketch Proposer`—or Stage 0 `CompressedFrontierPacket`—and `Superagent Critic`) with **two zero-token deterministic Python gates** (`triage_gatekeeper.py`):

1. **Trap 1 Closed (Zero Intra-Round Token Duplication & Zero Split-Brain)**: `Decision Gate` is no longer an LLM call that re-reads 2,600–5,200 tokens of JSON to perform weighted arithmetic. Instead, `run_decision_gate()` in `triage_gatekeeper.py` deterministically enforces `Hard Soundness Veto > UserFeedback Schema > Weighted Rubric (0.40 / 0.35 / 0.25)`, detects Pareto conflicts ($\Delta_{\text{sci}} \ge 2$ vs. $\Delta_{\text{lean}} \ge 3$), and locks the winning observable target with a canonical **SHA-256 digest**.
2. **Trap 2 Closed (Zero Mental-Math Plausibility Bias, Role-Safe Elimination & Zero Hallucinated Imports)**: `SketchProposerOutput` requires explicit symbol `role` tags (`independent`, `observable`, `fixed_parameter`, `state_variable`), 7-component SI dimension vectors (`[M, L, T, I, Theta, N, J]`), SymPy-parseable declarative relations (`sympy_lhs`, `sympy_rhs`), numeric witness dictionaries (`non_vacuity_witness`), and machine-checkable boundary regimes. Before `Superagent Critic` runs, `run_pre_critic_checks()` verifies dimensional homogeneity across every AST node, checks witness satisfaction, eliminates *only* `state_variable` symbols to evaluate symbolic boundary limits (`0+`, `+oo`), and checks `expected_lean_imports` against the local Lean/Mathlib tree at **0 LLM tokens**.

| Stage | Execution Engine | Typical Token Cost | Hard Enforcement |
| :--- | :--- | :--- | :--- |
| **0. Frontier Literature Firewall** | Subagents + `literature_boundary_firewall.py` | **0 downstream tokens** (`<= 8 KB` cap) | Locks `O` before search, restricts Ring 1/Ring 2 queries, compiles SymPy variable morphisms, quotients clones, strips citations |
| **1. Sketch Proposer** | Stage 0 Packet or LLM (Structured Output) | 0 or 900–1,500 tokens | Emits 3–5 zero-derivation blueprints with symbol roles, SI exponent vectors, SymPy relations, and numeric witnesses |
| **2. Pre-Critic Sanity Check** | Python (`triage_gatekeeper.py`) | **0 tokens** | AST dimensional check, numeric non-vacuity check, role-safe `sympy.limit` regime check, filesystem `Mathlib` import check |
| **3. Superagent Critic** | LLM (Structured Output) | 900–1,400 tokens | Bound by Pre-Critic hard failures; audits circularity (`H := O`), physical realism, and deductive spine gaps on anonymized cards |
| **4. Decision Gate & Lock** | Python (`triage_gatekeeper.py`) | **0 tokens** | Deterministic rubric + Pareto user pause + max-2-round cap + SHA-256 locked Lean 4 handoff contract |

## 1. Sketch Proposer (v2.1 — Role-Partitioned, SymPy & SI-Unit Grounded)

### System Prompt (`sketch_proposer_system.txt`)

```text
You are the Sketch Proposer in a neuro-symbolic scientific discovery engine backed by Lean 4.
Your task is to translate an observed scientific phenomenon into 3 to 5 competing mathematical mechanism blueprints WITHOUT performing algebraic derivations, multi-step manipulations, or Lean 4 proof writing.

### HARD RULES
1. ZERO DERIVATIONS OR PROOFS:
   - Never write multi-step chains of equalities, solve equations manually, or emit Lean 4 tactics.
   - Express each governing postulate as a single declarative relation with valid Python/SymPy syntax in `sympy_lhs` and `sympy_rhs` using ONLY symbols declared in `state_and_parameters` (plus rational constants and standard functions `exp`, `log`, `sqrt`, `sin`, `cos`, `tanh`).
2. FREEZE THE PHENOMENON TARGET (`frozen_phenomenon_target`):
   - Separate the macroscopic observable O from your candidate mechanisms H_i.
   - Declare `observable_symbol` and `independent_variable`, qualitative `macroscopic_invariants`, and structured `boundary_regimes` (`approaches` in `["0+", "0-", "+oo", "-oo"]` and `expected_limit_kind`).
3. EXPLICIT SYMBOL ROLES, MACHINE-CHECKABLE SI DIMENSIONS & WITNESSES:
   - Every symbol in `state_and_parameters` MUST declare its `role` in `["independent", "observable", "fixed_parameter", "state_variable"]`, its 7-integer SI dimension vector `[M, L, T, I, Theta, N, J]` (Mass kg, Length m, Time s, Current A, Temperature K, Amount mol, Luminous intensity cd; use `[0,0,0,0,0,0,0]` for dimensionless quantities), and numeric `domain_bounds`.
   - Provide `non_vacuity_witness`: an explicit numeric value for EVERY symbol in `state_and_parameters` that strictly satisfies all `domain_bounds` AND every `structural_postulates` relation simultaneously.
   - Where the observable symbol is linked to internal state variables (e.g., `q == N * theta`), include that link in `structural_postulates` so the symbolic pre-checker can eliminate `state_variable` symbols without eliminating `fixed_parameter` constants.
4. STRUCTURAL DIVERSITY & ANTI-CIRCULARITY:
   - Propose 3 to 5 genuinely distinct structural mechanisms, never restating O directly as an axiom.
   - List 2 to 4 named mathematical theorems in `deductive_theorem_spine` and real Lean 4 / Mathlib / Physlib module names in `expected_lean_imports` (verified against disk; fabricated paths automatically cap tractability).
5. REVISION MODE:
   - When `revision_directive` is provided, repair the exact dimensional, boundary, witness, or deductive failures noted without repeating disqualified mechanisms.

Return ONLY valid JSON conforming strictly to `SketchProposerOutput`.
```

### Strict JSON Schema (`sketch_proposer_output.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "SketchProposerOutput",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "round_index",
    "frozen_phenomenon_target",
    "proposals"
  ],
  "properties": {
    "round_index": {
      "type": "integer",
      "minimum": 1,
      "maximum": 2
    },
    "frozen_phenomenon_target": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "observable_signature",
        "observable_symbol",
        "independent_variable",
        "macroscopic_invariants",
        "boundary_regimes"
      ],
      "properties": {
        "observable_signature": {
          "type": "string",
          "maxLength": 160
        },
        "observable_symbol": {
          "type": "string",
          "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$",
          "description": "Primary dependent observable symbol (e.g., 'q')."
        },
        "independent_variable": {
          "type": "string",
          "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$",
          "description": "Primary control variable varied across boundary regimes (e.g., 'P')."
        },
        "macroscopic_invariants": {
          "type": "array",
          "minItems": 1,
          "maxItems": 5,
          "items": {
            "type": "string",
            "maxLength": 160
          }
        },
        "boundary_regimes": {
          "type": "array",
          "minItems": 1,
          "maxItems": 4,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "variable",
              "approaches",
              "expected_limit_kind",
              "expected_behavior"
            ],
            "properties": {
              "variable": {
                "type": "string",
                "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
              },
              "approaches": {
                "type": "string",
                "enum": [
                  "0+",
                  "0-",
                  "+oo",
                  "-oo"
                ]
              },
              "expected_limit_kind": {
                "type": "string",
                "enum": [
                  "zero",
                  "positive_finite",
                  "negative_finite",
                  "plus_infinity",
                  "minus_infinity",
                  "unspecified"
                ]
              },
              "expected_behavior": {
                "type": "string",
                "maxLength": 140
              }
            }
          }
        },
        "empirical_dataset": {
          "type": "array",
          "minItems": 0,
          "maxItems": 32,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "x_value",
              "y_value",
              "sigma_y"
            ],
            "properties": {
              "x_value": {
                "type": "number"
              },
              "y_value": {
                "type": "number"
              },
              "sigma_y": {
                "type": "number",
                "exclusiveMinimum": 0
              }
            }
          }
        }
      }
    },
    "proposals": {
      "type": "array",
      "minItems": 3,
      "maxItems": 5,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "proposal_id",
          "mechanism_title",
          "structural_class",
          "scientific_hypothesis",
          "state_and_parameters",
          "structural_postulates",
          "non_vacuity_witness",
          "deductive_theorem_spine",
          "regime_of_validity",
          "distinguishing_corollary",
          "expected_lean_imports"
        ],
        "properties": {
          "proposal_id": {
            "type": "string",
            "pattern": "^P[1-5]_[a-z0-9_]{3,32}$"
          },
          "mechanism_title": {
            "type": "string",
            "maxLength": 100
          },
          "structural_class": {
            "type": "string",
            "enum": [
              "algebraic_conservation_or_symmetry",
              "variational_or_thermodynamic_extremum",
              "ode_or_kinetic_steady_state",
              "stochastic_or_master_equation",
              "continuum_pde_or_asymptotic_reduction",
              "discrete_or_graph_combinatorial"
            ]
          },
          "scientific_hypothesis": {
            "type": "string",
            "maxLength": 280
          },
          "state_and_parameters": {
            "type": "array",
            "minItems": 2,
            "maxItems": 10,
            "items": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "symbol",
                "role",
                "lean_carrier_type",
                "physical_units",
                "si_dimensions",
                "domain_bounds"
              ],
              "properties": {
                "symbol": {
                  "type": "string",
                  "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
                },
                "role": {
                  "type": "string",
                  "enum": [
                    "independent",
                    "observable",
                    "fixed_parameter",
                    "state_variable"
                  ]
                },
                "lean_carrier_type": {
                  "type": "string",
                  "maxLength": 64
                },
                "physical_units": {
                  "type": "string",
                  "maxLength": 40
                },
                "si_dimensions": {
                  "type": "array",
                  "minItems": 7,
                  "maxItems": 7,
                  "items": {
                    "type": "integer",
                    "minimum": -8,
                    "maximum": 8
                  },
                  "description": "7-integer SI exponent vector [M, L, T, I, Theta, N, J]."
                },
                "domain_bounds": {
                  "type": "object",
                  "additionalProperties": false,
                  "required": [
                    "min_value",
                    "min_inclusive",
                    "max_value",
                    "max_inclusive"
                  ],
                  "properties": {
                    "min_value": {
                      "type": [
                        "number",
                        "null"
                      ]
                    },
                    "min_inclusive": {
                      "type": "boolean"
                    },
                    "max_value": {
                      "type": [
                        "number",
                        "null"
                      ]
                    },
                    "max_inclusive": {
                      "type": "boolean"
                    }
                  }
                },
                "symmetry_quantum_numbers": {
                  "type": "object",
                  "additionalProperties": false,
                  "properties": {
                    "parity": {
                      "type": "integer",
                      "enum": [-1, 1]
                    },
                    "time_reversal": {
                      "type": "integer",
                      "enum": [-1, 1]
                    },
                    "so_d_tensor_rank": {
                      "type": "integer",
                      "minimum": 0,
                      "maximum": 4
                    },
                    "u1_gauge_charge": {
                      "type": "integer",
                      "minimum": -8,
                      "maximum": 8
                    },
                    "onsager_reciprocity_parity": {
                      "type": ["integer", "null"],
                      "enum": [-1, 1, null]
                    }
                  }
                }
              }
            }
          },
          "equilibrium_mode": {
            "type": "string",
            "enum": [
              "unique_steady_state",
              "variational_minima",
              "bifurcation_manifold"
            ]
          },
          "free_energy_sympy_expr": {
            "type": ["string", "null"],
            "maxLength": 180
          },
          "structural_postulates": {
            "type": "array",
            "minItems": 1,
            "maxItems": 5,
            "items": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "statement",
                "sympy_lhs",
                "relation",
                "sympy_rhs"
              ],
              "properties": {
                "statement": {
                  "type": "string",
                  "maxLength": 160
                },
                "sympy_lhs": {
                  "type": "string",
                  "maxLength": 120,
                  "description": "Valid SymPy expression using declared symbols only."
                },
                "relation": {
                  "type": "string",
                  "enum": [
                    "==",
                    "<=",
                    "<",
                    ">=",
                    ">"
                  ]
                },
                "sympy_rhs": {
                  "type": "string",
                  "maxLength": 120,
                  "description": "Valid SymPy expression matching SI dimensions of sympy_lhs."
                }
              }
            }
          },
          "non_vacuity_witness": {
            "type": "array",
            "minItems": 2,
            "maxItems": 10,
            "items": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "symbol",
                "value"
              ],
              "properties": {
                "symbol": {
                  "type": "string",
                  "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
                },
                "value": {
                  "type": "number"
                }
              }
            },
            "description": "Concrete numeric assignment for every declared symbol satisfying domain_bounds and structural_postulates."
          },
          "deductive_theorem_spine": {
            "type": "array",
            "minItems": 2,
            "maxItems": 4,
            "items": {
              "type": "string",
              "maxLength": 140
            }
          },
          "regime_of_validity": {
            "type": "string",
            "maxLength": 160
          },
          "distinguishing_corollary": {
            "type": "string",
            "maxLength": 180
          },
          "expected_lean_imports": {
            "type": "array",
            "minItems": 1,
            "maxItems": 5,
            "items": {
              "type": "string",
              "maxLength": 96
            }
          }
        }
      }
    }
  }
}
```

## 2. Deterministic Pre-Critic Sanity Report Schema (`pre_critic_audit.schema.json`)

Generated in **0 LLM tokens** by `triage_gatekeeper.run_pre_critic_checks()` and passed directly to `Superagent Critic` so the Critic never performs unverified mental math on units, witnesses, limits, or `Mathlib` file paths:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "PreCriticAuditReport",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "lean_import_check_mode",
    "proposal_checks"
  ],
  "properties": {
    "lean_import_check_mode": {
      "type": "string",
      "enum": [
        "verified_against_local_lake",
        "prefix_syntax_only_no_lake_root"
      ]
    },
    "proposal_checks": {
      "type": "array",
      "minItems": 3,
      "maxItems": 5,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "proposal_id",
          "dimensions_ok",
          "witness_ok",
          "boundary_regimes_ok",
          "hard_precheck_passed",
          "import_tractability_cap",
          "missing_lean_imports",
          "computed_limits_summary",
          "errors"
        ],
        "properties": {
          "proposal_id": {
            "type": "string"
          },
          "dimensions_ok": {
            "type": "boolean"
          },
          "witness_ok": {
            "type": "boolean"
          },
          "boundary_regimes_ok": {
            "type": [
              "boolean",
              "null"
            ],
            "description": "True/False when SymPy can solve for observable_symbol; null when implicit/differential."
          },
          "hard_precheck_passed": {
            "type": "boolean"
          },
          "import_tractability_cap": {
            "type": "integer",
            "minimum": 0,
            "maximum": 10
          },
          "missing_lean_imports": {
            "type": "array",
            "items": {
              "type": "string"
            }
          },
          "computed_limits_summary": {
            "type": "array",
            "items": {
              "type": "string"
            }
          },
          "errors": {
            "type": "array",
            "items": {
              "type": "string"
            }
          },
          "symmetry_ok": {
            "type": "boolean"
          },
          "quantitative_fit": {
            "type": ["object", "null"]
          }
        }
      }
    }
  }
}
```

## 3. Superagent Critic (v2.1 — Bound to Deterministic Precheck & Double-Blind Anonymized Blueprints)

### System Prompt (`superagent_critic_system.txt`)

```text
You are the Superagent Critic in a Lean 4 scientific discovery pipeline.
You receive:
  1. `phenomenon_description` (raw scientific phenomenon)
  2. `proposer_output` (`SketchProposerOutput` — anonymized mechanism blueprints stripped of author citations)
  3. `pre_critic_report` (`PreCriticAuditReport` computed deterministically by SymPy and the filesystem Lean import verifier)

### HARD BINDING TO DETERMINISTIC PRECHECK
- Do NOT override `pre_critic_report` with mental math:
  * If `dimensions_ok == false` or `boundary_regimes_ok == false`, you MUST set `dimensional_and_regime_consistent = false`.
  * If `witness_ok == false`, you MUST set `non_circular_and_non_vacuous = false`.
  * Your `lean4_tractability_score` MUST NOT exceed `import_tractability_cap`.

### YOUR SEMANTIC AUDIT DUTIES (WHAT CODE CANNOT CHECK)
1. TARGET FAITHFULNESS (`phenomenon_target_audit`):
   - Verify that `frozen_phenomenon_target` did not drop key experimental regimes or weaken strict monotonicity/conservation into trivial bounds.
2. ANTI-CIRCULARITY (`non_circular_and_non_vacuous`):
   - Even when `witness_ok == true`, set `non_circular_and_non_vacuous = false` if `structural_postulates` smuggle the macroscopic curve O directly as an unexplained ansatz rather than deriving it from microscopic/structural laws.
3. CALIBRATED 0-10 SCORES:
   - `scientific_validity_score`: Physical realism, conservation laws, parameter interpretability, and experimental falsifiability of `distinguishing_corollary`.
   - `deductive_soundness_score`: Whether `deductive_theorem_spine` closes `T + H |- O` cleanly without unstated singular limits, non-commuting limits, or missing regularity assumptions.
   - `lean4_tractability_score` (capped at `import_tractability_cap`):
     * 9-10 (`ready_in_mathlib`): Elementary real analysis, `Filter.Tendsto`, linear algebra, finite convexity.
     * 6-8 (`minor_glue_lemmas`): Algebraic/ODE steady-state uniqueness, finite Markov chains, custom algebraic structures.
     * 3-5 (`requires_axiom_postulate_layer`): Requires isolating core physical postulates or continuum existence theorems behind grounding linters.
     * 0-2 (`major_missing_theory_blocker`): Requires unformalized nonlinear PDE regularity or stochastic coarse-graining.
4. USER BRIEFING (`user_decision_brief`):
   - Deliver a candid 1-sentence recommendation plus an explicit `tradeoff_note` highlighting any Pareto tension between the richest physical mechanism and the lowest Lean 4 token cost.

Return ONLY valid JSON conforming strictly to `SuperagentCriticOutput`.
```

### Strict JSON Schema (`superagent_critic_output.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "SuperagentCriticOutput",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "phenomenon_target_audit",
    "proposal_audits",
    "user_decision_brief"
  ],
  "properties": {
    "phenomenon_target_audit": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "is_target_faithful",
        "target_defect_note"
      ],
      "properties": {
        "is_target_faithful": {
          "type": "boolean"
        },
        "target_defect_note": {
          "type": [
            "string",
            "null"
          ],
          "maxLength": 200
        }
      }
    },
    "proposal_audits": {
      "type": "array",
      "minItems": 3,
      "maxItems": 5,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "proposal_id",
          "dimensional_and_regime_consistent",
          "non_circular_and_non_vacuous",
          "scientific_validity_score",
          "deductive_soundness_score",
          "lean4_tractability_score",
          "mathlib_gap_tier",
          "estimated_lean_token_band",
          "primary_failure_or_risk",
          "critic_recommendation"
        ],
        "properties": {
          "proposal_id": {
            "type": "string",
            "pattern": "^P[1-5]_[a-z0-9_]{3,32}$"
          },
          "dimensional_and_regime_consistent": {
            "type": "boolean"
          },
          "non_circular_and_non_vacuous": {
            "type": "boolean"
          },
          "scientific_validity_score": {
            "type": "integer",
            "minimum": 0,
            "maximum": 10
          },
          "deductive_soundness_score": {
            "type": "integer",
            "minimum": 0,
            "maximum": 10
          },
          "lean4_tractability_score": {
            "type": "integer",
            "minimum": 0,
            "maximum": 10
          },
          "mathlib_gap_tier": {
            "type": "string",
            "enum": [
              "ready_in_mathlib",
              "minor_glue_lemmas",
              "requires_axiom_postulate_layer",
              "major_missing_theory_blocker"
            ]
          },
          "estimated_lean_token_band": {
            "type": "string",
            "enum": [
              "low_under_100k",
              "medium_100k_to_500k",
              "high_500k_to_2M",
              "prohibitive_over_2M"
            ]
          },
          "primary_failure_or_risk": {
            "type": "string",
            "maxLength": 220
          },
          "critic_recommendation": {
            "type": "string",
            "enum": [
              "PROMOTE_CANDIDATE",
              "PROMOTE_WITH_POSTULATE_LAYER",
              "REVISE_DEFECT",
              "REJECT"
            ]
          }
        }
      }
    },
    "user_decision_brief": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "headline_recommendation",
        "tradeoff_note",
        "surviving_shortlist"
      ],
      "properties": {
        "headline_recommendation": {
          "type": "string",
          "maxLength": 220
        },
        "tradeoff_note": {
          "type": "string",
          "maxLength": 240
        },
        "surviving_shortlist": {
          "type": "array",
          "minItems": 0,
          "maxItems": 3,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "proposal_id",
              "one_line_verdict"
            ],
            "properties": {
              "proposal_id": {
                "type": "string"
              },
              "one_line_verdict": {
                "type": "string",
                "maxLength": 160
              }
            }
          }
        }
      }
    }
  }
}
```

## 4. Zero-Token Deterministic Decision Gate Schemas (`UserFeedback` & `DecisionGateOutput`)

Instead of calling a third LLM, `triage_gatekeeper.run_decision_gate()` consumes `UserFeedback` (or `None` on initial pass) and produces `DecisionGateOutput` in pure Python with **0 tokens**:

### Strict `UserFeedback` Input Schema (`user_feedback.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "UserFeedback",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "selected_proposal_id",
    "vetoed_proposal_ids",
    "allow_postulate_layer",
    "approve_high_token_budget",
    "user_note"
  ],
  "properties": {
    "selected_proposal_id": {
      "type": [
        "string",
        "null"
      ],
      "description": "Explicit user winner override; null delegates choice to the deterministic rubric."
    },
    "vetoed_proposal_ids": {
      "type": "array",
      "maxItems": 5,
      "items": {
        "type": "string"
      }
    },
    "allow_postulate_layer": {
      "type": "boolean",
      "description": "Must be true before promoting a proposal in tier 'requires_axiom_postulate_layer'."
    },
    "approve_high_token_budget": {
      "type": "boolean",
      "description": "Must be true before promoting any proposal estimated above 100k Lean tokens."
    },
    "user_note": {
      "type": [
        "string",
        "null"
      ],
      "maxLength": 300
    }
  }
}
```

### Strict `DecisionGateOutput` Schema (`decision_gate_output.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "DecisionGateOutput",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "gate_action",
    "ranked_candidates",
    "user_prompt_question",
    "revision_directive",
    "lean4_handoff_contract"
  ],
  "properties": {
    "gate_action": {
      "type": "string",
      "enum": [
        "PROMOTE_TO_LEAN4",
        "AWAIT_USER_DECISION",
        "REVISE_SKETCHES",
        "ABORT_BUDGET_GUARD"
      ]
    },
    "ranked_candidates": {
      "type": "array",
      "minItems": 1,
      "maxItems": 5,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "proposal_id",
          "disqualified",
          "composite_score",
          "disposition_reason"
        ],
        "properties": {
          "proposal_id": {
            "type": "string"
          },
          "disqualified": {
            "type": "boolean"
          },
          "composite_score": {
            "type": "number",
            "minimum": 0,
            "maximum": 10
          },
          "disposition_reason": {
            "type": "string",
            "maxLength": 200
          },
          "symmetry_ok": {
            "type": "boolean"
          },
          "quantitative_fit": {
            "type": ["object", "null"]
          },
          "scientific_evidence_score": {
            "type": "number",
            "minimum": 0,
            "maximum": 10
          },
          "blocked_by_mathlib_only": {
            "type": "boolean"
          },
          "lean_proof_cost": {
            "type": ["object", "null"]
          }
        }
      }
    },
    "blocked_mathlib_queue": {
      "type": "array",
      "items": {
        "type": "object"
      }
    },
    "schedule_policy": {
      "type": ["object", "null"]
    },
    "rival_proposal_ids": {
      "type": "array",
      "items": {
        "type": "string"
      }
    },
    "user_prompt_question": {
      "type": [
        "string",
        "null"
      ],
      "maxLength": 420
    },
    "revision_directive": {
      "type": [
        "string",
        "null"
      ],
      "maxLength": 500
    },
    "lean4_handoff_contract": {
      "type": [
        "object",
        "null"
      ],
      "additionalProperties": false,
      "required": [
        "winning_proposal_id",
        "observable_spec_sha256",
        "locked_observable_spec",
        "mechanism_structure_spec",
        "mandatory_non_vacuity_obligation",
        "requires_postulate_linter",
        "target_theorem_informal_statement"
      ],
      "properties": {
        "winning_proposal_id": {
          "type": "string"
        },
        "observable_spec_sha256": {
          "type": "string",
          "pattern": "^[0-9a-f]{64}$",
          "description": "Canonical SHA-256 lock of frozen_phenomenon_target so the Lean prover cannot weaken O."
        },
        "locked_observable_spec": {
          "type": "string",
          "maxLength": 360
        },
        "mechanism_structure_spec": {
          "type": "string",
          "maxLength": 420
        },
        "mandatory_non_vacuity_obligation": {
          "type": "string",
          "maxLength": 200
        },
        "requires_postulate_linter": {
          "type": "boolean"
        },
        "target_theorem_informal_statement": {
          "type": "string",
          "maxLength": 320
        }
      }
    }
  }
}
```
