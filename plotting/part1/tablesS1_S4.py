"""Supplementary Tables S1-S4 (Part 1) from results/. Tensions in te-f, changes in %.
S1: time-step and segment-length convergence. S2: settling of each run. S3: amplification of the maximum
warp tension under combined forcing, 35 m, surface. S4: warp stiffness and scope tests.
Writes output/tableS1.csv ... output/tableS4.csv."""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, '..', '..', 'results')
OUT = os.path.join(HERE, 'output')
NAME = {'gensbs': 'Gen-Sbs', 'gendbs': 'Gen-Dbs', 'offsbs': 'Off-Sbs', 'offdbs': 'Off-Dbs'}


def load(name, sensitivity=False):
    folder = os.path.join(RESULTS, 'sensitivity') if sensitivity else RESULTS
    return pd.concat([pd.read_csv(os.path.join(folder, f'{name}_{d}.csv')).assign(design=NAME[d]) for d in NAME],
                     ignore_index=True)


def wave(r):
    return 'none' if r.waveHeight == 0 else f'{r.waveHeight:g} m / {r.wavePeriod:g} s, {r.waveDirection:g}°'


def current(r):
    return 'none' if r.currentSpeed == 0 else f'{r.currentSpeed * 100:g} cm/s, {r.currentDirection:g}°'


def change(a, b):
    return (100 * (a / b - 1)).round(2) + 0.0   # + 0.0 turns -0.0 into 0.0


def conditions(s):
    return {'Design': s.design, 'Water depth (m)': s.waterDepth, 'Submergence': s.submergence,
            'Current': s.apply(current, axis=1), 'Wave': s.apply(wave, axis=1)}


def variantTable(s):
    return pd.DataFrame({**conditions(s), 'Variant': s.variant,
                         'Base max (te-f)': (s.baseMaxTension / 1000).round(2),
                         'Variant max (te-f)': (s.maxTension / 1000).round(2),
                         'Change in max (%)': change(s.maxTension, s.baseMaxTension),
                         'Change in mean (%)': change(s.meanTension, s.baseMeanTension)})


def tableS2():
    rm = pd.concat([pd.read_csv(os.path.join(HERE, '..', '..', 'runMatrix', f'runMatrix_{d}.csv')) for d in NAME])
    s = load('settling').merge(rm[['runId', 'simulationDuration']], on='runId')
    return pd.DataFrame({'Run': s.runId, **conditions(s), 'Run length (s)': s.simulationDuration.astype(int),
                         'Change in mean (%)': s.meanChange.round(2) + 0.0,
                         'Change in max (%)': s.maxChange.round(2) + 0.0})


def tableS3():
    t = load('tension')
    t = t[(t.waterDepth == 35) & (t.submergence == 'surface') & t.design.isin(['Gen-Sbs', 'Gen-Dbs'])]
    c = pd.read_csv(os.path.join(RESULTS, 'currentsOnly.csv'))
    c = c[c.currentSpeed == 0.5].assign(design=lambda x: x.design.map(NAME))
    currentOnly = c.set_index(['design', 'currentDirection']).maxTension
    waveOnly = t[t.currentSpeed == 0].set_index(['design', 'waveHeight', 'waveDirection']).maxTension
    comb = t[(t.currentSpeed == 0.5) & (t.waveHeight > 0)].copy()
    comb['co'] = [currentOnly[d, cd] for d, cd in zip(comb.design, comb.currentDirection)]
    comb['wo'] = [waveOnly[d, h, wd] for d, h, wd in zip(comb.design, comb.waveHeight, comb.waveDirection)]
    return pd.DataFrame({'Design': comb.design, 'Wave': [f'{h:g} m / {p:g} s' for h, p in zip(comb.waveHeight, comb.wavePeriod)],
                         'Current direction (°)': comb.currentDirection, 'Wave direction (°)': comb.waveDirection,
                         'Combined max (te-f)': (comb.maxTension / 1000).round(2),
                         'Currents-only max (te-f)': (comb.co / 1000).round(2),
                         'Waves-only max (te-f)': (comb.wo / 1000).round(2),
                         'Ratio': (comb.maxTension / comb[['co', 'wo']].max(axis=1)).round(2)})


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    sens = load('tension', sensitivity=True)
    tables = {'tableS1': variantTable(sens[sens.series.isin(['timestep', 'segmentLength'])]),
              'tableS2': tableS2(),
              'tableS3': tableS3(),
              'tableS4': variantTable(sens[sens.series.isin(['compliance', 'scope'])])}
    for name, df in tables.items():
        df.to_csv(os.path.join(OUT, f'{name}.csv'), index=False, encoding='utf-8-sig')
        print(f'{name}: {len(df)} rows')
