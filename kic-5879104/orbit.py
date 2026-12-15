"""Spherical, luminous binary with a single eccentric Keplerian orbit.

The primary event has body 2 in front. Distances are in relative semimajor
axes, times are in days. No tides, reflection, light-time delay or third light.
The depth degeneracy of partial eclipses makes the radii model-dependent.
"""

from functools import lru_cache
from math import acos, atan2, cos, degrees, hypot, pi, sin, sqrt

import numpy as np

from photometry import SEED

TAU = 2 * pi
EXPOSURE = 0.02043365
LIMB = (0.55, 0.65)


@lru_cache(maxsize=16)
def quadrature(n):
    x, w = np.polynomial.legendre.leggauss(n)
    return (x + 1) / 2, w / 2


def overlap(distance, r, k):
    """Intersection area of circular discs divided by pi."""
    s = np.maximum(1e-14, np.asarray(distance))
    rad = np.sqrt(np.maximum(0, ((r + k)**2 - s*s) * (s*s - (r - k)**2)))
    left = r*r * np.arctan2(rad, s*s + r*r - k*k)
    right = k*k * np.arctan2(rad, s*s + k*k - r*r)
    return (left + right - 0.5 * rad) / pi


def occult(separation, radius_ratio, u, rings):
    """Integrate nested uniform discs for a linear limb-darkening law."""
    flat = overlap(separation, 1.0, radius_ratio)
    mu, w = quadrature(rings)
    radius = np.sqrt(1 - mu*mu)
    shaded = (overlap(separation[..., None], radius, radius_ratio) * w).sum(-1)
    return ((1 - u) * flat + u * shaded) / (1 - u / 3)


def minimum(h, k, cos_i, family):
    """Mean anomaly at stationary projected separation near conjunction."""
    longitude = pi * (0.5 + family)
    g = 1 - cos_i*cos_i
    for _ in range(5):
        c, s = cos(longitude), sin(longitude)
        a, b = k*c + h*s, k*s - h*c
        v = c*c + cos_i*cos_i*s*s
        f = b*v - g*s*c*(1 + a)
        df = a*v - g*s*c*b - g*(c*c - s*s)*(1 + a)
        longitude -= f / df
    nu = longitude - atan2(h, k)
    e = hypot(h, k)
    anomaly = atan2(sqrt(1 - e*e) * sin(nu), e + cos(nu))
    return anomaly - e * sin(anomaly)


def elements(h, cos_i, phase):
    """Solve for k = e cos(omega) with h = e sin(omega) held fixed.

    Seed the solution analytically for an edge-on system. Then correct
    for finite inclination using the two actual conjunctions.
    """
    def pair(k):
        a = minimum(h, k, cos_i, 0)
        return a, (minimum(h, k, cos_i, 1) - a) % TAU

    b = 1 - h*h
    z = -0.47
    for _ in range(4):
        p = sqrt(1 - z*z)
        z -= (acos(-z) + z*p - pi*phase) / (2*p)
    k = z * sqrt(b)
    for _ in range(3):
        _, delta = pair(k)
        k -= (delta - phase*TAU) * sqrt(b) / (4 * sqrt(1 - k*k/b))
    a, delta = pair(k)
    if abs(delta / TAU - phase) > 1e-8:
        raise ArithmeticError("The eclipse separation did not converge.")
    return k, a, a + delta


def separation(mean_anomaly, h, k, cos_i):
    """Solve Kepler's equation and project the orbit onto the sky."""
    e = hypot(h, k)
    a = mean_anomaly + e * np.sin(mean_anomaly)
    for _ in range(5):
        a -= (a - e*np.sin(a) - mean_anomaly) / (1 - e*np.cos(a))
    x = np.cos(a) - e
    y = np.sin(a) * sqrt(1 - e*e)
    return np.hypot(x*k - y*h, cos_i*(x*h + y*k)) / e


def inputs(events, samples):
    """Set up Gauss-Legendre exposure integration and local noise weights."""
    g, w = quadrature(samples)
    t = np.concatenate([r["x"] for r in events])
    idx = np.repeat(np.arange(len(events)), [len(r["x"]) for r in events])
    families = np.array([r["fam"] for r in events])[idx]
    cycles = np.array([r["n"] for r in events])[idx]
    y = np.concatenate([r["y"] for r in events])
    sigma = np.maximum(0.002, np.array([r["noise"] for r in events]))[idx]
    dm = (t[:, None] + (g - 0.5) * EXPOSURE) * TAU / SEED["p"]
    return dict(dm=dm, w=w, family=families, index=idx, y=y, sigma=sigma, cycles=cycles)


def clock(v):
    """Offsets are measured at cycle 10 and over a baseline of 16 cycles."""
    shift, stretch, delay = v[-3:]
    step = stretch / 16
    return dict(p=SEED["p"] + step, t0=SEED["t0"] + shift - 10*step,
                gap=SEED["gap"] + delay)


def predict(v, data, rings, delta=0.0):
    """Relative loss. J denotes the ratio of disk-averaged surface brightness."""
    h, cos_i, radii_sum, q, J, shift, stretch, delay = v
    clk = clock(v)
    k, a, b = elements(h, cos_i, clk["gap"] / clk["p"])
    j = data["family"]
    adj = shift + (data["cycles"] - 10) * (stretch / 16) + delay*j
    dm = (data["dm"] * SEED["p"] - TAU * adj[:, None]) / clk["p"]
    dm -= delta * TAU / clk["p"]
    sep = separation(np.where(j[:, None] == 0, a, b) + dm, h, k, cos_i)
    radius = radii_sum / (1 + q)
    loss = np.zeros_like(sep)
    for family in (0, 1):
        inside = (j[:, None] == family) & (sep < radii_sum)
        if not inside.any():
            continue
        ratio = q if family == 0 else 1/q
        unit = radius if family == 0 else radius*q
        frac = occult(sep[inside] / unit, ratio, LIMB[family], rings)
        loss[inside] = frac * (1 if family == 0 else J*q*q) / (1 + J*q*q)
    return loss @ data["w"]


def geometry(v):
    h, cos_i, radii_sum, q, J = v[:5]
    clk = clock(v)
    k, a, b = elements(h, cos_i, clk["gap"] / clk["p"])
    r1 = radii_sum / (1 + q)
    return dict(e=hypot(k, h), omega_deg=degrees(atan2(h, k)) % 360,
                inclination_deg=degrees(acos(cos_i)), radius_1=r1, radius_2=q*r1,
                brightness_ratio=J, mean_A=a, mean_B=b)


def simplex(objective, start, step, cap):
    """Deterministic Nelder-Mead minimization with explicit steps and cap."""
    origin = np.array(start, dtype=float)
    points = np.vstack([origin, origin + np.diag(step)])
    scores = np.array([objective(p) for p in points])
    for _ in range(cap):
        order = np.argsort(scores)
        points, scores = points[order], scores[order]
        if np.max(abs((points[1:] - points[0]) / step)) < 0.0008:
            break
        center = points[:-1].mean(0)
        trial = 2 * center - points[-1]
        score = objective(trial)
        if score < scores[0]:
            extra = center + 2 * (trial - center)
            new = objective(extra)
            if new < score:
                trial, score = extra, new
        elif score >= scores[-2]:
            target = trial if score < scores[-1] else points[-1]
            extra = center + 0.5 * (target - center)
            new = objective(extra)
            if new < min(scores[-1], score):
                trial, score = extra, new
            else:
                points[1:] = 0.5 * (points[0] + points[1:])
                scores[1:] = [objective(x) for x in points[1:]]
                continue
        points[-1], scores[-1] = trial, score
    best = np.argmin(scores)
    return points[best], float(scores[best])


def fit(events, early):
    """Three starts at coarse resolution, then refine the best solution."""
    starts = [
        [0.10, 0.018, 0.028, 0.65, 0.64, 0, 0, 0],
        [0.12, 0.021, 0.030, 0.95, 0.79, 0, 0, 0],
        [0.14, 0.022, 0.030, 1.30, 0.88, 0, 0, 0],
    ]
    step = np.array([0.015, 0.00085, 0.0009, 0.084, 0.05, 0.0025, 0.0032, 0.0025])
    stages = [(5, 17, 520 if early else 600), (11, 52 if early else 55, 690 if early else 780)]

    def loss(v):
        h, c, r, q, J, a, b, d = v
        if not (-0.27 < h < 0.36 and 0 <= c < 0.055 and 0.018 < r < 0.043
                and 0.25 < q < 2.1 and 0.13 < J < 1.44 and max(abs(a), abs(b), abs(d)) < 0.05):
            return 1e15
        resid = (predict(v, data, rings) - data["y"]) / data["sigma"]
        return float(resid @ resid)

    for samples, rings, cap in stages:
        data = inputs(events, samples)
        trials = [simplex(loss, guess, step, cap) for guess in starts]
        winner, score = min(trials, key=lambda row: row[1])
        if score >= 1e12:
            raise ArithmeticError("The orbital fit failed.")
        starts = [winner]
    return winner


def time_error(v, event):
    """Hold shape, depth and baseline fixed. Return observed minus calculated minutes."""
    data = inputs([event], 11)

    def loss(shift):
        diff = data["y"] - predict(v, data, 52, delta=shift[0])
        return float(diff @ diff)

    shift, _ = simplex(loss, [0.0], [1/1440], 57)
    return float(shift[0] * 1440)
