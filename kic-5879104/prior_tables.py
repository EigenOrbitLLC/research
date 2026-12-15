"""Recheck two revised TESS catalogs, a spectroscopic list and Kepler short binaries.

Only standard Python libraries are needed. Use --download to stream the archived
table versions or --directory with the filenames in data/period-sources.csv.
No catalog rows are distributed with the script. All identifiers remain strings.
"""
import argparse
from collections import Counter
import csv
import hashlib
import io
from math import asin, cos, degrees, radians, sin, sqrt
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

DATA = Path(__file__).resolve().parent / "data"
TARGETS = [
    ("5879104", "137759612", "2053560723360107264", 292.722137923, 41.107501318),
    ("5879114", "137759599", "2053560826439325440", 292.724656048, 41.110471199),
]
PERIOD = 39.79435236216538
HOSTS = {"content.cld.iop.org", "zenodo.org", "vizier.cfa.harvard.edu"}


def inputs(directory):
    tables = {}
    with (DATA / "period-sources.csv").open(encoding="utf-8") as stream:
        for r in csv.DictReader(stream):
            url = r["url"]
            name = r["label"]
            if urlsplit(url).scheme != "https" or urlsplit(url).hostname not in HOSTS:
                raise ValueError("Unrecognized source")
            if Path(r["filename"]).name != r["filename"]:
                raise ValueError("Invalid filename")
            h = urlopen(url, timeout=80) if directory is None else (directory / r["filename"]).open("rb")
            with h:
                b = h.read(4_500_001)
            if len(b) > 4_500_000:
                raise ValueError("Unexpected file size")
            # The VizieR server writes a dynamic comment header.
            norm = b
            if name == "bKplr21":
                norm = b"\n".join(s.rstrip() for s in b.splitlines() if s.strip() and not s.startswith(b"#"))
            if hashlib.sha256(norm).hexdigest() != r["table_sha256"]:
                raise ValueError(f"Version changed or incomplete table for {name}")
            tables[name] = b
    return tables


def read_liu(raw):
    lines = raw.decode("latin1").splitlines()
    start = max(i for i, s in enumerate(lines) if s.startswith("-------------------"))
    rows = []
    for s in lines[start+1:]:
        if s.strip():
            tid, ra, dec, typ, p, epoch = s.split()[:6]
            if not tid.isdigit() or typ not in {"EA", "EB", "EW"}:
                raise ValueError("Liu column mismatch")
            rows.append((tid, float(ra), float(dec), float(p), (), float(epoch)))
    return rows


def read_odd(raw, periods):
    rows = []
    for s in raw.decode("utf-8").splitlines():
        if not s[:9].strip().isdigit():
            continue
        tid = s[:9].strip()
        gaia = s[10:38].strip().removeprefix("Gaia DR3 ")
        if gaia and not gaia.isdigit():
            raise ValueError("Bad Gaia source ID")
        rows.append((tid, float(s[39:49]), float(s[50:60]), periods[tid], (gaia,)))
    return rows


def oddo_periods(raw):
    periods = {}
    seen = []
    for s in raw.decode("utf-8").splitlines():
        if not s[:9].strip().isdigit():
            continue
        tid, period, epoch = s.split()[:3]
        seen.append(tid)
        if tid in periods and periods[tid] != (float(period), float(epoch)):
            raise ValueError("Conflicting ephemerides")
        periods[tid] = (float(period), float(epoch))
    if len(seen) != 1292 or Counter(seen).most_common(1) != [("354051137", 2)]:
        raise ValueError("Unexpected identifier duplication")
    return {k: v[0] for k, v in periods.items()}


def spectra(b, individual):
    rows = []
    for v in csv.DictReader(io.StringIO(b.decode("utf-8-sig"))):
        tid = v["TIC number"].removeprefix("TIC ")
        p = None if individual else float(v["Period(d)"])
        rows.append((tid, float(v["RAJ2000"]), float(v["DECJ2000"]), p, ()))
    return rows


def bienias(b):
    lines = [s for s in b.decode("utf-8", "replace").splitlines() if s.strip() and not s.startswith("#")]
    keys = lines[0].split("\t")
    out = []
    for line in lines[3:]:
        v = dict(zip(keys, (s.strip() for s in line.split("\t")), strict=True))
        gaia = tuple(v[f"Gaia{i}"] for i in range(1, 6) if v[f"Gaia{i}"])
        out.append((v["KIC"], float(v["_RA"]), float(v["_DE"]), float(v["PMD"]), gaia))
    if sum(len(v[4]) for v in out) != 684:
        raise ValueError("Unexpected number of Gaia associations")
    return out


def distance(a, b, x, y):
    cos_lat = cos(radians(b)) * cos(radians(y))
    h = sin(radians((b-y)/2))**2 + cos_lat * sin(radians((a-x)/2))**2
    return degrees(2 * asin(min(1., sqrt(h)))) * 3600.


def compare(label, rows, star):
    kic, tic, gaia, ra, dec = star
    ref = kic if label == "Bienias" else tic
    ordered = sorted((distance(ra, dec, v[1], v[2]), i) for i, v in enumerate(rows))
    direct = [v[0] for v in rows if v[0] == ref or gaia in v[4]]
    near = sum(d <= 60. for d, _ in ordered)
    matches = []
    for d, index in ordered:
        if d > 3600.:
            break
        ident, _, _, p, _ = rows[index][:5]
        if p is None:
            continue
        for n in range(1, 9):
            if min(abs(p / (PERIOD*n) - 1), abs(p*n / PERIOD - 1)) <= .002:
                matches.append(ident)
                break
    d, ix = ordered[0]
    return dict(table=label, kic=kic, rows=len(rows), unique=len({v[0] for v in rows}),
                exact_ids=len(direct), within_60arcsec=near, nearest_id=rows[ix][0], distance_arcsec=f"{d:.3f}",
                period_matches=len(matches) if rows[ix][3] is not None else "NA")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--directory", type=Path)
    group.add_argument("--download", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    raw = inputs(args.directory)
    old, new = read_liu(raw["liu1"]), read_liu(raw["liu2"])
    a, b = ({r[0]: r for r in data} for data in (old, new))
    print("Liu removed", len(a.keys() - b.keys()), "added", len(b.keys() - a.keys()))
    for i, what in ((3, "period"), (5, "epoch")):
        print("Liu changed", what, sum(a[k][i] != b[k][i] for k in a.keys() & b.keys()))
    periods = oddo_periods(raw["mmfirst2"])
    pairs = [("Liu original", old), ("Liu corrected", new),
             ("Oddo original", read_odd(raw["mmfirst1"], periods)),
             ("Oddo corrected", read_odd(raw["revised25"], periods)),
             ("Spectroscopic", spectra(raw["specEB"], False)),
             ("Components", spectra(raw["mainseqEB"], True)), ("Bienias", bienias(raw["bKplr21"]))]
    if [len(p[1]) for p in pairs] != [20196, 18290, 1292, 1291, 280, 345, 547]:
        raise ValueError("Incomplete comparison")
    out = [compare(label, rows, star) for label, rows in pairs for star in TARGETS]
    for v in out:
        print(v["table"], v["kic"], v["distance_arcsec"], "arcsec", "IDs", v["exact_ids"],
              "within 60 arcsec", v["within_60arcsec"], "period matches", v["period_matches"])
    if args.output:
        with args.output.open("x", encoding="utf-8", newline="") as h:
            w = csv.DictWriter(h, fieldnames=list(out[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(out)


if __name__ == "__main__":
    main()
