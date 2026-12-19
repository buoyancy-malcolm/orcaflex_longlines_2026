"""Achieved depth of the backbone (Part 2).

Vertical position (Z, m, negative below the surface) of the backbone NBB1 at mid-span and at its two ends,
averaged over the same analysis window as sweptVolume.py; the mean along the backbone is meanBackboneDepth
in results/sweptVolume_<design>.csv. Writes results/backboneDepth_<design>.csv."""
import os
import numpy as np
from multiprocessing import Pool

import OrcFxAPI as orca
from common import DESIGNS, NUM_PROCESSES, simFiles, loadSim, saveResults
from tension import windowLength, wavePeriodOf
from sweptVolume import analysisSamples, backbonePoints


def processSimulation(sim_file):
    model = loadSim(sim_file)
    times = np.asarray(model.SampleTimes(orca.pnWholeSimulation))
    idx = analysisSamples(times, windowLength(wavePeriodOf(model)))
    backbone = model['NBB1']
    length = np.sum(backbone.Length)
    z = backbonePoints(backbone, np.array([0.0, length / 2, length]), idx)[:, :, 2].mean(axis=0)
    return {'runId': os.path.basename(sim_file)[:-4], 'midSpanDepth': float(z[1]), 'endDepth': float((z[0] + z[2]) / 2)}


if __name__ == '__main__':
    for design in DESIGNS:
        with Pool(NUM_PROCESSES) as pool:
            rows = pool.map(processSimulation, simFiles(design), chunksize=1)
        saveResults(design, rows, 'backboneDepth')
