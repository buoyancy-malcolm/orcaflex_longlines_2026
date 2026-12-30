"""Sensitivity of swept volume and equivalent tension range to the analysis settings (Part 2).

Storm runs at 50 m (7 m / 12 s, 0.5 m/s; 5 and 10 mbsl, and at the surface for the Gen designs). Swept volume is recomputed with other
alpha values, numbers of backbone points and sampling intervals; the equivalent range with other
analysis windows. Writes results/sensitivity/analysisSettings.csv (one row per run and variant)
and prints the change in each design median from the base settings (all storm runs at 50 m). Table S3
is made from the CSV by plotting/part2/tableS3_analysisSettings.py (5 and 10 mbsl, runs sweeping 25 m^3 or more)."""
import os
import numpy as np
import pandas as pd
from multiprocessing import Pool

import OrcFxAPI as orca
from common import analysisPeriod, REPO, DESIGNS, NUM_PROCESSES, SIM_DIR, runMatrix, loadSim, getWarps
from sweptVolume import ALPHA, STATIC_MOTION_TOL, PLANARITY_TOL, backbonePoints, principalExtents, alphaVolume
from cyclicLoading import M_REFERENCE, rainflow

PLANAR_M3 = 25.0   # alpha volumes below this are numerical noise on a planar cloud

# (label, alpha, points along the backbone, sample interval s, wave periods in the final window)
VOLUME_VARIANTS = [('base', ALPHA, 100, 0.25, 8),
                   ('alpha0.05', 0.05, 100, 0.25, 8), ('alpha0.2', 0.2, 100, 0.25, 8),
                   ('points50', ALPHA, 50, 0.25, 8), ('points200', ALPHA, 200, 0.25, 8),
                   ('dt0.5', ALPHA, 100, 0.5, 8), ('dt1.0', ALPHA, 100, 1.0, 8),
                   ('periods4', ALPHA, 100, 0.25, 4), ('periods16', ALPHA, 100, 0.25, 16)]
# (label, wave periods in the final window); 8 periods = the 96 s tension window
RANGE_VARIANTS = [('base', 8), ('periods4', 4), ('periods16', 16)]


def stormRuns():
    rows = []
    for design in DESIGNS:
        rm = runMatrix(design)
        rm = rm[(rm.series == 'main') & (rm.waterDepth == 50) & (rm.waveHeight == 7) & (rm.currentSpeed == 0.5)]
        rows += [(design, r) for r in rm.runId]
    return rows


def volume(tracks, alpha):
    motion = float(np.ptp(tracks, axis=0).max())
    points = np.unique(tracks.reshape(-1, 3).round(decimals=6), axis=0)
    ext = principalExtents(points)
    planar = ext[0] == 0 or ext[-1] / ext[0] < PLANARITY_TOL
    if motion < STATIC_MOTION_TOL or planar:
        return 0.0
    v = alphaVolume(points, alpha)
    return v if v >= PLANAR_M3 else 0.0


def eqRange(ts, nWaves):
    cyc = rainflow(ts)
    if len(cyc) == 0:
        return 0.0, 0.0
    rng, cnt = cyc[:, 0], cyc[:, 2]
    s = float((cnt * rng ** M_REFERENCE).sum())
    return s, (s / nWaves) ** (1.0 / M_REFERENCE)


def processRun(job):
    design, runId = job
    model = loadSim(os.path.join(SIM_DIR, design, f'{runId}.sim'))
    simPeriod = analysisPeriod(model, runId, 2)
    times = np.asarray(model.SampleTimes(simPeriod))
    dt = times[1] - times[0]
    period = model.environment.WavePeriod
    rows = []

    backbone = model['NBB1']
    length = np.sum(backbone.Length)
    for label, alpha, n, interval, periods in VOLUME_VARIANTS:
        idx = np.flatnonzero(times >= times[-1] - periods * period - 1e-6)
        idx = idx[::-1][::max(1, int(round(interval / dt)))][::-1]
        spacing = 268.45 / (n - 1)
        tracks = backbonePoints(backbone, np.arange(0, length + spacing, spacing), idx, simPeriod)
        rows.append(dict(runId=runId, design=design, metric='sweptVolume', variant=label,
                         value=volume(tracks, alpha)))

    ts = [np.asarray(w.TimeHistory('Effective Tension', simPeriod, orca.oeEndB))
          for w in getWarps(model)]
    for label, periods in RANGE_VARIANTS:
        idx = np.flatnonzero(times >= times[-1] - periods * period - 1e-6)
        (d1, e1), (d2, e2) = eqRange(ts[0][idx], periods), eqRange(ts[1][idx], periods)
        rows.append(dict(runId=runId, design=design, metric='eqRange', variant=label,
                         value=(e1 if d1 >= d2 else e2) / 1000))
    print(runId, flush=True)
    return rows


def summarise(df):
    out = []
    for (metric, variant), g in df.groupby(['metric', 'variant'], sort=False):
        g = g[g.value > 0] if metric == 'sweptVolume' else g
        med = g.groupby('design').value.median()
        base = df[(df.metric == metric) & (df.variant == 'base')]
        base = base[base.value > 0] if metric == 'sweptVolume' else base
        bmed = base.groupby('design').value.median()
        dbs = g[g.design.str.endswith('dbs')].value.median()
        sbs = g[g.design.str.endswith('sbs')].value.median()
        row = dict(metric=metric, variant=variant, doubleOverSingle=dbs / sbs)
        row.update({f'{d} %': 100 * (med[d] / bmed[d] - 1) for d in DESIGNS})
        row['ranking'] = ' < '.join(med.sort_values().index)
        out.append(row)
    return pd.DataFrame(out)


if __name__ == '__main__':
    with Pool(NUM_PROCESSES) as pool:
        rows = sum(pool.map(processRun, stormRuns(), chunksize=1), [])
    df = pd.DataFrame(rows)
    os.makedirs(os.path.join(REPO, 'results', 'sensitivity'), exist_ok=True)
    df.to_csv(os.path.join(REPO, 'results', 'sensitivity', 'analysisSettings.csv'), index=False)
    print(summarise(df).round(2).to_string(index=False))
