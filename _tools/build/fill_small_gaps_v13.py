"""fill_small_gaps_v13.py - fill the remaining non-opening boundaries on v12 (v12 -> v13).

blender -b <rig_v12.blend> --python fill_small_gaps_v13.py -- <out.blend> <out.vrm> <report.json>

Keeps open only the intended face openings (eye rims, lid corners, mouth-edge loops at
|x|<0.07 and 1.18<z<1.33 or with |x|<0.03). Fills every other remaining boundary loop with
bmesh.ops.holes_fill. Adds faces only; no vertices move.
"""
import bpy, bmesh, sys, json
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]

obj = bpy.data.objects['Moneybags']
bm = bmesh.new(); bm.from_mesh(obj.data)
bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
open_e = [e for e in bm.edges if len(e.link_faces) == 1]
par = {}
def find(a):
    while par.setdefault(a, a) != a: a = par[a]
    return a
for e in open_e: par[find(e.verts[0].index)] = find(e.verts[1].index)
groups = {}
for e in open_e: groups.setdefault(find(e.verts[0].index), []).append(e)

def is_opening(c, r):
    if c.y >= -0.10: return False
    if 0.04 <= abs(c.x) <= 0.07 and 1.18 < c.z < 1.30 and r < 0.05: return True
    if abs(c.x) < 0.07 and 1.18 < c.z < 1.33: return True
    if abs(c.x) < 0.03 and 1.03 < c.z < 1.30: return True
    return False

kept, filled = [], []
for es in groups.values():
    vs = {v for e in es for v in e.verts}
    c = sum((v.co for v in vs), Vector()) / len(vs)
    r = max((v.co - c).length for v in vs)
    rec = {'edges': len(es), 'centre': [round(x, 3) for x in c]}
    if is_opening(c, r):
        kept.append(rec)
    else:
        before = len(bm.faces)
        bmesh.ops.holes_fill(bm, edges=es, sides=0)
        if len(bm.faces) == before:
            # holes_fill refused this loop; triangle_fill connects the loop's own verts (no new verts)
            bmesh.ops.triangle_fill(bm, edges=es, use_beauty=True)
        rec['new_faces'] = len(bm.faces) - before
        filled.append(rec)

bm.normal_update()
bm.to_mesh(obj.data); bm.free()
report = {'kept_open': kept, 'filled': filled, 'new_faces': sum(r.get('new_faces', 0) for r in filled)}
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
print('V13', len(kept), len(filled), report['new_faces'])

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
