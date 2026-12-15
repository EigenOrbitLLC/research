"""Pinned Kepler Bonus photometry and selection for KIC 5879104.

Only the first binary table of this specific release is needed. It is verified
byte for byte before decoding. A revised source must be reviewed separately.
"""

from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np

URL = (
    "https://archive.stsci.edu/hlsps/kbonus-bkg/lcs/0058/005879104/"
    "hlsp_kbonus-bkg_kepler_kepler_kic-005879104_kepler_v1.0_lc.fits"
)
HEADER = 11520
END = HEADER + 33507 * 76
PREFIX_SHA256 = "eb362afec4b7545c2bf609dcbd0e89831ec92a0cceb078b3f6fee858dcf091ee"
TABLE_SHA256 = "f99e25e4ff7cc4b98335fb271784d7e6d56b71d6e516f70763b861afc6287bbc"
FIELDS = [
    ("TIME", ">f8"), ("CADENCENO", ">i4"), ("QUARTER", ">i8"),
    ("FLUX", ">f8"), ("FLUX_ERR", ">f8"),
    ("SAP_FLUX", ">f8"), ("SAP_FLUX_ERR", ">f8"),
    ("PSF_FLAT_FLUX", ">f8"), ("PSF_FLAT_FLUX_ERR", ">f8"),
    ("SAP_QUALITY", ">i4"), ("FLATTEN_MASK", ">i4"),
]
# The discovery search supplied these loose starting times in BKJD.
SEED = dict(t0=203.55026652498378, p=39.793721567944075, gap=8.49)


def load(path=None):
    """Read a local FITS file or fetch a fixed public byte range from MAST."""
    if path is None:
        req = Request(URL, headers={
            "Range": f"bytes=0-{END-1}", "Accept-Encoding": "identity",
        })
        with urlopen(req, timeout=90) as response:
            raw = response.read(END)
    else:
        with Path(path).open("rb") as handle:
            raw = handle.read(END)
    if sha256(raw).hexdigest() != PREFIX_SHA256:
        raise ValueError("Unexpected file or version. Check the MAST URL and FITS release.")
    if sha256(raw[HEADER:]).hexdigest() != TABLE_SHA256:
        raise ValueError("Stitched photometry checksum failed.")
    # This is a version-pinned layout, not a general-purpose FITS reader.
    cards = {}
    for pos in range(0, HEADER, 80):
        card = raw[pos:pos+80].decode("ascii")
        if card[8:10] == "= ":
            cards[card[:8].strip()] = card[10:].split("/")[0].strip().strip("'").strip()
    expected = {
        "GAIAID": "Gaia DR3 2053560723360107264", "TIMESYS": "TDB",
        "KEPLERID": "5879104", "TPFORG": "5879114", "NAXIS1": "76",
        "NAXIS2": "33507", "EXTNAME": "LIGHTCURVE_STITCHED",
    }
    for key, value in expected.items():
        if cards.get(key) != value:
            raise ValueError(f"Unexpected {key} header")
    return np.frombuffer(raw, dtype=np.dtype(FIELDS), offset=HEADER)


def select(data):
    """Replicate the search mask. Keep the original fluxes for the local fits."""
    t = data["TIME"]
    flux = data["FLUX"].astype(float)
    error = data["FLUX_ERR"]
    q = data["QUARTER"]
    valid = ((data["SAP_QUALITY"] == 0) & (flux > 0) & np.isfinite(flux)
             & np.isfinite(t) & (error > 0) & np.isfinite(error))
    selected = []
    for quarter in range(1, 18):
        if quarter == 4:
            continue
        ix = np.flatnonzero(valid & (q == quarter))
        if len(ix) < 500:
            continue
        if np.any(np.diff(t[ix]) <= 0):
            raise ValueError("Cadences out of order")
        use = np.zeros(len(data), bool)
        trend = np.empty(len(data))
        splits = np.flatnonzero(np.diff(t[ix]) > 0.3) + 1
        for block in np.split(ix, splits):
            padded = np.pad(flux[block], 48, mode="reflect")
            views = np.lib.stride_tricks.sliding_window_view(padded, 97)
            trend[block] = np.median(views, axis=1)
            use[block] = (t[block] >= t[block[0]] + 1) & (t[block] <= t[block[-1]] - 1)
        residual = flux[ix] / trend[ix] - 1
        mad = np.median(abs(residual - np.median(residual)))
        # The original search clipped positive excursions only.
        accepted = residual < 12 * 1.4826 * mad
        if accepted.sum() >= 500:
            selected.extend(ix[accepted & use[ix]])
    return data[np.asarray(selected, dtype=int)]


def observations(data):
    """Local straight-line baselines and the two families of well-sampled events."""
    rows = select(data)
    t, q, f = (rows[name].astype(float) for name in ("TIME", "QUARTER", "FLUX"))
    events = []
    for family in (0, 1):
        for cycle in range(-1, 36):
            center = SEED["t0"] + cycle * SEED["p"] + family * SEED["gap"]
            dt = t - center
            inside = abs(dt) < 0.065
            if not inside.any():
                continue
            quarter = int(np.median(q[inside]))
            box = (abs(dt) < 0.72) & (q == quarter)
            x, y = dt[box], f[box]
            if min(sum(x < -0.22), sum(x > 0.22)) < 5 or sum(abs(x) < 0.08) < 3:
                continue
            keep = abs(x) > 0.22
            for stage in range(2):
                slope = np.polyfit(x[keep], y[keep], 1)
                loss = 1 - y / np.polyval(slope, x)
                sigma = max(0.00025, 1.4826 * np.median(abs(loss[keep] - np.median(loss[keep]))))
                if stage == 0:
                    keep &= abs(loss) < 5 * sigma
            core = abs(x) < 0.21
            events.append(dict(fam=family, n=cycle, q=quarter, noise=sigma,
                               x=x[core], y=loss[core], time=t[box][core]))
    return events
