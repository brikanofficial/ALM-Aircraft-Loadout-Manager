"""Measure the J-11 wing underside along the chord at W1S5 / W1S6 (x = +4.367 / -4.436 m) -> wing_contour.json
(same format as pyl_j11b/wing_contour.json: s = meters forward of the station, dy = underside height above the
underside point directly over the station)."""
import sys, json, pickle
sys.path.insert(0, '/home/claude/models/pyl_j11/scripts'); sys.path.insert(0, '/home/claude/models/pyl_j11b/scripts')
import numpy as np
import airframe, slice as SL
A = airframe.load()
pickle.dump(A, open('/home/claude/models/pyl_j11/wip/airframe.pkl', 'wb'))
V, F = A['hull']
ST_Z, ST_Y = -2.1157, -0.3203
res = {}
for x0 in (4.367, -4.436):
    segs = SL.slice_x(V, F, x0)
    pts = np.array([p for s in segs for p in s])      # (z, y)
    lo = []
    zs = np.arange(pts[:, 0].min() + 0.002, pts[:, 0].max() - 0.002, 0.01)
    for z in zs:
        ys = []
        for (a, b) in segs:
            if (a[0] - z) * (b[0] - z) <= 0 and a[0] != b[0]:
                u = (z - a[0]) / (b[0] - a[0]); ys.append(a[1] + u * (b[1] - a[1]))
        ys = [y for y in ys if y > ST_Y - 0.05]
        if len(ys) >= 2:
            lo.append((z, min(ys), max(ys)))
    lo = np.array(lo)
    res[x0] = lo
    print('x', x0, 'LE z %.3f TE z %.3f' % (lo[:, 0].max(), lo[:, 0].min()), 'chord %.3f' % (lo[:, 0].max() - lo[:, 0].min()))
    for z in (-3.6, -3.0, -2.5, -2.1157, -1.5, -1.0, -0.6):
        i = np.argmin(abs(lo[:, 0] - z)); print('   z %.3f underside %.4f top %.4f' % (lo[i, 0], lo[i, 1], lo[i, 2]))
lo = res[4.367]
yst = float(np.interp(ST_Z, lo[:, 0], lo[:, 1]))
s = (lo[:, 0] - ST_Z); dy = lo[:, 1] - yst
o = np.argsort(s)
le_s = float(lo[:, 0].max() - ST_Z); te_s = float(lo[:, 0].min() - ST_Z)
json.dump({'z_station': ST_Z, 'y_station_underside': yst, 's': [round(float(v), 4) for v in s[o]],
           'dy': [round(float(v), 5) for v in dy[o]], 'le_s': le_s, 'te_s': te_s, 'station_y': ST_Y},
          open('/home/claude/models/pyl_j11/wing_contour.json', 'w'))
print('underside at station y %.4f, station y %.4f -> %.3f m below the wing; LE %.3f TE %.3f (s)' % (yst, ST_Y, yst - ST_Y, le_s, te_s))
