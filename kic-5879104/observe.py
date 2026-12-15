"""Check a Kepler-only eclipse forecast. No network calls, clocks, or reminders.

Default: verify the supplied 20 rows with just the Python standard library.
--recalculate: recompute from the geocenter with Astropy's built-in ephemeris.
--site LAT EAST_LONGITUDE: estimate how much of each event is visible there.
"""
import argparse
import csv
import json
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
RA, DEC = 292.72213792, 41.10750132
DURATIONS = {"A": 6.28, "B": 7.18}


def centers():
    clock = json.loads((DATA / "models.json").read_text(encoding="utf-8"))["full"]["clock_bkjd"]
    with (DATA / "observing.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    expected = [(n, label) for n in range(160, 170) for label in ("A", "B")]
    if [(int(x["orbit"]), x["eclipse"]) for x in rows] != expected:
        raise ValueError("Unexpected dates or missing prediction")
    for item, (n, label) in zip(rows, expected):
        jd = 2454833.0 + clock["t0"] + n * clock["p"] + (clock["gap"] if label == "B" else 0)
        if not abs(jd - float(item["BJD_TDB"])) < 1e-7:
            raise ValueError(f"Orbit {n}{label} does not match models.json")
        # Coarse consistency check. TDB - UTC is about 69.184 s here, assuming
        # TAI - UTC remains 37 s. Allow rounding of the displayed UTC minute.
        offset = float(item["geometric_seconds"])
        unix = (jd - 2440587.5) * 86400.0 - offset - 69.184
        t = datetime.fromisoformat(item["mid_utc"].replace("Z", "+00:00"))
        if not (abs(t.timestamp() - unix) <= 30.1 and abs(offset) < 520.0):
            raise ValueError(f"UTC mismatch for {n}{label}")
        if not (0 < float(item["Sun_distance_deg"]) <= 180):
            raise ValueError("Invalid solar elongation")
    return rows


def recalculate(rows, site):
    import numpy as np
    import astropy.units as u
    from astropy.coordinates import AltAz, EarthLocation, SkyCoord, get_sun, solar_system_ephemeris
    from astropy.time import Time
    from astropy.utils import iers

    iers.conf.auto_download = False
    iers.conf.auto_max_age = None
    solar_system_ephemeris.set("builtin")
    obj = SkyCoord(ra=RA * u.deg, dec=DEC * u.deg, frame="icrs")
    geo = EarthLocation.from_geocentric(0, 0, 0, unit=u.m)
    epoch = Time([float(x["BJD_TDB"]) for x in rows], format="jd", scale="tdb")
    # Solve arrival at the Earth center + projected light travel = arrival at the barycenter.
    t = epoch
    for _ in range(4):
        t = epoch - t.light_travel_time(obj, location=geo, kind="barycentric")
    correction = (epoch - t).to_value(u.s)
    offset = np.array([float(x["geometric_seconds"]) for x in rows])
    if np.max(abs(correction - offset)) > 0.1:
        raise ValueError("Recomputed Earth-center delay differs by more than 0.1 s")
    utc = Time([r["mid_utc"][:-1] + ":00" for r in rows], format="isot", scale="utc")
    if np.max(abs((utc - t).to_value(u.s))) > 31:
        raise ValueError("Review UTC conversion and any leap-second changes")
    sun = get_sun(t)
    target = obj.transform_to(sun.frame)
    if np.max(abs(sun.separation(target).deg - [float(r["Sun_distance_deg"]) for r in rows])) > 0.08:
        raise ValueError("Solar elongation mismatch")
    print("Geocentric delays and UTC minutes agree with the orbital model.")
    if site is None:
        return
    lat, lon = site
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Use decimal degrees north and east. West longitude is negative.")
    here = EarthLocation.from_geodetic(lon * u.deg, lat * u.deg, 0 * u.m)
    # 121 samples covering first to last contact. This is a planning estimate.
    span = np.array([DURATIONS[r["eclipse"]] for r in rows])[:, None]
    instants = t[:, None] + np.linspace(-0.5, 0.5, 121)[None, :] * span * u.hour
    local = AltAz(obstime=instants, location=here, pressure=0 * u.hPa)
    height = obj.transform_to(local).alt.deg
    daylight = get_sun(instants).transform_to(local).alt.deg
    ok = (height >= 30) & (daylight <= -18)
    print("UTC midpoint         kind    alt   Sun     hours with target >=30 deg, Sun <=-18 deg")
    for i, row in enumerate(rows):
        usable = (ok[i, :-1] & ok[i, 1:]).sum() * span[i, 0] / 120
        print(f"{row['mid_utc']}    {row['eclipse']}     {height[i, 60]:4.0f}  {daylight[i, 60]:4.0f}      {usable:4.1f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=float, nargs=2, metavar=("LAT", "EAST_LONGITUDE"))
    parser.add_argument("--recalculate", action="store_true")
    args = parser.parse_args()
    catalog = centers()
    print(f"{len(catalog)} midpoints checked against the published clock.")
    if args.recalculate or args.site is not None:
        recalculate(catalog, args.site)
    else:
        for x in catalog:
            print(x["mid_utc"], x["eclipse"], "BJD TDB", x["BJD_TDB"])
