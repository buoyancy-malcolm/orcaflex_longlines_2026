"""Fig S7: achieved depth of the backbone in the storm set: at mid-span (A) and averaged along the backbone (B),
at nominal submergences of 5 mbsl (1) and 10 mbsl (2). Filled markers 50 m water depth, open 35 m."""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from common import (RESULTS, DESIGNS, ORDER, COLOUR, INK, INK2, GRID, MM, WAVE_HEIGHT, CURRENT_SPEED, save,
                    CDIRS, CMARK, CLAB)


def load():
    out = []
    for d, name in DESIGNS.items():
        bd = pd.read_csv(os.path.join(RESULTS, f'backboneDepth_{d}.csv'))
        sv = pd.read_csv(os.path.join(RESULTS, f'sweptVolume_{d}.csv'))
        m = bd.merge(sv[['runId', 'meanBackboneDepth']], on='runId')
        m.insert(1, 'design', name)
        out.append(m)
    df = pd.concat(out, ignore_index=True)
    return df[(df.waveHeight == WAVE_HEIGHT) & (df.currentSpeed == CURRENT_SPEED) & (df.submergence != 'surface')]


def main():
    df = load()
    print(f'{len(df)} runs')
    fig, axs = plt.subplots(2, 2, figsize=(170 * MM, 150 * MM), sharey='row')
    fig.subplots_adjust(left=0.1, right=0.98, top=0.93, bottom=0.13, hspace=0.42, wspace=0.08)
    rng = np.random.default_rng(1)
    for r, (col, lab) in enumerate((('midSpanDepth', 'Depth at mid-span (m)'), ('meanBackboneDepth', 'Mean depth along backbone (m)'))):
        for c, sub in enumerate(('5mbsl', '10mbsl')):
            ax, nom = axs[r, c], float(sub[:-4])
            ax.axhline(-nom, color=INK2, lw=0.8, ls=(0, (4, 3)), zorder=1)
            ax.text(2.5, -nom + 0.3, 'nominal', fontsize=6.5, color=INK2, ha='center', va='bottom')
            for i, d in enumerate(ORDER):
                g = df[(df.design == d) & (df.submergence == sub)]
                for k, cd in enumerate(CDIRS):
                    for wd, x0 in ((35.0, -0.17), (50.0, 0.17)):
                        gg = g[(g.currentDirection == cd) & (g.waterDepth == wd)]
                        x = i + x0 + (k - 1) * 0.06 + rng.normal(0, 0.012, len(gg))
                        ax.scatter(x, gg[col], s=16, marker=CMARK[cd], lw=0.9, zorder=3, edgecolors=COLOUR[d],
                                   facecolors=COLOUR[d] if wd == 50.0 else 'white')
            ax.set_xticks(range(len(ORDER)))
            ax.set_xticklabels(ORDER, fontsize=8, color=INK)
            ax.set_xlim(-0.5, 3.5)
            ax.set_ylim(-22, 0)
            ax.grid(axis='y', color=GRID, lw=0.5, zorder=0)
            for s in ('top', 'right'):
                ax.spines[s].set_visible(False)
            for s in ('left', 'bottom'):
                ax.spines[s].set_color(INK2)
            ax.tick_params(colors=INK2, labelsize=7.5)
            if c == 0:
                ax.set_ylabel(lab, fontsize=8, color=INK2)
            ax.set_title(f'{"AB"[r]}{c + 1}   Nominal submergence {nom:.0f} mbsl', fontsize=8.5, color=INK, loc='left')
    h = [Line2D([], [], marker=CMARK[cd], ls='', mfc=INK2, mec=INK2, ms=5, label=CLAB[cd]) for cd in CDIRS]
    h += [Line2D([], [], marker='o', ls='', mfc=INK2, mec=INK2, ms=5, label='50 m water depth'),
          Line2D([], [], marker='o', ls='', mfc='white', mec=INK2, ms=5, label='35 m water depth')]
    fig.legend(handles=h, loc='lower center', ncol=5, fontsize=7.2, frameon=False, handletextpad=0.3, columnspacing=1.2)
    save(fig, 'figS7_backboneDepth')


if __name__ == '__main__':
    main()
