"""Check Gaia's G measurements against the early and full Kepler orbits.

Run with no arguments for the bundled, derived visit table. The optional
--directory and --download modes rebuild the comparison from the ten Gaia
DR4 products identified in data/gaia-sources.csv. No phase or amplitude fit.
Python 3.10+, NumPy and the orbit module in this folder.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np

import orbit

DATA = Path(__file__).resolve().parent / "data"
TARGET = "2053560723360107264"
SERVICE = "https://gea.esac.esa.int/data-server/data?"
COLUMNS = ("source_id", "transit_id", "time_tcb", "g_loss", "detector_loss",
           "detectors", "clean_loss", "clean_detectors", "same_six_loss", "sm_loss")


def table(name):
    with (DATA / name).open(encoding="ascii", newline="") as handle:
        return list(csv.DictReader(handle))


def bkjd(days):
    """Barycentric TCB relative to 2455197.5 into TDB relative to 2454833."""
    since_1977 = (2455197.5 - 2443144.5) + days - 32.184 / 86400
    return days + 364.5 - 1.550519768e-8 * since_1977 - 0.0000655 / 86400


def predict(times, v):
    """Light losses from the two conjunctions, averaged over 44 seconds."""
    clk = orbit.clock(v)
    motion = 2 * np.pi / clk["p"]
    h, cos_i, radii, ratio, brightness = v[:5]
    k, a, b = orbit.elements(h, cos_i, clk["gap"] / clk["p"])
    nodes, weights = orbit.quadrature(9)
    flux_ratio = brightness * ratio**2
    losses, offsets = [], []
    for j, angle in enumerate((a, b)):
        phase = times - (clk["t0"] + j * clk["gap"])
        phase -= np.round(phase / clk["p"]) * clk["p"]
        offsets.append(phase)
        dt = phase[:, None] + (nodes - .5) * (44 / 86400)
        sep = orbit.separation(angle + motion * dt, h, k, cos_i)
        # Reject the opposite conjunction when treating each family separately.
        use = (sep < radii) & (np.abs(dt) < .5)
        radius = radii * (ratio if j else 1) / (1 + ratio)
        obscured = np.zeros_like(sep)
        if use.any():
            obscured[use] = orbit.occult(sep[use] / radius, 1/ratio if j else ratio,
                                         orbit.LIMB[j], 128)
        scale = (flux_ratio if j else 1) / (1 + flux_ratio)
        losses.append(scale * (obscured @ weights))
    return np.column_stack(losses), np.column_stack(offsets)


def get_source(item, directory):
    sid, product = item["source_id"], item["product"]
    assert sid.isdigit() and product in ("EPOCH_PHOTOMETRY", "EPOCH_PHOTOMETRY_CCD")
    url = (SERVICE + f"ID=Gaia+DR4+{sid}&RETRIEVAL_TYPE={product}"
           "&FORMAT=CSV&VALID_DATA=true")
    assert item["url"] == url and item["filename"] == f"{sid}-{product}.csv"
    size = int(item["bytes"])
    assert 0 < size < 200000
    stream = (directory / item["filename"]).open("rb") if directory else urlopen(url, timeout=90)
    with stream as handle:
        data = handle.read(size + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise ValueError(f"Gaia response differs from the pinned release for {sid} {product}")
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    assert all(r["source_id"] == sid for r in rows)
    keyed = {r["transit_id"]: r for r in rows}
    assert len(keyed) == len(rows)
    return keyed


def values(raw):
    assert raw.startswith("(") and raw.endswith(")")
    return [float(x.strip() or "nan") for x in raw[1:-1].split(",")]


def leave_one_out(flux):
    """Use only other visits in each column's empirical reference."""
    x = np.where((flux > 0) & np.isfinite(flux), flux, np.nan)
    result = np.full_like(x, np.nan)
    for i in range(len(x)):
        outside = np.arange(len(x)) != i
        result[i] = 1 - x[i] / np.nanmedian(x[outside], axis=0)
    return result


def average(row):
    return float(np.nanmean(row)) if np.isfinite(row).any() else np.nan


def derive(fov, ccd):
    """All source-level ranks include non-event visits under identical rules."""
    assert set(fov) == set(ccd)
    ids = [k for k, r in fov.items() if r["g_flux"] and float(r["g_flux"]) > 0 and r["g_obs_time"]]
    ids.sort(key=lambda k: float(fov[k]["g_obs_time"]))
    counts = np.array([values(ccd[k]["af_flux"]) for k in ids])
    flags = np.array([values(ccd[k]["phot_ccd_proc_flags"])[1:10] for k in ids])
    assert counts.shape == flags.shape == (len(ids), 9)
    af = leave_one_out(counts)
    clean = leave_one_out(np.where(flags == 0, counts, np.nan))
    g = leave_one_out(np.array([float(fov[k]["g_flux"]) for k in ids]))
    sm = leave_one_out(np.array([float(ccd[k]["sm_flux"] or "nan") for k in ids]))
    six = [0, 1, 3, 4, 7, 8]  # Additional diagnostic selected from the target visit's flags.
    for i, k in enumerate(ids):
        yield dict(zip(COLUMNS, (
            fov[k]["source_id"], k, float(fov[k]["g_obs_time"]), g[i],
            average(af[i]), np.isfinite(af[i]).sum(), average(clean[i]),
            np.isfinite(clean[i]).sum(), np.mean(clean[i, six]), sm[i]
        ))), af[i], clean[i], flags[i]


def rebuild(source_list, directory):
    groups = {}
    for item in source_list:
        fields = groups.setdefault(item["source_id"], {})
        assert item["product"] not in fields
        fields[item["product"]] = get_source(item, directory)
    for pair in groups.values():
        yield from derive(pair["EPOCH_PHOTOMETRY"], pair["EPOCH_PHOTOMETRY_CCD"])


def group_rows():
    rows = table("gaia-visits.csv")
    assert len(rows) == len({(r["source_id"], r["transit_id"]) for r in rows}) == 424
    grouped = {}
    for r in rows:
        for k in COLUMNS[2:]:
            r[k] = float(r[k] or "nan")
        grouped.setdefault(r["source_id"], []).append(r)
    assert len(grouped) == 5 and len(grouped[TARGET]) == 85
    return grouped


def compare_raw(grouped, directory):
    lookup = {(r["source_id"], r["transit_id"]): r for group in grouped.values() for r in group}
    sources = table("gaia-sources.csv")
    assert len(sources) == 10
    for row, all_af, clean, flags in rebuild(sources, directory):
        ref = lookup.pop((row["source_id"], row["transit_id"]))
        for name in COLUMNS[2:]:
            if not np.isclose(row[name], ref[name], rtol=0, atol=5e-10, equal_nan=True):
                raise ValueError(f'Different {name} in transit {row["transit_id"]}')
        if row["transit_id"] == "22147002352296436":
            assert row["source_id"] == TARGET
            assert np.all(all_af > 0) and np.all(clean[np.isfinite(clean)] > 0)
            np.testing.assert_array_equal(flags, [0, 0, 64, 0, 0, 128, 128, 0, 0])
            for kind, z in (("all", all_af), ("zero flag", clean)):
                a = z[np.isfinite(z)]
                leave = (a.sum() - a) / (len(a) - 1)
                print(kind, "detector losses (%)", (a * 100).round(3))
                print("omit one (%)", round(100 * min(leave), 3), round(100 * max(leave), 3))
    assert not lookup
    print("Verified every visit against both Gaia products for all five stars.")


def rank(rows, ix, key, minimum=None):
    eligible = [r[key] for r in rows if np.isfinite(r[key])
                and (minimum is None or r[minimum] >= 5)]
    r = rows[ix]
    assert np.isfinite(r[key]) and (minimum is None or r[minimum] >= 5)
    return 1 + sum(x > r[key] for x in eligible), len(eligible)


def inspect(grouped):
    models = json.loads((DATA / "models.json").read_bytes())
    target = grouped[TARGET]
    times = bkjd(np.array([r["time_tcb"] for r in target]))
    event = None
    for label in ("early", "full"):
        params = models[label]["parameters"]
        loss, dt = predict(times, params)
        assert list((loss > 0).sum(axis=0)) == [0, 1]
        i, = np.flatnonzero(loss[:, 1] > 0)
        assert event is None or event == i
        event = i
        print(label, "predicted loss (%)", round(100 * loss[i, 1], 4),
              "hours from B", round(24 * dt[i, 1], 4))
    assert target[event]["transit_id"] == "22147002352296436"
    print("BJD TDB", round(times[event] + 2454833, 8))
    for sid, rows in grouped.items():
        delta = np.array([r["time_tcb"] for r in rows]) - target[event]["time_tcb"]
        ix, = np.flatnonzero(np.abs(delta * 86400) < 2)
        print(sid, "seconds", round(86400 * delta[ix], 4))
        for name, cut in (("g_loss", None), ("detector_loss", "detectors"),
                          ("clean_loss", "clean_detectors")):
            print(" ", name, round(100 * rows[ix][name], 4), "%, rank", rank(rows, ix, name, cut))
    for name in ("same_six_loss", "sm_loss"):
        print(name, round(100 * target[event][name], 4), "%, rank", rank(target, event, name))
    assert rank(target, event, "detector_loss", "detectors") == (1, 85)
    assert rank(target, event, "clean_loss", "clean_detectors") == (1, 83)
    assert rank(target, event, "same_six_loss") == (1, 53)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--directory", type=Path, help="Directory with files named as in gaia-sources.csv")
    inputs.add_argument("--download", action="store_true", help="Read ten ESA products without saving them")
    args = parser.parse_args()
    grouped = group_rows()
    inspect(grouped)
    if args.directory or args.download:
        compare_raw(grouped, args.directory)
