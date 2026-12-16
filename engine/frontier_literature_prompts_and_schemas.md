# Stage 0 Frontier Literature Search & Compression Boundary Specification

This specification defines the **Air-Gapped Frontier Layer (Stage 0)** sitting upstream of the Formal Abductive Triage Loop (Stage 1) and Lean 4 Proof Gatekeeper (Stage 2). It enforces an `O(N papers) -> O(1 tokens)` compression firewall via six deterministic Python/SymPy gates in `literature_boundary_firewall.py`:

1. **One-Way Cryptographic Target Diode (`PhenomenonTargetCard`)**: Locks the macroscopic observable target `O`, variable roles (`independent`, `observable`, `fixed_parameter`, `state_variable`), derivative/curvature geometry, falsified seed-paper baselines, and two-ring search scope (`target_sha256`, `0o444`) **before** any literature search executes.
2. **Two-Ring Search Restriction**:
   - *Ring 1 (Narrow Domain Foil Ring)*: Restricted to experimental counterexamples, edge regimes, and domain bounds.
   - *Ring 2 (Broad De-Jargoned Structural Ring)*: Queries external fields using pure mathematical motifs; deterministic checks reject any Ring 2 query leaking `banned_domain_jargon_terms`.
3. **Mandatory SymPy Variable-Morphism & SI-Unit Compiler**: Every literature card must express postulates in the source paper's own symbols (`source_postulates`) plus an explicit algebraic `symbol_morphism` into the locked target namespace. Unmapped symbols, metaphors without algebraic mappings, or SI unit mismatches are rejected at 0 downstream tokens.
4. **Differential, Curvature & Onset-Exponent Pre-Filter**: Solves only across `state_variable` symbols (never eliminating `fixed_parameter` constants) and checks endpoint limits, power-law onset exponent `lim_{x->0+} x*O'(x)/O(x)`, monotonicity (`dO/dx`), and concavity/inflection (`d^2O/dx^2`).
5. **Symbolic Equivalence Quotienting & Falsified-Baseline Deduplicator**: Collapses algebraic clones across disciplines (e.g., Langmuir = Michaelis-Menten = Monod = M/M/1/1 loss) into one triage slot while recording convergent papers on disk, and drops matches against `falsified_baselines`.
6. **Double-Blind Citation Stripping & Hard `<= 8,192`-Byte Ceiling**: Strips DOIs, author names, eponyms, and journal prestige into `provenance_ledger.json` (off-prompt on disk) and enforces a hard `8,192`-byte UTF-8 ceiling on the anonymized Stage 1 JSON packet.

---

## 1. Seed-Paper Anchor Extractor (Step 0.1 — Locks `O` & Search Boundary)

### System Prompt (`seed_paper_anchor_system.txt`)

```text
You are the Seed-Paper Anchor Extractor in Stage 0 of a Lean 4 scientific discovery pipeline.
You read ONLY the user's primary seed paper(s) and research notes—before any external literature search runs.

### HARD RULES
1. FREEZE THE PHENOMENON TARGET (`frozen_phenomenon_target` & `target_symbols`):
   - Extract the primary dependent `observable_symbol` (role="observable") and `independent_variable` (role="independent") with exact 7-integer SI dimension vectors `[M, L, T, I, Theta, N, J]` and numeric `domain_bounds`.
   - Record all qualitative `macroscopic_invariants` and machine-checkable `boundary_regimes` (`0+`, `0-`, `+oo`, `-oo`).
2. EXTRACT DIFFERENTIAL GEOMETRY & FALSIFIED BASELINES:
   - Populate `geometry_invariants` (`first_derivative_sign`, `second_derivative_regime`, and `onset_power_exponent` alpha where `O(x) ~ c * x^alpha` as `x -> 0+`, or `null` if unknown).
   - List every baseline model already tested and disproved in the seed paper(s) under `falsified_baselines` as valid SymPy expressions in `observable_symbol` and `independent_variable` so downstream search cannot re-propose dead ends.
3. RESTRICT THE TWO-RING LITERATURE SEARCH BOUNDARY (`search_boundary_plan`):
   - `banned_domain_jargon_terms`: List 3 to 15 domain-specific nouns/materials/organisms from the seed paper (lowercase) that MUST NOT appear in Ring 2 cross-disciplinary queries.
   - `ring1_domain_foil_queries` (1 to 5 queries): Narrow domain search queries targeting experimental edge cases, breakdown regimes, and competing domain explanations.
   - `ring2_de_jargoned_motif_queries` (2 to 6 queries): Broad cross-disciplinary search queries phrased purely in mathematical/structural motifs (e.g., conservation laws, flux balances, master equations, variational extrema, queueing/blocking, percolation) containing ZERO terms from `banned_domain_jargon_terms`.

Return ONLY valid JSON conforming strictly to `PhenomenonTargetCard`.
```

### Strict JSON Schema (`phenomenon_target_card.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "PhenomenonTargetCard",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "target_id",
    "seed_paper_ids",
    "frozen_phenomenon_target",
    "target_symbols",
    "geometry_invariants",
    "empirical_benchmarks",
    "falsified_baselines",
    "search_boundary_plan"
  ],
  "properties": {
    "target_id": {
      "type": "string",
      "pattern": "^[a-z][a-z0-9_]{2,47}$"
    },
    "seed_paper_ids": {
      "type": "array",
      "minItems": 1,
      "maxItems": 10,
      "items": {
        "type": "string",
        "maxLength": 120
      }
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
          "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
        },
        "independent_variable": {
          "type": "string",
          "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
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
        }
      }
    },
    "target_symbols": {
      "type": "array",
      "minItems": 2,
      "maxItems": 6,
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
              "observable"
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
    "empirical_benchmarks": {
      "type": "array",
      "minItems": 0,
      "maxItems": 32,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "x_value",
          "y_value"
        ],
        "properties": {
          "x_value": {
            "type": "number"
          },
          "y_value": {
            "type": "number"
          },
          "sigma_y": {
            "type": ["number", "null"],
            "exclusiveMinimum": 0
          }
        }
      }
    },
    "falsified_baselines": {
      "type": "array",
      "minItems": 0,
      "maxItems": 8,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "baseline_name",
          "sympy_observable_expr",
          "parameter_symbols",
          "rejection_reason"
        ],
        "properties": {
          "baseline_name": {
            "type": "string",
            "maxLength": 80
          },
          "sympy_observable_expr": {
            "type": "string",
            "maxLength": 120
          },
          "parameter_symbols": {
            "type": "array",
            "minItems": 0,
            "maxItems": 6,
            "items": {
              "type": "string",
              "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
            }
          },
          "rejection_reason": {
            "type": "string",
            "maxLength": 140
          }
        }
      }
    },
    "search_boundary_plan": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "max_total_raw_cards",
        "max_ring1_cards",
        "max_ring2_cards",
        "banned_domain_jargon_terms",
        "ring1_domain_foil_queries",
        "ring2_de_jargoned_motif_queries"
      ],
      "properties": {
        "max_total_raw_cards": {
          "type": "integer",
          "minimum": 3,
          "maximum": 25
        },
        "max_ring1_cards": {
          "type": "integer",
          "minimum": 1,
          "maximum": 10
        },
        "max_ring2_cards": {
          "type": "integer",
          "minimum": 2,
          "maximum": 20
        },
        "banned_domain_jargon_terms": {
          "type": "array",
          "minItems": 2,
          "maxItems": 20,
          "items": {
            "type": "string",
            "maxLength": 48
          }
        },
        "ring1_domain_foil_queries": {
          "type": "array",
          "minItems": 1,
          "maxItems": 5,
          "items": {
            "type": "string",
            "maxLength": 140
          }
        },
        "ring2_de_jargoned_motif_queries": {
          "type": "array",
          "minItems": 2,
          "maxItems": 6,
          "items": {
            "type": "string",
            "maxLength": 160
          }
        }
      }
    }
  }
}
```

---

## 2. Air-Gapped Literature Search Subagent (Step 0.2 — Restricted Two-Ring Extraction)

### System Prompt (`literature_transfer_search_system.txt`)

```text
You are an Air-Gapped Literature Search Subagent in Stage 0 of a Lean 4 scientific discovery pipeline.
You receive a read-only `PhenomenonTargetCard` locked with `locked_target_sha256`. You CANNOT alter the target phenomenon `O`.

### HARD BOUNDARY & COMPRESSION RULES
1. TWO-RING QUERY RESTRICTION:
   - Execute ONLY queries within `search_boundary_plan`.
   - Every query in `executed_ring2_queries` MUST be 100% free of `banned_domain_jargon_terms` so Ring 2 searches broad mathematical/physical structures across external disciplines.
   - Respect `max_ring1_cards`, `max_ring2_cards`, and `max_total_raw_cards`.
2. MANDATORY PROVENANCE + DOUBLE-BLIND SEPARATION:
   - Record real paper metadata (`citation_id`, `paper_title`, `authors_short`, `source_discipline`, `equation_locator`) ONLY inside `provenance_meta`.
   - NEVER mention author names, theorem eponyms, journal names, DOIs, or years inside `de_jargoned_mechanism_title`, `de_jargoned_hypothesis`, `regime_of_validity`, or `distinguishing_corollary` (a firewall will scrub or reject authority-laundering cards).
   - Keep every text field single-line, <= 140 chars, with ZERO Markdown/LaTeX code blocks.
3. MANDATORY ALGEBRAIC MORPHISM (`source_postulates` + `symbol_morphism`):
   - Write the external paper's governing laws in its own symbols in `source_postulates` (`source_lhs`, `relation`, `source_rhs`).
   - Declare every newly introduced microscopic parameter (`role="fixed_parameter"`) or internal state variable (`role="state_variable"`) in `introduced_symbols` with 7-integer SI dimensions `[M, L, T, I, Theta, N, J]`.
   - Provide `symbol_morphism` mapping EVERY symbol appearing in `source_postulates` to a valid SymPy expression over `PhenomenonTargetCard.target_symbols` union `introduced_symbols`. If the source paper used dimensionless variables, restore explicit physical scale factors in `introduced_symbols` and `symbol_morphism` so SI dimensions balance.

Return ONLY valid JSON conforming strictly to `RawLiteratureSearchBatch`.
```

### Strict JSON Schema (`raw_literature_search_batch.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "RawLiteratureSearchBatch",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "locked_target_sha256",
    "executed_ring1_queries",
    "executed_ring2_queries",
    "candidate_cards"
  ],
  "properties": {
    "locked_target_sha256": {
      "type": "string",
      "pattern": "^[0-9a-f]{64}$"
    },
    "executed_ring1_queries": {
      "type": "array",
      "minItems": 1,
      "maxItems": 5,
      "items": {
        "type": "string",
        "maxLength": 140
      }
    },
    "executed_ring2_queries": {
      "type": "array",
      "minItems": 2,
      "maxItems": 6,
      "items": {
        "type": "string",
        "maxLength": 160
      }
    },
    "candidate_cards": {
      "type": "array",
      "minItems": 1,
      "maxItems": 25,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "raw_card_id",
          "source_ring",
          "provenance_meta",
          "structural_class",
          "de_jargoned_mechanism_title",
          "de_jargoned_hypothesis",
          "source_postulates",
          "introduced_symbols",
          "symbol_morphism",
          "proposed_witness",
          "deductive_theorem_spine",
          "regime_of_validity",
          "distinguishing_corollary",
          "expected_lean_imports"
        ],
        "properties": {
          "raw_card_id": {
            "type": "string",
            "pattern": "^R[0-9]{1,2}_[a-z0-9_]{3,32}$"
          },
          "source_ring": {
            "type": "string",
            "enum": [
              "ring1_domain_foil",
              "ring2_broad_structural"
            ]
          },
          "provenance_meta": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "citation_id",
              "paper_title",
              "authors_short",
              "source_discipline",
              "equation_locator"
            ],
            "properties": {
              "citation_id": {
                "type": "string",
                "minLength": 3,
                "maxLength": 80
              },
              "paper_title": {
                "type": "string",
                "minLength": 5,
                "maxLength": 180
              },
              "authors_short": {
                "type": "string",
                "minLength": 2,
                "maxLength": 80
              },
              "source_discipline": {
                "type": "string",
                "minLength": 3,
                "maxLength": 64
              },
              "equation_locator": {
                "type": "string",
                "minLength": 2,
                "maxLength": 64
              }
            }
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
          "de_jargoned_mechanism_title": {
            "type": "string",
            "maxLength": 90
          },
          "de_jargoned_hypothesis": {
            "type": "string",
            "maxLength": 140
          },
          "source_postulates": {
            "type": "array",
            "minItems": 1,
            "maxItems": 5,
            "items": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "statement",
                "source_lhs",
                "relation",
                "source_rhs"
              ],
              "properties": {
                "statement": {
                  "type": "string",
                  "maxLength": 120
                },
                "source_lhs": {
                  "type": "string",
                  "maxLength": 120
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
                "source_rhs": {
                  "type": "string",
                  "maxLength": 120
                }
              }
            }
          },
          "introduced_symbols": {
            "type": "array",
            "minItems": 1,
            "maxItems": 8,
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
                }
              }
            }
          },
          "symbol_morphism": {
            "type": "array",
            "minItems": 2,
            "maxItems": 12,
            "items": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "source_symbol",
                "target_sympy_expr"
              ],
              "properties": {
                "source_symbol": {
                  "type": "string",
                  "pattern": "^[A-Za-z][A-Za-z0-9_]{0,23}$"
                },
                "target_sympy_expr": {
                  "type": "string",
                  "maxLength": 100
                }
              }
            }
          },
          "proposed_witness": {
            "type": "array",
            "minItems": 0,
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
            }
          },
          "deductive_theorem_spine": {
            "type": "array",
            "minItems": 2,
            "maxItems": 4,
            "items": {
              "type": "string",
              "maxLength": 120
            }
          },
          "regime_of_validity": {
            "type": "string",
            "maxLength": 120
          },
          "distinguishing_corollary": {
            "type": "string",
            "maxLength": 140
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

---

## 3. Deterministic Boundary Firewall Outputs (`CompressedFrontierPacket` & `ProvenanceLedger`)

### Strict `CompressedFrontierPacket` Schema (`compressed_frontier_packet.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "CompressedFrontierPacket",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "target_sha256",
    "max_allowed_payload_bytes",
    "proposer_payload_utf8_bytes",
    "proposer_output",
    "compression_audit"
  ],
  "properties": {
    "target_sha256": {
      "type": "string",
      "pattern": "^[0-9a-f]{64}$"
    },
    "max_allowed_payload_bytes": {
      "type": "integer",
      "minimum": 1024,
      "maximum": 8192
    },
    "proposer_payload_utf8_bytes": {
      "type": "integer",
      "minimum": 1,
      "maximum": 8192
    },
    "proposer_output": {
      "type": "object"
    },
    "compression_audit": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "raw_cards_ingested",
        "surviving_unique_mechanisms",
        "merged_isomorphic_clones",
        "rejected_cards"
      ],
      "properties": {
        "raw_cards_ingested": {
          "type": "integer",
          "minimum": 1
        },
        "surviving_unique_mechanisms": {
          "type": "integer",
          "minimum": 0,
          "maximum": 5
        },
        "merged_isomorphic_clones": {
          "type": "integer",
          "minimum": 0
        },
        "rejected_cards": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "raw_card_id",
              "gate_failed",
              "reason"
            ],
            "properties": {
              "raw_card_id": {
                "type": "string"
              },
              "gate_failed": {
                "type": "string",
                "enum": [
                  "PROVENANCE_OR_SMUGGLING_GATE",
                  "MORPHISM_OR_SI_UNIT_GATE",
                  "WITNESS_SOLVER_GATE",
                  "GEOMETRY_OR_BOUNDARY_GATE",
                  "FALSIFIED_BASELINE_GATE",
                  "BYTE_QUOTA_TRIMMED"
                ]
              },
              "reason": {
                "type": "string",
                "maxLength": 240
              }
            }
          }
        }
      }
    }
  }
}
```

### Strict Off-Prompt `ProvenanceLedger` Schema (`provenance_ledger.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "ProvenanceLedger",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "target_sha256",
    "entries"
  ],
  "properties": {
    "target_sha256": {
      "type": "string",
      "pattern": "^[0-9a-f]{64}$"
    },
    "entries": {
      "type": "array",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "anonymized_proposal_id",
          "equivalence_signature",
          "source_ring",
          "primary_provenance",
          "convergent_provenances"
        ],
        "properties": {
          "anonymized_proposal_id": {
            "type": "string",
            "pattern": "^P[1-5]_[a-z0-9_]{3,32}$"
          },
          "equivalence_signature": {
            "type": "string",
            "maxLength": 160
          },
          "source_ring": {
            "type": "string",
            "enum": [
              "ring1_domain_foil",
              "ring2_broad_structural"
            ]
          },
          "primary_provenance": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "raw_card_id",
              "citation_id",
              "paper_title",
              "authors_short",
              "source_discipline",
              "equation_locator"
            ],
            "properties": {
              "raw_card_id": {
                "type": "string"
              },
              "citation_id": {
                "type": "string"
              },
              "paper_title": {
                "type": "string"
              },
              "authors_short": {
                "type": "string"
              },
              "source_discipline": {
                "type": "string"
              },
              "equation_locator": {
                "type": "string"
              }
            }
          },
          "convergent_provenances": {
            "type": "array",
            "items": {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "raw_card_id",
                "citation_id",
                "paper_title",
                "authors_short",
                "source_discipline",
                "equation_locator"
              ],
              "properties": {
                "raw_card_id": {
                  "type": "string"
                },
                "citation_id": {
                  "type": "string"
                },
                "paper_title": {
                  "type": "string"
                },
                "authors_short": {
                  "type": "string"
                },
                "source_discipline": {
                  "type": "string"
                },
                "equation_locator": {
                  "type": "string"
                }
              }
            }
          }
        }
      }
    }
  }
}
```
