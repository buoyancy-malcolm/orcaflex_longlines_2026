"""Fig S2: still-water static shapes (no current, no waves) of the four designs at 5 and 10 mbsl
in 50 m of water, side view along the backbone. Statics are run once with OrcFxAPI and cached in
output/figS2_stillWater.npz (delete it to recompute). Writes output/figS2_stillWater.png and .tif (600 dpi) and .pdf."""
import os
import sys
from multiprocessing import Pool
import numpy as np
import pandas as pd
import matplotlib
from PIL import Image
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, '..', '..')
OUT = os.path.join(HERE, 'output', 'figS2_stillWater')
CACHE = OUT + ".npz"

WIDTH_MM, HEIGHT_MM, MM = 170.0, 190.0, 1 / 25.4
WATER_DEPTH = 50.0
# design -> (5 mbsl run, 10 mbsl run); any 50 m run at that submergence, current and waves are removed
RUNS = {'gensbs': ('gensbs_112', 'gensbs_127'), 'gendbs': ('gendbs_115', 'gendbs_130'),
        'offsbs': ('offsbs_022', 'offsbs_037'), 'offdbs': ('offdbs_019', 'offdbs_034')}
NAME = {'gensbs': 'Gen-Sbs', 'gendbs': 'Gen-Dbs', 'offsbs': 'Off-Sbs', 'offdbs': 'Off-Dbs'}
SUBS = ('5mbsl', '10mbsl')

plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 8, 'axes.labelsize': 8.5, 'axes.titlesize': 9,
    'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8,
    'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
    'pdf.fonttype': 42, 'ps.fonttype': 42,
})
# Okabe-Ito
BLUE, ORANGE, GREEN, VERMILLION, SKY = '#0072B2', '#E69F00', '#009E73', '#D55E00', '#56B4E9'
INK, INK2, GRID = '#0b0b0b', '#52514e', '#d8d8d4'
SEA, SEABED = '#e8f3fa', '#c9b99a'


def category(name):
    if name.startswith('warp'):
        return 'warp'
    if name.startswith(('NBB', 'SBB')):
        return 'backbone'
    if name.startswith('mL'):
        return 'dropper'
    if name.startswith('strop'):
        return 'strop'
    if 'buoy' in name.lower():
        return 'float'
    return None


def statics(runId):
    import OrcFxAPI as orca
    design = runId.split('_')[0]
    path = os.path.join(REPO, 'models', design, 'runs', f'{runId}.yml')
    # start each float from its static position with the run's current: from the input positions,
    # zero-current statics can fold a strop and sink an end float
    model = orca.Model(path)
    model.CalculateStatics()
    floats = {o.Name: [o.StaticResult(v) for v in 'XYZ'] for o in model.objects
              if o.type in (orca.ObjectType.Buoy3D, orca.ObjectType.Buoy6D)}
    model = orca.Model(path)
    for name, (x, y, z) in floats.items():
        try:
            model[name].InitialX, model[name].InitialY, model[name].InitialZ = x, y, z
        except orca.DLLError:   # buoy connected to another object: position is set by its parent
            pass
    model.environment.RefCurrentSpeed = 0.0   # single current profile scaled by the reference speed
    model.CalculateStatics()
    out = {}
    for obj in model.objects:
        cat = category(obj.Name)
        if cat is None:
            continue
        if isinstance(obj, orca.OrcaFlexLineObject):
            xyz = [np.array(obj.RangeGraph(v, orca.pnStaticState).Mean) for v in 'XYZ']
        elif obj.type in (orca.ObjectType.Buoy3D, orca.ObjectType.Buoy6D):
            xyz = [np.array([obj.StaticResult(v)]) for v in 'XYZ']
        else:
            continue
        out[f'{runId}|{cat}|{obj.Name}'] = np.vstack(xyz)
    print(f'  {runId}: statics done', flush=True)
    return out


def loadShapes():
    if not os.path.exists(CACHE):
        rm = pd.concat([pd.read_csv(os.path.join(REPO, 'runMatrix', f'runMatrix_{d}.csv')) for d in RUNS])
        for d, runs in RUNS.items():
            for r, s in zip(runs, SUBS):
                row = rm[rm.runId == r].iloc[0]
                assert row.waterDepth == WATER_DEPTH and row.submergence == s, (r, row.waterDepth, row.submergence)
        with Pool(8) as p:
            parts = p.map(statics, [r for runs in RUNS.values() for r in runs])
        np.savez_compressed(CACHE, **{k: v for part in parts for k, v in part.items()})
    data = np.load(CACHE)
    shapes = {}
    for k in data.files:
        runId, cat, name = k.split('|')
        shapes.setdefault(runId, {}).setdefault(cat, {})[name] = data[k]
    return shapes


def backboneDepth(sh):
    """Mean backbone depth over all backbone nodes, the median, end depths and the deepest point."""
    z = -np.concatenate([v[2] for v in sh['backbone'].values()])
    ends = -np.array([v[2][[0, -1]] for v in sh['backbone'].values()])
    return dict(median=np.median(z), mean=z.mean(), ends=ends.mean(), deepest=z.max())


def label(d, b):
    if d == 'offdbs':
        return f"Backbone depth: mean {b['mean']:.1f} m\nends {b['ends']:.1f} m, middle {b['deepest']:.1f} m"
    return f"Backbone depth: mean {b['mean']:.1f} m"


def panel(ax, sh, d, colour, x0):
    ax.axhspan(-WATER_DEPTH, 0, color=SEA, lw=0, zorder=0)
    ax.axhspan(-WATER_DEPTH - 6, -WATER_DEPTH, color=SEABED, lw=0, zorder=0)
    ax.axhline(0, color=SKY, lw=0.9, zorder=1)
    ax.axhline(-WATER_DEPTH, color='#8c7a5b', lw=0.8, zorder=1)
    for v in sh.get('dropper', {}).values():
        ax.plot(v[0] - x0, v[2], color=colour, lw=0.35, alpha=0.35, zorder=2)
    for v in sh.get('strop', {}).values():
        ax.plot(v[0] - x0, v[2], color=INK2, lw=0.5, zorder=3)
    for v in sh['warp'].values():
        ax.plot(v[0] - x0, v[2], color=INK, lw=0.8, zorder=3)
    for v in sh['backbone'].values():
        ax.plot(v[0] - x0, v[2], color=colour, lw=1.8, zorder=4, solid_capstyle='round')
    for v in sh.get('float', {}).values():
        if v.shape[1] > 1:   # float modelled as a line: draw it and mark its upper end
            ax.plot(v[0] - x0, v[2], color=INK2, lw=0.5, zorder=3)
            v = v[:, [np.argmax(v[2])]]
        ax.plot(v[0] - x0, v[2], 'o', ms=2.2, mfc='white', mec=INK, mew=0.5, zorder=5)

def saveTiff(png):
    """Flatten onto white and write an RGB TIFF beside the PNG."""
    im = Image.open(png).convert('RGBA')
    flat = Image.new('RGB', im.size, 'white')
    flat.paste(im, mask=im.getchannel('A'))
    flat.save(png[:-4] + '.tif', dpi=(600, 600), compression='tiff_lzw')


def main():
    shapes = loadShapes()
    fig, axes = plt.subplots(4, 2, figsize=(WIDTH_MM * MM, HEIGHT_MM * MM), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.085, right=0.985, top=0.95, bottom=0.06, hspace=0.2, wspace=0.06)
    colours = dict(zip(RUNS, (ORANGE, GREEN, BLUE, VERMILLION)))   # design colours as in Fig 11
    print('Still-water backbone depth (m): median, mean, ends, deepest')
    for i, (d, runs) in enumerate(RUNS.items()):
        for j, (r, s) in enumerate(zip(runs, SUBS)):
            ax, sh = axes[i, j], shapes[r]
            xb = np.concatenate([v[0] for v in sh['backbone'].values()])
            x0 = 0.5 * (xb.min() + xb.max())
            panel(ax, sh, d, colours[d], x0)
            b = backboneDepth(sh)
            print(f"  {NAME[d]:8s} {s:7s} {r}: {b['median']:.2f} {b['mean']:.2f} {b['ends']:.2f} {b['deepest']:.2f}")
            ax.text(0, -36, label(d, b), ha='center', va='center', fontsize=8, color=INK,
                    bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='none', alpha=0.85), zorder=6)
            ax.text(0, 1.02, 'ABCDEFGH'[2 * i + j], transform=ax.transAxes,
                    ha='left', va='bottom', fontsize=10, fontweight='bold')
            ax.text(0.04, 1.022, f"{NAME[d]}, {s.replace('mbsl', ' mbsl')}", transform=ax.transAxes,
                    ha='left', va='bottom', fontsize=8, color=INK)
            ax.tick_params(length=2.5, pad=1.5)
            ax.set_yticks([0, -10, -20, -30, -40, -50], ['0', '10', '20', '30', '40', '50'])
    ax = axes[0, 0]
    ax.set_xlim(-290, 290)
    ax.set_ylim(-WATER_DEPTH - 4, 4)
    for a in axes[:, 0]:
        a.set_ylabel('Depth (m)')
    for a in axes[-1]:
        a.set_xlabel('Horizontal distance from backbone centre (m)')
    for a in axes.flat:
        a.set_aspect(5.0)   # 5x vertical exaggeration
    handles = [Line2D([], [], color=INK, lw=0.8, label='Warp'),
               Line2D([], [], color=INK2, lw=1.8, label='Backbone (design colour)'),
               Line2D([], [], color='#b9b9b4', lw=1.2, label='Droppers'),
               Line2D([], [], color=INK2, lw=0.5, label='Strop / float line'),
               Line2D([], [], ls='', marker='o', ms=3, mfc='white', mec=INK, mew=0.5, label='Float')]
    fig.legend(handles=handles, loc='upper center', ncol=5, frameon=False, bbox_to_anchor=(0.53, 1.0),
               handlelength=1.8, columnspacing=1.4)
    fig.savefig(OUT + '.png', dpi=600, facecolor='white')
    saveTiff(OUT + '.png')
    fig.savefig(OUT + '.pdf')
    print('Saved', OUT + '.png/.pdf (vertical exaggeration 5x)')


if __name__ == '__main__':
    main()
