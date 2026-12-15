import os
import glob
import pandas as pd
import OrcFxAPI as orca

# ====== CONFIGURATION ======
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIM_DIR = r"D:/orcaflex_longlines_2026_sims"   # <design>/<runId>.sim, written by runSimulations.py
DESIGNS = ['gensbs', 'gendbs', 'offsbs', 'offdbs']
NUM_PROCESSES = 8
# ===========================

PARAMS = ['waterDepth', 'submergence', 'currentSpeed', 'currentDirection', 'waveHeight', 'wavePeriod',
          'waveDirection']


def runMatrix(design):
    return pd.read_csv(os.path.join(REPO, 'runMatrix', f'runMatrix_{design}.csv'))


def simFiles(design):
    return sorted(glob.glob(os.path.join(SIM_DIR, design, '*.sim')))


def loadSim(sim_file):
    model = orca.Model()
    model.threadCount = 1   # one OrcaFlex thread per worker process
    model.LoadSimulation(sim_file)
    return model


def getWarps(model):
    """The two anchor warps (named warpAnchor2Bridle* or warpAnchor2BB* depending on the design)."""
    warp1 = warp2 = None
    for obj in model.objects:
        if not isinstance(obj, orca.OrcaFlexLineObject):
            continue
        if 'warpAnchor2Bridle1' in obj.Name or 'warpAnchor2BB1' in obj.Name:
            warp1 = obj
        if 'warpAnchor2Bridle2' in obj.Name or 'warpAnchor2BB2' in obj.Name:
            warp2 = obj
    return warp1, warp2


def saveResults(design, rows, name, sensitivity=False):
    """Join results to the run matrix and write results/<name>_<design>.csv (main runs) and, if
    sensitivity is True, results/sensitivity/<name>_<design>.csv (all other series)."""
    res = pd.DataFrame(rows)
    rm = runMatrix(design)
    df = rm.merge(res, on='runId', how='inner').sort_values('runId')
    metrics = [c for c in res.columns if c != 'runId']
    main = df[df.series == 'main'].dropna(axis=1, how='all')   # base* columns apply to sensitivity rows only
    if len(main):
        main[['runId'] + PARAMS + [m for m in metrics if m in main]].to_csv(os.path.join(REPO, 'results', f'{name}_{design}.csv'), index=False)
    sens = df[df.series != 'main']
    if sensitivity and len(sens):
        os.makedirs(os.path.join(REPO, 'results', 'sensitivity'), exist_ok=True)
        cols = ['runId', 'series', 'variant', 'derivedFrom'] + PARAMS + metrics
        sens[cols].to_csv(os.path.join(REPO, 'results', 'sensitivity', f'{name}_{design}.csv'), index=False)
    print(f'{design}: {len(main)} main and {len(sens) if sensitivity else 0} sensitivity rows written')
