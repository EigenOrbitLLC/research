"""Compact timing template used in the pixel and ground-based tests."""
import numpy as np

# Preliminary trapezoid fit to the Kepler Bonus light curve, in BKJD and days.
# Shape parameters are total width and ingress fraction of the width.
PERIOD, EPOCH, INTERVAL = 39.79434177732682, 203.54518279526823, 8.494657384042059
SHAPE = {"primary": (0.23816118173936268, 0.4077436571108003),
         "secondary": (0.27380101042717425, 0.40338690447129233)}
EXPOSURE = 0.02043365


def eclipse(dt, width, ingress, exposure=EXPOSURE):
    ramp = ingress * width

    def integral(x):
        z = np.clip(x + 0.5 * width, 0, width)
        return (z**2 - np.maximum(0, z - ramp)**2 - np.maximum(0, z - width + ramp)**2) / (2 * ramp)

    return np.clip((integral(dt + exposure/2) - integral(dt - exposure/2)) / exposure, 0, 1)
