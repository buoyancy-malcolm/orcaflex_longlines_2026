"""Table 2: median swept volume, peak warp tension and cyclic tension range of the four designs at 50 m water
depth (storm sea: 7 m / 12 s waves, 50 cm/s current), pooled over 5 and 10 mbsl. Volume medians leave out
planar runs. Writes output/table2.csv and prints the table."""
import os
import pandas as pd
from common import load, storm, ORDER

if __name__ == '__main__':
    w = storm(load())
    w = w[w.waterDepth == 50]
    rows = []
    for d in ORDER:
        g = w[w.design == d]
        v = g[g.sweptVolume > 0]
        rows.append(dict(design=d, sweptVolume_m3=round(v.sweptVolume.median()), peakTension_tef=round(g.peak.median(), 2),
                         cyclicRange_tef=round(g.range.median(), 2), nVolume=len(v), nTension=len(g)))
    t = pd.DataFrame(rows)
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output'), exist_ok=True)
    t.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'table2.csv'), index=False)
    print(t.to_string(index=False))
