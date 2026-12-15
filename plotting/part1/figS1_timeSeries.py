"""Fig S1: effective tension at the anchor end of both warps over the whole of run gensbs_054
(Gen-Sbs, 35 m, surface, 50 cm/s current at 0 deg, 7 m / 12 s waves at 0 deg).
(a) both warps, with the build-up stage and the analysis window (final 100 s trimmed to whole wave periods) shaded;
(b) the trailing warp on its own scale.
Needs the simulation file (see analysis/runSimulations.py).
Usage: python figS1_timeSeries.py [path to gensbs_054.sim]"""
import os
import sys
import numpy as np
import pandas as pd
import matplotlib
from PIL import Image
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'analysis'))
import OrcFxAPI as orca
from common import SIM_DIR, getWarps

RUN = 'gensbs_054'
WAVE_PERIOD = 12.0   # s
SIM = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SIM_DIR, 'gensbs', RUN + '.sim')
TABLE = os.path.join(HERE, '..', '..', 'results', 'tension_gensbs.csv')
OUT = os.path.join(HERE, 'output', 'figS1')

C_LEAD, C_TRAIL = '#0072B2', '#D55E00'
INK, INK2, GRID = '#0b0b0b', '#52514e', '#d8d8d4'
MM = 1 / 25.4
plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 8, 'axes.labelsize': 8.5, 'xtick.labelsize': 8, 'ytick.labelsize': 8,
    'legend.fontsize': 8, 'axes.linewidth': 0.6, 'pdf.fonttype': 42,
})

def saveTiff(png):
    """Flatten onto white and write an RGB TIFF beside the PNG."""
    im = Image.open(png).convert('RGBA')
    flat = Image.new('RGB', im.size, 'white')
    flat.paste(im, mask=im.getchannel('A'))
    flat.save(png[:-4] + '.tif', dpi=(600, 600), compression='tiff_lzw')


def main():
    model = orca.Model()
    model.LoadSimulation(SIM)
    warp1, warp2 = getWarps(model)
    t = np.asarray(model.SampleTimes(orca.pnWholeSimulation))
    i0 = int(np.searchsorted(t, t[-1] - np.floor(100 / WAVE_PERIOD) * WAVE_PERIOD - 1e-6))
    T1 = np.asarray(warp1.TimeHistory('Effective Tension', orca.pnWholeSimulation, orca.oeEndB)) / 1000.0
    T2 = np.asarray(warp2.TimeHistory('Effective Tension', orca.pnWholeSimulation, orca.oeEndB)) / 1000.0
    m1, m2 = i0 + int(np.argmax(T1[i0:])), i0 + int(np.argmax(T2[i0:]))
    print(f'warp 1 max {T1[m1]:.4f} te-f at t = {t[m1]:.2f} s, warp 2 max {T2[m2]:.4f} te-f at t = {t[m2]:.2f} s')
    print(f'window means: warp 1 {T1[i0:].mean():.4f}, warp 2 {T2[i0:].mean():.4f} te-f')

    row = pd.read_csv(TABLE).set_index('runId').loc[RUN]
    for k, v in (('maxTensionWarp1', T1[m1]), ('maxTensionWarp2', T2[m2]),
                 ('meanTensionWarp1', T1[i0:].mean()), ('meanTensionWarp2', T2[i0:].mean())):
        assert abs(row[k] / 1000.0 - v) < 1e-6, (k, row[k], v)

    fig, (ax, bx) = plt.subplots(2, 1, figsize=(170 * MM, 125 * MM), sharex=True,
                                 gridspec_kw=dict(height_ratios=[1.35, 1], hspace=0.12))
    tw = t[i0]
    for a in (ax, bx):
        a.axvspan(t[0], 0.0, color='#ececea', lw=0, zorder=0)      # build-up stage is t < 0
        a.axvspan(tw, t[-1], color='#fdf1d8', lw=0, zorder=0)
        a.axvline(tw, color=INK2, lw=0.6, ls=(0, (3, 2)), zorder=1)
        a.axhline(0, color=INK2, lw=0.5, zorder=1)
        a.grid(True, axis='y', color=GRID, lw=0.5)
        a.set_xlim(t[0], t[-1])
        for s in ('top', 'right'):
            a.spines[s].set_visible(False)

    ax.plot(t, T1, color=C_LEAD, lw=0.6, label=f'Warp 1 (leading) - {warp1.Name}', zorder=3)
    ax.plot(t, T2, color=C_TRAIL, lw=0.6, label=f'Warp 2 (trailing) - {warp2.Name}', zorder=3)
    ax.set_ylabel('Effective tension at\nanchor end (te-f)')
    top = T1.max() * 1.25
    ax.set_ylim(-0.4, top)
    ax.text(t[0] / 2, top * 0.97, 'build-up\n(stage 0)', ha='center', va='top', fontsize=8, color=INK2)
    ax.text((tw + t[-1]) / 2, top * 0.97, 'analysis window\n(final eight wave periods)',
            ha='center', va='top', fontsize=8, color=INK2)
    ax.plot(t[m1], T1[m1], 'o', ms=5, mfc='none', mec=INK, mew=1.0, zorder=5, clip_on=False)
    ax.annotate(f'max {T1[m1]:.2f} te-f', (t[m1], T1[m1]), xytext=(-4, -24), textcoords='offset points',
                ha='right', va='top', fontsize=8, color=INK, arrowprops=dict(arrowstyle='-', color=INK2, lw=0.5))
    ax.plot(t[m2], T2[m2], 'o', ms=5, mfc='none', mec=INK, mew=1.0, zorder=5, clip_on=False)
    ax.legend(loc='center left', bbox_to_anchor=(0.30, 0.42), frameon=False, handlelength=1.6)
    ax.text(-0.085, 1.0, '(a)', transform=ax.transAxes, fontsize=9, fontweight='bold', va='top')

    bx.plot(t, T2, color=C_TRAIL, lw=0.6, zorder=3)
    lo, hi = min(-0.02, T2.min() * 1.1), T2[i0:].max() * 1.6
    bx.set_ylim(lo, hi)
    bx.plot(t[m2], T2[m2], 'o', ms=5, mfc='none', mec=INK, mew=1.0, zorder=5, clip_on=False)
    bx.annotate(f'max {T2[m2]:.3f} te-f', (t[m2], T2[m2]), xytext=(-8, 2), textcoords='offset points',
                ha='right', va='bottom', fontsize=8, color=INK)
    bx.text(0.01, 0.96, 'Warp 2 (trailing) on its own scale - nearly slack '
            f'(window mean {T2[i0:].mean():.3f}, min {T2[i0:].min():.3f} te-f)',
            transform=bx.transAxes, ha='left', va='top', fontsize=8, color=INK2)
    bx.set_ylabel('Trailing warp (te-f)')
    bx.set_xlabel('Simulation time (s)')
    bx.text(-0.085, 1.0, '(b)', transform=bx.transAxes, fontsize=9, fontweight='bold', va='top')
    if T2.max() > hi:
        bx.text(0.995, 0.96, f'build-up transient to {T2.max():.2f} te-f clipped', transform=bx.transAxes,
                ha='right', va='top', fontsize=8, color=INK2)

    fig.subplots_adjust(left=0.105, right=0.985, top=0.97, bottom=0.09)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT + '.png', dpi=600, facecolor='white')
    saveTiff(OUT + '.png')
    fig.savefig(OUT + '.pdf', facecolor='white')


if __name__ == '__main__':
    main()
