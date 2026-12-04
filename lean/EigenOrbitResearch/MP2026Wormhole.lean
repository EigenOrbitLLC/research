import Mathlib

/-!
# Traversal times in Mehulić–Prokopec, Phys. Rev. D 114, 105012 (2026), Sec. E

Lean 4 / Mathlib check of the mathematics behind the correction in `wormhole-traversal-time/`
(Eqs. 132, 136 and 137)
(journal numbering; arXiv:2603.11724 numbers them two lower).

The paper's equations enter as *definitions*, never as axioms:
* metric function (Eq. 105): `F z = 1 + H^2 * (L0^2/4 - z^2)` on `|z| ≤ L0/2`;
* radial equation (Eq. 129): `(dz/dτ)^2 = ℓ^2 * (𝓔^2 - F z)`, where `𝓔 = (E/m)/ℓ`;
* proper-time integral (Eq. 130): `Δτ = ∫_{-L0/2}^{L0/2} dz / (ℓ √(𝓔^2 - F z))`;
* the solution (Eq. 131): `z τ = (e^{ωτ} - C e^{-ωτ}) / (2H)`, with `ω = Hℓ`, `C = 𝓔^2 - 1 - u^2`;
* the printed "interval" (Eq. 132): `log (√(𝓔^2 - 1) - H L0 / 2) / (H ℓ)`.

Notation: `s = √(𝓔^2 - 1)` and `u = H L0 / 2`. The traversal condition (Eq. 133) is `u < s`.

What is proved (no `sorry`, standard axioms only):
1. `hasDerivAt_z`, `radial_eq`: Eq. 131 solves Eq. 129.
2. `z_strictMono`, `z_τin`, `z_τout`, `inside_iff`: the traveller is inside the wormhole
   (`|z| ≤ L0/2`) exactly for `τ ∈ [τin, τout]`, with `τin = log (s-u)/(Hℓ)`, `τout = log (s+u)/(Hℓ)`.
3. `printed132_eq_τin`: the printed Eq. 132 is `τin`, the clock reading at the entry mouth.
4. `elapsed_eq`, `Δτ_pos`: the elapsed proper time is `τout - τin = log ((s+u)/(s-u)) / (Hℓ) > 0`.
5. `integral_eq_Δτ`: the paper's own integral, Eq. 130, equals the corrected `Δτ`.
6. `golden_instance`: at `H = L0 = ℓ = 1`, `𝓔 = 3/2` the printed value is `-log φ < 0`
   while the true interval is `2 log φ`, with `φ = (1 + √5)/2`.
-/

namespace EigenOrbit.MP2026

open Real Set intervalIntegral

/-- Parameters of a traversing radial geodesic (journal Eq. 133: `𝓔^2 > 1 + u^2`). -/
structure Traverse where
  H : ℝ
  L0 : ℝ
  ℓ : ℝ
  /-- `𝓔 = (E/m)/ℓ` in the paper's notation. -/
  E : ℝ
  hH : 0 < H
  hL0 : 0 < L0
  hℓ : 0 < ℓ
  hE : 1 < E
  htrav : H * L0 / 2 < √(E ^ 2 - 1)

namespace Traverse

variable (p : Traverse)

noncomputable def s : ℝ := √(p.E ^ 2 - 1)
noncomputable def u : ℝ := p.H * p.L0 / 2
noncomputable def C : ℝ := p.s ^ 2 - p.u ^ 2
noncomputable def ω : ℝ := p.H * p.ℓ
/-- Journal Eq. 105. -/
noncomputable def F (z : ℝ) : ℝ := 1 + p.H ^ 2 * (p.L0 ^ 2 / 4 - z ^ 2)
/-- Journal Eq. 131. -/
noncomputable def z (τ : ℝ) : ℝ := (exp (p.ω * τ) - p.C * exp (-(p.ω * τ))) / (2 * p.H)
/-- Journal Eq. 132, exactly as printed. -/
noncomputable def printed132 : ℝ := log (√(p.E ^ 2 - 1) - p.H * p.L0 / 2) / (p.H * p.ℓ)
noncomputable def τin : ℝ := log (p.s - p.u) / p.ω
noncomputable def τout : ℝ := log (p.s + p.u) / p.ω
/-- The corrected proper-time interval. -/
noncomputable def Δτ : ℝ := log ((p.s + p.u) / (p.s - p.u)) / (p.H * p.ℓ)

lemma u_pos : 0 < p.u := by
  unfold u; have := p.hH; have := p.hL0; positivity

lemma u_lt_s : p.u < p.s := p.htrav

lemma s_pos : 0 < p.s := lt_trans p.u_pos p.u_lt_s

lemma sub_pos' : 0 < p.s - p.u := by linarith [p.u_lt_s]

lemma add_pos' : 0 < p.s + p.u := by linarith [p.u_pos, p.s_pos]

lemma s_sq : p.s ^ 2 = p.E ^ 2 - 1 := by
  unfold s; exact Real.sq_sqrt (by nlinarith [p.hE])

lemma C_pos : 0 < p.C := by
  have h := mul_pos p.sub_pos' p.add_pos'
  unfold C; nlinarith [h]

lemma C_eq : p.C = (p.s - p.u) * (p.s + p.u) := by unfold C; ring

lemma ω_pos : 0 < p.ω := by unfold ω; exact mul_pos p.hH p.hℓ

lemma E_sq_sub_F (y : ℝ) : p.E ^ 2 - p.F y = p.C + p.H ^ 2 * y ^ 2 := by
  have h := p.s_sq
  unfold F C u at *
  nlinarith [h]

/-- Velocity along Eq. 131. -/
theorem hasDerivAt_z (τ : ℝ) :
    HasDerivAt p.z (p.ℓ * (exp (p.ω * τ) + p.C * exp (-(p.ω * τ))) / 2) τ := by
  have h1 : HasDerivAt (fun t => exp (p.ω * t)) (exp (p.ω * τ) * p.ω) τ := by
    have := ((hasDerivAt_id τ).const_mul p.ω).exp
    simpa using this
  have h2 : HasDerivAt (fun t => exp (-(p.ω * t))) (exp (-(p.ω * τ)) * (-p.ω)) τ := by
    have := ((hasDerivAt_id τ).const_mul p.ω).neg.exp
    simpa using this
  have h3 := (h1.sub (h2.const_mul p.C)).div_const (2 * p.H)
  have hH := p.hH.ne'
  convert h3 using 1
  · rfl
  · unfold ω
    field_simp
    ring

/-- Eq. 131 solves the radial equation Eq. 129: `(dz/dτ)^2 = ℓ^2 (𝓔^2 - F(z))`. -/
theorem radial_eq (τ : ℝ) :
    (p.ℓ * (exp (p.ω * τ) + p.C * exp (-(p.ω * τ))) / 2) ^ 2 = p.ℓ ^ 2 * (p.E ^ 2 - p.F (p.z τ)) := by
  rw [E_sq_sub_F]
  unfold z
  rw [exp_neg]
  have hx : exp (p.ω * τ) ≠ 0 := (exp_pos _).ne'
  have hH := p.hH.ne'
  field_simp
  ring

/-- The traveller moves monotonically from one mouth to the other. -/
theorem z_strictMono : StrictMono p.z := by
  intro a b hab
  have ha : exp (p.ω * a) < exp (p.ω * b) := exp_lt_exp.mpr (mul_lt_mul_of_pos_left hab p.ω_pos)
  have hb : exp (-(p.ω * b)) < exp (-(p.ω * a)) := by
    apply exp_lt_exp.mpr
    have := mul_lt_mul_of_pos_left hab p.ω_pos
    linarith
  have hc := mul_lt_mul_of_pos_left hb p.C_pos
  have h2H : 0 < 2 * p.H := by linarith [p.hH]
  unfold z
  exact div_lt_div_of_pos_right (by linarith) h2H

lemma ω_mul_div (a : ℝ) : p.ω * (a / p.ω) = a := by
  have := p.ω_pos.ne'; field_simp

/-- Entry mouth `z = -L0/2` is reached at `τin = log (s - u) / (Hℓ)`. -/
theorem z_τin : p.z p.τin = -(p.L0 / 2) := by
  unfold z τin
  rw [ω_mul_div, exp_neg, exp_log p.sub_pos', C_eq]
  have h1 := p.sub_pos'.ne'
  have hH := p.hH.ne'
  field_simp
  unfold u
  ring

/-- Exit mouth `z = +L0/2` is reached at `τout = log (s + u) / (Hℓ)`. -/
theorem z_τout : p.z p.τout = p.L0 / 2 := by
  unfold z τout
  rw [ω_mul_div, exp_neg, exp_log p.add_pos', C_eq]
  have h1 := p.add_pos'.ne'
  have hH := p.hH.ne'
  field_simp
  unfold u
  ring

/-- The traveller is inside the wormhole region exactly during `[τin, τout]`. -/
theorem inside_iff (τ : ℝ) : |p.z τ| ≤ p.L0 / 2 ↔ τ ∈ Icc p.τin p.τout := by
  rw [abs_le, mem_Icc, ← p.z_τin, ← p.z_τout, p.z_strictMono.le_iff_le, p.z_strictMono.le_iff_le]

/-- **The printed Eq. 132 is the entry epoch `τin`, not an interval.** -/
theorem printed132_eq_τin : p.printed132 = p.τin := rfl

/-- The elapsed proper time between the mouths is the corrected `Δτ`. -/
theorem elapsed_eq : p.τout - p.τin = p.Δτ := by
  unfold τout τin Δτ ω
  rw [log_div p.add_pos'.ne' p.sub_pos'.ne']
  ring

theorem Δτ_pos : 0 < p.Δτ := by
  unfold Δτ
  apply div_pos _ (mul_pos p.hH p.hℓ)
  apply log_pos
  rw [one_lt_div p.sub_pos']
  linarith [p.u_pos]

/-- The printed value differs from the true interval by exactly the exit epoch shift:
`Δτ - printed132 = τout - 2 τin`; in particular they agree only if `(s-u)^2 = s+u`. -/
theorem Δτ_sub_printed : p.Δτ - p.printed132 = p.τout - 2 * p.τin := by
  rw [printed132_eq_τin, ← elapsed_eq]; ring

lemma sqrt_Q_pos (y : ℝ) : 0 < √(p.C + p.H ^ 2 * y ^ 2) :=
  Real.sqrt_pos.mpr (by have := p.C_pos; positivity)

lemma abs_lt_sqrt_Q (y : ℝ) : |p.H * y| < √(p.C + p.H ^ 2 * y ^ 2) := by
  rw [Real.lt_sqrt (abs_nonneg _), sq_abs]
  nlinarith [p.C_pos]

lemma w_pos (y : ℝ) : 0 < p.H * y + √(p.C + p.H ^ 2 * y ^ 2) := by
  have := p.abs_lt_sqrt_Q y
  have := neg_abs_le (p.H * y)
  linarith

/-- An antiderivative of the integrand of Eq. 130. -/
noncomputable def G (y : ℝ) : ℝ := log (p.H * y + √(p.C + p.H ^ 2 * y ^ 2)) / (p.H * p.ℓ)

theorem hasDerivAt_G (y : ℝ) : HasDerivAt p.G (1 / (p.ℓ * √(p.E ^ 2 - p.F y))) y := by
  have hQ : p.C + p.H ^ 2 * y ^ 2 ≠ 0 := by have := p.C_pos; positivity
  have hq : HasDerivAt (fun t => p.C + p.H ^ 2 * t ^ 2) (p.H ^ 2 * (2 * y)) y := by
    have := ((hasDerivAt_pow 2 y).const_mul (p.H ^ 2)).const_add p.C
    convert this using 1
    simp
  have hs := hq.sqrt hQ
  have hw := ((hasDerivAt_id y).const_mul p.H).add hs
  have hl := hw.log (p.w_pos y).ne'
  have hG := hl.div_const (p.H * p.ℓ)
  rw [E_sq_sub_F]
  have hS := (p.sqrt_Q_pos y).ne'
  have hW := (p.w_pos y).ne'
  have hH := p.hH.ne'
  have hl' := p.hℓ.ne'
  convert hG using 1
  · rfl
  · simp only [id, Pi.add_apply]
    field_simp
    ring

lemma integrand_continuous : Continuous (fun y => 1 / (p.ℓ * √(p.E ^ 2 - p.F y))) := by
  have : (fun y => 1 / (p.ℓ * √(p.E ^ 2 - p.F y))) =
      fun y => 1 / (p.ℓ * √(p.C + p.H ^ 2 * y ^ 2)) := by
    funext y; rw [E_sq_sub_F]
  rw [this]
  apply Continuous.div continuous_const
    (continuous_const.mul ((continuous_const.add (continuous_const.mul (continuous_pow 2))).sqrt))
  intro y
  exact (mul_pos p.hℓ (p.sqrt_Q_pos y)).ne'

/-- **The paper's own proper-time integral (Eq. 130) equals the corrected interval.** -/
theorem integral_eq_Δτ :
    ∫ y in (-(p.L0 / 2))..(p.L0 / 2), 1 / (p.ℓ * √(p.E ^ 2 - p.F y)) = p.Δτ := by
  rw [integral_eq_sub_of_hasDerivAt (fun y _ => p.hasDerivAt_G y)
    (p.integrand_continuous.intervalIntegrable _ _)]
  have hR : p.C + p.H ^ 2 * (p.L0 / 2) ^ 2 = p.s ^ 2 := by unfold C u; ring
  have hL : p.C + p.H ^ 2 * (-(p.L0 / 2)) ^ 2 = p.s ^ 2 := by unfold C u; ring
  have h1 : p.H * (p.L0 / 2) = p.u := by unfold u; ring
  have h2 : p.H * (-(p.L0 / 2)) = -p.u := by unfold u; ring
  unfold G Δτ
  rw [hR, hL, h1, h2, Real.sqrt_sq p.s_pos.le, log_div p.add_pos'.ne' p.sub_pos'.ne']
  ring_nf

/-! ### Outside-observer time (journal Eqs. 135–137)

Eq. 128 gives `dt/dτ = (E/m)/F = ℓ 𝓔 / F(z(τ))`. The paper's Eq. 136 is
`t(τ) = (ℓ/ℓ0) ln[(e^{2ωτ} - (ℓ0 - 𝓔)^2)/(e^{2ωτ} - (ℓ0 + 𝓔)^2)]`, `ℓ0 = √(1 + u^2)`.
We keep the paper's logarithm verbatim (`Real.log` is `log |·|`) and show that the prefactor
must be `1/(2Hℓ0)`; then the time between the mouths is `(1/(Hℓ0)) ln[(ℓ0 s + 𝓔u)/(ℓ0 s - 𝓔u)]`,
i.e. `(2/(Hℓ0)) atanh(𝓔u/(ℓ0 s))`. -/

noncomputable def ℓ0 : ℝ := √(1 + p.u ^ 2)
/-- The logarithm of Eq. 136, verbatim. -/
noncomputable def L136 (τ : ℝ) : ℝ :=
  log ((exp (2 * p.ω * τ) - (p.ℓ0 - p.E) ^ 2) / (exp (2 * p.ω * τ) - (p.ℓ0 + p.E) ^ 2))
/-- Eq. 136 as printed. -/
noncomputable def printed136 (τ : ℝ) : ℝ := p.ℓ / p.ℓ0 * p.L136 τ
/-- Eq. 136 with the corrected prefactor `1/(2Hℓ0)`. -/
noncomputable def t136 (τ : ℝ) : ℝ := p.L136 τ / (2 * p.H * p.ℓ0)

lemma ℓ0_pos : 0 < p.ℓ0 := Real.sqrt_pos.mpr (by positivity)
lemma ℓ0_sq : p.ℓ0 ^ 2 = 1 + p.u ^ 2 := Real.sq_sqrt (by positivity)
lemma C_eq' : p.C = p.E ^ 2 - p.ℓ0 ^ 2 := by
  have h1 := p.s_sq; have h2 := p.ℓ0_sq; unfold C; linarith

lemma F_eq' (y : ℝ) : p.F y = p.ℓ0 ^ 2 - p.H ^ 2 * y ^ 2 := by
  have h2 := p.ℓ0_sq; unfold F u at *; linarith

/-- `4 X F(z(τ)) = (X - (ℓ0-𝓔)^2) ((ℓ0+𝓔)^2 - X)` with `X = e^{2ωτ}`. -/
lemma F_z_factor (τ : ℝ) :
    4 * exp (2 * p.ω * τ) * p.F (p.z τ) =
      (exp (2 * p.ω * τ) - (p.ℓ0 - p.E) ^ 2) * ((p.ℓ0 + p.E) ^ 2 - exp (2 * p.ω * τ)) := by
  have hX : exp (2 * p.ω * τ) = exp (p.ω * τ) ^ 2 := by
    rw [sq, ← exp_add]; congr 1; ring
  rw [F_eq', hX]
  unfold z
  rw [C_eq', exp_neg]
  have hx : exp (p.ω * τ) ≠ 0 := (exp_pos _).ne'
  have hH := p.hH.ne'
  field_simp
  ring

lemma F_ge_one {y : ℝ} (hy : |y| ≤ p.L0 / 2) : 1 ≤ p.F y := by
  unfold F
  have h1 : y ^ 2 ≤ (p.L0 / 2) ^ 2 := by
    rw [← sq_abs]; exact pow_le_pow_left₀ (abs_nonneg _) hy 2
  nlinarith [sq_nonneg p.H]

/-- The corrected Eq. 136 solves Eq. 135, `dt/dτ = ℓ𝓔 / F(z(τ))`, wherever `F(z(τ)) ≠ 0`. -/
theorem hasDerivAt_t136 (τ : ℝ) (hF : p.F (p.z τ) ≠ 0) :
    HasDerivAt p.t136 (p.ℓ * p.E / p.F (p.z τ)) τ := by
  set X := exp (2 * p.ω * τ) with hXdef
  have hXpos : 0 < X := exp_pos _
  have hfac := p.F_z_factor τ
  rw [← hXdef] at hfac
  have hprod : (X - (p.ℓ0 - p.E) ^ 2) * ((p.ℓ0 + p.E) ^ 2 - X) ≠ 0 := by
    rw [← hfac]; exact mul_ne_zero (mul_ne_zero (by norm_num) hXpos.ne') hF
  have hN : X - (p.ℓ0 - p.E) ^ 2 ≠ 0 := left_ne_zero_of_mul hprod
  have hD' : (p.ℓ0 + p.E) ^ 2 - X ≠ 0 := right_ne_zero_of_mul hprod
  have hD : X - (p.ℓ0 + p.E) ^ 2 ≠ 0 := by
    intro h; apply hD'; linarith
  have hXd : HasDerivAt (fun t => exp (2 * p.ω * t)) (exp (2 * p.ω * τ) * (2 * p.ω)) τ := by
    have := ((hasDerivAt_id τ).const_mul (2 * p.ω)).exp
    simpa using this
  have hq := (hXd.sub_const ((p.ℓ0 - p.E) ^ 2)).div (hXd.sub_const ((p.ℓ0 + p.E) ^ 2)) hD
  have hl := (hq.log (div_ne_zero hN hD)).div_const (2 * p.H * p.ℓ0)
  have hH := p.hH.ne'
  have hl0 := p.ℓ0_pos.ne'
  have hFv : p.F (p.z τ) = (X - (p.ℓ0 - p.E) ^ 2) * ((p.ℓ0 + p.E) ^ 2 - X) / (4 * X) := by
    field_simp; linarith [hfac]
  convert hl using 1
  · rfl
  · simp only [Pi.div_apply]
    rw [hFv, ← hXdef]
    unfold ω
    field_simp
    ring

/-- **Eq. 136 as printed is `2Hℓ` times the correct clock**, so it violates Eq. 135 unless `2Hℓ = 1`
(the printed prefactor `ℓ/ℓ0` is dimensionless, while `t` must carry the dimension of `1/H`). -/
theorem printed136_eq (τ : ℝ) : p.printed136 τ = 2 * p.H * p.ℓ * p.t136 τ := by
  unfold printed136 t136
  have hH := p.hH.ne'
  have hl0 := p.ℓ0_pos.ne'
  field_simp

theorem hasDerivAt_printed136 (τ : ℝ) (hF : p.F (p.z τ) ≠ 0) :
    HasDerivAt p.printed136 (2 * p.H * p.ℓ * (p.ℓ * p.E / p.F (p.z τ))) τ := by
  have h : p.printed136 = fun t => 2 * p.H * p.ℓ * p.t136 t := funext p.printed136_eq
  rw [h]
  exact (p.hasDerivAt_t136 τ hF).const_mul _

lemma τin_le_τout : p.τin ≤ p.τout := by
  have := p.Δτ_pos; have := p.elapsed_eq; linarith

lemma F_z_ne_zero {τ : ℝ} (hτ : τ ∈ Icc p.τin p.τout) : p.F (p.z τ) ≠ 0 := by
  have := p.F_ge_one ((p.inside_iff τ).mpr hτ); linarith

lemma z_cont : Continuous p.z := by
  show Continuous fun τ => (exp (p.ω * τ) - p.C * exp (-(p.ω * τ))) / (2 * p.H)
  fun_prop

lemma F_cont : Continuous p.F := by
  show Continuous fun y => 1 + p.H ^ 2 * (p.L0 ^ 2 / 4 - y ^ 2)
  fun_prop

/-- **Corrected Eq. 137:** the outside-observer time between the mouths,
`Δt = ∫_{τin}^{τout} ℓ𝓔/F(z(τ)) dτ = (1/(Hℓ0)) ln[(ℓ0 s + 𝓔u)/(ℓ0 s - 𝓔u)]`. -/
theorem Δt_eq :
    ∫ τ in p.τin..p.τout, p.ℓ * p.E / p.F (p.z τ) =
      log ((p.ℓ0 * p.s + p.E * p.u) / (p.ℓ0 * p.s - p.E * p.u)) / (p.H * p.ℓ0) := by
  have hle := p.τin_le_τout
  have hcont : ContinuousOn (fun τ => p.ℓ * p.E / p.F (p.z τ)) (uIcc p.τin p.τout) := by
    rw [uIcc_of_le hle]
    exact ContinuousOn.div continuousOn_const (p.F_cont.comp p.z_cont).continuousOn
      (fun τ hτ => p.F_z_ne_zero hτ)
  rw [integral_eq_sub_of_hasDerivAt (fun τ hτ => p.hasDerivAt_t136 τ
      (p.F_z_ne_zero (by rwa [uIcc_of_le hle] at hτ))) (hcont.intervalIntegrable)]
  have hω := p.ω_pos.ne'
  have hout : exp (2 * p.ω * p.τout) = (p.s + p.u) ^ 2 := by
    unfold τout
    rw [show 2 * p.ω * (log (p.s + p.u) / p.ω) = log (p.s + p.u) + log (p.s + p.u) by
      field_simp; ring]
    rw [exp_add, exp_log p.add_pos']; ring
  have hin : exp (2 * p.ω * p.τin) = (p.s - p.u) ^ 2 := by
    unfold τin
    rw [show 2 * p.ω * (log (p.s - p.u) / p.ω) = log (p.s - p.u) + log (p.s - p.u) by
      field_simp; ring]
    rw [exp_add, exp_log p.sub_pos']; ring
  have hs1 := p.s_sq
  have hl1 := p.ℓ0_sq
  have f1 : (p.s + p.u) ^ 2 - (p.ℓ0 - p.E) ^ 2 = 2 * (p.ℓ0 * p.E + p.s * p.u - 1) := by
    linear_combination hs1 - hl1
  have f2 : (p.s + p.u) ^ 2 - (p.ℓ0 + p.E) ^ 2 = -2 * (p.ℓ0 * p.E - p.s * p.u + 1) := by
    linear_combination hs1 - hl1
  have f3 : (p.s - p.u) ^ 2 - (p.ℓ0 - p.E) ^ 2 = 2 * (p.ℓ0 * p.E - p.s * p.u - 1) := by
    linear_combination hs1 - hl1
  have f4 : (p.s - p.u) ^ 2 - (p.ℓ0 + p.E) ^ 2 = -2 * (p.ℓ0 * p.E + p.s * p.u + 1) := by
    linear_combination hs1 - hl1
  have hab : (p.ℓ0 * p.E - p.s * p.u) ^ 2 - 1 = (p.ℓ0 * p.s - p.E * p.u) ^ 2 := by
    linear_combination (-(p.ℓ0 ^ 2 - p.u ^ 2)) * hs1 + hl1
  have hab' : (p.ℓ0 * p.E + p.s * p.u) ^ 2 - 1 = (p.ℓ0 * p.s + p.E * p.u) ^ 2 := by
    linear_combination (-(p.ℓ0 ^ 2 - p.u ^ 2)) * hs1 + hl1
  have h0 : 0 < p.ℓ0 * p.s := mul_pos p.ℓ0_pos p.s_pos
  have h1 : 0 < p.E * p.u := mul_pos (by linarith [p.hE]) p.u_pos
  have hlo : 0 < p.ℓ0 * p.s - p.E * p.u := by
    have hd : (p.ℓ0 * p.s) ^ 2 - (p.E * p.u) ^ 2 = p.s ^ 2 - p.u ^ 2 := by
      linear_combination p.s ^ 2 * hl1 + p.u ^ 2 * hs1
    have hC := p.C_pos
    unfold C at hC
    nlinarith
  have hhi : 0 < p.ℓ0 * p.s + p.E * p.u := by linarith
  have hus : p.u < p.ℓ0 := by nlinarith [p.ℓ0_pos, p.u_pos, hl1]
  have hsE : p.s < p.E := by nlinarith [p.s_pos, hs1, p.hE]
  have hgt : p.s * p.u < p.ℓ0 * p.E := by
    have := mul_lt_mul'' hsE hus p.s_pos.le p.u_pos.le
    nlinarith [this]
  have hb0 : 0 < p.s * p.u := mul_pos p.s_pos p.u_pos
  set a := p.ℓ0 * p.E with ha
  set b := p.s * p.u with hb
  have hsq1 : 1 < (a - b) ^ 2 := by nlinarith [hab, mul_pos hlo hlo]
  have ha1 : 1 < a - b := by nlinarith [hsq1, hgt]
  have n1 : 2 * (a + b - 1) ≠ 0 := (by linarith : (0:ℝ) < 2 * (a + b - 1)).ne'
  have d1 : -2 * (a - b + 1) ≠ 0 := (by linarith : -2 * (a - b + 1) < 0).ne
  have n3 : 2 * (a - b - 1) ≠ 0 := (by linarith : (0:ℝ) < 2 * (a - b - 1)).ne'
  have d4 : -2 * (a + b + 1) ≠ 0 := (by linarith : -2 * (a + b + 1) < 0).ne
  unfold t136 L136
  rw [hout, hin, f1, f2, f3, f4, ← sub_div, ← log_div (div_ne_zero n1 d1) (div_ne_zero n3 d4)]
  have e1 : a - b + 1 ≠ 0 := by linarith
  have e2 : a + b + 1 ≠ 0 := by linarith
  have e3 : a - b - 1 ≠ 0 := by linarith
  have e4 : (a - b) ^ 2 - 1 ≠ 0 := by linarith
  have hratio : 2 * (a + b - 1) / (-2 * (a - b + 1)) / (2 * (a - b - 1) / (-2 * (a + b + 1))) =
      ((p.ℓ0 * p.s + p.E * p.u) / (p.ℓ0 * p.s - p.E * p.u)) ^ 2 := by
    rw [div_pow, ← hab, ← hab']
    field_simp
    ring
  have hH := p.hH.ne'
  have hl0 := p.ℓ0_pos.ne'
  rw [hratio, log_pow]
  push_cast
  field_simp

/-- The paper's sample point `H = L0 = ℓ = 1`, `𝓔 = 3/2`. -/
noncomputable def golden : Traverse where
  H := 1
  L0 := 1
  ℓ := 1
  E := 3 / 2
  hH := one_pos
  hL0 := one_pos
  hℓ := one_pos
  hE := by norm_num
  htrav := by
    rw [Real.lt_sqrt (by norm_num)]
    norm_num

/-- At the sample point the printed "duration" is `-log φ < 0`; the true one is `2 log φ`. -/
theorem golden_instance :
    golden.printed132 = -log ((1 + √5) / 2) ∧ golden.Δτ = 2 * log ((1 + √5) / 2) ∧
      golden.printed132 < 0 := by
  have h5 : √5 ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  have h5p : 1 < √5 := by
    rw [Real.lt_sqrt (by norm_num)]; norm_num
  have hs : golden.s = √5 / 2 := by
    unfold s golden
    rw [show (3 / 2 : ℝ) ^ 2 - 1 = 5 / 4 by norm_num, Real.sqrt_div' _ (by norm_num : (0:ℝ) ≤ 4),
      show (4 : ℝ) = 2 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
  have hu : golden.u = 1 / 2 := by unfold u golden; norm_num
  have hφ : 0 < (1 + √5) / 2 := by positivity
  have hinv : √5 / 2 - 1 / 2 = ((1 + √5) / 2)⁻¹ := by
    field_simp
    nlinarith [h5]
  have hratio : (√5 / 2 + 1 / 2) / (√5 / 2 - 1 / 2) = ((1 + √5) / 2) ^ 2 := by
    have hne : √5 / 2 - 1 / 2 ≠ 0 := by linarith
    field_simp
    nlinarith [h5]
  have hp : golden.printed132 = -log ((1 + √5) / 2) := by
    rw [printed132_eq_τin]
    unfold τin ω
    rw [hs, hu, hinv, log_inv]
    simp [golden]
  refine ⟨hp, ?_, ?_⟩
  · unfold Δτ
    rw [hs, hu, hratio, log_pow]
    simp [golden]
  · rw [hp, neg_lt_zero]
    apply log_pos
    linarith

end Traverse

end EigenOrbit.MP2026
