"""Fig 13 and the pair counts in its caption (values in Table S2): median % change in peak tension, swept volume and cyclic range
when one lever is changed. Each value is the median ratio over pairs of storm-set runs matched on every
other factor. The backbone lever pairs Gen-Sbs with Gen-Dbs. Planar runs are left out of the volume
comparison only."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from common import load, storm, save, INK, INK2, GRID, MM

# grey, Okabe-Ito blue and vermillion
METRICS = [('peak', 'Peak warp tension', '#4D4D4D'),
           ('sweptVolume', 'Swept volume', '#0072B2'),
           ('range', 'Cyclic tension range', '#D55E00')]
FACTORS = ['design', 'waterDepth', 'currentSpeed', 'currentDirection',
           'waveHeight', 'wavePeriod', 'waveDirection', 'submergence']
LEVERS = [('waterDepth', 35.0, 50.0, 'Water depth  35 → 50 m'),
          ('submergence', '5mbsl', '10mbsl', 'Submergence  5 → 10 mbsl'),
          ('currentDirection', 0.0, 90.0, 'Current direction  0 → 90°'),
          ('waveDirection', 0.0, 90.0, 'Wave direction  0 → 90°'),
          ('design', 'Gen-Sbs', 'Gen-Dbs', 'Backbone  single → double')]
TITLE = 'Median effect of each design and siting lever on sea space and mooring duty'


def paired_change(df, factor, a, b):
    keys = [f for f in FACTORS if f != factor]
    g = df.groupby(FACTORS, as_index=False)[[m for m, _, _ in METRICS]].median()
    A, B = g[g[factor] == a].set_index(keys), g[g[factor] == b].set_index(keys)
    common = A.index.intersection(B.index)
    out = {}
    for met, _, _ in METRICS:
        av, bv = A.loc[common, met].values, B.loc[common, met].values
        ok = (av > 0) & (bv > 0)
        out[met] = 100 * (np.median(bv[ok] / av[ok]) - 1)
        out['n_' + met] = int(ok.sum())
    return out


def main():
    w = storm(load())
    rows = [dict(paired_change(w, f, a, b), label=lab) for f, a, b, lab in LEVERS]

    fig, ax = plt.subplots(figsize=(170 * MM, 120 * MM))
    h, mid = 0.24, (len(METRICS) - 1) / 2
    for i, r in enumerate(rows):
        y0 = len(rows) - 1 - i
        for k, (met, _, col) in enumerate(METRICS):
            v, y = r[met], y0 + (mid - k) * h
            ax.barh(y, v, height=h * 0.86, color=col, edgecolor='none', alpha=.9, zorder=3)
            ax.annotate(f'{v:+.0f}%', (v, y), textcoords='offset points', xytext=(4 if v >= 0 else -4, 0),
                        fontsize=6.8, color=INK, va='center', ha='left' if v >= 0 else 'right', zorder=6)
        if i:
            ax.axhline(y0 + 0.5, color=GRID, lw=0.7, zorder=0)
    ax.axvline(0, color=INK2, lw=0.8, zorder=2)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r['label'] for r in reversed(rows)], fontsize=8)
    ax.set_ylim(-0.5, len(rows) - 0.5)
    vals = [r[m] for r in rows for m, _, _ in METRICS]
    pad = 0.16 * (max(vals) - min(vals))
    ax.set_xlim(min(vals) - pad, max(vals) + pad)
    ax.set_xlabel('Median change when the lever is pulled (%)', fontsize=8.5, color=INK2)
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=7.5, length=2.5)
    ax.tick_params(axis='y', length=0)
    fig.legend(handles=[Line2D([], [], color=c, lw=5, label=l) for _, l, c in METRICS], frameon=False,
               fontsize=7.5, ncol=4, loc='lower center', bbox_to_anchor=(0.5, 0.005),
               handletextpad=.5, columnspacing=1.5)
    ax.set_title(TITLE, loc='left', fontsize=9, color=INK, pad=6)
    fig.subplots_adjust(left=0.245, right=0.965, top=0.925, bottom=0.185)
    save(fig, 'fig13_levers')

    print(f"{len(w)} runs\n  {'lever':32s} {'peak':>16s} {'volume':>16s} {'range':>16s}")
    for r in rows:
        lab = r['label'].replace('→', '->').replace('°', ' deg')
        print(f'  {lab:32s}' + ''.join(f" {r[m]:+8.1f}% (n={r['n_' + m]:3d})" for m, _, _ in METRICS))
    c = rows[-1]
    print(f"single -> double: volume {1 / (1 + c['sweptVolume'] / 100):.2f}x less, "
          f"cyclic range {1 + c['range'] / 100:.2f}x more")


if __name__ == '__main__':
    main()
