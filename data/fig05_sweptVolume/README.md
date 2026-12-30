# Data for Part 2 Figure 5

Backbone point clouds and alpha-shape envelopes behind Part 2 Figure 5 (construction of the swept volume),
read by `plotting/part2/fig05_sweptVolume.m`.

| File (original batch name) | Run | Waves (no current) |
|---|---|---|
| `singleReRun_73_..._0.0deg.sim_alpha_shape.mat` | `gensbs_025` | 7 m, 12 s, 0° |
| `singleReRun_74_..._45.0deg.sim_alpha_shape.mat` | `gensbs_026` | 7 m, 12 s, 45° |
| `singleReRun_75_..._90.0deg.sim_alpha_shape.mat` | `gensbs_027` | 7 m, 12 s, 90° |

Each file holds `all_points` (backbone node positions in m: 100 points along the backbone at 121 times,
every 2.5 s), `initial_position` (static backbone) and the alpha shape (`vertices`, zero-based `faces`,
alpha = 0.1).

The files were made in September 2026 from the first 300 s after build-up, before the runs were extended
and before the analysis window was fixed at the final whole wave periods. The figure only shows how the
envelope is built. The swept volumes reported in Part 2 come from `analysis/sweptVolume.py`
(`results/sweptVolume_gensbs.csv`).
