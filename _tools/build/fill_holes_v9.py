"""fill_holes_v9.py - fill missing-triangle holes on the joined Moneybags mesh (v8 -> v9).

blender -b <rig_v8.blend> --python fill_holes_v9.py -- <out.blend> <out.vrm> <report.json>

Rule: each open boundary loop is classed by its centre. Loops in the FACE FRONT band
(y < -0.10 and 0.95 < z < 1.45: eye rims, mouth, chin front) are kept open as intended openings.
All other open loops are capped with bmesh.ops.holes_fill (no vertices added or moved).
No vertex positions, UVs, weights or shape keys change; only faces are added.
"""
import bpy, bmesh, sys, json
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]

obj = bpy.data.objects['Moneybags']
bm = bmesh.new(); bm.from_mesh(obj.data)
bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()

open_e = [e for e in bm.edges if len(e.link_faces) == 1]
parent = {}
def find(a):
    while parent.setdefault(a, a) != a: a = parent[a]
    return a
for e in open_e:
    parent[find(e.verts[0].index)] = find(e.verts[1].index)
groups = {}
for e in open_e: groups.setdefault(find(e.verts[0].index), []).append(e)

keep, fill = [], []
for k, es in groups.items():
    vs = {v for e in es for v in e.verts}
    c = sum((v.co for v in vs), Vector()) / len(vs)
    rec = {'edges': len(es), 'centre': [round(x, 3) for x in c]}
    if c.y < -0.10 and 0.95 < c.z < 1.45:
        keep.append(rec)
    else:
        fill.append((es, rec))

filled_edges = []
for es, rec in fill:
    before = len(bm.faces)
    res = bmesh.ops.holes_fill(bm, edges=es, sides=0)
    rec['new_faces'] = len(bm.faces) - before
    filled_edges.append(rec)

bm.normal_update()
bm.to_mesh(obj.data); bm.free()

report = {'open_edges_before': len(open_e), 'loops': len(groups),
          'kept_open_face_front': keep, 'filled_loops': len(fill),
          'new_faces_total': sum(r['new_faces'] for r in filled_edges), 'filled': filled_edges}
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
print('FILL_REPORT', json.dumps({k: v for k, v in report.items() if k not in ('filled', 'kept_open_face_front')}), 'kept', len(keep))

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
