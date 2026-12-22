import numpy as np
def slice_x(V, F, x0):
    """Intersect triangles with plane x=x0 -> list of segments [(p,q)] in (z,y)."""
    T = V[F]; d = T[:, :, 0] - x0
    segs = []
    for t, dd in zip(T, d):
        s = np.sign(dd)
        if (s > 0).all() or (s < 0).all(): continue
        pts = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]; da, db = dd[i], dd[(i + 1) % 3]
            if (da > 0) != (db > 0) and da != db:
                u = da / (da - db); p = a + u * (b - a); pts.append((p[2], p[1]))
        if len(pts) == 2: segs.append(pts)
    return segs
