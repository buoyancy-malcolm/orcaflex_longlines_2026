"""Table S3: sensitivity of swept volume and cyclic tension range to the analysis settings, over the 72 storm-sea
runs at 50 m water depth (5 and 10 mbsl). Each value is the change in a design's median from the settings used
throughout; the last column is the median of the double-backbone runs over that of the single-backbone runs.
Swept-volume medians are over the runs that sweep at least 25 m^3 with the base settings.
Reads results/sensitivity/analysisSettings.csv (analysis/analysisSettings.py) and results/cyclicLoading_<design>.csv;
the ranges at m = 5 and 3 come from the damage rates there. Writes output/tableS3.csv and prints the table."""
import os
import pandas as pd
from common import RESULTS, DESIGNS, ORDER, PLANAR_M3

MBL_KGF = 13.24e3
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROWS = [('sweptVolume', 'base', 'Swept volume as used (m3)'), ('sweptVolume', 'alpha0.05', 'alpha = 0.05 1/m'),
        ('sweptVolume', 'alpha0.2', 'alpha = 0.2 1/m'), ('sweptVolume', 'points50', '50 stations'),
        ('sweptVolume', 'points200', '200 stations'), ('sweptVolume', 'dt0.5', 'Sampled every 0.5 s'),
        ('sweptVolume', 'dt1.0', 'Sampled every 1.0 s'), ('sweptVolume', 'periods4', '4 wave periods (48 s)'),
        ('sweptVolume', 'periods16', '16 wave periods (192 s)'),
        ('eqRange', 'base', 'Cyclic tension range as used (te-f)'), ('eqRange', 'periods4', '4 wave periods (48 s)'),
        ('eqRange', 'periods16', '16 wave periods (192 s)'), ('eqRange', 'm5', 'm = 5'), ('eqRange', 'm3', 'm = 3')]


def settings():
    df = pd.read_csv(os.path.join(RESULTS, 'sensitivity', 'analysisSettings.csv'))
    rm = pd.concat([pd.read_csv(os.path.join(REPO, 'runMatrix', f'runMatrix_{d}.csv')) for d in DESIGNS]).set_index('runId')
    df = df.join(rm[['waterDepth', 'submergence', 'wavePeriod']], on='runId')
    df = df[(df.waterDepth == 50) & (df.submergence != 'surface')]
    df['design'] = df.design.map(DESIGNS)
    # cyclic range of the governing warp at m = 5 and 3: the constant range, once per wave, with the same damage
    cy = pd.concat([pd.read_csv(os.path.join(RESULTS, f'cyclicLoading_{d}.csv')) for d in DESIGNS]).set_index('runId')
    base = df[(df.metric == 'eqRange') & (df.variant == 'base')]
    extra = []
    for m in (5, 3):
        e = base.copy()
        e['variant'] = f'm{m}'
        e['value'] = [MBL_KGF * (cy.at[r, f'damage_m{m}'] * p) ** (1 / m) / 1000 for r, p in zip(e.runId, e.wavePeriod)]
        extra.append(e)
    return pd.concat([df] + extra)


if __name__ == '__main__':
    df = settings()
    vbase = df[(df.metric == 'sweptVolume') & (df.variant == 'base')].set_index('runId').value
    moving = set(vbase[vbase >= PLANAR_M3].index)
    out = []
    for metric, variant, label in ROWS:
        g = df[(df.metric == metric) & (df.variant == variant)]
        b = df[(df.metric == metric) & (df.variant == 'base')]
        if metric == 'sweptVolume':
            g, b = g[g.runId.isin(moving)], b[b.runId.isin(moving)]
        med = g.groupby('design').value.median()
        bmed = b.groupby('design').value.median()
        row = {'metric': metric, 'variant': label}
        for d in ORDER:
            row[d] = round(med[d], 2 if metric == 'eqRange' else 0) if variant == 'base' else round(100 * (med[d] / bmed[d] - 1), 1)
        dbs = g[g.design.str.endswith('Dbs')].value.median()
        sbs = g[g.design.str.endswith('Sbs')].value.median()
        row['double / single'] = round(dbs / sbs, 2)
        out.append(row)
    t = pd.DataFrame(out)
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output'), exist_ok=True)
    t.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'tableS3.csv'), index=False)
    print(t.to_string(index=False))
