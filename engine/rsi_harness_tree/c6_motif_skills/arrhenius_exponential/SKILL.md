# Skill: Exponential & Arrhenius Decay (`Real.exp`)

- Always prove positive Arrhenius rates with `mul_pos hk_d0 (Real.exp_pos _)`.
- For `Real.exp (-T_ads * beta) -> 0` at `Filter.atTop`, compose `Real.tendsto_exp_atBot.comp` with an explicit `funext` equality `((fun y => -y) ∘ (fun b => T_ads * b)) = (fun b => -T_ads * b)` before calling `Filter.tendsto_neg_atTop_atBot.comp`.
- When simplifying `Tendsto` target `nhds (N * ((k * 1) / (k * 1 + 0)))`, rewrite via a dedicated `have h_target : ... = N := by simp [ne_of_gt hk]` so `mul_one` does not alter `k * 1` inside the function argument.
