"""cap_small_loops_v16.py - cap three small leftover openings on v15 (v15 -> v16). Experiment.

blender -b <rig_v15.blend> --python cap_small_loops_v16.py -- <out.blend> <out.vrm> <report.json>

Targets the boundary loops whose centres match the list below within 0.01 m (found by probe on v15):
  (-0.006,-0.049,1.464) top of head / fez base
  (0.081,-0.125,1.413)  right brow region
  (0.071,-0.157,1.266)  right eye corner (candidate monocle-side gap)
Other open loops (eye sockets, lid corners) are left open. Adds faces only; no vertex moves.
"""
import bpy, bmesh, sys, json
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
TARGETS = [(-0.006, -0.049, 1.464), (0.081, -0.125, 1.413), (0.071, -0.157, 1.266)]

obj = bpy.data.objects['Moneybags']
bm = bmesh.new(); bm.from_mesh(obj.data)
bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
op = [e for e in bm.edges if len(e.link_faces) == 1]
par = {}
def find(a):
    while par.setdefault(a, a) != a: a = par[a]
    return a
for e in op: par[find(e.verts[0].index)] = find(e.verts[1].index)
groups = {}
for e in op: groups.setdefault(find(e.verts[0].index), []).append(e)

done = []
for es in groups.values():
    vs = {v for e in es for v in e.verts}
    c = sum((v.co for v in vs), Vector()) / len(vs)
    if any((c - Vector(t)).length < 0.01 for t in TARGETS):
        before = len(bm.faces)
        bmesh.ops.holes_fill(bm, edges=es, sides=0)
        if len(bm.faces) == before:
            bmesh.ops.triangle_fill(bm, edges=es, use_beauty=True)
        done.append({'centre': [round(x, 3) for x in c], 'new_faces': len(bm.faces) - before})

bm.normal_update()
bm.to_mesh(obj.data); bm.free()
with open(out_report, 'w') as fh: json.dump({'capped': done}, fh, indent=1)
print('CAP_V16', len(done), sum(d['new_faces'] for d in done))

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
