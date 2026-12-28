"""Run with Python 3 and NumPy. Recomputes statistics from derived CSV tables."""
from pathlib import Path
import csv
import numpy as np

def table(stem):
    with Path(__file__).with_name(stem + '.csv').open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))

def col(rows, name):
    return np.array([float(t[name]) for t in rows])

def verify():
    events = table('kepler-windows')
    for typ, expected in [('A', 644), ('B', 658)]:
        selected = [r for r in events if r['type'] == typ and
                    r['channel'] == 'PSF_FLAT_FLUX' and r['kic'] == '11191453']
        depths = col(selected, 'fractional_loss')
        assert len(depths) == expected and np.min(depths) > 0
        print('11191453', typ, 'number and median percent', len(depths), 100 * np.median(depths))

    timing = table('11191453-timing')
    a, b = [[t for t in timing if t['type'] == z] for z in 'AB']
    assert len(a) == 13 and np.array_equal(col(a, 'quarter'), col(b, 'quarter'))
    x, y = col(a, 'mean_cycle'), col(b, 'mean_cycle')
    ta, tb = col(a, 'offset_min'), col(b, 'offset_min')
    errors = []
    for j in range(len(x)):
        keep = np.arange(len(x)) != j
        curvature = np.polyfit(x[keep], ta[keep], 2)[0]
        residual = []
        for coeff in (0, curvature, -curvature):
            shifted = tb - coeff*y*y
            line = np.polyfit(y[keep], shifted[keep], 1)
            residual.append(shifted[j] - np.polyval(line, y[j]))
        errors.append(residual)
    rms = np.sqrt(np.mean(np.square(errors), axis=0))
    print('11191453 RMS in minutes for linear, shared and opposite', rms)
    assert np.allclose(rms, [5.90225, .80073, 12.07761], atol=.00001)

    images = table('11862160-images')
    later = [r for r in images if float(r['later_sample']) == 1]
    for group, expected in [(images, (121, 122)), (later, (112, 113))]:
        result = (int(sum(col(group, 'cost_bright_minus_faint') > 0)), len(group))
        print('11862160 favor faint and total', result)
        assert result == expected
    q = sorted(set(col(later, 'quarter')))
    paired = np.array([[np.mean([float(t['faint_loss_e_s']) for t in later
                                if float(t['quarter']) == i and t['type'] == z])
                        for z in 'AB'] for i in q])
    assert len(q) == 17 and np.all(paired > 0)
    x = paired[np.random.default_rng(339).integers(0, len(q), (10000, len(q)))].mean(axis=1)
    estimate = paired[:, 1].mean()/paired[:, 0].mean()
    interval = np.quantile(x[:, 1]/x[:, 0], [.025,.975])
    print('11862160 ratio and paired-quarter interval', estimate, interval)
    assert abs(estimate-.5274353) < .000001 and np.allclose(interval, [.46541, .59147], atol=.00001)

    g = table('9016742-ground')
    assert not any(r['type'] == 'A' and int(r['cycle'])%2 for r in g)
    for cycle, expected in [(11,.1983815), (19,.31091975)]:
        sample = [r for r in g if int(r['cycle']) == cycle and r['type'] == 'B']
        mag = np.median(col(sample, 'differential_mag'))
        print('9016742 intervening broad dip', cycle, 'mag', mag)
        assert abs(mag-expected) < .000001
    trials = [t for t in table('9016742-periods') if t['divisor'] == '4']
    peak = np.max(abs(col(trials, 'fractional_loss')))
    assert len(trials) == 4 and peak < .0006
    print('9016742 maximum absolute change for extra 141-day dips in percent', 100*peak)

if __name__ == '__main__':
    verify()
