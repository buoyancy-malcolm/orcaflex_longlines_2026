"""Settling test (Part 1, Section 2.4).

Compares the analysis window (see tension.py) with the window of the same length immediately before it.
A run has settled when its mean warp tension changes by no more than 1% and its maximum by no more than 2%;
runs that had not were extended in 300 s steps (General: StageDuration in the run's model file).
Writes results/settling_<design>.csv and results/sensitivity/settling_<design>.csv."""
import numpy as np
from multiprocessing import Pool

import OrcFxAPI as orca
from common import analysisEnd, DESIGNS, NUM_PROCESSES, loadSim, getWarps, saveResults
from tension import windowLength, jobs

MEAN_TOL = 1.0   # %
MAX_TOL = 2.0    # %


def processSimulation(job):
    runId, simFile, wavePeriod, _ = job
    model = loadSim(simFile)
    end = min(model.simulationTimeStatus.CurrentTime, analysisEnd(runId, 1))
    length = windowLength(wavePeriod)
    mean, peak = [], []
    for start in (end - 2 * length, end - length):
        period = orca.SpecifiedPeriod(start, start + length)
        ts = [np.asarray(w.TimeHistory('Effective Tension', period, orca.oeEndB)) for w in getWarps(model)]
        mean.append(np.mean([t.mean() for t in ts]))
        peak.append(max(t.max() for t in ts))
    result = {'runId': runId, 'endTime': end,
              'meanChange': 100 * (mean[1] / mean[0] - 1), 'maxChange': 100 * (peak[1] / peak[0] - 1)}
    result['settled'] = abs(result['meanChange']) <= MEAN_TOL and abs(result['maxChange']) <= MAX_TOL
    print(f"{runId}: {result['meanChange']:+.2f}% mean, {result['maxChange']:+.2f}% max")
    return result


if __name__ == '__main__':
    for design in DESIGNS:
        with Pool(NUM_PROCESSES) as pool:
            rows = pool.map(processSimulation, jobs(design), chunksize=1)
        saveResults(design, rows, 'settling', sensitivity=True)
