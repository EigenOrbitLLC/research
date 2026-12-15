"""Locate the flux deficit in each Kepler orientation.

This test uses known times. Positions are fitted across the full stamp and
only then compared with field stars. See pixels.py for the period search.
"""
from io import BytesIO

import numpy as np
from astropy.io import fits

from orbit import simplex
from pixels import QUARTERS, SOURCE, field, inputs, read_file, stamp, table

from eclipse import EPOCH, INTERVAL, PERIOD, SHAPE, eclipse


def image(t, flux, motion, family, pointing):
    """Fit a baseline and eclipse loss at every pixel. Average events equally."""
    epoch = EPOCH + (INTERVAL if family == "secondary" else 0)
    loss, shifts = [], []
    for n in np.unique(np.rint((t - epoch) / PERIOD)):
        x = t - (epoch + n * PERIOD)
        use = abs(x) < 0.72
        if min(sum(use & (x < -0.22)), sum(use & (x > 0.22))) < 5:
            continue
        if sum(use & (abs(x) < 0.08)) < 3:
            continue
        shape = eclipse(x[use], *SHAPE[family])
        moves = motion[use]
        shifts.append(np.average(moves, axis=0, weights=shape))
        design = np.c_[np.ones(len(shape)), x[use]]
        if pointing:
            design = np.c_[design, moves - moves.mean(axis=0)]
        coeff = np.linalg.lstsq(np.c_[design, -shape], flux[use], rcond=None)[0]
        loss.append(coeff[-1])
    return len(loss), np.mean(loss, axis=0), np.mean(shifts, axis=0)


def responses(q, directory, reference):
    """Three combinations of five archived detector response functions."""
    with fits.open(BytesIO(read_file(q, "response", directory)), memmap=False) as hd:
        if hd[0].header["TELESCOP"] != "Kepler" or len(hd) != 6:
            raise ValueError("Unexpected response file")
        for part in hd[1:]:
            if part.verify_checksum() != 1 or part.verify_datasum() != 1:
                raise ValueError("Invalid response checksum")
            if part.data.shape != (550, 550) or part.header["CDELT1P"] != 0.02 or part.header["CDELT2P"] != 0.02:
                raise ValueError("Unexpected detector grid")
        loc = np.array([[a.header["CRVAL1P"], a.header["CRVAL2P"]] for a in hd[1:]])
        cube = np.array([a.data.astype(float) for a in hd[1:]])
    inv = 1 / np.linalg.norm(loc - reference, axis=1)**2
    for i in range(4):
        idx = [i, (i+1) % 4, 4]
        weights = np.linalg.solve(np.c_[loc[idx], np.ones(3)].T, np.r_[reference, 1])
        if min(weights) >= -1.e-7:
            triangle = np.zeros(5)
            triangle[idx] = weights
            return {"triangle": np.tensordot(triangle, cube, axes=1),
                    "near": cube[np.argmax(inv)],
                    "idw": np.tensordot(inv / inv.sum(), cube, axes=1)}
    raise ValueError("Outside calibration grid")


def sample(prf, col, row):
    """Bilinear interpolation on the 50x oversampled detector grid."""
    u = 274.5 + 50 * col
    v = 274.5 + 50 * row
    i = np.floor(u).astype(int).clip(0, 548)
    j = np.floor(v).astype(int).clip(0, 548)
    a, b = u - i, v - j
    top = (1-a) * prf[j, i] + a * prf[j, i+1]
    bottom = (1-a) * prf[j+1, i] + a * prf[j+1, i+1]
    return np.where((u >= 0) & (u <= 549) & (v >= 0) & (v <= 549), top*(1-b) + bottom*b, 0.)


def locate(xy, size, prf, loss, background):
    h, w = size
    col, row = xy.T
    data = loss - np.mean(loss) if background else loss

    def residual(pos):
        pat = sample(prf, col - pos[0], row - pos[1])
        if background:
            pat = pat - pat.mean(axis=-1, keepdims=True)
        scale = np.maximum(0., pat @ data) / np.maximum(1.e-16, np.sum(pat**2, axis=-1))
        diff = data - scale[..., None]*pat
        return np.linalg.norm(diff, axis=-1) / np.linalg.norm(data)

    def objective(pos):
        if min(pos) < -2.15 or pos[0] > w + 1.15 or pos[1] > h + 1.15:
            return 2.
        return float(residual(pos))

    x, y = np.meshgrid(np.arange(-2, w+1.01, .10), np.arange(-2, h+1.01, .10))
    best = np.argmin(residual((x.ravel()[:, None], y.ravel()[:, None])))
    return simplex(objective, [x.ravel()[best], y.ravel()[best]], [.041, .051], 165)


def verify(directory):
    reference = {(int(r["quarter"]), r["eclipse"], r["prf"], r["baseline"]): r
                 for r in table("positions")}
    distances, alternatives = [], []
    for q in QUARTERS:
        t, flux, xy, motion, origin, shape = stamp(q, directory)
        stars = field(q)
        # The known star position only chooses a local response calibration
        # within the channel. The position search itself uses no source list.
        kernel = responses(q, directory, origin + stars[SOURCE])
        for family in SHAPE:
            for mode in ("basic", "pointing", "offset"):
                count, loss, shift = image(t, flux, motion, family, mode == "pointing")
                for interp, prf in kernel.items():
                    pos, residual = locate(xy - shift, shape, prf, loss, mode == "offset")
                    near = sorted((np.linalg.norm(pos - v), k) for k, v in stars.items())
                    ref = reference.pop((q, family, interp, mode))
                    expected = np.array([float(ref["fit_col"]), float(ref["fit_row"])])
                    if count != int(ref["events"]) or np.linalg.norm(expected - pos) > .003:
                        raise ValueError(f"Position mismatch in Q{q} {family} {interp} {mode}")
                    if near[0][1] != SOURCE or near[1][1] != ref["next_Gaia_id"]:
                        raise ValueError("Star identification changed")
                    if abs(residual - float(ref["relative_residual"])) > .001:
                        raise ValueError("Residual changed")
                    distances.append(near[0][0])
                    alternatives.append(near[1][0])
                    if interp == "triangle" and mode == "pointing":
                        print(f"Q{q} {family:9s} {count} events   "
                              f"offset {near[0][0]:.4f} px   next {near[1][0]:.4f} px")
    if reference or len(distances) != 72:
        raise ValueError("Incomplete position table")
    print(f"{len(distances)} fits to eight images. Largest offset {max(distances):.5f} px, "
          f"closest alternative {min(alternatives):.5f} px.")
    return float(max(distances)), float(min(alternatives))


if __name__ == "__main__":
    verify(inputs())
