"""Recompute the KIC 5879104 eclipse timings. No network access by default."""

import argparse
import csv
import json
import os
from itertools import groupby
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

import orbit
import photometry

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def read_rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def bundled(rows):
    """Recover events and model weights from the small, derived table."""
    def key(row):
        return int(row["quarter"]), int(row["cycle"]), "AB".index(row["family"])

    result = []
    for (quarter, cycle, family), group in groupby(rows, key):
        samples = list(group)
        require(all((s["split"] == "early") == (quarter <= 8) for s in samples), "Split")
        require(len({s["local_sigma"] for s in samples}) == 1, "Noise weights")
        result.append(dict(
            q=quarter, n=cycle, fam=family, noise=float(samples[0]["local_sigma"]),
            x=np.array([float(s["offset_from_seed_days"]) for s in samples]),
            y=1 - np.array([float(s["relative_flux"]) for s in samples]),
            time=np.array([float(s["bjd_tdb"]) - 2454833 for s in samples]),
        ))
    return result


def check_raw(expected, actual):
    require(len(expected) == len(actual), "Changed number of eclipses")
    for a, b in zip(expected, actual):
        for field in ("n", "q", "fam"):
            require(a[field] == b[field], f"Different event field {field}")
        for field in ("x", "y", "time", "noise"):
            np.testing.assert_allclose(a[field], b[field], rtol=0, atol=2e-9)
    print("MAST source matches all 455 normalized samples in 24 eclipses.")


def run(args):
    samples = read_rows("photometry.csv")
    rows = bundled(samples)
    if args.mast or args.fits:
        raw = photometry.load(args.fits)
        measured = photometry.observations(raw)
        check_raw(rows, measured)
        rows = measured

    prior = json.loads((DATA / "models.json").read_text(encoding="utf-8"))
    train = [e for e in rows if e["q"] <= 8]
    test = [e for e in rows if e["q"] > 8]
    require(len(train) == len(test) == 12, "Expected 12 early and 12 later events")
    require(sum(len(e["x"]) for e in test) == 235 and len(samples) == 455, "Sample count")
    records = {
        (int(r["orbit"]), "AB".index(r["eclipse"])): r for r in read_rows("events.csv")
    }
    require(len(records) == 24, "Expected one record for each observed event")
    all_data = orbit.inputs(rows, 13)
    for name, column in (("early", "early_prediction"), ("full", "full_model")):
        early = name == "early"
        ref = prior[name]
        v = np.array(ref["parameters"], float)
        if args.refit:
            print(f"Fitting {name} model...", flush=True)
            v = orbit.fit(train if early else rows, early)
        clk = orbit.clock(v)
        geo = orbit.geometry(v)
        print(f"{name}  P = {clk['p']:.8f} d   gap = {clk['gap']:.7f} d   e = {geo['e']:.5f}")
        require(abs(clk["p"] - ref["clock_bkjd"]["p"]) < 1e-5, "Period mismatch")
        require(abs(geo["e"] - ref["geometry"]["e"]) < 0.005, "Geometry mismatch")
        flux = 1 - orbit.predict(v, all_data, 84)
        stored = [float(r[column]) for r in samples]
        np.testing.assert_allclose(flux, stored, atol=0.001 if args.refit else 2e-8, rtol=0)
        if not early:
            continue

        errors = []
        for event in sorted(test, key=lambda r: r["time"][0]):
            cycle, family = event["n"], event["fam"]
            record = records[cycle, family]
            require(record["used_for_early_fit"] == "False", "Wrong forecast subset")
            prediction = 2454833 + clk["t0"] + cycle * clk["p"] + family * clk["gap"]
            require(abs(prediction - float(record["forecast_BJD_TDB"])) < 0.0003,
                    "Forecast time mismatch")
            minutes = orbit.time_error(v, event)
            require(abs(minutes - float(record["timing_offset_minutes"])) < 0.35,
                    "Timing residual mismatch")
            errors.append(minutes)
            print(f"  Q{event['q']:02d}  cycle {cycle:2d}{'AB'[family]}  {minutes:+6.3f} min")
        seconds = abs(np.asarray(errors)) * 60
        rms = np.sqrt(np.mean(np.square(errors)))
        print(f"{sum(seconds <= 48)}/12 within 48 s. RMS {rms:.3f} min. Largest miss {max(seconds)/60:.3f} min.")
        if not args.refit:
            require(sum(seconds <= 48) == 11, "Check the event timings")
    print("Checks passed. The prediction test is retrospective.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--mast", action="store_true", help="Read the pinned public FITS prefix from MAST")
    group.add_argument("--fits", type=Path, help="Use a local copy of the same MAST FITS file")
    parser.add_argument("--refit", action="store_true", help="Re-estimate both orbits from the fluxes")
    run(parser.parse_args())
