"""fill_holes_v10.py - fill missing-triangle holes on the joined Moneybags mesh (v8 -> v10).

blender -b <rig_v8.blend> --python fill_holes_v10.py -- <out.blend> <out.vrm> <report.json>

v10 keep-open rule (tighter than v9): a loop stays open only if it is a face-front opening:
  - eye rim:  |x| in [0.04, 0.07], 1.18 < z < 1.30, y < -0.10, radius < 0.05
  - mouth/chin midline: |x| < 0.03, y < -0.10, 1.03 < z < 1.30
  - small lower-lid/corner loops near the eye (|x| < 0.07, 1.18 < z < 1.33, y < -0.10)
Everything else (cheek, brow, side of head, arms, torso, hands) is capped with bmesh.ops.holes_fill.
v9 kept the whole band y<-0.10, 0.95<z<1.45 open, which left cheek/brow triangles missing.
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

def is_face_opening(c, r):
    if c.y >= -0.10: return False
    if 0.04 <= abs(c.x) <= 0.07 and 1.18 < c.z < 1.30 and r < 0.05: return True   # eye rim
    if abs(c.x) < 0.03 and 1.03 < c.z < 1.30: return True                          # mouth / chin midline
    if abs(c.x) < 0.07 and 1.18 < c.z < 1.33: return True                          # lid corner
    return False

keep, fill = [], []
for k, es in groups.items():
    vs = {v for e in es for v in e.verts}
    c = sum((v.co for v in vs), Vector()) / len(vs)
    r = max((v.co - c).length for v in vs)
    rec = {'edges': len(es), 'centre': [round(x, 3) for x in c], 'radius': round(r, 3)}
    if is_face_opening(c, r): keep.append(rec)
    else: fill.append((es, rec))

for es, rec in fill:
    before = len(bm.faces)
    bmesh.ops.holes_fill(bm, edges=es, sides=0)
    rec['new_faces'] = len(bm.faces) - before

bm.normal_update()
bm.to_mesh(obj.data); bm.free()

report = {'open_edges_before': len(open_e), 'loops': len(groups),
          'kept_open': keep, 'filled_loops': len(fill),
          'new_faces_total': sum(r['new_faces'] for _, r in fill), 'filled': [r for _, r in fill]}
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
print('FILL10', json.dumps({k: v for k, v in report.items() if k not in ('filled', 'kept_open')}), 'kept', len(keep))

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
