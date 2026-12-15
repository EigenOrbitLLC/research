"""Cross-field timing audit for the two eclipses in KIC 5879104.

Run without arguments to replay the period-neighbor subset. Supply the
three source CSVs to independently regenerate and check that subset.
No network access, credentials, or survey software required.
"""
import argparse
import csv
from hashlib import sha256
import json
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
GROUP = ("EB", "KOI", "TCE")
TOL = 0.001


def read_table(raw, kind):
    lines = raw.decode("utf-8-sig").splitlines()
    if kind == "EB":
        # Villanova Third Revision, default Download Catalog CSV columns.
        start = next(i for i, line in enumerate(lines) if line.startswith("#KIC,period,"))
        records = csv.DictReader(lines[start:])
    else:
        records = csv.DictReader(lines)
    for r in records:
        if kind == "EB":
            k = r["#KIC"]
            yield (kind, k, k, float(r["period"]), float(r["bjd0"]) - 54833.0)
        elif kind == "KOI":
            yield (kind, r["kepid"], r["kepoi_name"], float(r["koi_period"]), float(r["koi_time0bk"]))
        elif kind == "TCE":
            k = r["kepid"]
            yield (kind, k, k + "-" + r["tce_plnt_num"], float(r["tce_period"]), float(r["tce_time0bk"]))


def clock():
    return json.loads((DATA / "models.json").read_text(encoding="utf-8"))["full"]["clock_bkjd"]


def ratio(p, p_ref):
    # m candidate cycles per n catalog cycles.
    if not math.isfinite(p_ref) or p_ref <= 0:
        raise ValueError("Unusable period")
    a = [(1, n) for n in range(1, 9)] + [(n, 1) for n in range(2, 9)]
    return next(((m, n) for m, n in a if abs(n*p_ref / (m*p) - 1) <= TOL), None)


def subset(source):
    p = clock()["p"]
    out = []
    for kind in GROUP:
        raw = source[kind]
        rows = list(read_table(raw, kind))
        print(kind, len(rows), sha256(raw).hexdigest())
        if not rows:
            raise ValueError("Empty table")
        for r in rows:
            if not ratio(p, r[3]):
                continue
            if not math.isfinite(r[4]) or abs(r[4]) > 5000:
                raise ValueError("Review the epoch of this period neighbor")
            out.append(r)
    return sorted(out)


def offsets(p, e, other_period, other_epoch):
    m, n = ratio(p, other_period)
    t0 = e + p*math.ceil((135.0 - e)/p)
    steps = max(1, round(1400.0/(m*p)))
    # Choose which subcycle lines up best, then follow that same subcycle.
    # Rewrapping the second time independently could hide a cycle slip.
    options = []
    for j in range(m):
        t = t0 + p*j
        idx = round((t - other_epoch)/other_period)
        d0 = 24*(t - (other_epoch + idx*other_period))
        d1 = 24*(t + m*steps*p - (other_epoch + (idx+n*steps)*other_period))
        options.append((max(abs(d0), abs(d1)), d0, d1))
    return min(options)


def analyze(rows, show=True):
    c = clock()
    results = {}
    for kind in GROUP:
        group = [r for r in rows if r[0] == kind]
        for key, gap in (("A", 0), ("B", c["gap"])):
            tests = [(offsets(c["p"], c["t0"] + gap, r[3], r[4]), r[2]) for r in group]
            tight = [(key_id, dt) for (dt, key_id) in sorted(tests) if dt[0] <= 3.0]
            result = (len(group), sum(dt[0] <= 12.0 for dt, _ in tests), tight)
            results[(kind, key)] = result
            if show:
                print(kind, key, len(group), "period neighbors,", result[1], "within 12 h,", len(tight), "within 3 h")
                for label, (_, first, last) in tight:
                    print(f"  {label}  offsets {first:+.3f} h and {last:+.3f} h")
    return results


def saved():
    with (DATA / "period-neighbors.csv").open(encoding="utf-8", newline="") as f:
        return sorted((v["source"], v["kic"], v["identifier"], float(v["period_days"]),
                       float(v["epoch_bkjd"])) for v in csv.DictReader(f))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogs", nargs=3, type=Path, metavar=("EB", "KOI", "TCE"))
    args = parser.parse_args()
    rows = saved()
    if args.catalogs:
        fresh = subset({kind: path.read_bytes() for kind, path in zip(GROUP, args.catalogs)})
        if len(fresh) != len(rows) or any(a[:3] != b[:3] or abs(a[3]-b[3]) > 1e-10 or abs(a[4]-b[4]) > 1e-8
                                         for a, b in zip(fresh, rows)):
            raise ValueError("The catalog snapshot differs. Review it before updating the reported results.")
    analyze(rows)
