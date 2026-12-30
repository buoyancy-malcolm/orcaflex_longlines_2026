"""Cyclic warp loading (Part 2).

Effective tension at End B of each warp over the final 100 s trimmed to whole wave periods (the
tension window, 96 s for the 12 s wave) ending at part2End in the run matrix, at the full log interval. Rainflow cycle counting (ASTM E1049-85), a relative damage rate
sum(n * (range / MBL)^m) / duration for m = 3, 5 and 13.46, the cyclic tension range at m = 13.46
(the constant range that, once per wave, gives the same damage sum), and slack (tension below 100 kgf) and slack-to-taut events.
The governing warp is the one with the larger damage at m = 13.46.
Writes results/cyclicLoading_<design>.csv."""
import os
import numpy as np
from multiprocessing import Pool

import OrcFxAPI as orca
from common import analysisPeriod, DESIGNS, NUM_PROCESSES, simFiles, loadSim, getWarps, saveResults
from tension import windowLength, wavePeriodOf

# ====== CONFIGURATION ======
SN_EXPONENTS = (3, 5, 13.46)
M_REFERENCE = 13.46            # DNV-OS-E301 fibre rope T-N slope
SLACK_THRESHOLD = 100.0        # kgf
MBL_KGF = 13.24e3              # 28 mm polyethylene, OrcaFlex line wizard
# ===========================


def turningPoints(x):
    x = np.asarray(x, dtype=float)
    if len(x) < 3:
        return x
    d = np.diff(x)
    d = d[d != 0]
    if len(d) < 2:
        return np.array([x[0], x[-1]])
    nz = np.flatnonzero(np.diff(x) != 0)
    xs = x[np.append(nz, nz[-1] + 1)]
    keep = [0] + [i for i in range(1, len(xs) - 1) if (xs[i] - xs[i - 1]) * (xs[i + 1] - xs[i]) < 0] + [len(xs) - 1]
    return xs[keep]


def rainflow(x):
    """[range, mean, count] per cycle; count 1.0 for a full cycle, 0.5 for a half cycle."""
    cycles, stack = [], []
    for point in turningPoints(x):
        stack.append(point)
        while len(stack) >= 3:
            x1, x2, x3 = stack[-3], stack[-2], stack[-1]
            if abs(x3 - x2) < abs(x2 - x1):
                break
            if len(stack) == 3:
                cycles.append([abs(x2 - x1), (x1 + x2) / 2.0, 0.5])
                stack.pop(0)
            else:
                cycles.append([abs(x2 - x1), (x1 + x2) / 2.0, 1.0])
                del stack[-3:-1]
    for a, b in zip(stack[:-1], stack[1:]):
        cycles.append([abs(b - a), (a + b) / 2.0, 0.5])
    return np.array(cycles) if cycles else np.empty((0, 3))


def cyclicMetrics(ts, duration, dt, w, period):
    out = {}
    peak = float(ts.max())
    out[f'max{w}'] = peak
    out[f'min{w}'] = float(ts.min())
    out[f'mean{w}'] = float(ts.mean())
    out[f'std{w}'] = float(ts.std())
    out[f'peakToPeak{w}'] = peak - float(ts.min())
    out[f'maxPctMBL{w}'] = 100.0 * peak / MBL_KGF

    cyc = rainflow(ts)
    if len(cyc) == 0:
        for f in ['nCycles', 'maxRange', 'maxRangePctMBL']:
            out[f'{f}{w}'] = 0.0
        for m in SN_EXPONENTS:
            out[f'damage_m{m}{w}'] = 0.0
        for f in ['eqRange', 'eqRangePctMBL', 'rangeOverPeak']:
            out[f'{f}{w}'] = 0.0
    else:
        rng, cnt = cyc[:, 0], cyc[:, 2]
        out[f'nCycles{w}'] = float(cnt.sum())
        out[f'maxRange{w}'] = float(rng.max())
        out[f'maxRangePctMBL{w}'] = 100.0 * float(rng.max()) / MBL_KGF
        for m in SN_EXPONENTS:
            out[f'damage_m{m}{w}'] = float((cnt * (rng / MBL_KGF) ** m).sum() / duration)
        nWaves = duration / period if period > 0 else cnt.sum()
        eq = float(((cnt * rng ** M_REFERENCE).sum() / nWaves) ** (1.0 / M_REFERENCE))
        out[f'eqRange{w}'] = eq
        out[f'eqRangePctMBL{w}'] = 100.0 * eq / MBL_KGF
        out[f'rangeOverPeak{w}'] = eq / peak if peak > 0 else np.nan

    slack = ts < SLACK_THRESHOLD
    out[f'fracSlack{w}'] = float(slack.mean())
    snatch = np.flatnonzero(slack[:-1] & ~slack[1:])
    out[f'nSnatch{w}'] = int(len(snatch))
    rise = np.diff(ts)
    out[f'maxRiseRate{w}'] = float(rise.max() / dt) if len(rise) else 0.0
    if len(snatch):
        out[f'maxPeakAfterSnatch{w}'] = float(max(ts[i:i + 5].max() for i in snatch))
        out[f'maxRiseRateAtSnatch{w}'] = float(max(rise[i:i + 4].max() for i in snatch) / dt)
    else:
        out[f'maxPeakAfterSnatch{w}'] = np.nan
        out[f'maxRiseRateAtSnatch{w}'] = np.nan
    return out


def processSimulation(sim_file):
    result = {'runId': os.path.basename(sim_file)[:-4]}
    model = loadSim(sim_file)
    simPeriod = analysisPeriod(model, result['runId'], 2)
    times = np.asarray(model.SampleTimes(simPeriod))
    warp1, warp2 = getWarps(model)
    ts1 = np.asarray(warp1.TimeHistory('Effective Tension', simPeriod, orca.oeEndB))
    ts2 = np.asarray(warp2.TimeHistory('Effective Tension', simPeriod, orca.oeEndB))

    idx = np.flatnonzero(times >= times[-1] - windowLength(wavePeriodOf(model)) - 1e-6)
    duration = float(times[idx][-1] - times[idx][0])
    dt = float(np.median(np.diff(times)))
    result['windowDuration_s'] = duration
    result['nSamples'] = len(idx)
    result['sampleInterval_s'] = dt
    result['samplesPerWavePeriod'] = model.environment.WavePeriod / dt
    period = wavePeriodOf(model)
    result.update(cyclicMetrics(ts1[idx], duration, dt, 'Warp1', period))
    result.update(cyclicMetrics(ts2[idx], duration, dt, 'Warp2', period))

    m = M_REFERENCE
    gov = 'Warp1' if result[f'damage_m{m}Warp1'] >= result[f'damage_m{m}Warp2'] else 'Warp2'
    result['governingWarp'] = gov
    for f in ['max', 'min', 'mean', 'peakToPeak', 'maxRange', 'eqRange', 'nCycles', 'fracSlack', 'nSnatch',
              'maxPctMBL', 'eqRangePctMBL', 'maxRangePctMBL', 'rangeOverPeak']:
        result[f] = result[f'{f}{gov}']
    for k in SN_EXPONENTS:
        result[f'damage_m{k}'] = result[f'damage_m{k}{gov}']
    for k in SN_EXPONENTS:
        result[f'damageTotal_m{k}'] = result[f'damage_m{k}Warp1'] + result[f'damage_m{k}Warp2']

    # slack-taut behaviour on either warp (the governing warp is rarely the slack one)
    s1, s2 = result['nSnatchWarp1'] > 0, result['nSnatchWarp2'] > 0
    result['anySlackWarp'] = bool(s1 or s2)
    result['nSnatchAnyWarp'] = int(result['nSnatchWarp1'] + result['nSnatchWarp2'])
    result['slackWarp'] = 'both' if s1 and s2 else 'Warp1' if s1 else 'Warp2' if s2 else 'none'
    if s1 != s2:
        sl, ta = ('Warp1', 'Warp2') if s1 else ('Warp2', 'Warp1')
        result['peakSlackWarp'] = result[f'max{sl}']
        result['peakTautWarp'] = result[f'max{ta}']
        result['peakSlackWarpPctMBL'] = result[f'maxPctMBL{sl}']
        result['peakTautWarpPctMBL'] = result[f'maxPctMBL{ta}']
        result['damageSlackWarp'] = result[f'damage_m{m}{sl}']
        result['damageTautWarp'] = result[f'damage_m{m}{ta}']
    else:
        for f in ['peakSlackWarp', 'peakTautWarp', 'peakSlackWarpPctMBL', 'peakTautWarpPctMBL',
                  'damageSlackWarp', 'damageTautWarp']:
            result[f] = np.nan
    print(f"{result['runId']}: eq range {result['eqRangePctMBL']:.1f}% MBL, slack warp {result['slackWarp']}")
    return result


if __name__ == '__main__':
    for design in DESIGNS:
        with Pool(NUM_PROCESSES) as pool:
            rows = pool.map(processSimulation, simFiles(design), chunksize=1)
        saveResults(design, rows, 'cyclicLoading')
