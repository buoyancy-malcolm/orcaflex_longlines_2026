"""Peak and mean warp tension (Part 1).

Effective tension at End B (anchor end) of each warp, over the last 25% of the samples.
Writes results/tension_<design>.csv and results/sensitivity/tension_<design>.csv."""
import os
import numpy as np
from multiprocessing import Pool

import OrcFxAPI as orca
from common import DESIGNS, NUM_PROCESSES, simFiles, loadSim, getWarps, saveResults


def processSimulation(sim_file):
    result = {'runId': os.path.basename(sim_file)[:-4]}
    model = loadSim(sim_file)
    times = model.SampleTimes(orca.pnWholeSimulation)
    i0 = int(len(times) * 0.75)
    warp1, warp2 = getWarps(model)
    for n, warp in ((1, warp1), (2, warp2)):
        ts = warp.TimeHistory('Effective Tension', orca.pnWholeSimulation, orca.oeEndB)[i0:]
        result[f'maxTensionWarp{n}'] = max(ts)
        result[f'meanTensionWarp{n}'] = np.mean(ts)
    result['maxTension'] = max(result['maxTensionWarp1'], result['maxTensionWarp2'])
    result['meanTension'] = np.mean([result['meanTensionWarp1'], result['meanTensionWarp2']])
    print(f"{result['runId']}: {result['maxTension']:.0f} kgf")
    return result


if __name__ == '__main__':
    for design in DESIGNS:
        with Pool(NUM_PROCESSES) as pool:
            rows = pool.map(processSimulation, simFiles(design), chunksize=1)
        saveResults(design, rows, 'tension', sensitivity=True)
