# OrcaFlex models and analysis: designing mussel longlines for exposed sites

This repository holds the OrcaFlex models, analysis scripts, results tables and figure scripts behind two papers:

- Smeaton, M., Buck, B. H., Scott, N. and Heasman, K. *Designing mussel longlines for exposed sites. Part 1: How
  orientation, water depth, submergence and system design control peak mooring loads.* Frontiers (in press).
- Smeaton, M., Buck, B. H., Scott, N. and Heasman, K. *Designing mussel longlines for exposed sites. Part 2: Beyond
  peak load – sea space and cyclic mooring loads.* Frontiers (submitted).

Every simulation in both papers can be rebuilt from the model files here. The simulation output (.sim files,
about 150 GB) is not stored. The steps below go from the model files to the figures and tables.

```
models/      OrcaFlex model of each design (base.yml) and one variation file per run (runs/<runId>.yml)
runMatrix/   one row per run: design, conditions, run length, analysis end times, provenance
analysis/    run the simulations, then extract tensions, swept volumes, cyclic loads, tidal results
results/     the results tables used in the papers (CSV)
plotting/    figure and table scripts, part1/ and part2/ (Python and MATLAB)
data/        measured dropper properties; source data for Part 2 Figure 5
```

## The four designs

| Code | Name in the papers | Base model(s) |
|---|---|---|
| `gensbs` | Gen-Sbs, generalised single backbone system | `base.yml` (surface), `base_5mbsl_10mbsl.yml` (submerged) |
| `gendbs` | Gen-Dbs, generalised double backbone system | `base.yml`, `base_5mbsl_10mbsl.yml` |
| `offsbs` | Off-Sbs, offshore-adapted single backbone system | `base.yml` |
| `offdbs` | Off-Dbs, offshore-adapted double backbone system | `base.yml` |

Run IDs are `<design>_<nnn>`. Each run's `.yml` is an OrcaFlex variation file: it names its base model and sets
only what changes (water depth, current, waves, line start positions, stage lengths).

## Requirements

- **OrcaFlex** with a licence, for running simulations and for any script that reads `.sim` files or runs
  statics. The results were extracted with OrcaFlex 11.3g. Its Python interface (OrcFxAPI) is installed with the environment below.
- **Python 3.11 or later**, managed with [uv](https://docs.astral.sh/uv/). From the repository root:
  ```
  uv sync
  ```
  installs numpy, pandas, scipy, matplotlib, pillow and OrcFxAPI into `.venv`. Run scripts with `uv run python ...`.
- **MATLAB** (R2026b was used) for the Part 1 Figures 6, 8–11 and S3 and Part 2 Figure 5.

## From model files to figures

### 1. Run the simulations

```
uv run python analysis/runSimulations.py                    # all runs
uv run python analysis/runSimulations.py gendbs             # one design
uv run python analysis/runSimulations.py gensbs_054 gendbs_118   # named runs
```

Simulations are written to `SIM_DIR/<design>/<runId>.sim`. `SIM_DIR` is set in `analysis/common.py`; to use
another folder without editing the code, set the environment variable `LONGLINE_SIM_DIR`. Runs that exist already
are skipped. `NUM_PROCESSES` in `common.py` sets how many runs go at once (one OrcaFlex thread each).

### 2. Extract the results

Run these from the repository root after the simulations. Each writes to `results/` and overwrites the
committed tables.

| Script | Paper | Output |
|---|---|---|
| `analysis/tension.py` | Part 1 | `tension_<design>.csv`, `sensitivity/tension_<design>.csv`: peak and mean warp tension |
| `analysis/settling.py` | Part 1 | `settling_<design>.csv`, `sensitivity/settling_<design>.csv`: settling test |
| `analysis/currentsOnly.py` | Part 1 | `currentsOnly.csv`: warp tension under current alone (statics from the model files; no simulations needed) |
| `analysis/sweptVolume.py` | Part 2 | `sweptVolume_<design>.csv`: swept volume, mean backbone depth, envelope shape |
| `analysis/cyclicLoading.py` | Part 2 | `cyclicLoading_<design>.csv`: rainflow counts, cyclic tension range, damage, slack |
| `analysis/backboneDepth.py` | Part 2 | `backboneDepth_<design>.csv`: backbone depth at mid-span and ends |
| `analysis/analysisSettings.py` | Part 2 | `sensitivity/analysisSettings.csv`: swept volume and cyclic range under other analysis settings (for Table S3) |
| `analysis/tidal.py` | Part 2 | `sensitivity/tidalReversal.csv`, `sensitivity/tidalEnvelope.csv`, `sensitivity/tidalEnvelope/*.npz` |

`tidal.py` uses `cyclicLoading.py` and `sweptVolume.py`, so run it after them.

### 3. Draw the figures and tables

Python scripts write to `plotting/part<n>/output/`, for example `uv run python plotting/part2/fig07_sweptVolume.py`.
MATLAB scripts are run from their own folder (`cd plotting/part1`, then `fig06_currentsAndWaves`). From a
terminal, `matlab -batch "cd('plotting/part1'); fig06_currentsAndWaves; exit"`; the explicit `exit` avoids
MATLAB hanging on shutdown after it exports figures in batch mode.

**Part 1**

| Item | Script | Needs |
|---|---|---|
| Figures 1–5 | schematics, no script | |
| Figure 6 | `fig06_currentsAndWaves.m` | results |
| Figure 7 | `fig07_polarTensions.py` | results |
| Figures 8, 9 | `fig08_fig09_waterDepth.m` | results |
| Figure 10 | `fig10_submergence.m` | results |
| Figure 11 | `fig11_fourDesigns.m` | results |
| Figure S1 | `figS1_timeSeries.py` | `gensbs_054.sim` |
| Figure S2 | `figS2_stillWater.py` | OrcaFlex (runs statics, slow; cached in `output/figS2_stillWater.npz`) |
| Figure S3 | `figS3_submergenceModerateSea.m` | results |
| Tables S1–S4 | `tablesS1_S4.py` | results |

**Part 2**

| Item | Script | Needs |
|---|---|---|
| Figures 1–4 | schematics, no script | |
| Figure 5 | `fig05_sweptVolume.m` | `data/fig05_sweptVolume/` |
| Figure 6 | `fig06_meanDepth.py` | results |
| Figure 7 | `fig07_sweptVolume.py` | results |
| Figures 8, 9 | `fig08_fig09_pairs.py` | results |
| Figure 10 | `fig10_polarOrientation.py` | results |
| Figure 11, Figure S3 | `fig11_figS3_tidalCyclic.py` | results |
| Figure 12 | `fig12_spaceVsCyclic.py` | results |
| Figure 13, Table S2 | `fig13_levers.py` (prints the Table S2 values) | results |
| Table 2 | `table2_medians.py` | results |
| Figure S1, Figure S6 | `figS6_figS1_slack.py` | results |
| Figure S2 | Part 1 Figure S2 (same figure) | |
| Figure S4 | `figS4_tidalVolume.py` | results |
| Figure S5 | `figS5_tidalEnvelope.py` | results |
| Figure S7 | `figS7_backboneDepth.py` | results |
| Table S3 | `tableS3_analysisSettings.py` | results (`analysisSettings.csv`, from `analysis/analysisSettings.py`) |

Every figure can be redrawn from the committed `results/` without the simulations, except Part 1 Figures S1
and S2.

## The run matrix

`runMatrix/runMatrix_<design>.csv` has one row per run:

| Column | Meaning |
|---|---|
| `runId` | run ID; the model file is `models/<design>/runs/<runId>.yml` |
| `series` | `main` (the run grid in the papers) or a sensitivity series: `timestep`, `segmentLength`, `opposingCurrent`, `moderateSea`, `scope`, `dropper`, `compliance`, `tidalReversal` |
| `variant` | what the sensitivity run changes |
| `waterDepth` (m), `submergence`, `currentSpeed` (m/s), `currentDirection` (deg), `waveHeight` (m), `wavePeriod` (s), `waveDirection` (deg) | conditions; directions are where the current or waves go, 0 deg along the backbone |
| `simulationDuration` | simulated time after the 120 s build-up (s) |
| `baseFile` | base model of the variation file |
| `derivedFrom` | for a sensitivity run, the run it changes (its "base run") |
| `oldId` | name of the run in the original batch files |
| `part1End`, `part2End` | end of the analysis window in Part 1 and in Part 2 (s); empty when the run is not in that paper |

## Analysis windows

Both papers analyse the final 100 s of a run, trimmed to whole wave periods (96 s for the 12 s waves). A run is
long enough when it passes the settling test in `settling.py`. Runs that had not settled were extended in 300 s
steps, and the stage list in each `.yml` gives the final length.

Some runs were extended after the Part 1 results were final, while Part 2 was being revised. Part 1 used the
earlier end and Part 2 the later one, so the window ends at `part1End` in `tension.py` and `settling.py`
and at `part2End` in the Part 2 scripts. Extending a run continues it, so the Part 1 window is unchanged in
the longer simulation.

Ten Gen-Dbs waves-only runs (`gendbs_029` to `gendbs_044`) were stopped by hand part-way through an 1800 s
stage (between 1516 and 1783 s). They were analysed where they stopped, which is the `part1End` and `part2End`
recorded for them. A rerun from the `.yml` goes on to 1800 s, and the scripts still end the window at the
recorded time.

## Tidal reversal (Part 2)

The flood runs are `<design>_901` to `<design>_908` (series `tidalReversal`). Each is the ebb run named in
`derivedFrom` with the current turned through 180 deg, at 50 m water depth, 5 mbsl, 7 m / 12 s waves and
50 cm/s current. With waves at 90 deg and current at 0 deg (or waves at 0 deg and current at 90 deg) the
flood is a mirror image of the ebb, so it is not run separately. `analysis/tidal.py` explains how the envelope
over a tide is measured.

## How well the results reproduce

On 30 December 2026 every analysis script was rerun on the final simulation files and compared with the
committed tables, and every figure was redrawn and compared with the submitted figures.

- **Part 2 results** (`cyclicLoading`, `sweptVolume`, `backboneDepth`, `analysisSettings`): identical for every run.
- **Part 1 results** (`tension`, `settling`): identical for all main runs, with these exceptions:
  - five Off-Dbs runs (`offdbs_004`, `009`, `021`, `042`, `047`) were rerun after the analysis, and their peak and
    mean tensions differ by less than 0.05%;
  - the settling percentages of those five runs differ by more, because each is a small difference of two windows;
  - a few runs extended after Part 1 differ in the fourth significant figure of a slack-warp mean tension;
  - `offdbs_401` and `offdbs_402` differ by less than 0.01%.
  The scope and compliance runs are the exception (see below).
- **Tidal reversal** (`tidal.py`): `tidalEnvelope.csv` reproduces in full. `tidalReversal.csv` reproduces except:
  - the Off-Sbs and Off-Dbs ebb on the 135 deg axis, within 0.05% (see below);
  - two planar ebb runs (Gen-Dbs and Off-Dbs, current and waves at 0 deg), which show their small swept volume
    (6.6 and 18.2 m³) where the committed table has 0. Planar runs (under 25 m³) are plotted as zero either way.
- **Figures**: every Python figure redrawn from `results/` matches the submitted figure to within 0.4% of its
  pixels (text and line edges shift by a pixel between matplotlib versions). The MATLAB figures match to
  within 0.06% (Part 1 Figures 6, 10, 11 and S3 pixel for pixel).
- **Tables**: Part 1 Tables S1–S4 and Part 2 Tables 2, S2 and S3 are produced by the scripts listed above, and their
  values match the papers.

Rerunning a simulation from its `.yml` can give results that differ from the archived run by up to about
0.05% in tension, because of floating-point differences between runs.

### Runs that must be rerun to reproduce their results

The simulations of the scope tests (`gensbs_601`–`606`, `offsbs_601`–`606`) and the compliance tests
(`gensbs_801`–`818`) were not kept, only their results. The `.yml` files are complete, so
`runSimulations.py` rebuilds them; until that is done, `tension.py` and `settling.py` give wrong values for
these runs.

### Known differences from the papers

- `offsbs_401` and `offdbs_401` (current at 135 deg, the ebb of the 135/315 deg tidal axis) each exist as two
  600 s runs of the same case with the same inputs. The run used in Part 1, which the repository keeps, came
  from the 300 s settling extensions; the run used for the Part 2 tidal analysis was run in a later batch. The two are
  identical up to 300 s and drift apart slightly after that, by up to 0.2% (Off-Sbs) and 0.4% (Off-Dbs) in
  warp tension. `tidal.py` therefore reproduces the 135 deg rows of the tidal table only to within these margins.
- Part 2 Figure 5 shows how the swept volume is built. Its point clouds and envelopes
  (`data/fig05_sweptVolume/`) come from an earlier, 300 s analysis of `gensbs_025` to `gensbs_027` (see the
  README there), not from the final analysis window.
- In runs logged every 0.1 s (for example `gendbs_004` to `gendbs_006`), the 0.25 s subsampling in `sweptVolume.py` takes every
  third sample (0.3 s), because the sample spacing is read from the first two samples of the log. The papers
  used this setting, and the code keeps it.

## Licence

To be confirmed.

## Contact

Malcolm Smeaton, Buoyancy Limited, New Zealand.
