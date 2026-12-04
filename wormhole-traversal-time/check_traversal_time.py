#!/usr/bin/env python3
"""Numerical check of the traversal times in Mehulic & Prokopec, Phys. Rev. D 114, 105012 (2026).

Integrates the paper's own expressions between the two mouths z = -L0/2 and z = +L0/2 and compares them with
the corrected closed forms and with Eq. 132 as printed. Python 3 standard library only; runs in under a second.

    python check_traversal_time.py

Exits 1 if any check fails.
"""
import math
import sys


def simpson(f, a, b, n=20000):
    """Composite Simpson rule; the integrands here are smooth on [a, b]."""
    h = (b - a) / n
    total = f(a) + f(b)
    for i in range(1, n):
        total += (4 if i % 2 else 2) * f(a + i * h)
    return total * h / 3


def case(H, L0, l, E):
    """H, L0, l and E (the paper's script-E) as in Eqs. 105, 129 and 133."""
    s = math.sqrt(E * E - 1)
    u = H * L0 / 2
    l0 = math.sqrt(1 + u * u)
    assert u < s, "not a traversing geodesic (Eq. 133)"
    F = lambda z: 1 + H * H * (L0 * L0 / 4 - z * z)                                        # Eq. 105
    dtau_quad = simpson(lambda z: 1 / (l * math.sqrt(E * E - F(z))), -L0 / 2, L0 / 2)       # Eq. 130
    dt_quad = simpson(lambda z: E / (F(z) * math.sqrt(E * E - F(z))), -L0 / 2, L0 / 2)      # Eq. 135 between the mouths
    dtau_corr = math.log((s + u) / (s - u)) / (H * l)
    dt_corr = (2 / (H * l0)) * math.atanh(E * u / (l0 * s))
    dtau_printed = math.log(s - u) / (H * l)                                                # Eq. 132 as printed
    return dtau_quad, dtau_corr, dtau_printed, dt_quad, dt_corr


def main():
    ok = True

    def check(name, got, want, tol=1e-9):
        nonlocal ok
        good = abs(got - want) <= tol * max(1.0, abs(want))
        ok &= good
        print(f"  {'PASS' if good else 'FAIL'}  {name}: {got:.12f} vs {want:.12f}")

    print("Corrected formulas against the paper's own integrals:")
    for H, L0, l, E in [(1, 1, 1, 1.5), (0.5, 2, 1.2, 2), (0.001, 1, 1, 1.5)]:
        dtau_quad, dtau_corr, dtau_printed, dt_quad, dt_corr = case(H, L0, l, E)
        print(f" H={H}, L0={L0}, l={l}, E={E}: Eq. 132 as printed gives {dtau_printed:.6f}")
        check("proper time, corrected = Eq. 130", dtau_corr, dtau_quad)
        check("outside time, corrected = integral of Eq. 135", dt_corr, dt_quad)

    phi = (1 + math.sqrt(5)) / 2
    _, dtau_corr, dtau_printed, _, _ = case(1, 1, 1, 1.5)
    print("Sample point H = L0 = l = 1, E = 3/2 (phi = golden ratio):")
    check("corrected proper time = 2 ln(phi)", dtau_corr, 2 * math.log(phi))
    check("printed Eq. 132 = -ln(phi), a negative time", dtau_printed, -math.log(phi))

    print("Flat-tube limit (H -> 0) at L0 = 2, l = 1.2, E = 2: should approach length / speed = L0/(l s):")
    flat = 2 / (1.2 * math.sqrt(3))
    for H in (0.1, 0.01, 0.001):
        _, corr, printed, _, _ = case(H, 2, 1.2, 2)
        print(f"  H={H:<6} corrected {corr:.5f}   printed {printed:10.3f}   (length/speed {flat:.5f})")
    _, corr, printed, _, _ = case(1e-6, 2, 1.2, 2)
    check("corrected proper time at H = 1e-6 -> L0/(l s)", corr, flat, tol=1e-6)
    print(f"  printed Eq. 132 at H = 1e-6: {printed:.1f} (grows like 1/H)")

    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
