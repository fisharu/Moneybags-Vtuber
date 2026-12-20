"""export_parts.py - dump every rigid mesh part of an EDB to JSON (no welding, no culling).

    python export_parts.py <model.edb> <out.json>

Each part keeps its own vertices, per-corner UVs and faces, so the Blender build can keep
the game's part structure (head, eyes, brows, arms, body, hat ...) as separate meshes.
Stdlib only; uses _tools/extract/ps2_edb.py.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'extract'))
import ps2_edb  # noqa: E402


def main(edb_path, out_path):
    ed = ps2_edb.EDB(edb_path)
    parts = []
    for it in ed.iter_meshes():
        a = it['address']
        m = ed.extract_mesh(a)
        parts.append(dict(
            addr=a,
            path=it['path'],
            texlist=m['texlist'],
            verts=[list(v) for v in m['verts']],
            uvs=[list(u) for u in m['uvs']],
            # (v0,v1,v2, uv0,uv1,uv2, mat)
            faces=[list(f) for f in m['faces']],
            src_index=list(m['src_index']),
        ))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, 'w') as fh:
        json.dump(dict(edb=os.path.basename(edb_path), parts=parts), fh)
    for p in parts:
        print('0x%x' % p['addr'], p['path'], len(p['verts']), 'v', len(p['faces']), 'f')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
