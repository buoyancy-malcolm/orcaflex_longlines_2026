"""Fig S4: swept volume on the ebb and on the flood of a reversing tidal current for the four current axes,
50 m water depth, 5 mbsl nominal submergence. Sources and mirror images as fig11_figS3_tidalCyclic.py
(volumes need no warp swap)."""
import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.transforms import offset_copy
from common import load, storm, save, RESULTS, ORDER, COLOUR, INK, INK2, GRID, MM
from fig11_figS3_tidalCyclic import axisHeader, WAVES

AXES = (0.0, 45.0, 90.0, 135.0)
BW, EG = 0.07, 0.012
SETTLE_VOL = 5.0   # % change in swept volume over the last extension


def volumes():
    w = storm(load(), depths=[50.0], subs=['5mbsl'])
    vol = {(r.design, r.waveDirection, r.currentDirection): r.sweptVolume for r in w.itertuples()}
    t = pd.read_csv(os.path.join(RESULTS, 'sensitivity', 'tidalReversal.csv'))
    unsettled = set()
    for r in t.itertuples():
        vol.setdefault((r.design, r.waveDirection, r.ebbCurrentDirection), r.ebbSweptVolume)
        vol[r.design, r.waveDirection, r.floodCurrentDirection] = r.floodSweptVolume
        if abs(r.ebbVolumeChange) > SETTLE_VOL:
            unsettled.add((r.design, r.waveDirection, r.ebbCurrentDirection))
        if abs(r.floodVolumeChange) > SETTLE_VOL:
            unsettled.add((r.design, r.waveDirection, r.floodCurrentDirection))
    for d in ORDER:
        for c in range(0, 360, 45):
            c = float(c)
            if (d, 0.0, c) not in vol and (d, 0.0, -c % 360) in vol:
                vol[d, 0.0, c] = vol[d, 0.0, -c % 360]
            if (d, 90.0, c) not in vol and (d, 90.0, (180 - c) % 360) in vol:
                vol[d, 90.0, c] = vol[d, 90.0, (180 - c) % 360]
    return vol, unsettled


def main():
    vol, unsettled = volumes()
    h = 255
    fig, axs = plt.subplots(len(AXES), 1, figsize=(170 * MM, h * MM), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.1, right=0.98, top=1 - 12 / h, bottom=30 / h, hspace=0.75)
    for r, (ax, c) in enumerate(zip(axs, AXES)):
        for g, wd in enumerate(WAVES):
            for i, d in enumerate(ORDER):
                x0 = g + (i - 1.5) * 0.23
                for side, cc, lab in ((-1, c, 'Ebb'), (1, c + 180, 'Flood')):
                    v, xb = vol[d, wd, cc], x0 + side * (BW + EG) / 2
                    ax.bar(xb, v, BW, facecolor=COLOUR[d] if side < 0 else 'white', edgecolor=COLOUR[d], lw=1.0, zorder=3)
                    if (d, wd, cc) in unsettled:
                        ax.text(xb, v + 120, '†', ha='center', va='bottom', fontsize=8, color=INK)
                    ax.text(xb, 0, lab, rotation=90, ha='center', va='top', fontsize=6.5, color=INK2,
                            transform=offset_copy(ax.get_xaxis_transform(), fig, y=-2, units='points'))
                ax.text(x0, 0, d, ha='center', va='top', fontsize=7, color=INK2, transform=offset_copy(ax.get_xaxis_transform(), fig, y=-25, units='points'))
        if c == 0:
            ax.text(0, 1500, 'Near-planar:\nunder 40 m³', ha='center', va='bottom', fontsize=7, color=INK2, style='italic')
        for xs in (0.5, 1.5):
            ax.axvline(xs, color=GRID, lw=0.8, ls=(0, (4, 3)), zorder=1)
        ax.set_ylim(0, 10000)
        ax.set_yticks(range(0, 10001, 2000))
        ax.set_yticklabels([f'{v:,}' for v in range(0, 10001, 2000)])
        ax.grid(axis='y', color=GRID, lw=0.5, zorder=0)
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
        for s in ('left', 'bottom'):
            ax.spines[s].set_color(INK2)
        ax.tick_params(colors=INK2, labelsize=8)
        ax.set_ylabel('Swept volume (m³)', fontsize=8, color=INK2)
        ax.set_xlim(-0.52, 2.52)
        ax.set_xticks([0, 1, 2])
        ax.set_xticklabels([f'Waves going to {wd:.0f}°' for wd in WAVES], fontsize=8.5, color=INK)
        ax.tick_params(axis='x', pad=38, length=0, labelbottom=True)
        axisHeader(fig, ax, 'ABCD'[r], c)
    if unsettled:
        fig.text(0.98, 0.004, '† swept volume not settled', fontsize=7, color=INK2, style='italic', ha='right', va='bottom')
    save(fig, 'figS4_tidalVolume')


if __name__ == '__main__':
    main()
