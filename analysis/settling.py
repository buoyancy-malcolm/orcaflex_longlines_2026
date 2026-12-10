"""Has each storm run settled over the analysis window (last 50% of the dynamic stage)?

Compares the first and last quarters of the window: the ratio of warp tension ranges and the
horizontal drift of the backbone mid-point. Writes results/sensitivity/settling.csv."""
import os
import numpy as np
import pandas as pd
from multiprocessing import Pool

import OrcFxAPI as orca
from common import REPO, DESIGNS, NUM_PROCESSES, SIM_DIR, runMatrix, loadSim, getWarps

RANGE_TOL = 0.05   # flag a change in tension range larger than 5%
DRIFT_TOL = 0.5    # m


def processRun(job):
    design, runId = job
    model = loadSim(os.path.join(SIM_DIR, design, f'{runId}.sim'))
    t = np.asarray(model.SampleTimes(orca.pnWholeSimulation))
    end = t[-1]
    quarter = end / 8
    first = (t >= end / 2) & (t < end / 2 + quarter)
    last = t >= end - quarter

    row = dict(runId=runId, design=design, dynamic_s=end)
    for i, w in enumerate(getWarps(model), start=1):
        T = np.asarray(w.TimeHistory('Effective Tension', orca.pnWholeSimulation, orca.oeEndB))
        row[f'rangeRatioWarp{i}'] = np.ptp(T[last]) / max(np.ptp(T[first]), 1.0)

    backbone = model['NBB1']
    mid = orca.oeArcLength(np.sum(backbone.Length) / 2)
    x, y = (np.asarray(backbone.TimeHistory(c, orca.pnWholeSimulation, mid)) for c in ('X', 'Y'))
    row['drift_m'] = float(np.hypot(x[last].mean() - x[first].mean(), y[last].mean() - y[first].mean()))
    ratios = np.array([row['rangeRatioWarp1'], row['rangeRatioWarp2']])
    row['settled'] = bool(np.all(np.abs(ratios - 1) <= RANGE_TOL) and row['drift_m'] <= DRIFT_TOL)
    return row


if __name__ == '__main__':
    jobs = []
    for design in DESIGNS:
        rm = runMatrix(design)
        rm = rm[(rm.series == 'main') & (rm.waveHeight == 7)]
        jobs += [(design, r) for r in rm.runId]
    with Pool(NUM_PROCESSES) as pool:
        df = pd.DataFrame(pool.map(processRun, jobs, chunksize=1))
    os.makedirs(os.path.join(REPO, 'results', 'sensitivity'), exist_ok=True)
    df.to_csv(os.path.join(REPO, 'results', 'sensitivity', 'settling.csv'), index=False)
    print(df.groupby('design').settled.agg(['sum', 'count']))
    print(df[~df.settled].round(2).to_string(index=False))
