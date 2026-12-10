"""Warp tension under current alone (Part 1, currents-only lines on the polar plots).

Statics of the surface Gen-Sbs and Gen-Dbs in 35 m with no waves (runs gensbs_050 and gendbs_050),
for current speeds 0-1.0 m/s in 0.05 m/s steps and directions 0, 45 and 90 deg. With no waves the
dynamic response stays at the static solution, so this is the maximum tension under current alone.
Writes results/currentsOnly.csv."""
import os
import numpy as np
import pandas as pd
from multiprocessing import Pool

import OrcFxAPI as orca
from common import REPO, NUM_PROCESSES, getWarps

BASE = {'gensbs': 'gensbs_050', 'gendbs': 'gendbs_050'}
SPEEDS = np.round(np.arange(0.0, 1.0001, 0.05), 2)
DIRECTIONS = (0.0, 45.0, 90.0)


def solve(job):
    design, speed, direction = job
    model = orca.Model(os.path.join(REPO, 'models', design, 'runs', BASE[design] + '.yml'))
    model.threadCount = 1
    env = model.environment
    env.RefCurrentSpeed = speed
    env.RefCurrentDirection = direction
    note = ''
    try:
        model.CalculateStatics()
    except orca.DLLError:
        model.general.StaticsMaxIterations = 20000
        model.general.StaticsMinDamping = 5
        model.general.StaticsMaxDamping = 50
        model.CalculateStatics()
        note = 'damped'
    t = [w.StaticResult('Effective Tension', orca.oeEndB) for w in getWarps(model)]
    return dict(design=design, waterDepth=env.WaterDepth, currentSpeed=speed, currentDirection=direction,
                maxTensionWarp1=t[0], maxTensionWarp2=t[1], maxTension=max(t), note=note)


if __name__ == '__main__':
    jobs = [(d, s, c) for d in BASE for c in DIRECTIONS for s in SPEEDS]
    with Pool(NUM_PROCESSES) as pool:
        rows = pool.map(solve, jobs, chunksize=1)
    pd.DataFrame(rows).to_csv(os.path.join(REPO, 'results', 'currentsOnly.csv'), index=False)
