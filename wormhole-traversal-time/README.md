# A note on the traversal-time formulas in Mehulić–Prokopec, Phys. Rev. D 114, 105012 (2026)

Aaron Kaphle, EigenOrbit LLC · Research · December 2026 · AI-assisted, human-checked

Paper: H. Mehulić and T. Prokopec, "Quantum backreaction and stability of topological wormholes",
Phys. Rev. D 114, 105012 (2026), https://doi.org/10.1103/rqr3-6w4j, arXiv:2603.11724.

**Status:** we emailed the authors on 30 Nov 2026 and have not heard back as of 4 Dec 2026. We are posting this so
the correction is easy to find for the next reader. If the authors reply, we will add their answer here.

## In plain words
The paper gives formulas for how long it takes to cross a wormhole. We believe there is a slip in them.
**It does not affect their conclusions**: the wormhole is still traversable, the times are still finite, and the
minimum-energy condition (Eq. 134) is unchanged.

1. **Crossing time on your own watch (Δτ, Eq. 132).** For Δτ, the printed formula is τ_initial, the moment you reach
   the entrance, instead of τ_final − τ_initial, how long the crossing takes. It is like answering "How long is the
   flight?" with "We board at 3:00."
2. **The outside clock (Eq. 136).** The prefactor has no units of time. A time here must carry 1/H, the wormhole's
   size scale; the printed prefactor is a bare number. The right prefactor is 1/(2Hℓ₀).
3. **Crossing time on an outside clock (Δt, Eq. 137).** It inherits items 1 and 2: it is timed from τ = 0 instead of
   from the entrance to the exit, with the prefactor of item 2.
4. **1250 vs 1260 (Sec. IV, after Eq. 91).** A copying typo: the paper's own Eq. 74 has 2520, and half of that is 1260.

**The check anyone can follow.** Flatten the wormhole into an ordinary tube (H → 0). The crossing time must become
plain length ÷ speed, L₀/(ℓs) = 0.96225 at L₀ = 2, ℓ = 1.2, 𝓔 = 2.

| H (smaller = flatter) | 0.1 | 0.01 | 0.001 |
|---|---:|---:|---:|
| Corrected formula | 0.963 | 0.9623 | 0.96225 |
| Printed Eq. 132 | 4.08 | 45.3 | 457 |

The corrected formula approaches 0.962. The printed one blows up: it would say a flat tube takes forever to cross.

## The details
Equation numbers are the journal's; the arXiv v1 numbers them two lower.

Notation (from the paper):
- Interior metric function (Eq. 105): F(z) = 1 + H²(L₀²/4 − z²) for |z| ≤ L₀/2.
- Radial geodesic (Eq. 129): (dz/dτ)² = ℓ²(𝓔² − F(z)), with 𝓔 = (E/m)/ℓ.
- Write s = √(𝓔² − 1), u = HL₀/2, C = s² − u², ω = Hℓ and ℓ₀ = √(1 + u²). Traversal requires u < s (Eq. 133).
- The solution (Eq. 131) is z(τ) = (e^{ωτ} − C e^{−ωτ})/(2H).

What is printed, and what it should be:
1. **Eq. 132.** z(τ) reaches the entry mouth z = −L₀/2 at τ_in = ln(s − u)/(Hℓ) and the exit mouth z = +L₀/2 at
   τ_out = ln(s + u)/(Hℓ). The printed Δτ = ln(√(𝓔²−1) − HL₀/2)/(Hℓ) is exactly τ_in. The interval is
   Δτ = τ_out − τ_in = ln[(s + u)/(s − u)]/(Hℓ) = (2/(Hℓ)) asinh[u/√(𝓔² − 1 − u²)].
2. **Eq. 136.** The logarithm is right. The prefactor ℓ/ℓ₀ should be 1/(2Hℓ₀): the printed t(τ) is 2Hℓ times the
   correct one, and it does not satisfy dt/dτ = (E/m)/F (Eq. 135) unless 2Hℓ = 1.
3. **Eq. 137.** The time between the mouths is
   Δt = (1/(Hℓ₀)) ln[(ℓ₀s + 𝓔u)/(ℓ₀s − 𝓔u)] = (2/(Hℓ₀)) atanh[𝓔u/(ℓ₀s)].
4. **After Eq. 91.** The angular pressure is printed as p⊥ ≃ −ℏ/(1250π²a⁶m²). Eq. 74 gives
   (κ²/2)⟨ΔT^ϑ_ϑ⟩ = −ℏκ²/(2520π²a⁶m²), so p⊥ = −ℏ/(1260π²a⁶m²). This also matches H_z² = 2ℏG/(315πa⁶m²) in
   Eq. 91 with κ² = 16πG.

## Numbers

| H, L₀, ℓ, 𝓔 | Δτ, integral of Eq. 130 | Δτ, corrected | Eq. 132 as printed | Δt, integral of Eq. 135 | Δt, corrected | Eq. 137 as printed |
|---|---|---|---|---|---|---|
| 1, 1, 1, 1.5 | 0.962423650119207 | 0.962423650119207 | −0.481211825059603 | 1.23993937131549 | 1.23993937131549 | −1.23993937131549 |
| 0.5, 2, 1.2, 2 | 0.990401172228169 | 0.990401172228169 | 0.347800173617982 | 2.04435682719329 | 2.04435682719329 | 1.3574133210877 |
| 0.001, 1, 1, 1.5 | 0.894427250628402 | 0.894427250628402 | 111.124462031781 | 1.34164065233583 | 1.34164065233583 | 0.335130206290874 |

At the first point the true crossing time is 2 ln φ and the printed one is −ln φ, a negative time, where
φ = (1 + √5)/2. At the second point the traveller reaches the entrance at τ = 0.3478 (exactly the printed "Δτ") and
the exit at 1.3382, so the crossing takes 0.9904.

## How it was checked
- **Check it yourself** (Python 3, standard library only, under a second):

      python check_traversal_time.py

  It integrates the paper's own expressions between the mouths, compares them with the corrected formulas, and
  reproduces the printed values, the golden-ratio point and the flat-tube limit.
- **Independently:** 40-digit quadrature, a separate integration of the geodesic equations, and three separate
  derivations agree. The journal PDF prints the same equations as arXiv.
- **In Lean 4 with Mathlib** ([`../lean/EigenOrbitResearch/MP2026Wormhole.lean`](../lean/EigenOrbitResearch/MP2026Wormhole.lean),
  no `sorry`, only the standard axioms `propext`, `Classical.choice` and `Quot.sound`). For every H, L₀, ℓ > 0 and
  𝓔 > 1 with u < s:
  - `radial_eq`: Eq. 131 solves Eq. 129.
  - `inside_iff`: the traveller is inside |z| ≤ L₀/2 exactly for τ ∈ [τ_in, τ_out].
  - `printed132_eq_τin`: the printed Eq. 132 equals τ_in.
  - `elapsed_eq`, `Δτ_pos`: the elapsed proper time is ln[(s+u)/(s−u)]/(Hℓ), and it is positive.
  - `integral_eq_Δτ`: the paper's integral, Eq. 130, equals that corrected Δτ.
  - `hasDerivAt_t136`, `printed136_eq`, `hasDerivAt_printed136`: Eq. 136 with prefactor 1/(2Hℓ₀) solves Eq. 135,
    and the printed one is 2Hℓ times it.
  - `Δt_eq`: the integral of Eq. 135 between the mouths is (1/(Hℓ₀)) ln[(ℓ₀s + 𝓔u)/(ℓ₀s − 𝓔u)].
  - `golden_instance`: at H = L₀ = ℓ = 1, 𝓔 = 3/2 the printed value is −ln φ < 0 and the interval is 2 ln φ.

  To build it: install Lean with elan, then run `lake build` in [`../lean/`](../lean/) (it fetches Mathlib).
  Lean checks the mathematics from the paper's equations onward. It does not check the physics that leads to those
  equations, and item 4 is plain arithmetic, not checked in Lean.

## How to cite
Kaphle, A., & EigenOrbit LLC (2026). *A note on the traversal-time formulas in Mehulić–Prokopec, Phys. Rev. D 114, 105012 (2026)*. EigenOrbit Research. https://github.com/EigenOrbitLLC/research/blob/main/wormhole-traversal-time/README.md

Please cite the paper itself for the wormhole and its physics.

## Built on
H. Mehulić and T. Prokopec, Phys. Rev. D 114, 105012 (2026), arXiv:2603.11724. Thank you for a clear and interesting
paper.

---
EigenOrbit LLC · Research. Looking for EigenOrbit, the quantum computing company? That is a different company:
[eigenorbit.com](https://eigenorbit.com). If we got something wrong, please tell us (hello@eigenorbit.ai): we welcome
criticism and will correct this page in public.
