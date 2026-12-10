"""Submerged mass and diameter of the measured droppers (Maclab farm, 20 Feb 2026).

Each dropper was hung from a scale underwater, read every 0.5 s for 10 s, and its
half length and circumference (lower/upper estimate) measured.
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))

w = pd.read_csv(os.path.join(HERE, 'scaleReadings_kg.csv')).drop(columns='time_s')
d = pd.read_csv(os.path.join(HERE, 'dimensions.csv')).set_index('dropper')

d['medianWeight_kg'] = w.median().values
d['meanWeight_kg'] = w.mean().values
d['length_m'] = 2 * d.halfLength_m
d['diameter_cm'] = (d.circumferenceLow_cm + d.circumferenceHigh_cm) / 2 / np.pi
d['submergedMass_kgm'] = d.medianWeight_kg / d.length_m

print(d.round(3).to_string())
print(f"\nmean diameter {d.diameter_cm.mean():.2f} cm, "
      f"median submerged mass {d.submergedMass_kgm.median():.3f} kg/m, "
      f"mean {d.submergedMass_kgm.mean():.3f} kg/m")
