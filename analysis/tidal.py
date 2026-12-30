"""Tidal reversal (Part 2): the same sea with the current reversed (flood) and the envelope swept over a tide.

Cases: 50 m water depth, 5 mbsl, 7 m / 12 s waves, 50 cm/s current, all four designs. Each flood run
(series tidalReversal, <design>_901..908) is the ebb run named in derivedFrom with the current turned through
180 deg. Waves at 90 deg with the current at 0 deg (and waves at 0 deg with the current at 90 deg) are symmetric,
so their flood is the ebb mirrored end to end (or across the backbone line) rather than a separate run.

Writes, in results/sensitivity:
  tidalReversal.csv   peak and equivalent cyclic tension range of each warp (kgf), swept volume (m^3), and the
                      settling of each flood run (mean / peak tension and swept volume, % change between the
                      last two analysis windows);
  tidalEnvelope.csv   swept volume of the ebb, the flood and the envelope over the tide, and the horizontal
                      offset between the ebb and flood centroids (m);
  tidalEnvelope/<design>_<ebb current>_<wave>.npz  backbone point clouds (every fourth point) for Figure S5.

Tension and swept volume use the Part 2 analysis window (cyclicLoading.py, sweptVolume.py). The envelope over
the tide is the union of the two alpha shapes, counted on a 0.25 m voxel grid where the ebb and flood envelopes
overlap (current along the backbone, waves at 0 or 45 deg; current at 135 deg; the mirrored 0/90 case); elsewhere
the two envelopes are apart and the union is the alpha shape of the combined point cloud."""
import os
import numpy as np
import pandas as pd
from multiprocessing import Pool
from scipy.spatial import Delaunay

import OrcFxAPI as orca
from common import REPO, DESIGNS, NUM_PROCESSES, SIM_DIR, runMatrix, loadSim, getWarps, analysisEnd
from sweptVolume import ALPHA, BXX_SPACING, alphaVolume
import cyclicLoading
import sweptVolume

# ====== CONFIGURATION ======
NAMES = {'gensbs': 'Gen-Sbs', 'gendbs': 'Gen-Dbs', 'offsbs': 'Off-Sbs', 'offdbs': 'Off-Dbs'}
SETTLE_MEAN, SETTLE_PEAK, SETTLE_VOLUME = 1.0, 2.0, 5.0   # % change between the last two windows
MIN_VOLUME = 20.0               # m^3; below this the volume change is not evaluated
ENVELOPE_WINDOW = 96.0          # s (eight 12 s wave periods)
ENVELOPE_POINTS = 100           # points along the backbone
VOXEL = 0.25                    # m
PLANARITY_TOL = 1e-4
# ===========================


def sim(runId):
    return os.path.join(SIM_DIR, runId.split('_')[0], runId + '.sim')


def settling(runId, wavePeriod):
    """% change of mean and peak warp tension and of swept volume between the last two analysis windows."""
    model = loadSim(sim(runId))
    end = model.simulationTimeStatus.CurrentTime
    length = np.floor(100.0 / wavePeriod) * wavePeriod
    period = orca.SpecifiedPeriod(end - 2 * length - 1, end)
    t = np.asarray(model.SampleTimes(period))
    halves = [(t >= end - 2 * length - 1e-6) & (t < end - length - 1e-6), t >= end - length - 1e-6]
    ts = [np.asarray(w.TimeHistory('Effective Tension', period, orca.oeEndB)) for w in getWarps(model)]
    mean = [sum(x[h].mean() for x in ts) for h in halves]
    peak = [max(x[h].max() for x in ts) for h in halves]
    bb = model['NBB1']
    bxx = np.arange(0, np.sum(bb.Length) + BXX_SPACING, BXX_SPACING)
    xyz = np.stack([np.stack([np.asarray(bb.TimeHistory(c, period, orca.oeArcLength(b))) for c in 'XYZ'], -1)
                    for b in bxx], 1)
    vol = [alphaVolume(np.unique(xyz[h].reshape(-1, 3).round(6), axis=0), ALPHA) for h in halves]
    change = lambda v: 100 * (v[1] / v[0] - 1)
    return dict(meanChange=change(mean), peakChange=change(peak),
                volumeChange=change(vol) if vol[0] > MIN_VOLUME else np.nan)


def runMetrics(job):
    runId, wavePeriod = job
    c = cyclicLoading.processSimulation(sim(runId))
    out = {'runId': runId, 'sweptVolume': sweptVolume.processSimulation(sim(runId))['sweptVolume']}
    for w in (1, 2):
        out[f'maxWarp{w}'] = c[f'maxWarp{w}']
        out[f'eqRangeWarp{w}'] = c[f'eqRangeWarp{w}']
    out.update(settling(runId, wavePeriod))
    print(runId, flush=True)
    return out


# ---- envelope over the tide
def tracks(runId):
    """Backbone point cloud over the final ENVELOPE_WINDOW s, and the mean anchor positions (x, y)."""
    model = loadSim(sim(runId))
    end = min(model.simulationTimeStatus.CurrentTime, analysisEnd(runId, 2))
    period = orca.SpecifiedPeriod(end - ENVELOPE_WINDOW, end)
    bb = model['NBB1']
    bxx = np.linspace(0, np.sum(bb.Length), ENVELOPE_POINTS)
    pts = np.stack([np.stack([np.asarray(bb.TimeHistory(c, period, orca.oeArcLength(b))) for c in 'XYZ'], 1)
                    for b in bxx], 1)
    t = np.asarray(model.SampleTimes(period))
    pts = pts[::max(1, int(round(0.25 / (t[1] - t[0]))))]
    anchors = np.array([[np.mean(w.TimeHistory(c, period, orca.oeEndB)) for c in 'XY'] for w in getWarps(model)])
    return pts.reshape(-1, 3), anchors


def volume(points):
    points = np.unique(points.round(6), axis=0)
    ext = np.linalg.svd(points - points.mean(0), compute_uv=False)
    return 0.0 if ext[-1] / ext[0] < PLANARITY_TOL else alphaVolume(points, ALPHA)


def solid(points):
    """Delaunay triangulation and the tetrahedra kept in the alpha shape."""
    points = np.unique(points.round(6), axis=0)
    tri = Delaunay(points)
    s = tri.simplices
    p0, p1, p2, p3 = (points[s[:, i]] for i in range(4))
    e1, e2, e3 = p1 - p0, p2 - p0, p3 - p0
    A = 2 * np.stack([e1, e2, e3], 1)
    b = np.stack([(q ** 2).sum(1) - (p0 ** 2).sum(1) for q in (p1, p2, p3)], 1)
    ok = np.abs(np.linalg.det(A)) > 1e-12
    r = np.full(len(s), np.inf)
    r[ok] = np.linalg.norm(np.linalg.solve(A[ok], b[ok][..., None])[..., 0] - p0[ok], axis=1)
    return tri, r < 1 / ALPHA


def voxelUnion(pe, pf):
    (te, ke), (tf, kf) = solid(pe), solid(pf)
    lo = np.minimum(pe.min(0), pf.min(0)) - VOXEL
    hi = np.maximum(pe.max(0), pf.max(0)) + VOXEL
    ax = [np.arange(l, h, VOXEL) + VOXEL / 2 for l, h in zip(lo, hi)]
    Y, Z = np.meshgrid(ax[1], ax[2], indexing='ij')
    n = 0
    for x in ax[0]:                                   # slab by slab to keep memory small
        g = np.column_stack([np.full(Y.size, x), Y.ravel(), Z.ravel()])
        ie = te.find_simplex(g); i_f = tf.find_simplex(g)
        n += (((ie >= 0) & ke[np.maximum(ie, 0)]) | ((i_f >= 0) & kf[np.maximum(i_f, 0)])).sum()
    return n * VOXEL ** 3


def envelope(job):
    design, axis, wave, ebb, flood, mirror = job
    pe, anchors = tracks(ebb)
    if mirror == 'x':        # waves at 90 deg, current at 0 deg: the flood is the ebb mirrored end to end
        pf = pe * [-1, 1, 1] + [2 * anchors[:, 0].mean(), 0, 0]
    elif mirror == 'y':      # waves at 0 deg, current at 90 deg: mirrored across the backbone line
        pf = pe * [1, -1, 1] + [0, 2 * anchors[:, 1].mean(), 0]
    else:
        pf, _ = tracks(flood)
    ve, vf = volume(pe), volume(pf)
    overlapping = (axis == 0 and wave in (0, 45) and ve + vf > 0) or axis == 135 or mirror == 'x'
    tide = voxelUnion(pe, pf) if overlapping else volume(np.vstack([pe, pf]))
    ce, cf = pe.mean(0), pf.mean(0)
    if (axis, wave) in ((0, 90), (90, 90)):
        os.makedirs(os.path.join(REPO, 'results', 'sensitivity', 'tidalEnvelope'), exist_ok=True)
        np.savez_compressed(os.path.join(REPO, 'results', 'sensitivity', 'tidalEnvelope', f'{design}_{axis}_{wave}.npz'),
                            ebb=pe[::4].astype('f4'), flood=pf[::4].astype('f4'))
    print(design, axis, wave, flush=True)
    return dict(design=NAMES[design], ebbCurrentDirection=axis, floodCurrentDirection=axis + 180, waveDirection=wave,
                ebbSweptVolume=ve, floodSweptVolume=vf, tidalSweptVolume=tide,
                centroidOffset=float(np.hypot(*(cf - ce)[:2])), settled=True)


def cases():
    pairs, mirrors = [], []
    for d in DESIGNS:
        rm = runMatrix(d).set_index('runId')
        for runId, r in rm[rm.series == 'tidalReversal'].iterrows():
            pairs.append((d, r.derivedFrom, runId, r.wavePeriod))
        main = rm[(rm.series == 'main') & (rm.waterDepth == 50) & (rm.submergence == '5mbsl') & (rm.waveHeight == 7)
                  & (rm.currentSpeed == 0.5)]
        for runId, r in main.iterrows():
            if (r.currentDirection, r.waveDirection) == (0, 90):
                mirrors.append((d, 0, 90, runId, None, 'x'))
            if (r.currentDirection, r.waveDirection) == (90, 0):
                mirrors.append((d, 90, 0, runId, None, 'y'))
    return pairs, mirrors


if __name__ == '__main__':
    pairs, mirrors = cases()
    rm = pd.concat([runMatrix(d) for d in DESIGNS]).set_index('runId')
    runs = sorted({(r, p) for _, e, f, p in pairs for r in (e, f)})
    with Pool(NUM_PROCESSES) as pool:
        m = pd.DataFrame(pool.map(runMetrics, runs, chunksize=1)).set_index('runId')
        env = pool.map(envelope, [(d, int(rm.currentDirection[e] % 180), int(rm.waveDirection[e]), e, f, None)
                                  for d, e, f, _ in pairs] + mirrors, chunksize=1)

    rows = []
    for d, e, f, _ in pairs:
        row = dict(design=NAMES[d], waterDepth=rm.waterDepth[f], submergence=rm.submergence[f],
                   waveDirection=rm.waveDirection[f], ebbCurrentDirection=rm.currentDirection[e],
                   floodCurrentDirection=rm.currentDirection[f])
        for tide, r in (('ebb', e), ('flood', f)):
            for w in (1, 2):
                row[f'{tide}MaxWarp{w}'] = round(m.at[r, f'maxWarp{w}'], 1)
                row[f'{tide}EqRangeWarp{w}'] = round(m.at[r, f'eqRangeWarp{w}'], 1)
            row[f'{tide}SweptVolume'] = round(m.at[r, 'sweptVolume'], 1)
        # the ebb's volume settling is reported for the 135 deg ebb runs (opposingCurrent series) only, as in Part 2;
        # the other ebb runs are storm-set main runs
        row['ebbVolumeChange'] = round(m.at[e, 'volumeChange'], 3) if rm.series[e] != 'main' else np.nan
        row['floodMeanChange'] = round(m.at[f, 'meanChange'], 3)
        row['floodPeakChange'] = round(m.at[f, 'peakChange'], 3)
        row['floodVolumeChange'] = round(m.at[f, 'volumeChange'], 3)
        row['tensionSettled'] = abs(m.at[f, 'meanChange']) <= SETTLE_MEAN and abs(m.at[f, 'peakChange']) <= SETTLE_PEAK
        row['volumeSettled'] = row['tensionSettled'] and abs(m.at[f, 'volumeChange']) <= SETTLE_VOLUME \
            and not abs(row['ebbVolumeChange']) > SETTLE_VOLUME
        rows.append(row)
    out = os.path.join(REPO, 'results', 'sensitivity')
    pd.DataFrame(rows).sort_values(['design', 'ebbCurrentDirection', 'waveDirection']).to_csv(
        os.path.join(out, 'tidalReversal.csv'), index=False)
    e = pd.DataFrame(env).sort_values(['design', 'ebbCurrentDirection', 'waveDirection'])
    for c in ('ebbSweptVolume', 'floodSweptVolume', 'tidalSweptVolume'):
        e[c] = e[c].round(1)
    e['centroidOffset'] = e.centroidOffset.round(2)
    e.to_csv(os.path.join(out, 'tidalEnvelope.csv'), index=False)
    print(f'{len(rows)} pairs, {len(e)} envelopes written')
