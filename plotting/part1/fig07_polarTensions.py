"""Fig 7: maximum leading and trailing warp tension of the surface Gen-Sbs and Gen-Dbs in 35 m,
50 cm/s current, 3 m and 7 m waves. Rows are current direction, the polar angle is wave direction.
Arcs give the currents-only tension of the same warp (no waves).
Writes output/fig07.png and .tif (600 dpi), .pdf and an editable .svg (named groups)."""
import os
import numpy as np
import pandas as pd
import matplotlib
from PIL import Image
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, '..', '..', 'results')
OUT = os.path.join(HERE, 'output', 'fig07')

WIDTH_MM, HEIGHT_MM, MM = 170.0, 228.0, 1 / 25.4
WATER_DEPTH = 35
WAVE_HEIGHTS = (3.0, 7.0)
CDIRS = [0.0, 45.0, 90.0]

plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 8, 'axes.labelsize': 8.5, 'axes.titlesize': 9,
    'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8,
    'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none',
})


def ramp(hexc):
    c = np.array([int(hexc[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    steps = [c + (1 - c) * 0.28, c, c * 0.78, c * 0.58]
    return ['#%02X%02X%02X' % tuple(int(round(v * 255)) for v in x) for x in steps]


# Okabe-Ito colour family per current direction, light to dark across the four series
PALETTE = {0.0: ramp('#0072B2'), 45.0: ramp('#E69F00'), 90.0: ramp('#009E73')}
REF_STYLE = {'gensbs': dict(ls=(0, (4, 2)), lw=0.9), 'gendbs': dict(ls=(0, (1, 1.5)), lw=1.1)}
NAME = {'gensbs': 'Gen-Sbs', 'gendbs': 'Gen-Dbs'}
# (palette index, marker, label, design, wave height)
SERIES = [(0, '^', '3 m waves, Gen-Sbs', 'gensbs', 3.0),
          (1, 's', '3 m waves, Gen-Dbs', 'gendbs', 3.0),
          (2, 'o', '7 m waves, Gen-Sbs', 'gensbs', 7.0),
          (3, 'D', '7 m waves, Gen-Dbs', 'gendbs', 7.0)]
INK, INK2, GRID = '#0b0b0b', '#52514e', '#d8d8d4'
MARKER_LW, MARKER_S = 1.0, 28
DODGE = {i: (i - 1.5) * 3.4 for i in range(len(SERIES))}   # small angular offset per series
# (column, radial label, r min, r max, r ticks, gid)
PANELS = [('maxTensionWarp1', 'Max. tension (te-f)', 0.0, 13.0, [4, 8, 12], 'leading'),
          ('maxTensionWarp2', 'Max. tension (te-f)', 0.0, 13.0, [4, 8, 12], 'trailing')]
TITLES = ['(i) Leading warp', '(ii) Trailing warp']
X1, X2 = 0.065, 0.545
YS = [0.684, 0.400, 0.116]
W, H = 0.356, 0.228


def load():
    data, ref = {}, {}
    for d in NAME:
        df = pd.read_csv(os.path.join(RESULTS, f'tension_{d}.csv'))
        df = df[(df.waterDepth == WATER_DEPTH) & (df.submergence == 'surface')]
        for c in ('maxTensionWarp1', 'maxTensionWarp2'):
            df[c] = df[c] / 1000.0
        runs = df[(df.currentSpeed > 0) & df.waveHeight.isin(WAVE_HEIGHTS)]
        data[d] = runs
        print(f'  {NAME[d]}: {len(runs)} runs')
        # currents-only: no waves, same current speed (two runs per direction, which agree)
        speed = runs.currentSpeed.unique()
        assert len(speed) == 1, speed
        co = df[(df.waveHeight == 0) & (df.currentSpeed == speed[0])]
        for cd in CDIRS:
            g = co[co.currentDirection == cd]
            for col in ('maxTensionWarp1', 'maxTensionWarp2'):
                v = g[col].to_numpy()
                assert len(v) and np.allclose(v, v[0], atol=1e-3), (d, cd, col, v)
                ref[(d, cd, col)] = v[0]
            print(f"  currents only {NAME[d]} {cd:4.0f} deg: warp1 {ref[(d, cd, 'maxTensionWarp1')]:.3f}, "
                  f"warp2 {ref[(d, cd, 'maxTensionWarp2')]:.3f} te-f  ({', '.join(g.runId)})")
    return data, ref


def conventionKey(fig, rect):
    ax = fig.add_axes(rect)
    ax.set_gid('convention_key')
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_xlim(-0.75, 1.75)
    ax.set_ylim(-0.30, 1.55)
    ax.plot([-0.45, 0.45], [0, 0], color=INK, lw=2.0, solid_capstyle='butt', zorder=3)
    ax.plot(np.linspace(-0.36, 0.36, 4), np.zeros(4), 'o', ms=2.4, mfc='white', mec=INK, mew=0.6, zorder=4)
    ax.plot([-0.75, 1.3], [0, 0], color=GRID, lw=0.6, zorder=1)
    ax.text(0.0, -0.09, 'backbone', fontsize=8, color=INK2, ha='center', va='top')
    for ang in (0, 45, 90):
        t = np.deg2rad(ang)
        ax.annotate('', xy=(0.62 * np.cos(t), 0.62 * np.sin(t)), xytext=(1.30 * np.cos(t), 1.30 * np.sin(t)),
                    arrowprops=dict(arrowstyle='-|>', color=INK2, lw=0.9, mutation_scale=7))
        ax.text(1.40 * np.cos(t), 1.40 * np.sin(t), f'{ang}°', fontsize=8, color=INK2,
                ha='left' if ang < 90 else 'center', va='center' if ang < 90 else 'bottom')
    tt = np.linspace(0, np.pi / 2, 40)
    ax.plot(0.95 * np.cos(tt), 0.95 * np.sin(tt), color=GRID, lw=0.6, zorder=1)
    fig.text(rect[0] + rect[2] + 0.005, rect[1] + rect[3] * 0.62,
             'radius = max. warp tension (te-f)\nangle = wave direction',
             fontsize=8, color=INK, ha='left', va='center', linespacing=1.4, gid='convention_text')


def polarAxes(ax, rmin, rmax, rticks, rlabel, arrows=False):
    gid = ax.get_gid()
    ax.set_theta_zero_location('E')
    ax.set_theta_direction(1)
    ax.set_thetamin(-14)
    ax.set_thetamax(104)
    ax.set_ylim(rmin, rmax)
    labels = ['0° ←', r'$\swarrow$ 45°', '90° ↓'] if arrows else ['0°', '45°', '90°']
    ax.set_thetagrids([0, 45, 90], labels=labels, fontsize=8)
    ax.tick_params(axis='x', pad=1 if arrows else 0, colors=INK2)
    ax.grid(True, color=GRID, lw=0.5)
    ax.set_ylabel(rlabel, fontsize=8, color=INK2, labelpad=18)
    ax.yaxis.label.set_gid(f'{gid}_ylabel')
    # radial labels placed by hand (set_rlabel_position is ignored once thetamin/max are set)
    ax.set_yticks(rticks)
    ax.set_yticklabels([])
    for r in rticks:
        t = ax.text(np.deg2rad(110), r, f'{r:g}', fontsize=8, color=INK2, ha='center', va='center',
                    bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='none', alpha=.8))
        t.set_gid(f'{gid}_rtick_{r:g}')
        t.get_bbox_patch().set_gid(f'{gid}_rtick_{r:g}_bg')
    for lab in ax.get_xticklabels():
        lab.set_horizontalalignment('left')
    ax.spines['polar'].set_color(GRID)
    for ang in (63, 24):
        arcText(ax, 'Wave direction', ang, rmax * 1.06, gid=f'{gid}_wavedir_{ang}', fontsize=8.5, color=INK2)


def arcText(ax, s, centre, r, gid, **kw):
    """Write s letter by letter along the arc of radius r, centred on angle centre (deg), reading clockwise."""
    rend = ax.figure.canvas.get_renderer()
    o, p = ax.transData.transform([(0, 0), (np.deg2rad(centre), r)])
    R = np.hypot(*(p - o))   # arc radius in display units

    def width(ch):
        t = ax.text(0, 0, ch, **kw)
        w = t.get_window_extent(rend).width
        t.remove()
        return w
    space = width('n n') - width('nn')
    widths = [space if ch == ' ' else width(ch) for ch in s]
    a = centre + np.rad2deg(sum(widths) / R) / 2
    for i, (ch, w) in enumerate(zip(s, widths)):
        mid = a - np.rad2deg(w / 2 / R)
        ax.text(np.deg2rad(mid), r, ch, rotation=mid - 90, rotation_mode='anchor', ha='center', va='baseline',
                gid=f'{gid}_{i}', **kw)
        a -= np.rad2deg(w / R)


def saveTiff(png):
    """Flatten onto white and write an RGB TIFF beside the PNG."""
    im = Image.open(png).convert('RGBA')
    flat = Image.new('RGB', im.size, 'white')
    flat.paste(im, mask=im.getchannel('A'))
    flat.save(png[:-4] + '.tif', dpi=(600, 600), compression='tiff_lzw')


def main():
    data, ref = load()
    for col, _, rmin, rmax, _, _ in PANELS:
        hi = max(df[col].max() for df in data.values())
        lo = min(df[col].min() for df in data.values())
        assert hi <= rmax, f'{col} reaches {hi:.2f}, above the {rmax:g} radial limit'
        print(f'  {col}: {lo:.2f} to {hi:.2f} against a {rmin:g}-{rmax:g} axis')

    fig = plt.figure(figsize=(WIDTH_MM * MM, HEIGHT_MM * MM))
    th = np.deg2rad(np.linspace(-14, 104, 120))
    for r, cd in enumerate(CDIRS):
        pal = PALETTE[cd]
        for c, (col, rlab, rmin, rmax, rticks, tag) in enumerate(PANELS):
            ax = fig.add_axes([X1 if c == 0 else X2, YS[r], W, H], projection='polar')
            ax.set_gid(f'polar_c{cd:.0f}_{tag}')
            polarAxes(ax, rmin, rmax, rticks, rlab, arrows=(r == 0))
            for i, (pi, mk, _, d, hs) in enumerate(SERIES):
                g = data[d][(data[d].currentDirection == cd) & (data[d].waveHeight == hs)]
                ax.scatter(np.deg2rad(g.waveDirection + DODGE[i]), g[col], s=MARKER_S, marker=mk,
                           facecolors='none', edgecolors=pal[pi], linewidths=MARKER_LW, alpha=.95, zorder=3)
            for d in NAME:
                ax.plot(th, np.full_like(th, ref[(d, cd, col)]), color=INK2, zorder=2, **REF_STYLE[d])
            fig.text((X1 if c == 0 else X2) + W + 0.04, YS[r] + H, TITLES[c], fontsize=9, color=INK,
                     ha='right', va='top', gid=f'panel_c{cd:.0f}_{tag}')
        top = YS[r] + H + 0.032
        fig.text(0.004, top, 'ABC'[r], fontsize=10, fontweight='bold', color=INK, ha='left', va='bottom',
                 gid=f'panel_c{cd:.0f}')
        speed = data['gensbs'].currentSpeed.iloc[0] * 100
        fig.text(0.045, top, f'Current speed: {speed:g} cm·s$^{{-1}}$  |  Current direction {cd:.0f}°', fontsize=9,
                 fontweight='bold', color=INK, ha='left', va='bottom', gid=f'rowlabel_c{cd:.0f}')

    fig.text(0.5, 0.993, 'Maximum warp tension of the Gen-Sbs and Gen-Dbs in different wave and current directions',
             fontsize=10, color=INK, ha='center', va='top', gid='title')
    conventionKey(fig, [0.03, 0.008, 0.16, 0.10])
    lax = fig.add_axes([0.43, 0.010, 0.56, 0.095])
    lax.set_gid('legend')
    lax.axis('off')
    handles = [Line2D([], [], ls='none', marker=mk, mfc='none', mec=INK2, mew=MARKER_LW, ms=6, label=lab)
               for _, mk, lab, _, _ in SERIES]
    handles += [Line2D([], [], color=INK2, label=f'currents only, {NAME[d]}', **REF_STYLE[d]) for d in NAME]
    lax.legend(handles=[handles[i] for i in (0, 1, 4, 2, 3, 5)], loc='center', fontsize=8, frameon=False,
               ncol=2, columnspacing=2.0, handlelength=2.2, handletextpad=0.5, labelspacing=0.7)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT + '.png', dpi=600, facecolor='white')
    saveTiff(OUT + '.png')
    fig.savefig(OUT + '.pdf', facecolor='white')
    fig.savefig(OUT + '_editable.svg', facecolor='white')

    both = pd.concat([df.assign(design=NAME[d]) for d, df in data.items()], ignore_index=True)
    print('\nmedian tension by current direction (te-f):')
    print(both.groupby('currentDirection')[['maxTensionWarp1', 'maxTensionWarp2']].median().round(2).to_string())
    print('\nmedian tension by series:')
    print(both.groupby(['design', 'waveHeight'])[['maxTensionWarp1', 'maxTensionWarp2']].median().round(2).to_string())


if __name__ == '__main__':
    main()
