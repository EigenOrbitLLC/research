"""Offline check of the original Kepler predictions using the derived TESS data.

Run python tess.py with NumPy. The file tess_fits.py independently regenerates
the photometry and control trials from TESScut. The response fits have their
own checks in tess_response.py. No catalog period is adjusted here.
"""
import csv
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

import orbit

DATA = Path(__file__).resolve().parent / "data"
MODEL = json.loads((DATA / "models.json").read_text(encoding="utf-8"))["full"]
CLOCK = MODEL["clock_bkjd"]
P, E, GAP = (CLOCK[k] for k in ("p", "t0", "gap"))
# Full duration in days and fractional ingress for the original matched filter.
SHAPES = {"A": (0.23816118173936268, 0.4077436571108003),
          "B": (0.27380101042717425, 0.40338690447129233)}
SECTORS = json.loads((DATA / "tess-sectors.json").read_text(encoding="utf-8"))
MINUTES = np.arange(-75, 76)


def rows(short_name):
    with (DATA / f"tess-{short_name}.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def close(found, reference, label, tol=2e-6):
    if not np.allclose(found, reference, rtol=0, atol=tol):
        raise ValueError(f"{label} differs from the archived values")


def group(table, event):
    return [r for r in table if r["sector"] == event["sector"] and r["kind"] == event["kind"]]


def column(entries, key):
    return np.array([float(r[key]) for r in entries])


def centers(start, stop, kind):
    t0 = E + (GAP if kind == "B" else 0.0)
    lo = math.ceil((start - 0.15 - t0) / P)
    hi = math.floor((stop + 0.15 - t0) / P)
    return [(n, t0 + n * P) for n in range(lo, hi + 1)]


def trapezoid(dt, kind, cadence):
    width, fraction = SHAPES[kind]
    ramp = width * fraction

    def integral(x):
        u = np.clip(x + width / 2, 0, width)
        a = np.maximum(0.0, u - ramp)
        b = np.maximum(0.0, u - width + ramp)
        return (u*u - a*a - b*b) / (2*ramp)

    return np.clip((integral(dt + cadence/2) - integral(dt - cadence/2)) / cadence, 0, 1)


def fit(x, y, profile):
    design = np.column_stack((np.ones(len(x)), x, -profile))
    return np.linalg.lstsq(design, y, rcond=None)[0][2]


def coverage(x, profile, kind, cadence):
    width, fraction = SHAPES[kind]
    fraction_seen = profile.sum() * cadence / (width * (1 - fraction))
    support = min((x < -0.22).sum(), (x > 0.22).sum()) >= 5 and (abs(x) < 0.08).sum() >= 3
    return support and fraction_seen >= 0.70, fraction_seen


def shoulders(x, y):
    left = (x > -0.45) & (x < -0.20)
    right = (x > 0.20) & (x < 0.45)
    center = abs(x) < 0.05
    if min(left.sum(), right.sum()) < 5 or center.sum() < 3:
        return None
    t0, t1 = np.median(x[left]), np.median(x[right])
    w = (x[center].mean() - t0) / (t1 - t0)
    return (1-w) * np.median(y[left]) + w * np.median(y[right]) - y[center].mean()


def physical_profile(kind, cadence):
    v = MODEL["parameters"]
    family = int(kind == "B")
    u, weights = orbit.quadrature(7)
    t = np.arange(-780, 781) / 4320.0
    shift = v[-3] + family * v[-1]
    dm = (t[:, None] + shift + (u - 0.5) * cadence) * orbit.TAU / orbit.SEED["p"]
    inputs = dict(dm=dm, w=weights, family=np.full(len(t), family), cycles=np.full(len(t), 10))
    loss = orbit.predict(v, inputs, 96)
    check(0.06 < loss.max() < 0.30 and abs(loss.argmax() - 780) < 2, "Center of eclipse")
    return lambda x: np.interp(x, t, loss / loss[780], left=0.0, right=0.0)


def timing(t, flux, profile, inject=0.0):
    use = abs(t) < 0.72
    x = t[use]
    y = flux[use] - inject * profile(x)
    baseline = np.column_stack((np.ones(len(x)), x))

    def remove_line(a):
        return a - baseline @ np.linalg.lstsq(baseline, a, rcond=None)[0]

    shapes = remove_line(profile(x[:, None] - MINUTES / 1440.0))
    numerator = -(remove_line(y) @ shapes)
    denominator = np.maximum(1.e-9, np.sum(shapes**2, axis=0))
    score = np.maximum(numerator, 0)**2 / denominator
    shift = int(MINUTES[np.argmax(score)]) if score.max() > 0 else None
    return numerator[75] / denominator[75], shift


def check_event(event, subset, controls, center):
    sector, kind = event["sector"], event["kind"]
    info = SECTORS[sector]
    label = sector + kind
    check(info["status"] == event["sample"], label)
    close(center - 2167, float(event["BTJD"]), label, 2e-9)
    t = column(subset, "dt_d")
    check(np.all(np.diff(t) > 0) and max(abs(t)) < 0.77, label)
    cad = info["cadence"]
    use = abs(t) < 0.72
    x = t[use]
    model = trapezoid(x, kind, cad)
    ok, area = coverage(x, model, kind, cad)
    check(ok, label + " coverage")
    close(area, float(event["area"]), label)
    y = column(subset, "raw") - column(subset, "sky")
    five = np.column_stack((column(subset, "raw"), column(subset, "sky"),
                            column(subset, "r085"), y, column(subset, "r180")))
    amps = fit(x, five[use], model)
    close(amps, [float(event[k]) for k in ("raw", "sky", "loss085", "loss125", "loss180")], label)
    loss = amps[3]
    comparison = column(controls, "loss")
    rank, n = 1 + int(np.sum(comparison >= loss)), 1 + len(controls)
    check(rank == int(event["rank"]) and n == int(event["places"]), label + " rank")

    # Secondary timing and sky checks. No changes to the primary statistic.
    correction = column(subset, "correction_s")
    adjusted = t + correction / 86400
    close(correction[np.argmin(abs(adjusted))], float(event["correction_s"]), label, 1e-5)
    edge = shoulders(adjusted, column(subset, "edge125"))
    close(edge, float(event["edge"]), label)
    values = [float(r["edge"]) for r in controls if r["edge"]]
    check(len(values) + 1 == int(event["edge_total"]), label + " edge count")
    check(1 + sum(v >= edge for v in values) == int(event["edge_rank"]), label + " edge rank")
    depth, shift = timing(adjusted, y, physical_profile(kind, cad))
    close(depth, float(event["orbit_loss"]), label)
    check(shift == int(event["offset_min"]), label + " shift")
    shifts = [abs(int(q["injected_offset_min"])) for q in controls if q["injected_offset_min"]]
    close(np.percentile(shifts, 90), float(event["injected_abs90_min"]), label, 0.006)
    check(sum(s == 75 for s in shifts) == int(event["injected_at_boundary"]), label)
    print(f"{label:>4}   {event['sample']:7}   {loss:6.3f} e-/s    {rank}/{n}    {shift:+3} min")
    return loss > 0 and rank * 10 <= n


def main():
    events, light, controls = rows("events"), rows("light"), rows("controls")
    predictions = {}
    for s, m in SECTORS.items():
        if not m["fully"]:
            check(s == "14" and m["area"] == 0, "Detector coverage")
            continue
        for kind in SHAPES:
            for n, t in centers(m["start"], m["stop"], kind):
                predictions[s, kind, n] = t
    check(len(predictions) == len(events) == 10, "Incomplete prediction list")
    check(len(light) == 3992 and len(controls) == 488, "Unexpected data length")
    passed = Counter()
    print("Event  sample       loss        rank    fitted offset")
    for event in events:
        key = (event["sector"], event["kind"], int(event["cycle"]))
        when = predictions.pop(key)
        if check_event(event, group(light, event), group(controls, event), when):
            passed[event["sample"], event["kind"]] += 1
    check(not predictions, "Missing event")
    check(passed == Counter({("test", "A"): 3, ("test", "B"): 3,
                             ("control", "A"): 2, ("control", "B"): 2}), "Result changed")
    print("All six test windows and four earlier controls pass. Ranks are descriptive.")


if __name__ == "__main__":
    main()
