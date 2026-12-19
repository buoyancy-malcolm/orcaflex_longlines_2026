"""Fig S5: plan views of the backbone point clouds on the ebb and on the flood for the 0/180 and 90/270 deg
current axes (waves going to 90 deg), 50 m water depth, 5 mbsl nominal submergence. Clouds are in
results/sensitivity/tidalEnvelope/<design>_<ebb current>_<wave>.npz (x, y, z in m); volumes in tidalEnvelope.csv."""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from common import save, RESULTS, DESIGNS, ORDER, COLOUR, INK, INK2, GRID, MM

FLOOD = '#A0A0A0'
CASES = [(0, 90), (90, 90)]   # (ebb current direction, wave direction)


def main():
    env = os.path.join(RESULTS, 'sensitivity')
    t = pd.read_csv(os.path.join(env, 'tidalEnvelope.csv')).set_index(['design', 'ebbCurrentDirection', 'waveDirection'])
    code = {v: k for k, v in DESIGNS.items()}
    fig, axs = plt.subplots(2, 4, figsize=(170 * MM, 92 * MM), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.085, right=0.995, top=0.87, bottom=0.17, hspace=0.62, wspace=0.06)
    for r, (axis, wave) in enumerate(CASES):
        for c, d in enumerate(ORDER):
            ax = axs[r, c]
            z = np.load(os.path.join(env, 'tidalEnvelope', f'{code[d]}_{axis}_{wave}.npz'))
            e, f = z['ebb'], z['flood']
            x0 = np.concatenate([e[:, 0], f[:, 0]]).mean()
            ax.scatter(f[:, 0] - x0, f[:, 1], s=0.6, color=FLOOD, rasterized=True, lw=0)
            ax.scatter(e[:, 0] - x0, e[:, 1], s=0.6, color=COLOUR[d], rasterized=True, lw=0)
            v = t.loc[(d, axis, wave)]
            ax.text(0.02, (0.02, 0.5)[r], f'Ebb {v.ebbSweptVolume:,.0f} m³\nFlood {v.floodSweptVolume:,.0f} m³\n'
                    f'Both {v.tidalSweptVolume:,.0f} m³', transform=ax.transAxes, fontsize=6.2, color=INK2,
                    va=('bottom', 'center')[r], ha='left', linespacing=1.25)
            ax.set_xlim(-150, 150)
            ax.set_ylim(-110, 100)
            ax.set_aspect('equal')
            ax.grid(color=GRID, lw=0.4)
            for s in ('top', 'right'):
                ax.spines[s].set_visible(False)
            for s in ('left', 'bottom'):
                ax.spines[s].set_color(INK2)
            ax.tick_params(colors=INK2, labelsize=7)
            if r == 0:
                ax.set_title(d, fontsize=8.5, color=INK)
            if r == 1:
                ax.set_xlabel('Along backbone, x (m)', fontsize=7.5, color=INK2)
            if c == 0:
                ax.set_ylabel('Across backbone, y (m)', fontsize=7.5, color=INK2)
        fig.text(0.004, axs[r, 0].get_position().y1 + 0.06,
                 f'{"AB"[r]}   Tidal current axis: Ebb / Flood = {axis}° / {axis + 180}°, waves going to {wave}°',
                 fontsize=8.5, fontweight='bold', color=INK, ha='left', va='bottom')
    h = [Patch(facecolor=COLOUR[d], label=f'Ebb, {d}') for d in ORDER] + [Patch(facecolor=FLOOD, label='Flood')]
    fig.legend(handles=h, loc='lower center', ncol=5, fontsize=7.2, frameon=False, handlelength=1.2,
               handletextpad=0.4, columnspacing=1.2)
    save(fig, 'figS5_tidalEnvelope')


if __name__ == '__main__':
    main()
