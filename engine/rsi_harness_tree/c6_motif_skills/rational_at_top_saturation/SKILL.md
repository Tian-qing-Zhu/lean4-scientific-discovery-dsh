# Skill: Rational Saturation (`Filter.atTop`) & Monotonicity

- Rewrite `N * (k * x / (k * x + d))` eventually on `Filter.atTop` via `Filter.eventually_ge_atTop (0 : ℝ)` to `N * (1 - d / (k * x + d))`.
- Prove denominator divergence with `Filter.Tendsto.atTop_add (Filter.Tendsto.const_mul_atTop hk Filter.tendsto_id) tendsto_const_nhds`, then apply `Filter.Tendsto.inv_tendsto_atTop`.
- For `StrictMonoOn` on `k * x / (k * x + d)`, apply `rw [div_lt_div_iff₀ hd₁ hd₂]`, bind `have h_prod : 0 < k * d := mul_pos hk hd`, and finish with `nlinarith`.
