"""Audit the ZTF alert identification against DR24 exposures and the Kepler clock.

Python 3.10+, standard library. Use --download for eight public requests or
--directory with the files listed by source in data/alert-checks.csv, appending
.json for broker responses and .csv for IRSA. A mismatch with the recorded
snapshot stops the check. A different byte stream may simply be an API update.
"""
import argparse
import csv
import hashlib
import io
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

BASE = Path(__file__).resolve().parent / "data"
BROKER_ID = "ZTF22abbmgvg"
OID = "728212400040091"
IRSA = "red" + OID
HOSTS = {"api.ztf.fink-portal.org", "api.alerce.online", "irsa.ipac.caltech.edu"}
SOURCES = {"objectFink17", "sampleFink17", "finkByName", "alerceobject",
           "alercemodel", "alercefeatures", "alerceepochs", IRSA}
POSITION = (292.72213792, 41.10750132)


def require(test, label):
    if not test:
        raise ValueError(label)


def read_sources(folder):
    data = {}
    with (BASE / "alert-checks.csv").open(encoding="utf-8", newline="") as log:
        for row in csv.DictReader(log):
            key = row["source"]
            require(key in SOURCES and key not in data, "unexpected or duplicate source")
            url = urlsplit(row["url"])
            require(url.scheme == "https" and url.netloc in HOSTS, key)
            size = int(row["bytes"])
            require(0 < size <= 500000, key)
            fname = key + (".csv" if key == IRSA else ".json")
            with (urlopen(url.geturl(), timeout=40) if folder is None
                  else (folder / fname).open("rb")) as stream:
                payload = stream.read(size + 1)
            require(len(payload) == size and hashlib.sha256(payload).hexdigest() == row["sha256"],
                    f"{key} has changed since the recorded snapshot. Review the new data first.")
            result = (list(csv.DictReader(io.StringIO(payload.decode("utf-8"))))
                      if key == IRSA else json.loads(payload))
            count = 1 if isinstance(result, dict) else len(result)
            require(count == int(row["records"]), f"record count for {key}")
            data[key] = result
    require(data.keys() == SOURCES, "incomplete sources")
    return data


def separation(ra, dec):
    x, y = map(math.radians, POSITION)
    a, b = math.radians(ra), math.radians(dec)
    h = math.sin((b-y)/2)**2 + math.cos(y)*math.cos(b)*math.sin((a-x)/2)**2
    return 7200 * math.degrees(math.asin(math.sqrt(h)))


def broker_summary(data):
    control, = data["sampleFink17"]
    require(control["i:objectId"] == "ZTF21abfmbix", "cone control")
    src, = data["objectFink17"]
    obj = data["alerceobject"]
    require(src["i:objectId"] == BROKER_ID == obj["oid"], "alert ID mismatch")
    sep = separation(src["i:ra"], src["i:dec"])
    other = separation(obj["meanra"], obj["meandec"])
    require(sep < 1 and other < 1, "position")
    print(f"{BROKER_ID}    separation (arcsec)    Fink {sep:.3f}    ALeRCE {other:.3f}")
    print("Fink classification and cross-match status", src["d:classification"], src["d:cdsxmatch"])
    for row in sorted(data["alercemodel"], key=lambda r: (r["classifier_name"], r["ranking"])):
        if row["ranking"] == 1 or row["class_name"] in {"EA", "EB/EW"}:
            print(row["classifier_name"], row["classifier_version"], row["class_name"],
                  row["probability"], "rank", row["ranking"])
    periods = [r for r in data["alercefeatures"] if r["name"] in {"Multiband_period", "Period_band"}]
    require(len(periods) == 3 and all(r["value"] is None for r in periods), "period features")
    print("Period fields", [(r["name"], r["fid"], r["value"]) for r in periods])


def compare(data):
    alerts = data["alerceepochs"]
    fink = data["finkByName"]
    require(len(alerts) == data["alerceobject"]["ndet"] == 4 and len(fink) == 3, "alert counts")
    by_id = {r["candid"]: r for r in alerts}
    require(len(by_id) == 4, "duplicated candidate ID")
    for r in fink:
        twin = by_id[str(r["i:candid"])]
        require(r["i:objectId"] == BROKER_ID and r["i:fid"] == 2 and r["i:isdiffpos"] == "f",
                "Fink identity, sign or band")
        require(abs(r["i:jd"] - 2400000.5 - twin["mjd"]) < 1e-7, "alert time")
    hits = {}
    for r in alerts:
        require(r["fid"] == 2 and r["isdiffpos"] == -1, "ALeRCE sign or band")
        match, = [v for v in data[IRSA] if v["filtercode"] == "zr" and v["oid"] == OID
                  and v["catflags"] == "0" and abs(float(v["mjd"]) - r["mjd"]) < 1e-7]
        expid = match["expid"]
        hits.setdefault(expid, []).append(r)
    require(sorted(map(len, hits.values())) == [1, 1, 2], "deduplication")
    with (BASE / "ztf.csv").open(encoding="utf-8", newline="") as handle:
        ztf = list(csv.DictReader(handle))
    clock = json.loads((BASE / "models.json").read_text(encoding="utf-8"))["full"]["clock_bkjd"]
    print("UTC date   exposure   alerts cycle  offset_hr    source     giant")
    for expid, rows in sorted(hits.items()):
        date = datetime(1858, 11, 17, tzinfo=timezone.utc) + timedelta(days=rows[0]["mjd"])
        def single(kic):
            item, = [v for v in ztf if v["expid"] == expid and v["kic"] == kic and v["band"] == "r"]
            require(int(item["night_utc_mjd"]) == int(rows[0]["mjd"]), "night")
            return item
        target, giant = single("5879104"), single("5879114")
        require(target["ztf_oid"] == OID, "DR24 ID")
        elapsed = float(target["bkjd_tdb"]) - clock["t0"]
        cycle = round(elapsed / clock["p"])
        offset = 24 * (elapsed - cycle * clock["p"])
        require(abs(offset) < 3.14, "outside the fitted primary")
        print(f"{date.date()} {expid:>9} {len(rows):>6} {cycle:>5} {offset:+10.4f}"
              f" {float(target['relative_flux']):9.5f} {float(giant['relative_flux']):9.5f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--download", action="store_true")
    group.add_argument("--directory", type=Path)
    values = read_sources(parser.parse_args().directory)
    broker_summary(values)
    compare(values)
