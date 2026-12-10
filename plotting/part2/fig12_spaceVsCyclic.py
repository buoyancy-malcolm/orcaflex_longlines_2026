"""Fig 12: cyclic tension range against swept volume for the four designs at 5 mbsl in 50 m of water.
Faint markers are runs; large markers are design medians with interquartile bars. Planar runs are left out."""
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, LogLocator
from common import load, storm, save, ORDER, COLOUR, INK, INK2, GRID, MM

MARK = {'Gen-Sbs': '^', 'Gen-Dbs': '^', 'Off-Sbs': 's', 'Off-Dbs': 's'}
TITLE = 'Cyclic loading versus sea-space efficiency of four longline systems submerged at 5 mbsl in 50 m deep water'
QUAD = {(0, 1): 'COMPACT, HIGH CYCLIC LOADING', (1, 1): 'SPACE INTENSIVE, HIGH CYCLIC LOADING',
        (0, 0): 'COMPACT, LOW CYCLIC LOADING', (1, 0): 'SPACE INTENSIVE, LOW CYCLIC LOADING'}


def main():
    w = storm(load(), depths=[50.0], subs=['5mbsl'])
    planar = w.sweptVolume <= 0
    print(f'{len(w)} runs, {int(planar.sum())} planar left out')
    w = w[~planar]

    fig, ax = plt.subplots(figsize=(170 * MM, 110 * MM))
    for (col, row), lab in QUAD.items():
        ax.text(0.008 if col == 0 else 0.992, 0.972 if row else 0.028, lab, transform=ax.transAxes, fontsize=6.6,
                color=INK2, ha='left' if col == 0 else 'right', va='top' if row else 'bottom', alpha=.8)
    for d in ORDER:
        g, c = w[w.design == d], COLOUR[d]
        ax.scatter(g.sweptVolume, g.range, s=26, marker=MARK[d], facecolors=c, edgecolors='none', alpha=.40, zorder=2)
        mx, my = g.sweptVolume.median(), g.range.median()
        ax.errorbar(mx, my, xerr=[[mx - g.sweptVolume.quantile(.25)], [g.sweptVolume.quantile(.75) - mx]],
                    yerr=[[my - g.range.quantile(.25)], [g.range.quantile(.75) - my]],
                    fmt='none', ecolor=c, elinewidth=1.1, capsize=2.2, alpha=.85, zorder=4)
        ax.scatter([mx], [my], s=140, marker=MARK[d], facecolors=c, edgecolors='white', linewidths=1.5, zorder=5)
    ax.set_title(TITLE, loc='left', fontsize=8.5, color=INK, pad=6)
    ax.set_ylabel('Cyclic tension range (te-f)', fontsize=8.5, color=INK2)
    ax.set_xlabel('Swept volume (m$^3$)', fontsize=8.5, color=INK2)
    ax.set_xscale('log')
    ax.set_xlim(w.sweptVolume.min() / 1.35, w.sweptVolume.max() * 1.35)
    ax.set_ylim(0, w.range.max() * 1.18)
    ax.xaxis.set_major_locator(LogLocator(base=10, subs=(1, 2, 3, 5), numticks=12))
    ax.xaxis.set_minor_formatter(FuncFormatter(lambda v, _: ''))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:,.0f}'))
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=7.5, length=2.5)
    fig.legend(handles=[Line2D([], [], ls='none', marker=MARK[d], mfc=COLOUR[d], mec=COLOUR[d], ms=6, label=d)
                        for d in ORDER], frameon=False, fontsize=7.5, ncol=4, loc='lower center',
               bbox_to_anchor=(0.5, 0.006), handletextpad=.4, columnspacing=2.0)
    fig.subplots_adjust(left=0.098, right=0.985, top=0.925, bottom=0.205)
    save(fig, 'fig12_spaceVsCyclic')

    for d in ORDER:
        g = w[w.design == d]
        print(f'  {d:8s} volume {g.sweptVolume.median():7,.0f} m3   range {g.range.median():5.2f} te-f   (n = {len(g)})')
    s, db = w[w.design.str.endswith('Sbs')], w[w.design.str.endswith('Dbs')]
    print(f'single -> double: volume {s.sweptVolume.median() / db.sweptVolume.median():.2f}x less, '
          f'cyclic range {db.range.median() / s.range.median():.2f}x more')


if __name__ == '__main__':
    main()
