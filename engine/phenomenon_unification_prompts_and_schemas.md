# Incremental Phenomenon Atlas & Multi-Regime Mathematical Unification Specification

This specification defines **Stage -1 (Incremental Phenomenon Atlas & Multi-Regime Unification Engine)** for collecting a large, growing corpus of local experimental/theoretical phenomena `{O_1, ..., O_K}` over a **shared physical state space** and synthesizing a **single unified mathematical formulation `M*`** prior to Lean 4 formalization.

## Architectural Guarantees

1. **`O(1)` Incremental Append-Only Ingestion (`phenomenon_atlas.jsonl`)**:
   - Shared canonical variables and 7D SI vectors live in `state_space_registry.json` (monotonically extensible; existing symbol SI dimensions are immutable).
   - Each new paper/observation is mapped into the shared state space once and appended without re-reading prior papers.
2. **Zero-Token Buckingham-Pi, Subsumption Lattice & Basis Compression (`<= 6,144` bytes)**:
   - SymPy computes the exact rational nullspace of the `7 x M` SI matrix to extract dimensionless `Pi`-groups.
   - Clusters equivalent observations (accumulating support weights `w_c`), detects directed specialization edges (`dimensional_slice`, `dynamical_steady_state`, `asymptotic_onset_limit`, `perturbative_regime_transition`), quarantines low-support conflicting artifacts, and emits a `<= 6,144`-byte `SufficientPhenomenonBasis`.
3. **Zero-Token Specialization Closure & Minimum-Description-Length (MDL) Unification Scorer**:
   - Evaluates candidate master formulations across 5 canonical mathematical paradigms (`variational_free_energy`, `dissipative_gradient_flow_ode`, `conservation_constitutive_pde`, `stochastic_master_equation`, `renormalization_scaling_law`).
   - Verifies per-regime specialization maps `sigma_c`, constructive per-regime non-vacuity witnesses, and ranks theories by `UnificationGain` (crushing piecewise patchwork formulas).
4. **Joint Multi-Regime Lean 4 Lock (`LockedUnifiedSpec.lean`)**:
   - Requires **one shared `MasterMechanism` type** and `#print axioms`-verified pure-Mathlib witnesses `Nonempty {m : MasterMechanism // Regime_c m}` for **every** basis regime `c`, preventing vacuous `Regime_c := False` cheats.

---

## 1. Incremental Atomic Phenomenon Extractor (Tier 1 — Streaming Ingestion)

### System Prompt (`atomic_phenomenon_extractor_system.txt`)

```text
You are the Incremental Phenomenon Extractor for a persistent scientific Phenomenon Atlas.
You receive:
  1. `state_space_registry` (`StateSpaceRegistry` defining canonical physical variables and 7D SI units)
  2. One local scientific paper, experimental dataset summary, or regime note.

### HARD RULES
1. ALIGN TO SHARED STATE SPACE:
   - Map all paper-local variable names to canonical symbols in `state_space_registry` via `symbol_alignment` (including numeric unit conversion factors if the paper uses non-SI multiples such as bar -> 100000 * P).
   - Only declare a symbol in `introduced_registry_extensions` if the paper varies or measures a physical quantity genuinely absent from `state_space_registry`; never redefine existing symbol dimensions.
2. RECORD REGIME SLICES & INVARIANTS:
   - Explicitly list which canonical control axes are varied (`varied_variables`) and which are held constant or taken to a limit (`fixed_conditions`).
   - Classify `operator_time_class`, `conservation_geometry_class`, `geometry_invariants` (`first_derivative_sign`, `second_derivative_regime`, `onset_power_exponent`), and `boundary_regimes`.
   - When an explicit local empirical/analytical scaling or steady-state relation is reported, provide it in canonical symbols in `local_sympy_law` (or `null` if purely qualitative).

Return ONLY valid JSON conforming strictly to `LocalPhenomenonRecord`.
```

### Strict `StateSpaceRegistry` Schema (`state_space_registry.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "StateSpaceRegistry",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "registry_id",
    "domain_description",
    "canonical_symbols"
  ],
  "properties": {
    "registry_id": {
      "type": "string",
      "pattern": "^[a-z][a-z0-9_]{2,47}$"
    },
    "domain_description": {
      "type": "string",
      "maxLength": 200
    },
    "canonical_symbols": {
      "type": "array",
      "minItems": 2,
      "maxItems": 24,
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
            }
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
    }
  }
}
```

### Strict `LocalPhenomenonRecord` Schema (`local_phenomenon_record.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "LocalPhenomenonRecord",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "phenomenon_id",
    "source_paper_id",
    "regime_title",
    "primary_observable",
    "primary_control_variable",
    "varied_variables",
    "fixed_conditions",
    "operator_time_class",
    "conservation_geometry_class",
    "geometry_invariants",
    "boundary_regimes",
    "local_sympy_law",
    "local_law_parameters",
    "introduced_registry_extensions",
    "symbol_alignment"
  ],
  "properties": {
    "phenomenon_id": {
      "type": "string",
      "pattern": "^[A-Za-z0-9_]{3,48}$"
    },
    "source_paper_id": {
      "type": "string",
      "minLength": 3,
      "maxLength": 100
    },
    "regime_title": {
      "type": "string",
      "maxLength": 110
    },
    "primary_observable": {
      "type": "string",
      "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
    },
    "primary_control_variable": {
      "type": "string",
      "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
    },
    "varied_variables": {
      "type": "array",
      "minItems": 1,
      "maxItems": 6,
      "items": {
        "type": "string",
        "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
      }
    },
    "fixed_conditions": {
      "type": "array",
      "minItems": 0,
      "maxItems": 6,
      "items": {
        "type": "string",
        "maxLength": 80
      }
    },
    "operator_time_class": {
      "type": "string",
      "enum": [
        "static_equilibrium",
        "monotone_relaxation",
        "oscillatory_wave",
        "hysteretic_bifurcation",
        "stochastic_fluctuation"
      ]
    },
    "conservation_geometry_class": {
      "type": "string",
      "enum": [
        "unbounded_cone",
        "finite_capacity_simplex",
        "conserved_integral",
        "periodic_manifold"
      ]
    },
    "geometry_invariants": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "first_derivative_sign",
        "second_derivative_regime",
        "onset_power_exponent"
      ],
      "properties": {
        "first_derivative_sign": {
          "type": "string",
          "enum": [
            "strictly_positive",
            "non_negative",
            "strictly_negative",
            "non_positive",
            "non_monotone",
            "unspecified"
          ]
        },
        "second_derivative_regime": {
          "type": "string",
          "enum": [
            "strictly_concave",
            "strictly_convex",
            "has_positive_inflection",
            "unspecified"
          ]
        },
        "onset_power_exponent": {
          "type": [
            "number",
            "null"
          ]
        },
        "essential_singularity_onset": {
          "type": "boolean"
        }
      }
    },
    "boundary_regimes": {
      "type": "array",
      "minItems": 0,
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
            "maxLength": 120
          }
        }
      }
    },
    "local_sympy_law": {
      "type": [
        "string",
        "null"
      ],
      "maxLength": 140
    },
    "local_law_parameters": {
      "type": "array",
      "minItems": 0,
      "maxItems": 6,
      "items": {
        "type": "string",
        "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
      }
    },
    "introduced_registry_extensions": {
      "type": "array",
      "minItems": 0,
      "maxItems": 4,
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
            }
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
    },
    "symbol_alignment": {
      "type": "array",
      "minItems": 2,
      "maxItems": 12,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "paper_symbol",
          "canonical_sympy_expr"
        ],
        "properties": {
          "paper_symbol": {
            "type": "string",
            "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
          },
          "canonical_sympy_expr": {
            "type": "string",
            "maxLength": 80
          }
        }
      }
    }
  }
}
```

---

## 2. Zero-Token Sufficient Phenomenon Basis (`SufficientPhenomenonBasis`)

Emitted in **0 LLM tokens** (`<= 6,144` UTF-8 bytes) by `phenomenon_atlas_unifier.compile_atlas_basis()`:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "SufficientPhenomenonBasis",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "registry_id",
    "atlas_snapshot_sha256",
    "total_records_ingested",
    "buckingham_pi_groups",
    "recommended_paradigms",
    "spanning_clusters",
    "subsumption_edges",
    "quarantined_anomalies",
    "basis_utf8_bytes"
  ],
  "properties": {
    "registry_id": {
      "type": "string"
    },
    "atlas_snapshot_sha256": {
      "type": "string",
      "pattern": "^[0-9a-f]{64}$"
    },
    "total_records_ingested": {
      "type": "integer",
      "minimum": 1
    },
    "buckingham_pi_groups": {
      "type": "array",
      "items": {
        "type": "string",
        "maxLength": 120
      }
    },
    "recommended_paradigms": {
      "type": "array",
      "minItems": 1,
      "maxItems": 5,
      "items": {
        "type": "string",
        "enum": [
          "variational_free_energy",
          "dissipative_gradient_flow_ode",
          "conservation_constitutive_pde",
          "stochastic_master_equation",
          "renormalization_scaling_law"
        ]
      }
    },
    "spanning_clusters": {
      "type": "array",
      "minItems": 1,
      "maxItems": 8,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "cluster_id",
          "basis_role",
          "support_weight",
          "medoid_regime_title",
          "primary_observable",
          "primary_control_variable",
          "varied_variables",
          "operator_time_class",
          "conservation_geometry_class",
          "canonical_curve_signature",
          "geometry_invariants",
          "boundary_regimes"
        ],
        "properties": {
          "cluster_id": {
            "type": "string",
            "pattern": "^C[1-9][0-9]*_[a-z0-9_]{2,28}$"
          },
          "basis_role": {
            "type": "string",
            "enum": [
              "maximal_parent",
              "core_medoid",
              "boundary_counterexample",
              "promoted_anomaly"
            ]
          },
          "support_weight": {
            "type": "integer",
            "minimum": 1
          },
          "medoid_regime_title": {
            "type": "string",
            "maxLength": 110
          },
          "primary_observable": {
            "type": "string"
          },
          "primary_control_variable": {
            "type": "string"
          },
          "varied_variables": {
            "type": "array",
            "items": {
              "type": "string"
            }
          },
          "operator_time_class": {
            "type": "string"
          },
          "conservation_geometry_class": {
            "type": "string"
          },
          "canonical_curve_signature": {
            "type": "string",
            "maxLength": 160
          },
          "geometry_invariants": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "first_derivative_sign",
              "second_derivative_regime",
              "onset_power_exponent"
            ],
            "properties": {
              "first_derivative_sign": {
                "type": "string"
              },
              "second_derivative_regime": {
                "type": "string"
              },
              "onset_power_exponent": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "essential_singularity_onset": {
                "type": "boolean"
              }
            }
          },
          "empirical_dataset": {
            "type": "array",
            "minItems": 0,
            "maxItems": 16,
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
          },
          "boundary_regimes": {
            "type": "array",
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
                  "type": "string"
                },
                "approaches": {
                  "type": "string"
                },
                "expected_limit_kind": {
                  "type": "string"
                },
                "expected_behavior": {
                  "type": "string"
                }
              }
            }
          }
        }
      }
    },
    "subsumption_edges": {
      "type": "array",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "specialized_cluster_id",
          "general_cluster_id",
          "relation_kind",
          "transition_note"
        ],
        "properties": {
          "specialized_cluster_id": {
            "type": "string"
          },
          "general_cluster_id": {
            "type": "string"
          },
          "relation_kind": {
            "type": "string",
            "enum": [
              "dimensional_slice",
              "dynamical_steady_state",
              "asymptotic_onset_limit",
              "perturbative_regime_transition"
            ]
          },
          "transition_note": {
            "type": "string",
            "maxLength": 140
          }
        }
      }
    },
    "quarantined_anomalies": {
      "type": "array",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "phenomenon_id",
          "reason"
        ],
        "properties": {
          "phenomenon_id": {
            "type": "string"
          },
          "reason": {
            "type": "string",
            "maxLength": 160
          }
        }
      }
    },
    "anomaly_hidden_variable_triggers": {
      "type": "array",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "phenomenon_id",
          "anomaly_kind",
          "candidate_hidden_variables",
          "hypothesis_prompt"
        ],
        "properties": {
          "phenomenon_id": {
            "type": "string"
          },
          "anomaly_kind": {
            "type": "string",
            "maxLength": 64
          },
          "candidate_hidden_variables": {
            "type": "array",
            "items": {
              "type": "string",
              "maxLength": 40
            }
          },
          "hypothesis_prompt": {
            "type": "string",
            "maxLength": 180
          }
        }
      }
    },
    "basis_utf8_bytes": {
      "type": "integer",
      "minimum": 1,
      "maximum": 6144
    }
  }
}
```

---

## 3. Master Unification Proposer & MDL Tournament Schemas (Tier 3)

### System Prompt (`master_unification_proposer_system.txt`)

```text
You are the Master Unification Theorist in a neuro-symbolic Lean 4 scientific discovery pipeline.
You receive ONLY the compressed `SufficientPhenomenonBasis` (`<= 6 KB`) summarizing `K` phenomena across a shared `StateSpaceRegistry`, including Buckingham-Pi dimensionless groups and the directed Subsumption Lattice.

### HARD UNIFICATION RULES
1. CHOOSE PARSIMONIOUS MASTER FORMULATIONS (NO PIECEWISE PATCHWORKS):
   - Propose 2 to 4 distinct `MasterFormulationCandidate` theories using the recommended mathematical paradigms (`variational_free_energy`, `dissipative_gradient_flow_ode`, `conservation_constitutive_pde`, `stochastic_master_equation`, `renormalization_scaling_law`).
   - NEVER use piecewise `if/else` patches; a genuine unified model derives multiple clusters from ONE small set of `master_postulates` and `universal_symbols`.
2. EXPLICIT PER-REGIME SPECIALIZATIONS (`regime_specializations`):
   - For each `cluster_id` in `spanning_clusters` explained by your candidate, provide `substitutions` (e.g., setting a time derivative `dq_dt -> 0` for steady-state clusters, setting an interaction coupling `E_int -> 0` for non-interacting limits, or `asymptotic_regime` in `["full_domain", "onset_zero_plus", "ceiling_plus_oo"]`) plus a valid `regime_witness` proving that regime is inhabited.
   - A deterministic SymPy MDL scorer will verify every specialization and rank theories by `UnificationGain = WeightedInvariantsCovered / (Postulates + UniversalParams + ExtraRegimeConstraints)`.

Return ONLY valid JSON conforming strictly to `MasterUnificationProposalBatch`.
```

### Strict `MasterUnificationProposalBatch` Schema (`master_unification_proposal_batch.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "MasterUnificationProposalBatch",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "atlas_snapshot_sha256",
    "candidates"
  ],
  "properties": {
    "atlas_snapshot_sha256": {
      "type": "string",
      "pattern": "^[0-9a-f]{64}$"
    },
    "candidates": {
      "type": "array",
      "minItems": 2,
      "maxItems": 4,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "formulation_id",
          "formulation_paradigm",
          "title",
          "scientific_core",
          "universal_symbols",
          "master_postulates",
          "regime_specializations",
          "distinguishing_new_prediction",
          "expected_lean_imports"
        ],
        "properties": {
          "formulation_id": {
            "type": "string",
            "pattern": "^U[1-4]_[a-z0-9_]{3,32}$"
          },
          "formulation_paradigm": {
            "type": "string",
            "enum": [
              "variational_free_energy",
              "dissipative_gradient_flow_ode",
              "conservation_constitutive_pde",
              "stochastic_master_equation",
              "renormalization_scaling_law"
            ]
          },
          "title": {
            "type": "string",
            "maxLength": 100
          },
          "scientific_core": {
            "type": "string",
            "maxLength": 180
          },
          "universal_symbols": {
            "type": "array",
            "minItems": 1,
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
                  }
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
          "master_postulates": {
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
                  "maxLength": 140
                },
                "sympy_lhs": {
                  "type": "string",
                  "maxLength": 140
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
                  "maxLength": 140
                }
              }
            }
          },
          "regime_specializations": {
            "type": "array",
            "minItems": 1,
            "maxItems": 8,
            "items": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "cluster_id",
                "regime_condition_note",
                "asymptotic_regime",
                "substitutions",
                "regime_witness"
              ],
              "properties": {
                "cluster_id": {
                  "type": "string"
                },
                "regime_condition_note": {
                  "type": "string",
                  "maxLength": 120
                },
                "asymptotic_regime": {
                  "type": "string",
                  "enum": [
                    "full_domain",
                    "onset_zero_plus",
                    "ceiling_plus_oo",
                    "singular_limit_zero_plus",
                    "essential_singularity_zero_plus"
                  ]
                },
                "substitutions": {
                  "type": "array",
                  "minItems": 0,
                  "maxItems": 5,
                  "items": {
                    "type": "object",
                    "additionalProperties": false,
                    "required": [
                      "target_symbol",
                      "assigned_sympy_expr"
                    ],
                    "properties": {
                      "target_symbol": {
                        "type": "string"
                      },
                      "assigned_sympy_expr": {
                        "type": "string",
                        "maxLength": 80
                      }
                    }
                  }
                },
                "regime_witness": {
                  "type": "array",
                  "minItems": 0,
                  "maxItems": 12,
                  "items": {
                    "type": "object",
                    "additionalProperties": false,
                    "required": [
                      "symbol",
                      "value"
                    ],
                    "properties": {
                      "symbol": {
                        "type": "string"
                      },
                      "value": {
                        "type": "number"
                      }
                    }
                  }
                }
              }
            }
          },
          "distinguishing_new_prediction": {
            "type": "string",
            "maxLength": 160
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

### Strict `UnifiedTheoryDecisionPacket` Schema (`unified_theory_decision_packet.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "UnifiedTheoryDecisionPacket",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "atlas_snapshot_sha256",
    "unification_action",
    "selected_formulation_id",
    "ranked_formulations",
    "unified_lean4_handoff_contract"
  ],
  "properties": {
    "atlas_snapshot_sha256": {
      "type": "string",
      "pattern": "^[0-9a-f]{64}$"
    },
    "unification_action": {
      "type": "string",
      "enum": [
        "PROMOTE_UNIFIED_THEORY_TO_LEAN4",
        "INSUFFICIENT_COVERAGE_REVISE"
      ]
    },
    "selected_formulation_id": {
      "type": [
        "string",
        "null"
      ]
    },
    "ranked_formulations": {
      "type": "array",
      "minItems": 1,
      "maxItems": 4,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "formulation_id",
          "formulation_paradigm",
          "dimensions_ok",
          "verified_cluster_ids",
          "failed_cluster_notes",
          "weighted_invariants_explained",
          "description_length_cost",
          "mdl_unification_gain",
          "cluster_coverage_ratio",
          "disqualified",
          "disposition_reason"
        ],
        "properties": {
          "formulation_id": {
            "type": "string"
          },
          "formulation_paradigm": {
            "type": "string"
          },
          "dimensions_ok": {
            "type": "boolean"
          },
          "verified_cluster_ids": {
            "type": "array",
            "items": {
              "type": "string"
            }
          },
          "failed_cluster_notes": {
            "type": "array",
            "items": {
              "type": "string"
            }
          },
          "weighted_invariants_explained": {
            "type": "number"
          },
          "description_length_cost": {
            "type": "number"
          },
          "mdl_unification_gain": {
            "type": "number"
          },
          "cluster_coverage_ratio": {
            "type": "number"
          },
          "disqualified": {
            "type": "boolean"
          },
          "disposition_reason": {
            "type": "string",
            "maxLength": 220
          },
          "symmetry_ok": {
            "type": "boolean"
          },
          "quantitative_fit": {
            "type": ["object", "null"]
          },
          "evidence_coverage_accounting": {
            "type": ["object", "null"]
          },
          "physics_epistemic_score": {
            "type": "number"
          }
        }
      }
    },
    "rival_formulation_ids": {
      "type": "array",
      "items": {
        "type": "string"
      }
    },
    "unified_lean4_handoff_contract": {
      "type": [
        "object",
        "null"
      ],
      "additionalProperties": false,
      "required": [
        "winning_formulation_id",
        "formulation_paradigm",
        "atlas_snapshot_sha256",
        "verified_regime_obligations",
        "master_postulates_summary",
        "mdl_unification_gain",
        "requires_postulate_linter"
      ],
      "properties": {
        "winning_formulation_id": {
          "type": "string"
        },
        "formulation_paradigm": {
          "type": "string"
        },
        "atlas_snapshot_sha256": {
          "type": "string",
          "pattern": "^[0-9a-f]{64}$"
        },
        "verified_regime_obligations": {
          "type": "array",
          "minItems": 1,
          "maxItems": 8,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "cluster_id",
              "regime_ident",
              "regime_condition_note"
            ],
            "properties": {
              "cluster_id": {
                "type": "string"
              },
              "regime_ident": {
                "type": "string",
                "pattern": "^Regime_[1-8]$"
              },
              "regime_condition_note": {
                "type": "string"
              }
            }
          }
        },
        "master_postulates_summary": {
          "type": "string",
          "maxLength": 420
        },
        "mdl_unification_gain": {
          "type": "number"
        },
        "requires_postulate_linter": {
          "type": "boolean"
        }
      }
    }
  }
}
```
