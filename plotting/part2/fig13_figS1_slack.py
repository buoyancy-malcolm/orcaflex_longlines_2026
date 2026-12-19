"""Fig 13: percentage of storm-set runs in which a terminal warp goes slack, by current and wave direction.
Fig S1: peak tension of the slack warp against its taut partner, for every run with a slack warp.
Also prints how the occurrence changes with the slack threshold."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from common import load, storm, save, ORDER, COLOUR, MARK, CDIRS, INK, INK2, GRID, MM

SLACK_KGF = 100.0                                   # threshold used by the cyclic-loading analysis
DIRLAB = ['0°', '45°', '90°']
SEQ = LinearSegmentedColormap.from_list('occ', ['#f7f7f5', '#0072B2', '#003B5C'])   # through Okabe-Ito blue


def occurrence(df, threshold):
    slack = df[['minWarp1', 'minWarp2']].min(axis=1) < threshold
    return df.assign(slack=slack).pivot_table(index='currentDirection', columns='waveDirection',
                                              values='slack', aggfunc='mean') * 100


def fig13(df):
    occ = occurrence(df, SLACK_KGF).reindex(index=CDIRS, columns=CDIRS).values
    cnt = df.pivot_table(index='currentDirection', columns='waveDirection', values='runId', aggfunc='count').values
    fig, ax = plt.subplots(figsize=(90 * MM, 82 * MM))
    ax.imshow(occ, cmap=SEQ, vmin=0, vmax=100, aspect='auto', origin='upper')
    for i in range(3):
        for j in range(3):
            ink = 'white' if occ[i, j] > 55 else INK
            ax.text(j, i - 0.10, f'{occ[i, j]:.0f}%', ha='center', va='center', fontsize=9, color=ink, fontweight='bold')
            ax.text(j, i + 0.22, f'n = {cnt[i, j]}', ha='center', va='center', fontsize=6.5, color=ink, alpha=.85)
    ax.set_xticks(range(3), DIRLAB)
    ax.set_yticks(range(3), DIRLAB)
    ax.set_xlabel('Wave direction', fontsize=8.5, color=INK2)
    ax.set_ylabel('Current direction', fontsize=8.5, color=INK2)
    ax.tick_params(colors=INK2, labelsize=7.5, length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-.5, 3, 1), minor=True)
    ax.set_yticks(np.arange(-.5, 3, 1), minor=True)
    ax.grid(which='minor', color='white', lw=1.6)
    ax.tick_params(which='minor', length=0)
    fig.subplots_adjust(left=0.155, right=0.975, top=0.965, bottom=0.135)
    save(fig, 'fig13_slackOccurrence')
    return occ


def figS1(df):
    p = df.dropna(subset=['peakSlackWarp', 'peakTautWarp']).copy()
    p['slackT'], p['tautT'] = p.peakSlackWarp / 1000, p.peakTautWarp / 1000
    hi = max(p.tautT.max(), p.slackT.max()) * 1.10
    fig, ax = plt.subplots(figsize=(100 * MM, 88 * MM))
    ax.plot([0, hi], [0, hi], color=INK2, lw=0.7, ls='--', alpha=.6, zorder=1)
    ax.text(hi * 0.97, hi * 0.93, 'equal load', fontsize=6.6, color=INK2, ha='right', va='top', alpha=.85,
            rotation=45, rotation_mode='anchor')
    for d in ORDER:
        g = p[p.design == d]
        if len(g):
            ax.scatter(g.tautT, g.slackT, s=24, marker=MARK[d], facecolors=COLOUR[d], edgecolors='none', alpha=.65,
                       zorder=3, label=d)
    ax.set_xlim(0, hi)
    ax.set_ylim(0, hi)
    ax.set_xlabel('Peak tension, taut warp (te-f)', fontsize=8.5, color=INK2)
    ax.set_ylabel('Peak tension, slack warp (te-f)', fontsize=8.5, color=INK2)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=7.5, length=2.5)
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, frameon=False, fontsize=7.2, ncol=4, loc='lower center', bbox_to_anchor=(0.5, 0.005),
               handletextpad=.4, columnspacing=2.0)
    fig.subplots_adjust(left=0.135, right=0.975, top=0.965, bottom=0.225)
    save(fig, 'figS1_slackTautPeaks')
    return p


def main():
    df = storm(load())
    any_slack = (df.fracSlackWarp1 > 0) | (df.fracSlackWarp2 > 0)
    assert (any_slack == (df[['minWarp1', 'minWarp2']].min(axis=1) < SLACK_KGF)).all()
    print(f'{len(df)} runs, {int(any_slack.sum())} with a slack warp ({100 * any_slack.mean():.1f}%); '
          f'warp 1 slack in {int((df.fracSlackWarp1 > 0).sum())} runs, warp 2 in {int((df.fracSlackWarp2 > 0).sum())}')
    occ = fig13(df)
    print(pd.DataFrame(occ, index=DIRLAB, columns=DIRLAB).round(0).to_string())
    frac = df.loc[any_slack, ['fracSlackWarp1', 'fracSlackWarp2']].max(axis=1)
    print(f'time slack when it occurs: median {100 * frac.median():.0f}% of the window')

    print('\nslack threshold sensitivity (occurrence, % of runs; rows current, cols wave direction):')
    for T in [25, 50, 100, 200, 500, 1000]:
        o = occurrence(df, T)
        n = int((df[['minWarp1', 'minWarp2']].min(axis=1) < T).sum())
        print(f'  {T:5.0f} kgf: {n:3d} runs   ' + '  '.join(
            f'c{cd:.0f}: ' + '/'.join(f'{v:.0f}' for v in o.loc[cd]) for cd in CDIRS))

    p = figS1(df)
    r = p.slackT / p.tautT
    print(f'\nslack/taut peak ratio over {len(p)} runs: median {r.median():.3f}, max {r.max():.3f}')


if __name__ == '__main__':
    main()
