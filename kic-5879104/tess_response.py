"""Separate TESS difference-image checks. Run offline with Python and NumPy.

With --models DIR use the 25 MAST calibration FITS files in DIR and Astropy.
The archived positions are cutout pixel coordinates at each observing epoch.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from tess import DATA, SECTORS, check, close, group, rows

TARGET = "2053560723360107264"
GIANT = "2053560826439325440"
Y, X = np.indices((5, 5), dtype=float).reshape(2, 25)
PLANE = np.column_stack((np.ones(25), X - 2, Y - 2))
INFO = json.loads((DATA / "tess-response.json").read_text(encoding="utf-8"))


def images(records):
    return np.array([[float(r[f"p{i}"]) for i in range(25)] for r in records])


def fit_sources(profiles, differences, weights, giant):
    """Remove a common plane and compare signed and positive-loss fits."""
    plane = weights[:, None] * PLANE
    remove = np.eye(25) - plane @ np.linalg.pinv(plane)
    stars = (profiles * weights) @ remove
    values = (differences * weights) @ remove
    unit = stars / np.linalg.norm(stars, axis=1)[:, None]
    merit = np.maximum(values @ unit.T, 0.0)**2
    delta = merit[:, 0] - merit[:, giant]
    winner = int(np.argmax(merit[0])) if merit[0].max() > 0 else -1
    pair = np.linalg.lstsq(stars[[0, giant]].T, values[0], rcond=None)[0]
    rank = 1 + np.sum(delta[1:] >= delta[0])
    return delta[0], winner, pair, rank, values[1:], stars[[0, giant]]


def insert(controls, profiles, strength):
    # A profile added to a difference image has the same effect as injecting
    # a scaled copy of the time template and repeating the linear regression.
    unit = profiles / np.linalg.norm(profiles, axis=1)[:, None]
    success = []
    for i in (0, 1):
        values = controls + profiles[i] * strength
        score = np.maximum(values @ unit.T, 0.0)**2
        success.append(int(np.sum(score[:, i] > score[:, 1 - i])))
    return success + [len(controls)]


def grids(directory):
    from astropy.io import fits

    original, normalized = {}, {}
    for name, spec in INFO["models"].items():
        path = directory / spec["url"].rsplit("/", 1)[1]
        check(hashlib.sha256(path.read_bytes()).hexdigest() == spec["sha"], str(path))
        grid, header = fits.getdata(path, 0, header=True)
        grid = grid.astype(float)
        check(header["NSAMP"] == 9 and header["VERSION"] == "UPDATED_2.0", name)
        check(grid.shape == (117, 117) and np.min(grid) >= 0, name)
        sums = grid.reshape(13, 9, 13, 9).sum(axis=(0, 2))
        check(np.max(abs(sums - 1)) < 0.003, name + " normalization")
        original[name] = grid
        normalized[name] = grid / np.tile(sums, (13, 13))
    return original, normalized


def sample(grid, xy):
    x, y = 58 + 9 * (X - xy[0]), 58 + 9 * (Y - xy[1])
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    dx, dy = x - ix, y - iy
    j, i = ix.clip(0, 115), iy.clip(0, 115)
    left = grid[i, j] * (1 - dy) + grid[i + 1, j] * dy
    right = grid[i, j + 1] * (1 - dy) + grid[i + 1, j + 1] * dy
    inside = (x >= 0) & (x <= 116) & (y >= 0) & (y <= 116)
    return np.where(inside, (1 - dx) * left + dx * right, 0.0)


def refit(sector, info, differences, noise_weights, models, sensitivity):
    offsets = [(0, 0), (0, 0), info["registration"]["best"][1:3]]
    offsets += [(i/10, j/10) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
    xy = np.array([info["coordinates"][k] for k in info["order"]])
    weights = info["model_weights"]
    check(abs(sum(weights.values()) - 1) < 1e-10 and len(weights) == 4, "Interpolation")
    for n, grids_by_id in enumerate(models):
        grid = sum(grids_by_id[k] * w for k, w in weights.items())
        for j, offset in enumerate(offsets):
            profiles = np.stack([sample(grid, point + offset) for point in xy])
            if n == j == 0:
                close(profiles, info["response"], sector + " response", 2e-10)
            wt = np.ones(25) if j == 1 else noise_weights
            delta, winner, *_ = fit_sources(profiles, differences, wt, info["rival"])
            check(winner == sensitivity["winners"][j], sector + " alternate winner")
            check(int(delta > 0) == sensitivity["favored"][j], sector + " giant comparison")


def main(directory=None):
    models = grids(directory) if directory is not None else None
    events, offsets = rows("events"), rows("controls")
    counts = {6: np.zeros(3, dtype=int), 12: np.zeros(3, dtype=int)}
    wins, pairs = [], []
    for event in events:
        s, h = event["sector"], event["kind"]
        info = INFO["fields"][s]
        ordered = info["order"]
        target, giant = ordered[0], info["rival"]
        check(target == TARGET and ordered[giant] == GIANT, "Gaia identity")
        check(np.linalg.norm(np.array(info["coordinates"][target]) - SECTORS[s]["xy"]) < 0.015,
              "Propagated target position")
        noise = np.array(info["noise"])
        wt = np.median(noise) / noise
        differences = images([event] + group(offsets, event))
        delta, win, pair, rank, base, profiles = fit_sources(
            np.array(info["response"]), differences, wt, giant)
        sensitivity = info["sensitivity"][h]
        close(delta, float(event["delta"]), s + h)
        close(pair, [float(event[k]) for k in ("target_joint", "giant_joint")], s + h)
        check(win >= 0 and ordered[win] == event["winner"], s + h + " preferred position")
        check(rank == sensitivity["rank"] and win == sensitivity["winners"][0], s + h + " rank")
        for strength in counts:
            trial = insert(base, profiles, strength)
            check(trial == sensitivity["injection"][str(strength)], s + h + " injections")
            counts[strength] += trial
        if models is not None:
            refit(s, info, differences, wt, models, sensitivity)
        wins.append(np.array(sensitivity["winners"]) == 0)
        pairs.append(sensitivity["favored"])
        print(f"{s}{h}  {len(ordered)} positions   target minus giant {delta:+6.3f}   "
              f"best Gaia ID {ordered[win]}")
    check(np.sum(wins, axis=0).tolist() == [9, 8, 9, 5, 7, 10, 5, 10, 4, 6, 8], "Position choices")
    check(np.all(pairs), "One or more pair comparisons changed")
    print("Target preferred to giant in 10/10 nominal comparisons. Best of all positions in 9/10.")
    for strength, (a, b, n) in counts.items():
        print(f"Added {strength} e-/s. Assigned correctly at target {a}/{n}, giant {b}/{n}.")
    if models is None:
        print("Use --models DIR to regenerate the 11 response choices from MAST calibration files.")
    else:
        print("Both original and renormalized response grids reproduce all position choices.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", type=Path)
    main(parser.parse_args().models)
