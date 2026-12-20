"""close_mouth_fill_v12.py - close the rest mouth by capping the mouth/chin midline openings, v10 -> v12.

blender -b <rig_v10.blend> --python close_mouth_fill_v12.py -- <out.blend> <out.vrm> <report.json>

Caps only the mouth/chin midline loops (|x| < 0.03, y < -0.10, 1.03 < z < 1.30). Eye rims and lid
corners stay open. Adds faces only; no vertex moves. Open-mouth shapes (aa/oh/ou/ih/ee) now have to
stretch the capped front surface, so the open mouth is expected to read as stretched skin, not a cavity.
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

done = []
for k, es in groups.items():
    vs = {v for e in es for v in e.verts}
    c = sum((v.co for v in vs), Vector()) / len(vs)
    if c.y < -0.10 and abs(c.x) < 0.03 and 1.03 < c.z < 1.30:
        before = len(bm.faces)
        bmesh.ops.holes_fill(bm, edges=es, sides=0)
        done.append({'edges': len(es), 'centre': [round(x, 3) for x in c], 'new_faces': len(bm.faces) - before})

bm.normal_update()
bm.to_mesh(obj.data); bm.free()
report = {'capped': done, 'new_faces': sum(d['new_faces'] for d in done)}
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
print('CAP_V12', len(done), report['new_faces'])

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
