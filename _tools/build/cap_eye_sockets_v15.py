"""cap_eye_sockets_v15.py - test: cap the eye-socket and lid-corner openings (v14 -> v15).

blender -b <rig_v14.blend> --python cap_eye_sockets_v15.py -- <out.blend> <out.vrm> <report.json>

Caps open loops with |x| < 0.07, 1.18 < z < 1.33, y < -0.10 (eye rims and lid corners). Adds faces only.
This is an experiment: it tests whether the black blink triangles come from open socket rims.
Eye visibility must be checked on the bench, since the eyeball discs sit at the same plane.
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
for es in groups.values():
    vs = {v for e in es for v in e.verts}
    c = sum((v.co for v in vs), Vector()) / len(vs)
    if abs(c.x) < 0.07 and 1.18 < c.z < 1.33 and c.y < -0.10:
        before = len(bm.faces)
        bmesh.ops.holes_fill(bm, edges=es, sides=0)
        if len(bm.faces) == before:
            bmesh.ops.triangle_fill(bm, edges=es, use_beauty=True)
        done.append({'centre': [round(x, 3) for x in c], 'new_faces': len(bm.faces) - before})

bm.normal_update()
bm.to_mesh(obj.data); bm.free()
with open(out_report, 'w') as fh: json.dump({'capped': done}, fh, indent=1)
print('SOCKET_V15', len(done), sum(d['new_faces'] for d in done))

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
