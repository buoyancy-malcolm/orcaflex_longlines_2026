"""Fig 6: mean depth along the backbone in the storm set, at nominal submergences of 5 mbsl (A) and 10 mbsl (B).
Filled markers 50 m water depth, open 35 m. Mid-span depth is in Fig S7."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from common import ORDER, COLOUR, INK, INK2, GRID, MM, CDIRS, CMARK, CLAB, save
from figS7_backboneDepth import load


def main():
    df = load()
    print(f'{len(df)} runs')
    fig, axs = plt.subplots(2, 1, figsize=(120 * MM, 140 * MM), sharex=True)
    fig.subplots_adjust(left=0.13, right=0.98, top=0.95, bottom=0.17, hspace=0.25)
    rng = np.random.default_rng(1)
    for r, sub in enumerate(('5mbsl', '10mbsl')):
        ax, nom = axs[r], float(sub[:-4])
        ax.axhline(-nom, color=INK2, lw=0.8, ls=(0, (4, 3)), zorder=1)
        ax.text(-0.45, -nom + 0.3, 'nominal', fontsize=6.5, color=INK2, ha='left', va='bottom')
        for i, d in enumerate(ORDER):
            g = df[(df.design == d) & (df.submergence == sub)]
            for k, cd in enumerate(CDIRS):
                for wd, x0 in ((35.0, -0.17), (50.0, 0.17)):
                    gg = g[(g.currentDirection == cd) & (g.waterDepth == wd)]
                    x = i + x0 + (k - 1) * 0.06 + rng.normal(0, 0.012, len(gg))
                    ax.scatter(x, gg.meanBackboneDepth, s=16, marker=CMARK[cd], lw=0.9, zorder=3, edgecolors=COLOUR[d],
                               facecolors=COLOUR[d] if wd == 50.0 else 'white')
        ax.set_xticks(range(len(ORDER)))
        ax.set_xticklabels(ORDER, fontsize=8, color=INK)
        ax.tick_params(axis='x', labelbottom=True)
        ax.set_xlim(-0.5, 3.5)
        ax.set_ylim(-nom - 9.5, -nom + 2)
        ax.grid(axis='y', color=GRID, lw=0.5, zorder=0)
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
        for s in ('left', 'bottom'):
            ax.spines[s].set_color(INK2)
        ax.tick_params(colors=INK2, labelsize=7.5)
        ax.set_ylabel('Mean depth along backbone (m)', fontsize=8, color=INK2)
        ax.set_title(f'{"AB"[r]}   Mean backbone depth vs nominal submergence depth of {nom:.0f} mbsl',
                     fontsize=8.5, color=INK, loc='left')
    h = [Line2D([], [], marker=CMARK[cd], ls='', mfc=INK2, mec=INK2, ms=5, label=CLAB[cd]) for cd in CDIRS]
    h += [Line2D([], [], marker='o', ls='', mfc=INK2, mec=INK2, ms=5, label='50 m water depth'),
          Line2D([], [], marker='o', ls='', mfc='white', mec=INK2, ms=5, label='35 m water depth')]
    h = [h[0], h[3], h[1], h[4], h[2]]  # rows: current directions, then water depths
    fig.legend(handles=h, loc='lower center', ncol=3, fontsize=7.2, frameon=False, handletextpad=0.3, columnspacing=1.2)
    save(fig, 'fig06_meanDepth')


if __name__ == '__main__':
    main()
