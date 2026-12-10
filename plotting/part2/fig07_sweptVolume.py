"""Fig 7: swept volume of the four designs at 50 m, submerged 5 and 10 m, storm set (log scale).
Planar runs (no swept volume) cannot be shown on a log axis and are left out."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, LogLocator
from common import load, storm, save, strip, design_names, direction_legend, SUBS, INK2, MM

SUBLAB = {'5mbsl': '5 mbsl', '10mbsl': '10 mbsl'}


def main():
    w = storm(load(), depths=[50.0])
    planar = w.sweptVolume <= 0
    print(f'{len(w)} runs, {int(planar.sum())} planar (not plotted): '
          + ', '.join(f'{d} {n}' for d, n in w[planar].groupby('design').size().items()))
    w = w[~planar]

    fig, ax = plt.subplots(figsize=(170 * MM, 95 * MM))
    strip(ax, w, 'sweptVolume', 'submergence', SUBS, SUBLAB, np.random.default_rng(7))
    ax.set_ylabel('Swept volume (m$^3$)', fontsize=8.5, color=INK2)
    ax.set_yscale('log')
    ax.set_ylim(w.sweptVolume.min() / 1.6, w.sweptVolume.max() * 1.9)
    ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1, 2, 5), numticks=12))
    ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: ''))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:,.0f}'))
    design_names(ax, SUBS, -0.175)
    direction_legend(fig)
    fig.subplots_adjust(left=0.115, right=0.988, top=0.965, bottom=0.235)
    save(fig, 'fig07_sweptVolume')

    sb, db = w[w.design.str.endswith('Sbs')], w[w.design.str.endswith('Dbs')]
    print('\nmedian swept volume (m3) by design and submergence:')
    print(w.groupby(['submergence', 'design']).sweptVolume.median().round(0).to_string())
    print('\nby design:', w.groupby('design').sweptVolume.median().round(0).to_dict())
    print(f'single -> double: volume {sb.sweptVolume.median() / db.sweptVolume.median():.2f}x '
          f'(medians {sb.sweptVolume.median():.0f} / {db.sweptVolume.median():.0f} m3)')
    for a, b in [('Gen-Sbs', 'Off-Sbs'), ('Gen-Dbs', 'Off-Dbs')]:
        print(f'{a} -> {b}: volume {w[w.design == a].sweptVolume.median() / w[w.design == b].sweptVolume.median():.2f}x')


if __name__ == '__main__':
    main()
