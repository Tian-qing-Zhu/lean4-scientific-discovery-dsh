# Skill: Right-Hand Origin & Onset Power-Law Limits (`nhdsWithin 0 (Set.Ioi 0)`)

- Cancel `x != 0` on `Set.Ioi 0` using `filter_upwards [self_mem_nhdsWithin] with x hx` and `ne_of_gt (Set.mem_Ioi.mp hx)`.
- Prove `ContinuousAt g (0 : ℝ)` via `ContinuousAt.div` with explicit `hd0 : denom (0 : ℝ) != (0 : ℝ)`.
- Restrict from `nhds 0` to `nhdsWithin 0 (Set.Ioi 0)` via `have ht := h_cont.tendsto.mono_left nhdsWithin_le_nhds`.
- Rewrite ONLY the target limit value (`have h_val : g 0 = L := by simp; rw [h_val] at ht; exact ht`) instead of `simpa`, so `simp` never mutates the function body inside `Filter.Tendsto`.
