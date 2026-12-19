"""Figs 8 and 9: peak warp tension (A) and cyclic tension range (B) of the four designs.
Fig 9 pairs submergence (5 | 10 mbsl) at 50 m; Fig 10 pairs water depth (35 | 50 m) at 5 mbsl."""
import numpy as np
import matplotlib.pyplot as plt
from common import (load, storm, save, strip, designNames, directionLegend, panelLabel, ORDER, SUBS, WATER_DEPTHS,
                    INK, INK2, MM)

PANELS = [('peak', 'peak warp tension', 'Max. warp tension (te-f)'),
          ('range', 'cyclic loading', 'Cyclic tension range (te-f)')]
VARIANTS = [
    dict(name='fig09_submergence', pair='submergence', levels=SUBS, lab={'5mbsl': '5 mbsl', '10mbsl': '10 mbsl'},
         fix='waterDepth', val=50.0, head='submergence'),
    dict(name='fig10_waterDepth', pair='waterDepth', levels=WATER_DEPTHS, lab={35.0: '35 m', 50.0: '50 m'},
         fix='submergence', val='5mbsl', head='depth'),
]


def build(w, V):
    sub = w[w[V['fix']] == V['val']]
    fig, axes = plt.subplots(2, 1, figsize=(170 * MM, 140 * MM), sharex=True)
    rng = np.random.default_rng(7)
    meds = {}
    for r, (col, metric, ylab) in enumerate(PANELS):
        ax = axes[r]
        meds[col] = strip(ax, sub, col, V['pair'], V['levels'], V['lab'], rng)
        ax.set_ylim(0, sub[col].max() * 1.16)
        ax.set_ylabel(ylab, fontsize=8.5, color=INK2)
        ax.set_title(f'Effect of {V["head"]} on {metric}', loc='left', fontsize=9.5, color=INK, pad=6)
    designNames(axes[1], V['levels'], -0.185)
    directionLegend(fig)
    fig.subplots_adjust(left=0.098, right=0.988, top=0.945, bottom=0.152, hspace=0.40)
    for r, ax in enumerate(axes):
        panelLabel(fig, ax, 'AB'[r], dy=0.014)
    save(fig, V['name'])

    print(f"\n{V['name']}: {len(sub)} runs; medians (te-f)")
    for col, metric, _ in PANELS:
        print(f'  {metric}  (span of the eight group medians {max(meds[col].values()) / min(meds[col].values()):.2f}x)')
        for d in ORDER:
            a, b = (meds[col][(d, lv)] for lv in V['levels'])
            print(f"    {d:8s} {V['lab'][V['levels'][0]]:>7s} {a:5.2f}  {V['lab'][V['levels'][1]]:>7s} {b:5.2f}  {100 * (b / a - 1):+6.1f}%")
        a, b = (sub[sub[V['pair']] == lv][col].median() for lv in V['levels'])
        print(f"    all      {a:5.2f} -> {b:5.2f}  {100 * (b / a - 1):+6.1f}%")


def main():
    w = storm(load())
    for V in VARIANTS:
        build(w, V)


if __name__ == '__main__':
    main()
