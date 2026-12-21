"""fix_wedges_jaw_v21.py - v20 -> v21: (A) fill the two eye-socket corner wedges, (B) re-orient the jaw bone.

blender -b <rig_v20.blend> --python fix_wedges_jaw_v21.py -- <out.blend> <out.vrm> <report.json> [--dry]

(A) Dark wedges beside both eyes in Warudo (v20): v19 deleted the old socket-floor faces, which also uncovered the
    outer-corner extension of each skin hole (verts at lateral radius > 0.036 m from the eye centre; the ring itself
    is <= 0.034 and is hidden by the R = 0.037 eyeball). Per eye: fill the 9-edge skin loop with a triangulated
    cap, keep only triangles that touch a far-corner vertex, delete the rest (they would cover the eyeball).
    New faces: tex2, UVs copied per vertex from the neighbouring skin face, normal matched to the neighbours.
    No vertices are added, so weights and every shape key are unchanged.
(B) Warudo showed the mouth agape at rest with every shape at 0: the live Jaw bone sat 10 deg open and the
    'Jaw Close' muscle at +1 closed it (the game's rest is a closed smile). The jaw bone pointed forward-down
    (a 103 deg local rotation, where head has none), so Unity's humanoid zero for the jaw was not the bind pose.
    The jaw bone is re-oriented to point up like head (head position unchanged, roll 0). Rest skinning is
    unaffected by a bone's orientation; mouth shape keys are shape keys, not bone driven.
"""
import bpy, bmesh, sys, json
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
DRY = '--dry' in argv
FAR = 0.036   # lateral distance from the eye centre beyond which a hole vertex is a corner extension

obj = bpy.data.objects['Moneybags']; me = obj.data
arm = bpy.data.objects['Armature']
report = {'wedges': []}

eye_c = {1: arm.matrix_world @ arm.pose.bones['eye.L'].head, -1: arm.matrix_world @ arm.pose.bones['eye.R'].head}
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
uv = bm.loops.layers.uv.active
tex2 = [i for i, m in enumerate(me.materials) if m.name == 'tex2'][0]

open_e = [e for e in bm.edges if len(e.link_faces) == 1]
par = {}
def find(a):
    while par.setdefault(a, a) != a: a = par[a]
    return a
for e in open_e: par[find(e.verts[0].index)] = find(e.verts[1].index)
groups = {}
for e in open_e: groups.setdefault(find(e.verts[0].index), []).append(e)

def lateral(v, side):
    c = eye_c[side]
    return ((v.co.x - c.x) ** 2 + (v.co.z - c.z) ** 2) ** 0.5

targets = []
for es in groups.values():
    vs = {v for e in es for v in e.verts}
    c = sum((v.co for v in vs), Vector()) / len(vs)
    if len(es) != 9 or not (0.03 < abs(c.x) < 0.1 and 1.15 < c.z < 1.35 and c.y < -0.10): continue
    if {me.materials[f.material_index].name for e in es for f in e.link_faces} != {'tex2'}: continue
    targets.append((es, vs, 1 if c.x > 0 else -1))
print('TARGET LOOPS', len(targets))
assert len(targets) == 2, 'expected exactly the two eye skin loops'

for es, vs, side in targets:
    far = {v.index for v in vs if lateral(v, side) > FAR}
    print('side', side, 'verts', sorted(v.index for v in vs), 'far corner verts', sorted(far))
    assert far, 'no corner extension found'
    before = set(f.index for f in bm.faces)
    res = bmesh.ops.holes_fill(bm, edges=es, sides=9)
    cap = res['faces']
    assert cap, 'holes_fill added no face'
    tri = bmesh.ops.triangulate(bm, faces=cap, quad_method='BEAUTY', ngon_method='BEAUTY')['faces']
    keep, drop = [], []
    for f in tri:
        (keep if any(v.index in far for v in f.verts) else drop).append(f)
    bmesh.ops.delete(bm, geom=drop, context='FACES_ONLY')
    # drop the vertices-only leftovers: delete only removes faces, verts stay (they are skin verts)
    nb = {}
    for e in es:
        for f in e.link_faces:
            if f not in keep and f.is_valid: nb[e.verts[0].index] = f; nb[e.verts[1].index] = f
    for f in keep:
        f.material_index = tex2
        # outward direction = average normal of the skin faces adjoining the hole
        ref = Vector()
        for v in f.verts:
            for g in v.link_faces:
                if g not in keep and g.material_index == tex2:
                    ref += g.normal
        f.normal_update()
        if f.normal.dot(ref) < 0: f.normal_flip()
        for l in f.loops:
            src = [g for g in l.vert.link_faces if g not in keep and g.material_index == tex2]
            if src:
                for ll in src[0].loops:
                    if ll.vert == l.vert: l[uv].uv = ll[uv].uv.copy(); break
        f.normal_update()
    report['wedges'].append({'side': side, 'far_verts': sorted(far), 'kept_tris': len(keep), 'dropped_tris': len(drop),
                             'normals_y': [round(f.normal.y, 2) for f in keep]})
    print('  kept', len(keep), 'dropped', len(drop), 'normals y', [round(f.normal.y, 2) for f in keep])

bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()

# (B) jaw bone: point up like head, same head position
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
j = eb['jaw']; h = eb['head']
report['jaw_before'] = {'head': [round(x, 4) for x in j.head], 'tail': [round(x, 4) for x in j.tail], 'roll': round(j.roll, 4)}
length = 0.06
j.tail = j.head + Vector((0, 0, length)); j.roll = h.roll
report['jaw_head_roll'] = round(h.roll, 4)
report['jaw_after'] = {'head': [round(x, 4) for x in j.head], 'tail': [round(x, 4) for x in j.tail], 'roll': round(j.roll, 4)}
bpy.ops.object.mode_set(mode='OBJECT')
print('JAW', report['jaw_before'], '->', report['jaw_after'])

with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
if DRY:
    print('DRY RUN, nothing saved'); sys.exit(0)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
