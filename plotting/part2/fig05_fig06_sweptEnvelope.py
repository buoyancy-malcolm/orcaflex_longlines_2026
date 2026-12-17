"""Figs 5 and 6: swept envelope of the surface Gen-Sbs backbone in 35 m, 7 m / 12 s waves, no current.
Fig 5: point cloud of backbone positions with the static position (A) and its alpha shape (B), 90 deg waves.
Fig 6: point cloud and alpha shape at 0 (A), 45 (B) and 90 deg (C) wave direction.
Point clouds are rebuilt from the simulation files as in analysis/sweptVolume.py and checked against
results/sweptVolume_gensbs.csv. The folder may hold the files by runId or by their oldId (runMatrix).
Usage: python fig05_fig06_sweptEnvelope.py [simulation folder]"""
import os
import sys
import numpy as np
import pandas as pd
from scipy.spatial import Delaunay
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'analysis'))
import OrcFxAPI as orca
from common import SIM_DIR, runMatrix
from sweptVolume import ALPHA, BXX_SPACING, analysisSamples, backbonePoints, alphaVolume
from tension import windowLength, wavePeriodOf

SIMS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SIM_DIR, 'gensbs')
TABLE = os.path.join(HERE, '..', '..', 'results', 'sweptVolume_gensbs.csv')
OUT = os.path.join(HERE, 'output')

WAVE_DIRS = [0.0, 45.0, 90.0]
BLUE, INK, INK2 = '#0072B2', '#0b0b0b', '#52514e'
MM = 1 / 25.4
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
                     'font.size': 8, 'axes.titlesize': 9, 'pdf.fonttype': 42})


def runs():
    rm = runMatrix('gensbs')
    rm = rm[(rm.series == 'main') & (rm.waterDepth == 35) & (rm.submergence == 'surface') & (rm.currentSpeed == 0)
            & (rm.waveHeight == 7) & (rm.wavePeriod == 12) & rm.waveDirection.isin(WAVE_DIRS)]
    assert len(rm) == len(WAVE_DIRS), rm
    return rm.set_index('waveDirection', drop=False)


def simFile(row):
    for name in (row.runId, row.oldId):
        f = os.path.join(SIMS, name + '.sim')
        if os.path.exists(f):
            return f
    raise FileNotFoundError(f'{row.runId} ({row.oldId}) not in {SIMS}')


def envelope(row, volume):
    """Point cloud, static backbone and alpha-shape boundary triangles of one run."""
    model = orca.Model()
    model.LoadSimulation(simFile(row))
    backbone = model['NBB1']
    bxx = np.arange(0, np.sum(backbone.Length) + BXX_SPACING, BXX_SPACING)
    idx = analysisSamples(np.asarray(model.SampleTimes(orca.pnWholeSimulation)), windowLength(wavePeriodOf(model)))
    points = np.unique(backbonePoints(backbone, bxx, idx).reshape(-1, 3).round(decimals=6), axis=0)
    static = np.array([[backbone.StaticResult(c, orca.oeArcLength(b)) for c in ('X', 'Y', 'Z')] for b in bxx])
    faces = None
    if volume > 0:
        v = alphaVolume(points, ALPHA)
        assert abs(v - volume) < 1e-6 * volume, (row.runId, v, volume)
        faces = alphaFaces(points, ALPHA)
    print(f'{row.runId} ({row.waveDirection:.0f} deg waves): {len(points)} points, swept volume {volume:,.0f} m3')
    return points, static, faces


def alphaFaces(points, alpha):
    """Boundary triangles of the alpha shape: faces of exactly one tetrahedron with circumradius below 1/alpha."""
    tet = Delaunay(points).simplices
    p = points[tet]
    e = p[:, 1:] - p[:, :1]
    det = np.linalg.det(e)
    ok = np.abs(det) > 1e-9 * (np.linalg.norm(e, axis=2).mean(axis=1) ** 3)
    radius = np.full(len(tet), np.inf)
    centre = np.linalg.solve(2 * e[ok], (e[ok] ** 2).sum(axis=2)[..., None])[..., 0]
    radius[ok] = np.linalg.norm(centre, axis=1)
    f = np.sort(tet[radius < 1 / alpha][:, [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]]].reshape(-1, 3), axis=1)
    u, n = np.unique(f, axis=0, return_counts=True)
    return u[n == 1]


def axes3d(ax, title, lims):
    ax.set_box_aspect((4, 1, 1), zoom=1.45)
    for (lo, hi), setLim in zip(lims, (ax.set_xlim, ax.set_ylim, ax.set_zlim)):
        setLim(lo, hi)
    ax.view_init(elev=25, azim=-60)
    ax.set_xticklabels([])
    ax.set_yticklabels([])
    ax.set_zticklabels([])
    ax.set_xlabel('X', labelpad=-12, color=INK2)
    ax.set_ylabel('Y', labelpad=-12, color=INK2)
    ax.set_zlabel('Z', labelpad=-12, color=INK2)
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.pane.fill = False
        a._axinfo['grid'].update(color='#d8d8d4', linewidth=0.4)
    ax.set_title(title, color=INK, pad=0)


def cloud(ax, points, alpha):
    p = points[::5]
    ax.scatter(p[:, 0], p[:, 1], p[:, 2], s=1.2, color=BLUE, alpha=alpha, linewidths=0, depthshade=False)


def surface(ax, points, faces):
    ax.plot_trisurf(points[:, 0], points[:, 1], points[:, 2], triangles=faces, color=BLUE, alpha=0.30,
                    linewidth=0, shade=True)


def limits(clouds):
    allp = np.vstack(clouds)
    lo, hi = allp.min(axis=0), allp.max(axis=0)
    pad = 0.05 * (hi - lo)
    return list(zip(lo - pad, hi + pad))


def label(fig, ax, letter):
    fig.text(0.01, ax.get_position().y1, letter, fontsize=11, fontweight='bold', color=INK, ha='left', va='top')


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name + '.png'), dpi=300, facecolor='white', bbox_inches='tight', pad_inches=0.05)


def fig05(env):
    points, static, faces = env[90.0]
    lims = limits([points, static])
    fig = plt.figure(figsize=(170 * MM, 150 * MM))
    ax = fig.add_axes([0.0, 0.50, 1.0, 0.48], projection='3d')
    axes3d(ax, 'Point cloud of backbone positions', lims)
    cloud(ax, points, 0.5)
    ax.plot(static[:, 0], static[:, 1], static[:, 2], color=INK, lw=2.0, label='static position (no waves)')
    ax.legend(loc='upper left', bbox_to_anchor=(0.06, 0.92), frameon=False, fontsize=7.5)
    bx = fig.add_axes([0.0, 0.01, 1.0, 0.48], projection='3d')
    axes3d(bx, f'Alpha shape of the point cloud ($\\alpha$ = {ALPHA:g} m$^{{-1}}$)', lims)
    surface(bx, points, faces)
    for a, k in zip((ax, bx), 'AB'):
        label(fig, a, k)
    save(fig, 'fig05')


def fig06(env):
    lims = limits([env[wd][0] for wd in WAVE_DIRS])
    fig = plt.figure(figsize=(140 * MM, 200 * MM))
    for r, wd in enumerate(WAVE_DIRS):
        points, _, faces = env[wd]
        ax = fig.add_axes([0.0, 0.67 - r * 0.325, 1.0, 0.31], projection='3d')
        title = f'{wd:.0f}° wave direction' + ('' if faces is not None else ' (planar: no swept volume)')
        axes3d(ax, title, lims)
        cloud(ax, points, 0.15 if faces is None else 0.05)
        if faces is not None:
            surface(ax, points, faces)
        label(fig, ax, 'ABC'[r])
    save(fig, 'fig06')


def main():
    rm = runs()
    vol = pd.read_csv(TABLE).set_index('runId').sweptVolume
    env = {wd: envelope(rm.loc[wd], vol[rm.loc[wd].runId]) for wd in WAVE_DIRS}
    fig05(env)
    fig06(env)


if __name__ == '__main__':
    main()
