"""Achieved depth of the backbone (Part 2).

Vertical position (Z, m, negative below the surface) of the backbone NBB1 at mid-span and at its two ends,
averaged over the same analysis window as sweptVolume.py; the mean along the backbone is meanBackboneDepth
in results/sweptVolume_<design>.csv. Storm-set runs only (35 and 50 m, 5 and 10 mbsl, 7 m / 12 s waves,
0.5 m/s current), as in Figure S7. Writes results/backboneDepth_<design>.csv."""
import os
import numpy as np
from multiprocessing import Pool

import OrcFxAPI as orca
from common import analysisPeriod, DESIGNS, NUM_PROCESSES, simFiles, loadSim, saveResults, runMatrix
from tension import windowLength, wavePeriodOf
from sweptVolume import analysisSamples, backbonePoints


def processSimulation(sim_file):
    model = loadSim(sim_file)
    simPeriod = analysisPeriod(model, os.path.basename(sim_file)[:-4], 2)
    times = np.asarray(model.SampleTimes(simPeriod))
    idx = analysisSamples(times, windowLength(wavePeriodOf(model)))
    backbone = model['NBB1']
    length = np.sum(backbone.Length)
    z = backbonePoints(backbone, np.array([0.0, length / 2, length]), idx, simPeriod)[:, :, 2].mean(axis=0)
    return {'runId': os.path.basename(sim_file)[:-4], 'midSpanDepth': float(z[1]), 'endDepth': float((z[0] + z[2]) / 2)}


def stormFiles(design):
    rm = runMatrix(design)
    storm = rm[(rm.series == 'main') & rm.waterDepth.isin([35, 50]) & rm.submergence.isin(['5mbsl', '10mbsl'])
               & (rm.waveHeight == 7) & (rm.wavePeriod == 12) & (rm.currentSpeed == 0.5)]
    return [f for f in simFiles(design) if os.path.basename(f)[:-4] in set(storm.runId)]


if __name__ == '__main__':
    for design in DESIGNS:
        with Pool(NUM_PROCESSES) as pool:
            rows = pool.map(processSimulation, stormFiles(design), chunksize=1)
        saveResults(design, rows, 'backboneDepth')
