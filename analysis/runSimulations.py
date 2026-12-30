"""Run the models in models/<design>/runs and save the simulations to SIM_DIR/<design>/<runId>.sim.

Usage: python runSimulations.py [design ...] [runId ...]   (no arguments runs everything)
Simulations average about 310 MB; the full set of 472 is about 150 GB."""
import os
import sys
import glob
from multiprocessing import Pool

import OrcFxAPI as orca
from common import REPO, SIM_DIR, DESIGNS, NUM_PROCESSES


def run(yml):
    runId = os.path.basename(yml)[:-4]
    out = os.path.join(SIM_DIR, runId.split('_')[0], runId + '.sim')
    if os.path.exists(out):
        return
    model = orca.Model(yml)
    model.threadCount = 1
    model.RunSimulation()
    model.SaveSimulation(out)
    print(f'{runId} done')


if __name__ == '__main__':
    args = sys.argv[1:]
    designs = [a for a in args if a in DESIGNS] or DESIGNS
    runIds = [a for a in args if a not in DESIGNS]
    ymls = []
    for d in designs:
        os.makedirs(os.path.join(SIM_DIR, d), exist_ok=True)
        ymls += sorted(glob.glob(os.path.join(REPO, 'models', d, 'runs', '*.yml')))
    if runIds:
        ymls = [y for y in ymls if os.path.basename(y)[:-4] in runIds]
    with Pool(NUM_PROCESSES) as pool:
        pool.map(run, ymls, chunksize=1)
