"""Load the J-11 / J-11A game OBJ (PLAAF Aircraft Pack j-11.obj = j-11a.obj, identical md5; read-only, staged) into
numpy: {name: (V meters game frame x right y up z fwd, F)}."""
import numpy as np
U = 67.2
SRC = '/mnt/user-data/uploads/1286220/3812111085/assets/models/aircraft/j-11/j-11.obj'

def load(path=SRC):
    V, objs, cur = [], {}, None
    for line in open(path, encoding='utf-8', errors='replace'):
        if line.startswith('v '):
            V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith('o ') or line.startswith('g '):
            cur = line[2:].strip(); objs.setdefault(cur, [])
        elif line.startswith('f '):
            ix = [int(t.split('/')[0]) for t in line.split()[1:]]
            ix = [i - 1 if i > 0 else len(V) + i for i in ix]
            for j in range(1, len(ix) - 1):
                objs[cur].append((ix[0], ix[j], ix[j + 1]))
    V = np.asarray(V) * U
    out = {}
    for k, f in objs.items():
        if not f: continue
        f = np.asarray(f)
        used = np.unique(f); remap = np.full(len(V), -1); remap[used] = np.arange(len(used))
        out[k] = (V[used], remap[f])
    return out
