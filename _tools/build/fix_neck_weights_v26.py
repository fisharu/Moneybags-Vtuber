"""fix_neck_weights_v26.py - v25 -> v26: shoulder / collar vertices that were 100 % neck go back to the chest.

blender -b <rig_v25.blend> --python fix_neck_weights_v26.py -- <out.blend> <out.vrm> <report.json> [--dry]

Owner report on v25 (Warudo, head turned): part of the shoulder area stretches when the head turns because it is
weighted to the neck. Cause (build_rig.py body weights: `elif z > .9: 'neck' if z > .92 else 'chest'`, a height-only
rule): 10 collar / shoulder-top vertices at |x| 0.18 .. 0.27 m, z 0.92 .. 0.98 carried neck weight 1.0 and no other bone,
so they turned with the head while the vest and sleeves below them stayed on the chest.
Fix: neck weight is kept inside the neck cross-section and fades out radially:
    r = hypot(x, y); keep = 1 for r <= R0, 0 for r >= R1 (smoothstep between), the removed weight goes to `chest`.
Only vertices that carry a `neck` weight are touched (29 of them). No vertex moves, no key changes.
Verification: pose neck + head yaw 40 deg in Blender and report the displacement of the affected vertices and the
longest edge among the faces around them, before and after.
"""
import bpy, bmesh, sys, json, math
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
DRY = '--dry' in argv
def opt(name, default):
    for a in argv:
        if a.startswith('--' + name + '='): return float(a.split('=', 1)[1])
    return default


R0, R1 = opt('r0', 0.17), opt('r1', 0.22)   # v26 used 0.17 / 0.22; v27 used --r0=0.15 --r1=0.20

obj = bpy.data.objects['Moneybags']; me = obj.data; arm = bpy.data.objects['Armature']
vg = {g.name: g for g in obj.vertex_groups}
vname = {g.index: g.name for g in obj.vertex_groups}


def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def pose_probe(ids):
    """world displacement of vertices when neck+head yaw 40 deg (relative to the rest pose); longest edge afterwards."""
    for n in ('neck', 'head'):
        pb = arm.pose.bones[n]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = Euler((0, 0, math.radians(20)), 'XYZ')
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = obj.evaluated_get(dg); em = ev.to_mesh()
    disp = {i: (em.vertices[i].co - me.vertices[i].co).length for i in ids}
    bm = bmesh.new(); bm.from_mesh(em); bm.verts.ensure_lookup_table()
    longest = 0.0
    for i in ids:
        for e in bm.verts[i].link_edges:
            a, b = e.verts; rest = (me.vertices[a.index].co - me.vertices[b.index].co).length
            longest = max(longest, (a.co - b.co).length / max(rest, 1e-6))
    bm.free(); ev.to_mesh_clear()
    for n in ('neck', 'head'):
        arm.pose.bones[n].rotation_euler = Euler((0, 0, 0), 'XYZ')
    bpy.context.view_layer.update()
    return disp, longest


changed = []
for v in me.vertices:
    w = {vname[g.group]: g.weight for g in v.groups}
    wn = w.get('neck', 0.0)
    if wn <= 0: continue
    r = math.hypot(v.co.x, v.co.y)
    keep = 1.0 - smooth((r - R0) / (R1 - R0))
    if keep >= 0.999: continue
    new_n = wn * keep; moved = wn - new_n
    changed.append((v.index, round(r, 3), round(wn, 3), round(new_n, 3)))
ids = [c[0] for c in changed]
print('CHANGED', len(changed), changed)
before_disp, before_edge = pose_probe(ids)

for (i, r, wn, new_n) in changed:
    moved = wn - new_n
    if new_n > 1e-4: vg['neck'].add([i], new_n, 'REPLACE')
    else: vg['neck'].remove([i])
    cur = 0.0
    for g in me.vertices[i].groups:
        if vname[g.group] == 'chest': cur = g.weight
    vg['chest'].add([i], cur + moved, 'REPLACE')
me.update()
after_disp, after_edge = pose_probe(ids)
rep = {'R0': R0, 'R1': R1, 'changed': [{'v': c[0], 'r': c[1], 'neck_before': c[2], 'neck_after': c[3]} for c in changed],
       'yaw40_displacement_m': {'before_max': round(max(before_disp.values()), 4), 'after_max': round(max(after_disp.values()), 4),
                                 'per_vertex_before': {str(k): round(x, 4) for k, x in before_disp.items()},
                                 'per_vertex_after': {str(k): round(x, 4) for k, x in after_disp.items()}},
       'longest_edge_ratio': {'before': round(before_edge, 3), 'after': round(after_edge, 3)}}
print('PROBE', json.dumps({k: rep[k] for k in ('yaw40_displacement_m', 'longest_edge_ratio')}))
with open(out_report, 'w') as fh: json.dump(rep, fh, indent=1)
if DRY: print('DRY RUN'); sys.exit(0)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('EXPORT', bpy.ops.export_scene.vrm(filepath=out_vrm))
