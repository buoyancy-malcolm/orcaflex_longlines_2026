import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import matplotlib.patheffects as pe

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, '..', '..', 'results')
OUT = os.path.join(HERE, 'output')

# A run sweeping less than this is treated as planar (zero swept volume): alpha volumes this small are
# numerical noise on a near-planar cloud. The results tables keep the measured volumes.
PLANAR_M3 = 25.0

# The storm set: 7 m / 12 s waves, 0.5 m/s current, submerged 5 and 10 m, 35 and 50 m water depth
WATER_DEPTHS = [35.0, 50.0]
WAVE_HEIGHT, WAVE_PERIOD = 7.0, 12.0
CURRENT_SPEED = 0.5
SUBS = ['5mbsl', '10mbsl']

DESIGNS = {'gensbs': 'Gen-Sbs', 'gendbs': 'Gen-Dbs', 'offsbs': 'Off-Sbs', 'offdbs': 'Off-Dbs'}
ORDER = ['Gen-Sbs', 'Off-Sbs', 'Gen-Dbs', 'Off-Dbs']
# Okabe-Ito, as plotting/part1/okabeItoPalette.m (P.design); the marker shapes separate the orange and vermillion
# designs, which are hard to tell apart with protanopia or deuteranopia
COLOUR = {'Gen-Sbs': '#E69F00', 'Gen-Dbs': '#009E73', 'Off-Sbs': '#0072B2', 'Off-Dbs': '#D55E00'}
# white edge keeps the median bars visible over the markers
HALO = [pe.Stroke(linewidth=3.2, foreground='white'), pe.Normal()]
MARK = {'Gen-Sbs': '^', 'Gen-Dbs': '^', 'Off-Sbs': 's', 'Off-Dbs': 's'}
INK, INK2, GRID = '#0b0b0b', '#52514e', '#d8d8d4'
MM = 1 / 25.4

plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 8, 'axes.labelsize': 8.5, 'axes.titlesize': 9,
    'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8,
    'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none',
})


def load():
    """Cyclic loading and swept volume for every main run of the four designs."""
    out = []
    for d, name in DESIGNS.items():
        cy = pd.read_csv(os.path.join(RESULTS, f'cyclicLoading_{d}.csv'))
        sv = pd.read_csv(os.path.join(RESULTS, f'sweptVolume_{d}.csv'))
        m = cy.merge(sv[['runId', 'sweptVolume', 'degenerate']], on='runId')
        m.insert(1, 'design', name)
        out.append(m)
    df = pd.concat(out, ignore_index=True)
    planar = (df.sweptVolume > 0) & (df.sweptVolume < PLANAR_M3)
    df.loc[planar, 'sweptVolume'] = 0.0
    df.loc[planar, 'degenerate'] = True
    df['peak'] = df[['maxWarp1', 'maxWarp2']].max(axis=1) / 1000          # te-f, more loaded warp
    df['range'] = df[['eqRangeWarp1', 'eqRangeWarp2']].max(axis=1) / 1000  # te-f, warp with the larger range
    return df


def storm(df, depths=WATER_DEPTHS, subs=SUBS):
    """The storm-set runs at the given water depths and submergences; checks every cell is complete."""
    w = df[df.waterDepth.isin(depths) & (df.waveHeight == WAVE_HEIGHT) & (df.wavePeriod == WAVE_PERIOD)
           & (df.currentSpeed == CURRENT_SPEED) & df.submergence.isin(subs)].copy()
    n = w.groupby(['waterDepth', 'design', 'submergence']).size()
    assert len(n) == len(depths) * len(ORDER) * len(subs) and n.nunique() == 1, n
    return w


def panelLabel(fig, ax, letter, dy=0.012):
    """Bold panel letter at the left edge of the figure, level with the top of ax."""
    fig.text(0.004, ax.get_position().y1 + dy, letter, fontsize=11, fontweight='bold', color=INK,
             ha='left', va='bottom')


def save(fig, name, svg=False):
    os.makedirs(OUT, exist_ok=True)
    stem = os.path.join(OUT, name)
    kw = dict(facecolor='white', bbox_inches='tight', pad_inches=0.04)   # crop to the content
    fig.savefig(stem + '.png', dpi=600, **kw)
    fig.savefig(stem + '.pdf', **kw)
    if svg:
        fig.savefig(stem + '_editable.svg', **kw)


# ---- strip plots (Figs 8-10): design groups on x, two levels of one factor within each group
CDIRS = [0.0, 45.0, 90.0]
CMARK = {0.0: 'o', 45.0: '^', 90.0: 's'}
CLAB = {cd: f'{cd:.0f}° current direction' for cd in CDIRS}


def positions(levels):
    return {(d, lv): i + (j - 0.5) * 0.34 for i, d in enumerate(ORDER) for j, lv in enumerate(levels)}


def strip(ax, w, col, pair_col, levels, lab, rng):
    """Markers per current direction (filled = first level), group medians and the band spanning them."""
    pos, meds = positions(levels), {}
    for d in ORDER:
        for lv in levels:
            g = w[(w.design == d) & (w[pair_col] == lv)]
            if not len(g):
                continue
            x0, c = pos[(d, lv)], COLOUR[d]
            for k, cd in enumerate(CDIRS):
                gg = g[g.currentDirection == cd]
                if len(gg):
                    x = x0 + (k - 1) * 0.075 + rng.normal(0, .014, len(gg))
                    ax.scatter(x, gg[col], s=26, marker=CMARK[cd], facecolors=c if lv == levels[0] else 'none',
                               edgecolors=c, linewidths=0.9, alpha=.9, zorder=3)
            meds[(d, lv)] = m = float(np.median(g[col]))
            ax.plot([x0 - .15, x0 + .15], [m, m], color=INK, lw=1.7, zorder=5, solid_capstyle='butt', path_effects=HALO)
    ax.axhspan(min(meds.values()), max(meds.values()), color=GRID, alpha=.5, zorder=0)
    for i in range(len(ORDER) - 1):
        ax.axvline(i + .5, color=GRID, lw=0.7, zorder=0)
    ax.set_xlim(-0.72, len(ORDER) - 0.28)
    ax.set_xticks(list(pos.values()))
    ax.set_xticklabels([lab[lv] for _, lv in pos], fontsize=8)
    ax.tick_params(labelbottom=True, colors=INK2, labelsize=8, length=2.5)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color(GRID)
    return meds


def designNames(ax, levels, y):
    pos = positions(levels)
    for d in ORDER:
        ax.text(np.mean([pos[(d, lv)] for lv in levels]), y, d, transform=ax.get_xaxis_transform(),
                fontsize=8.5, color=INK, ha='center', va='top', clip_on=False)


def directionLegend(fig):
    h = [Line2D([], [], ls='none', marker=CMARK[cd], mfc=INK2, mec='none', ms=8, label=CLAB[cd]) for cd in CDIRS]
    h += [Line2D([], [], color=INK, lw=1.7, path_effects=HALO, label='Median of all current/wave pairs')]
    fig.legend(handles=h, frameon=False, fontsize=8, ncol=4, loc='lower center', bbox_to_anchor=(0.5, 0.005),
               handletextpad=.4, columnspacing=1.6, labelspacing=.35)
