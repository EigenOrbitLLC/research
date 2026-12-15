"""Match both stars against both Claytor & Tayar v1 tables.
Python 3.9+, standard library. Supply a directory with table1.csv and table2.csv
or explicitly use --download for the two pinned files on arXiv.
"""
import argparse
import csv
import hashlib
import io
import math
from pathlib import Path
from urllib.request import urlopen

STARS = {"5879104": "2053560723360107264", "5879114": "2053560826439325440"}
POSITION = (292.72213792, 41.10750132)
TABLES = (
    ("table1.csv", 4131373, "45ac14d9b3e1da85a2bfc100bd4b27f5351f380a535d3970c10cf7a43545bbc4"),
    ("table2.csv", 442869, "ef6c6589e59dc09347e04df8f576b45c8b3d316129216b3d482cf67cd0b1795e"),
)


def read_table(spec, folder):
    name, size, digest = spec
    url = "https://arxiv.org/src/2506.03248v1/anc/" + name
    with (urlopen(url, timeout=60) if folder is None else (folder / name).open("rb")) as f:
        payload = f.read(size + 1)
    if len(payload) != size or hashlib.sha256(payload).hexdigest() != digest:
        raise ValueError(f"Unverified bytes for {name}, comparison stopped")
    return list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))))


def separation(row):
    x, y = (math.radians(float(row[k])) for k in ("ra", "dec"))
    a, b = map(math.radians, POSITION)
    half = math.sin((y - b) / 2)**2 + math.cos(y) * math.cos(b) * math.sin((x - a) / 2)**2
    return 7200 * math.degrees(math.asin(math.sqrt(min(1, half))))


def match(rows, fields, kic, gaia):
    # Keep Gaia source identifiers as strings throughout.
    return [i for i, row in enumerate(rows, 1)
            if any(row[k].strip() == kic or row[g].strip() == "Gaia DR3 " + gaia for k, g in fields)]


def run(folder):
    periods, pairs = [read_table(spec, folder) for spec in TABLES]
    print(f"{len(periods):,} period records, {len(pairs):,} pairs")
    nearest = min(periods, key=separation)
    print(f"Nearest period record is KIC {nearest['kic']}, {separation(nearest):.3f} arcsec, "
          f"{nearest['period']} days")
    for kic, gaia in STARS.items():
        single = match(periods, [("kic", "gaia_designation")], kic, gaia)
        double = match(pairs, [("kic_fg", "gaiadr3_fg"), ("kic_bg", "gaiadr3_bg")], kic, gaia)
        print(f"KIC {kic} matches {len(single)} period rows and {len(double)} pairs")
        if single or double:
            print("Matching rows, one-based", single, double)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--directory", type=Path)
    group.add_argument("--download", action="store_true")
    run(parser.parse_args().directory)
