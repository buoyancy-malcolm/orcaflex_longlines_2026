"""Fig 11 and Fig S3: cyclic tension range of each warp on the ebb and on the flood of a reversing tidal current,
50 m water depth, 5 mbsl nominal submergence. Fig 11 shows the 0/180, 45/225 and 90/270 deg current axes;
Fig S3 adds the 135/315 deg axis.

Ebb runs are the storm-set runs (current going to 0, 45 or 90 deg) and the 135 deg runs of the reversed series;
flood runs are in results/sensitivity/tidalReversal.csv. The remaining cases are mirror images: with waves
going to 0 deg, current c is the mirror of -c across the backbone and each warp keeps its end; with waves going
to 90 deg, current c is the mirror of 180 - c end to end and the warps swap."""
import os
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, FancyArrowPatch
from matplotlib.transforms import offset_copy
from common import load, storm, save, RESULTS, ORDER, COLOUR, INK, INK2, GRID, MM

WAVES = (0.0, 45.0, 90.0)
BW, GAP, EG = 0.036, 0.004, 0.032   # bar width, gap between bars, extra gap between ebb and flood


def ranges():
    """(design, wave direction, current direction) -> (warp 1, warp 2) cyclic range, te-f, and the set of
    flood cases whose tensions had not settled."""
    w = storm(load(), depths=[50.0], subs=['5mbsl'])
    rg = {(r.design, r.waveDirection, r.currentDirection): (r.eqRangeWarp1 / 1000, r.eqRangeWarp2 / 1000) for r in w.itertuples()}
    t = pd.read_csv(os.path.join(RESULTS, 'sensitivity', 'tidalReversal.csv'))
    for r in t.itertuples():
        rg.setdefault((r.design, r.waveDirection, r.ebbCurrentDirection), (r.ebbEqRangeWarp1 / 1000, r.ebbEqRangeWarp2 / 1000))
        rg[r.design, r.waveDirection, r.floodCurrentDirection] = (r.floodEqRangeWarp1 / 1000, r.floodEqRangeWarp2 / 1000)
    unsettled = {(r.design, r.waveDirection, r.floodCurrentDirection) for r in t.itertuples() if not r.tensionSettled}
    for d in ORDER:
        for c in range(0, 360, 45):
            c = float(c)
            if (d, 0.0, c) not in rg and (d, 0.0, -c % 360) in rg:
                rg[d, 0.0, c] = rg[d, 0.0, -c % 360]
            if (d, 90.0, c) not in rg and (d, 90.0, (180 - c) % 360) in rg:
                rg[d, 90.0, c] = rg[d, 90.0, (180 - c) % 360][::-1]
    return rg, unsettled


def axisHeader(fig, ax, letter, c):
    top = ax.get_position().y1 + 0.012
    fig.text(0.004, top, letter, fontsize=10, fontweight='bold', color=INK, ha='left', va='bottom')
    ht = fig.text(0.04, top, f'Tidal current axis: Ebb / Flood = {c:.0f}° / {c + 180:.0f}°', fontsize=9,
                  fontweight='bold', color=INK, ha='left', va='bottom')
    hb = ht.get_window_extent(fig.canvas.get_renderer()).transformed(fig.transFigure.inverted())
    x0, y0 = hb.x1 + 0.03, (hb.y0 + hb.y1) / 2
    u = np.array([np.cos(np.deg2rad(c)), np.sin(np.deg2rad(c))]) * 0.02
    fig.patches.append(FancyArrowPatch((x0 - u[0], y0 - u[1] * 0.7), (x0 + u[0], y0 + u[1] * 0.7), transform=fig.transFigure,
                                       arrowstyle='<|-|>', mutation_scale=7, color=INK, lw=1.2))
    fig.text(x0 + 0.032, top, '|  Peak tidal current: 50 cm·s$^{-1}$', fontsize=9, fontweight='bold', color=INK, ha='left', va='bottom')


def figure(axes, name, height_mm):
    rg, unsettled = ranges()
    fig, axs = plt.subplots(len(axes), 1, figsize=(170 * MM, height_mm * MM), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.1, right=0.98, top=1 - 12 / height_mm, bottom=30 / height_mm, hspace=0.75)
    for r, (ax, c) in enumerate(zip(axs, axes)):
        for g, wd in enumerate(WAVES):
            for i, d in enumerate(ORDER):
                x0 = g + (i - 1.5) * (4 * (BW + GAP) + EG + 0.05)
                cases = [(c, 0), (c, 1), (c + 180, 0), (c + 180, 1)]   # ebb warp 1, warp 2; flood warp 1, warp 2
                for j, (cc, k) in enumerate(cases):
                    v = rg[d, wd, cc][k]
                    xb = x0 + (j - 1.5) * (BW + GAP) + (EG / 2 if j > 1 else -EG / 2)
                    ax.bar(xb, v, BW, facecolor='white' if k else COLOUR[d], edgecolor=COLOUR[d], lw=1.0, zorder=3)
                    if (d, wd, cc) in unsettled and k == int(np.argmax(rg[d, wd, cc])):
                        ax.text(xb, v + 0.05, '†', ha='center', va='bottom', fontsize=8, color=INK)
                for side, lab in ((-1, 'Ebb'), (1, 'Flood')):
                    ax.text(x0 + side * (BW + GAP + EG / 2), 0, lab, rotation=90, ha='center', va='top', fontsize=6.5,
                            color=INK2, transform=offset_copy(ax.get_xaxis_transform(), fig, y=-2, units='points'))
                ax.text(x0, 0, d, ha='center', va='top', fontsize=7, color=INK2, transform=offset_copy(ax.get_xaxis_transform(), fig, y=-25, units='points'))
        for xs in (0.5, 1.5):
            ax.axvline(xs, color=GRID, lw=0.8, ls=(0, (4, 3)), zorder=1)
        ax.legend(handles=[Patch(facecolor=INK2, edgecolor=INK2, lw=1.0, label='Warp 1'),
                           Patch(facecolor='white', edgecolor=INK2, lw=1.0, label='Warp 2')],
                  loc='upper right', bbox_to_anchor=(1.0, 1.04), ncol=2, fontsize=7.5, frameon=False,
                  handlelength=1.4, handletextpad=0.4, columnspacing=1.2)
        ax.set_ylim(0, 3.6)
        ax.set_yticks([0, 1, 2, 3])
        ax.grid(axis='y', color=GRID, lw=0.5, zorder=0)
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
        for s in ('left', 'bottom'):
            ax.spines[s].set_color(INK2)
        ax.tick_params(colors=INK2, labelsize=8)
        ax.set_ylabel('Cyclic tension\nrange (te-f)', fontsize=8, color=INK2)
        ax.set_xlim(-0.52, 2.52)
        ax.set_xticks([0, 1, 2])
        ax.set_xticklabels([f'Waves going to {wd:.0f}°' for wd in WAVES], fontsize=8.5, color=INK)
        ax.tick_params(axis='x', pad=38, length=0, labelbottom=True)
        axisHeader(fig, ax, 'ABCD'[r], c)
    if any(k[2] in [a + 180 for a in axes] for k in unsettled):
        fig.text(0.98, 0.004, '† flood run not settled', fontsize=7, color=INK2, style='italic', ha='right', va='bottom')
    save(fig, name)


if __name__ == '__main__':
    figure((0.0, 45.0, 90.0), 'fig11_tidalCyclic', 235)
    figure((0.0, 45.0, 90.0, 135.0), 'figS3_tidalCyclic', 255)
