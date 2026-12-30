"""Peak and mean warp tension (Part 1).

Effective tension at End B (anchor end) of each warp, over the final 100 s of the run trimmed to a whole
number of wave periods (eight periods of the 12 s wave), ending at part1End in the run matrix. For each sensitivity variant the base run
(derivedFrom) is evaluated over the same window, ending at the variant's end time.
Writes results/tension_<design>.csv and results/sensitivity/tension_<design>.csv."""
import os
import numpy as np
from multiprocessing import Pool

import OrcFxAPI as orca
from common import analysisEnd, DESIGNS, NUM_PROCESSES, simFiles, loadSim, getWarps, saveResults, runMatrix

WINDOW = 100.0   # s


def windowLength(wavePeriod):
    return WINDOW if wavePeriod == 0 else np.floor(WINDOW / wavePeriod) * wavePeriod


def wavePeriodOf(model):
    env = model.environment
    return env.WavePeriod if env.WaveHeight > 0 else 0.0


def tensions(model, end, wavePeriod):
    period = orca.SpecifiedPeriod(end - windowLength(wavePeriod), end)
    result = {}
    for n, warp in enumerate(getWarps(model), start=1):
        ts = warp.TimeHistory('Effective Tension', period, orca.oeEndB)
        result[f'maxTensionWarp{n}'] = max(ts)
        result[f'meanTensionWarp{n}'] = np.mean(ts)
    result['maxTension'] = max(result['maxTensionWarp1'], result['maxTensionWarp2'])
    result['meanTension'] = np.mean([result['meanTensionWarp1'], result['meanTensionWarp2']])
    return result


def processSimulation(job):
    runId, simFile, wavePeriod, baseFile = job
    model = loadSim(simFile)
    end = min(model.simulationTimeStatus.CurrentTime, analysisEnd(runId, 1))
    result = {'runId': runId, **tensions(model, end, wavePeriod), 'endTime': end}
    if baseFile:
        base = tensions(loadSim(baseFile), end, wavePeriod)
        result['baseMaxTension'] = base['maxTension']
        result['baseMeanTension'] = base['meanTension']
    print(f"{runId}: {result['maxTension']:.0f} kgf")
    return result


def jobs(design, files=None):
    """Part 1 runs (those with a part1End in the run matrix) and the sim of the run each was derived from."""
    rm = runMatrix(design).set_index('runId')
    rm = rm[rm.part1End.notna()]
    files = files or {os.path.basename(f)[:-4]: f for f in simFiles(design)}
    return [(r, f, rm.wavePeriod[r] if rm.waveHeight[r] > 0 else 0.0, files.get(rm.derivedFrom[r]))
            for r, f in sorted(files.items()) if r in rm.index]


if __name__ == '__main__':
    for design in DESIGNS:
        with Pool(NUM_PROCESSES) as pool:
            rows = pool.map(processSimulation, jobs(design), chunksize=1)
        saveResults(design, rows, 'tension', sensitivity=True)
