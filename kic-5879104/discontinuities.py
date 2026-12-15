"""Compare the 24 KIC 5879104 events with discontinuities at arbitrary cadences.

Run python discontinuities.py [--fits PATH] [--output PATH]. Without --fits
the same MAST byte range as photometry.py is read. This is a retrospective
shape check. The three flux columns are measurements of the same photons.
"""
import argparse
import csv
from pathlib import Path

import numpy as np

from eclipse import SHAPE, EXPOSURE, eclipse
from photometry import load


HOME = Path(__file__).resolve().parent
COLUMNS = ("FLUX", "SAP_FLUX", "PSF_FLAT_FLUX")
PERIOD = 39.79435236216538
OFFSETS = (("on", 0), ("early", -1.75), ("late", 1.75), ("quarter", PERIOD / 4))


def compare_models(time, signal, broad, pixel):
    """Eliminate the common straight trend and solve for each tested contrast."""
    n = len(time)
    baseline = np.column_stack((np.ones(n), time))
    q = np.linalg.qr(baseline, mode="reduced")[0]

    def residual(a):
        return a - q @ (q.T @ a)

    y = residual(signal)
    norm2 = y @ y

    def fixed(shape):
        col = residual(-shape)
        depth = col @ y / (col @ col)
        return depth, np.linalg.norm(y - col * depth) / np.sqrt(n)

    loss, rms = fixed(broad)
    pixel_loss, pixel_rms = fixed(pixel)
    edges = np.arange(6, n - 5)
    h = np.arange(n)[:, None] >= edges[None, :]
    a = residual(h.astype(float))
    gram = a.T @ a
    b = a.T @ y
    diag = gram.diagonal()
    one = int(np.argmax(b**2 / diag))
    one_rms = np.linalg.norm(y - a[:, one] * b[one] / diag[one]) / np.sqrt(n)
    left, right = np.triu_indices(len(edges), k=2)
    u, v, c = diag[left], diag[right], gram[left, right]
    det = u * v - c**2
    if np.any(det <= 0):
        raise ValueError("Degenerate step columns")
    # Two changes with independent amplitudes, then a return to the first level.
    two = (b[left]**2 * v + b[right]**2 * u - 2 * b[left] * b[right] * c) / det
    box = (b[left] - b[right])**2 / (u + v - 2 * c)

    def explicit(gain, level_return):
        i = int(np.argmax(gain))
        x1, x2 = h[:, left[i]].astype(float), h[:, right[i]].astype(float)
        cols = [x1 - x2] if level_return else [x1, x2]
        x = np.column_stack([baseline, *cols])
        fit = np.linalg.lstsq(x, signal, rcond=None)[0]
        rss = np.sum((signal - x @ fit)**2)
        np.testing.assert_allclose(norm2 - gain[i], rss, rtol=1e-7, atol=2e-14)
        return (np.sqrt(rss / n), int(edges[left[i]]), int(edges[right[i]]))

    two_rms, j, k = explicit(two, False)
    box_rms, j0, k0 = explicit(box, True)
    # Delete-one depth changes, and depths if an extra step is also free.
    g = residual(-broad)
    g2 = g @ g
    leverage = (q**2).sum(axis=1) + g**2 / g2
    leave = loss - (g / g2) * (y - g * loss) / (1 - leverage)
    cross = g @ a
    conditioned = (g @ y - cross * b / diag) / (g2 - cross**2 / diag)
    return dict(
        n_edges=len(edges), n_pairs=len(left), step_index=int(edges[one]),
        first=j, second=k, box_start=j0, box_stop=k0,
        broad_scale=loss, pixel_scale=pixel_loss,
        omit_min=leave.min(), omit_max=leave.max(), with_step_min=conditioned.min(),
        with_step_max=conditioned.max(), step_rms=one_rms, two_rms=two_rms,
        box_rms=box_rms, broad_rms=rms, pixel_rms=pixel_rms,
    )


def measure(arr, center, family, field, controls):
    use = (np.isfinite(arr["TIME"]) & (arr["SAP_QUALITY"] == 0)
           & np.isfinite(arr[field]) & (arr[field] > 0)
           & (np.abs(arr["TIME"] - center) < 19 / 24))
    time = arr["TIME"][use].astype(float) - center
    flux = arr[field][use].astype(float)
    cad = arr["CADENCENO"][use].astype(int)
    width = (6.5 if family == "A" else 8.0) / 24
    broad = eclipse(time, width, 0.25)
    valid = (len(time) >= 24
             and (time < -width / 2).sum() >= 6 and (time > width / 2).sum() >= 6
             and broad.sum() * EXPOSURE > width * 0.75 * 0.6)
    r = dict(samples=len(time), covered=int(valid))
    if not valid:
        return r
    if (np.diff(time) <= 0).any():
        raise ValueError("Time order changed")
    pixel = eclipse(time, *SHAPE["primary" if family == "A" else "secondary"])
    y = flux / np.median(flux[broad < 0.005]) - 1
    z = compare_models(time, y, broad, pixel)
    for key in ("step_index", "first", "second", "box_start", "box_stop"):
        z[key] = int(cad[z[key]])
    r.update(z)
    if controls:
        # Add signals in the same units and at a preselected central cadence.
        k = len(time) // 2
        fake_dip = compare_models(time, y - broad * 0.10, broad, pixel)
        fake_step = compare_models(time, y + (np.arange(len(time)) >= k) * 0.10, broad, pixel)
        np.testing.assert_allclose(fake_dip["broad_scale"] - z["broad_scale"], 0.10, atol=1e-10)
        r.update(injected_dip_wins=int(fake_dip["broad_rms"] < fake_dip["step_rms"]),
                 injected_step_wins=int(fake_step["step_rms"] < fake_step["broad_rms"]),
                 injected_edge_correct=int(fake_step["step_index"] == k))
    return r


def rows(arr):
    with (HOME / "data" / "events.csv").open(encoding="utf-8") as f:
        events = list(csv.DictReader(f))
    if len({(v["orbit"], v["eclipse"]) for v in events}) != 24 or len(events) != 24:
        raise ValueError("Expected the 24 distinct released events")
    for tag, offset in OFFSETS:
        for field in COLUMNS:
            for i, v in enumerate(events):
                center = float(v["full_fit_BJD_TDB"]) - 2454833 + offset
                z = measure(arr, center, v["eclipse"], field, tag != "on")
                yield dict(case=tag, column=field, event=i, family=v["eclipse"],
                           orbit=v["orbit"], bkjd=center, **z)


def forecast_rows(arr):
    """Repeat on the late events using the published early clock, shape and depth."""
    import json
    import orbit
    from photometry import SEED

    with (HOME / "data" / "models.json").open(encoding="utf-8") as f:
        params = np.array(json.load(f)["early"]["parameters"], dtype=float)
    clock = orbit.clock(params)
    with (HOME / "data" / "events.csv").open(encoding="utf-8") as f:
        events = list(csv.DictReader(f))
    late = [(i, r) for i, r in enumerate(events) if int(r["Kepler_quarter"]) > 8]
    if len(late) != 12 or any(r["used_for_early_fit"] != "False" for _, r in late):
        raise ValueError("Expected 12 withheld events")
    for tag, offset in OFFSETS:
        for field in COLUMNS:
            for i, v in late:
                family = "AB".index(v["eclipse"])
                cycle = int(v["orbit"])
                forecast = clock["t0"] + cycle * clock["p"] + family * clock["gap"]
                if abs(forecast + 2454833 - float(v["forecast_BJD_TDB"])) > 1e-8:
                    raise ValueError("Early clock mismatch")
                origin = SEED["t0"] + cycle * SEED["p"] + family * SEED["gap"]
                center = forecast + offset
                meta = dict(case=tag, column=field, event=i, family=v["eclipse"],
                            orbit=v["orbit"], bkjd=center)
                z = measure(arr, center, v["eclipse"], field, False)
                if not z["covered"]:
                    yield dict(**meta, covered=0, samples=z["samples"])
                    continue
                keep = ((arr["SAP_QUALITY"] == 0) & np.isfinite(arr[field])
                        & (arr[field] > 0) & (np.abs(arr["TIME"] - center) < 19 / 24))
                t = arr["TIME"][keep].astype(float)
                flux = arr[field][keep].astype(float)
                geom = dict(fam=family, n=cycle, noise=1.0, y=np.zeros_like(t),
                            x=(t - offset) - origin)
                shape = orbit.predict(params, orbit.inputs([geom], 13), 84)
                if not len(t) == z["samples"] or not 0 < np.max(shape) < 1:
                    raise ValueError("Inconsistent coverage")
                dt = t - center
                broad = eclipse(dt, (6.5 if family == 0 else 8.0) / 24, 0.25)
                flux /= np.median(flux[broad < 0.005])
                line = np.column_stack((np.ones(len(t)), dt))
                # Fit the baseline to the intensity. No eclipse parameter is adjusted.
                base = line * (1 - shape[:, None])
                fixed = np.linalg.lstsq(base, flux, rcond=None)[0]
                err = flux - base @ fixed
                free = np.column_stack((line, -shape))
                opt = np.linalg.lstsq(free, flux, rcond=None)[0]
                yield dict(**meta, covered=1, samples=len(t), step_rms=z["step_rms"],
                           box_rms=z["box_rms"], two_rms=z["two_rms"],
                           orbit_rms=np.sqrt(np.mean(err**2)),
                           scaled_rms=np.sqrt(np.mean((flux - free @ opt)**2)),
                           scale=opt[-1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fits", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--forecast", action="store_true",
                        help="Use only the early orbit to predict all 12 later events")
    args = parser.parse_args()
    calculate = forecast_rows if args.forecast else rows
    data = list(calculate(load(args.fits)))
    for tag, _ in OFFSETS:
        for field in COLUMNS:
            group = [r for r in data if r["case"] == tag and r["column"] == field and r["covered"]]
            print(tag, field, "covered", len(group))
            if args.forecast:
                for key in ("orbit", "scaled"):
                    print(" ", key, "wins vs step, box, two jumps", *(
                        sum((key == "orbit" or r["scale"] > 0)
                            and r[key + "_rms"] < r[other + "_rms"] for r in group)
                        for other in ("step", "box", "two")
                    ))
                continue
            for key in ("broad", "pixel"):
                print(" ", key, "wins vs step, box, two jumps", *(
                    sum(r[key + "_scale"] > 0 and r[key + "_rms"] < r[other + "_rms"] for r in group)
                    for other in ("step", "box", "two")
                ))
            if tag != "on":
                print("  injection checks", *(sum(r[k] for r in group) for k in (
                    "injected_dip_wins", "injected_step_wins", "injected_edge_correct")))
    if args.output:
        names = list(dict.fromkeys(k for v in data for k in v))
        with args.output.open("x", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=names, lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)


if __name__ == "__main__":
    main()
