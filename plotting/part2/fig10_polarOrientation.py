"""Fig 10: swept volume (left, log radius) and cyclic tension range (right) against wave direction,
one row per current direction; 50 m, 5 mbsl, storm set. Planar runs are left out of both columns
so that both show the same runs."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from common import load, storm, save, ORDER, COLOUR, CDIRS, INK, INK2, GRID, MM

MARK = {'Gen-Sbs': '^', 'Gen-Dbs': '^', 'Off-Sbs': 's', 'Off-Dbs': 's'}
DODGE = {d: (i - 1.5) * 3.4 for i, d in enumerate(ORDER)}   # degrees, so near-equal values stay separable
PANELS = [('sweptVolume', 'Swept volume (m$^3$)', 30.0, 30000.0, [100, 1000, 10000], True),
          ('range', 'Cyclic tension range (te-f)', 0.0, 3.0, [1, 2, 3], False)]
X1, X2, YS, W, H = 0.085, 0.565, [0.665, 0.385, 0.105], 0.375, 0.255


def polar_axes(ax, rmin, rmax, rticks, rlabel, logr, arrows):
    ax.set_theta_zero_location('E')
    ax.set_thetamin(-14)
    ax.set_thetamax(104)
    if logr:
        ax.set_rscale('log')
    ax.set_ylim(rmin, rmax)
    labels = ['0° ←', '45°', '90° ↓'] if arrows else ['0°', '45°', '90°']
    ax.set_thetagrids([0, 45, 90], labels=labels, fontsize=7.5)
    ax.tick_params(axis='x', pad=1 if arrows else 0, colors=INK2)
    ax.grid(True, color=GRID, lw=0.5)
    ax.set_ylabel(rlabel, fontsize=7.8, color=INK2, labelpad=18)
    ax.set_yticks(rticks)
    ax.set_yticklabels([])
    if logr:
        ax.minorticks_off()
    for r in rticks:   # set_rlabel_position is ignored once thetamin/max are set, so place labels by hand
        ax.text(np.deg2rad(110), r, f'{r:,g}', fontsize=6.8, color=INK2, ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='none', alpha=.8))
    for lab in ax.get_xticklabels():
        lab.set_horizontalalignment('left')
    ax.spines['polar'].set_color(GRID)


def main():
    w = storm(load(), depths=[50.0], subs=['5mbsl'])
    planar = w.sweptVolume <= 0
    print(f'{len(w)} runs, {int(planar.sum())} planar left out: ' + ', '.join(w[planar].design)
          + ' (their cyclic range: ' + ', '.join(f'{v:.2f}' for v in w[planar].range) + ' te-f)')
    w = w[~planar]
    for col, _, rmin, rmax, _, _ in PANELS:
        assert w[col].max() <= rmax and w[col].min() >= rmin, f'{col} outside the fixed radial axis'

    fig = plt.figure(figsize=(170 * MM, 215 * MM))
    for r, cd in enumerate(CDIRS):
        rows = w[w.currentDirection == cd]
        for c, (col, rlab, rmin, rmax, rticks, logr) in enumerate(PANELS):
            ax = fig.add_axes([X1 if c == 0 else X2, YS[r], W, H], projection='polar')
            polar_axes(ax, rmin, rmax, rticks, rlab, logr, arrows=(r == 0))
            for d in ORDER:
                g = rows[rows.design == d]
                ax.scatter(np.deg2rad(g.waveDirection + DODGE[d]), g[col], s=28, marker=MARK[d],
                           facecolors=COLOUR[d], edgecolors=COLOUR[d], linewidths=1.0, alpha=.9, zorder=3)
        fig.text(0.012, YS[r] + H / 2, f'Current direction  {cd:.0f}°', fontsize=8.5, color=INK,
                 ha='center', va='center', rotation=90)
    lax = fig.add_axes([0.06, 0.012, 0.88, 0.046])
    lax.axis('off')
    lax.legend(handles=[Line2D([], [], ls='none', marker=MARK[d], mfc=COLOUR[d], mec=COLOUR[d], ms=6, label=d)
                        for d in ORDER], loc='center', fontsize=7.2, frameon=False, ncol=4, columnspacing=2.2,
               handlelength=1.0, handletextpad=0.3)
    save(fig, 'fig10_polarOrientation', svg=True)

    print('\nmedian by direction pair (all designs):')
    print(w.groupby(['currentDirection', 'waveDirection'])[['sweptVolume', 'range', 'peak']].median().round(2).to_string())
    print('\nspread over direction pairs, (max - min) / mean:')
    for d in ORDER:
        g = w[w.design == d].set_index(['currentDirection', 'waveDirection'])
        print(f'  {d:8s} volume {100 * (g.sweptVolume.max() - g.sweptVolume.min()) / g.sweptVolume.mean():4.0f}%'
              f'   cyclic {100 * (g.range.max() - g.range.min()) / g.range.mean():4.0f}%')


if __name__ == '__main__':
    main()
