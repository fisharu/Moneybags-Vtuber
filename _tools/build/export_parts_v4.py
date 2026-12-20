"""export_parts_v4.py - parts.json with the eyeball repair (reproducible port of the v4 kernel build).

    python export_parts_v4.py <model.edb> <out.json>

All parts use ps2_edb.extract_mesh (restart on flag&5==5, skip ADC). Eyeball parts
(EYEBALLS) are replaced by a planar Delaunay triangulation of the raw 17-vertex block, with
per-vertex UVs from the strip entries, wound to face the character front (source -Z).
See STRIP_DECODE_NOTES.md.
"""
import collections
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'extract'))
import ps2_edb  # noqa: E402

EYEBALLS = (0x23690, 0x25ee0)


def delaunay(P):
    """Bowyer-Watson on 2D points (list of (x,y)); returns index triples."""
    n = len(P)
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    M = 1e4 * max(1.0, max(xs) - min(xs), max(ys) - min(ys))
    cx0, cy0 = sum(xs) / n, sum(ys) / n
    pts = list(P) + [(cx0 - M, cy0 - M), (cx0 + M, cy0 - M), (cx0, cy0 + M)]

    def circ(t):
        (ax, ay), (bx, by), (cx, cy) = [pts[i] for i in t]
        d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
        uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
        return ux, uy, (ax - ux) ** 2 + (ay - uy) ** 2

    T = [(n, n + 1, n + 2)]
    for i in range(n):
        bad = []
        for t in T:
            ux, uy, r2 = circ(t)
            if (pts[i][0] - ux) ** 2 + (pts[i][1] - uy) ** 2 < r2 * (1 - 1e-12):
                bad.append(t)
        edges = collections.Counter()
        for t in bad:
            for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                edges[tuple(sorted(e))] += 1
        T = [t for t in T if t not in bad] + [(e[0], e[1], i) for e, c in edges.items() if c == 1]
    return [t for t in T if max(t) < n]


def plane_basis(V):
    """Orthonormal basis (u, v) spanning the best-fit plane, via power iteration (no numpy)."""
    n = len(V)
    c = [sum(v[k] for v in V) / n for k in range(3)]
    D = [[v[k] - c[k] for k in range(3)] for v in V]
    C = [[sum(d[i] * d[j] for d in D) for j in range(3)] for i in range(3)]

    def top(C, ortho=()):
        x = [1.0, 0.7, 0.3]
        for _ in range(200):
            y = [sum(C[i][j] * x[j] for j in range(3)) for i in range(3)]
            for o in ortho:
                dp = sum(y[i] * o[i] for i in range(3))
                y = [y[i] - dp * o[i] for i in range(3)]
            m = sum(a * a for a in y) ** .5
            x = [a / m for a in y]
        return x
    u = top(C)
    v = top(C, (u,))
    return c, u, v


def eyeball(ed, a, mat):
    h = ed.mesh_header(a)
    b = ed.b
    verts = [list(struct.unpack_from('<fff', b, h['vert_ptr'] + 16 * i)) for i in range(h['vcount'])]
    uv = {}
    p = h['strip_ptr']
    for _ in range(h['tcount']):
        n = struct.unpack_from('<H', b, p)[0]
        p += 16
        for _k in range(n + 2):
            u, v = struct.unpack_from('<ff', b, p)
            w = struct.unpack_from('<H', b, p + 8)[0]
            uv.setdefault(w & 0x3ff, (u, v))
            p += 16
    c, u, v = plane_basis(verts)
    P = [(sum((x[k] - c[k]) * u[k] for k in range(3)), sum((x[k] - c[k]) * v[k] for k in range(3))) for x in verts]
    uvs, faces = [], []
    for t in delaunay(P):
        a_, b_, c_ = [verts[i] for i in t]
        e1 = [b_[k] - a_[k] for k in range(3)]
        e2 = [c_[k] - a_[k] for k in range(3)]
        nz = e1[0] * e2[1] - e1[1] * e2[0]
        if nz > 0:          # normal +Z = facing away; character front is -Z
            t = (t[0], t[2], t[1])
        cc = []
        for i in t:
            uvs.append(list(uv[i]))
            cc.append(len(uvs) - 1)
        faces.append([*t, *cc, mat])
    return verts, uvs, faces


def main(edb_path, out_path):
    ed = ps2_edb.EDB(edb_path)
    parts = []
    for it in ed.iter_meshes():
        a = it['address']
        m = ed.extract_mesh(a)
        if a in EYEBALLS:
            mat = m['faces'][0][6]
            verts, uvs, faces = eyeball(ed, a, mat)
            src_index = []
        else:
            verts = [list(v) for v in m['verts']]
            uvs = [list(u) for u in m['uvs']]
            faces = [list(f) for f in m['faces']]
            src_index = list(m['src_index'])
        parts.append(dict(addr=a, path=it['path'], texlist=m['texlist'], verts=verts, uvs=uvs,
                          faces=faces, src_index=src_index))
        print('0x%x' % a, len(verts), 'v', len(faces), 'f', '(delaunay)' if a in EYEBALLS else '')
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, 'w') as fh:
        json.dump(dict(edb=os.path.basename(edb_path), parts=parts), fh)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
