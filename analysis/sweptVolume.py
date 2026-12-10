"""Swept volume of the backbone (Part 2).

Backbone positions at 100 points along its length, every 0.25 s over the last 50% of the dynamic
stage, form a point cloud. The swept volume is the volume of its alpha shape (alpha = 0.1),
summed over the Delaunay tetrahedra with circumradius below 1/alpha.
A run whose backbone does not move (no waves) or moves in one plane has zero swept volume.
Writes results/sweptVolume_<design>.csv."""
import os
import numpy as np
from multiprocessing import Pool
from scipy.spatial import Delaunay

import OrcFxAPI as orca
from common import DESIGNS, NUM_PROCESSES, simFiles, loadSim, saveResults

# ====== CONFIGURATION ======
ALPHA = 0.1
SAMPLE_INTERVAL = 0.25          # s; the sims are logged at 0.25 s, so every sample is used
BXX_SPACING = 268.45 / 99       # m between points along the backbone
STATIC_MOTION_TOL = 1e-3        # m; largest nodal excursion below this = no motion
PLANARITY_TOL = 1e-4            # smallest / largest principal extent below this = planar
# ===========================


def analysisSamples(times):
    """Indices of the subsampled times in the last 50% of the dynamic stage (t >= 0)."""
    idx = np.arange(len(times))
    skip = max(1, int(SAMPLE_INTERVAL / (times[1] - times[0])))
    idx = idx[::skip]
    dynamic = idx[times[idx] >= -1e-6]
    return dynamic[int(len(dynamic) * 0.5):]


def backbonePoints(backbone, bxx, idx):
    """(n_times, n_points, 3) backbone positions."""
    points = np.empty((len(idx), len(bxx), 3))
    for j, bx in enumerate(bxx):
        for k, c in enumerate(('X', 'Y', 'Z')):
            points[:, j, k] = np.asarray(backbone.TimeHistory(c, orca.pnWholeSimulation, orca.oeArcLength(bx)))[idx]
    return points


def principalExtents(points):
    centred = points - points.mean(axis=0)
    return np.linalg.svd(centred, compute_uv=False) / np.sqrt(max(len(points) - 1, 1))


def alphaVolume(points, alpha):
    try:
        simplices = Delaunay(points).simplices
    except Exception:
        simplices = Delaunay(points, qhull_options='QJ').simplices
    p0, p1, p2, p3 = (points[simplices[:, i]] for i in range(4))
    e1, e2, e3 = p1 - p0, p2 - p0, p3 - p0
    # circumcentre of each tetrahedron
    A = 2.0 * np.stack([e1, e2, e3], axis=1)
    b = np.stack([(p1 ** 2).sum(1) - (p0 ** 2).sum(1),
                  (p2 ** 2).sum(1) - (p0 ** 2).sum(1),
                  (p3 ** 2).sum(1) - (p0 ** 2).sum(1)], axis=1)
    scale = (np.linalg.norm(e1, axis=1) + np.linalg.norm(e2, axis=1) + np.linalg.norm(e3, axis=1)) / 3.0
    ok = np.abs(np.linalg.det(A)) > 1e-9 * scale ** 3
    radius = np.full(len(simplices), np.inf)
    if ok.any():
        centres = np.linalg.solve(A[ok], b[ok][..., None])[..., 0]
        radius[ok] = np.linalg.norm(centres - p0[ok], axis=1)
    vol = np.abs(np.einsum('ij,ij->i', e1, np.cross(e2, e3))) / 6.0
    return float(vol[radius < 1.0 / alpha].sum())


def processSimulation(sim_file):
    result = {'runId': os.path.basename(sim_file)[:-4]}
    model = loadSim(sim_file)
    times = np.asarray(model.SampleTimes(orca.pnWholeSimulation))
    idx = analysisSamples(times)
    backbone = model['NBB1']
    length = np.sum(backbone.Length)
    tracks = backbonePoints(backbone, np.arange(0, length + BXX_SPACING, BXX_SPACING), idx)
    result['meanBackboneDepth'] = float(tracks[:, :, 2].mean())

    motion = float(np.ptp(tracks, axis=0).max())
    points = np.unique(tracks.reshape(-1, 3).round(decimals=6), axis=0)
    ext = principalExtents(points)
    planarity = 0.0 if ext[0] == 0 else ext[-1] / ext[0]
    reason = ''
    if motion < STATIC_MOTION_TOL:
        reason = f'static: max nodal excursion {motion:.2e} m (no wave motion)'
    elif planarity < PLANARITY_TOL:
        reason = f'planar: extent ratio {planarity:.2e} (motion confined to one plane)'
    result['sweptVolume'] = 0.0 if reason else alphaVolume(points, ALPHA)
    result['degenerate'] = bool(reason)
    result['degenerateReason'] = reason
    result['planarity'] = planarity
    result['extentAlong_m'], result['extentMajor_m'], result['extentMinor_m'] = (float(e) for e in ext)
    print(f"{result['runId']}: {result['sweptVolume']:.0f} m3")
    return result


if __name__ == '__main__':
    for design in DESIGNS:
        with Pool(NUM_PROCESSES) as pool:
            rows = pool.map(processSimulation, simFiles(design), chunksize=1)
        saveResults(design, rows, 'sweptVolume')
