"""arms_v20.py - v19 -> v20: fuller sleeves / upper arms (game frames f008, f069, f288 show wider, baggier sleeves).

blender -b <rig_v19.blend> --python arms_v20.py -- <out.blend> <out.vrm> <report.json> [scale=1.3]

Evidence: side-by-side of f008 (hands near hips) and the rig in the same pose: the game's white sleeves are about
1.3x as thick as the rig's relative to the torso (hands, cuffs and torso width already match).
The sleeve vertices (body island, |x| > 0.36, above the legs, excluding the hand islands) are scaled away from a
fitted arm axis, ramping from 1.0 at |x| = 0.36 to <scale> at |x| >= 0.48, so the shoulder seam does not move.
Applied identically to the Basis and to every shape key (keys are absolute positions: moving only the basis
would turn the sleeve into a mouth-key delta). No vertex is added or removed; weights are unchanged.
"""
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
K = float(argv[3]) if len(argv) > 3 else 1.3
X0, X1 = 0.36, 0.48

obj = bpy.data.objects['Moneybags']; me = obj.data
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
isl = {}; n = 0
for f0 in bm.faces:
    if f0.index in isl: continue
    st = [f0]; isl[f0.index] = n
    while st:
        f = st.pop()
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in isl: isl[g.index] = n; st.append(g)
    n += 1
vg = {g.index: g.name for g in obj.vertex_groups}
# body island = the one holding most spine/chest weighted verts
cnt = {}
for v in me.vertices:
    names = {vg[g.group] for g in v.groups}
    if names & {'spine', 'chest'}:
        fi = bm.verts[v.index].link_faces[0].index; cnt[isl[fi]] = cnt.get(isl[fi], 0) + 1
body = max(cnt, key=cnt.get)
report = {'scale': K, 'body_island': body}
sel = {1: [], -1: []}
for v in bm.verts:
    if not v.link_faces or isl[v.link_faces[0].index] != body: continue
    if abs(v.co.x) > X0 and 0.35 < v.co.z < 0.9: sel[1 if v.co.x > 0 else -1].append(v.index)
report['sleeve_verts'] = {str(k): len(v) for k, v in sel.items()}
print('SLEEVE', report)

new = {}
for side, ids in sel.items():
    P = np.array([list(bm.verts[i].co) for i in ids])
    c = P.mean(0); u, s_, vt = np.linalg.svd(P - c); axis = vt[0]
    for i, p in zip(ids, P):
        t = float(np.clip((abs(p[0]) - X0) / (X1 - X0), 0, 1)); t = t * t * (3 - 2 * t)   # smoothstep
        k = 1 + (K - 1) * t
        foot = c + axis * np.dot(p - c, axis)
        new[i] = Vector(foot + (p - foot) * k)
    report['axis_%d' % side] = [round(float(x), 3) for x in axis]; report['centre_%d' % side] = [round(float(x), 3) for x in c]
bm.free()

moved = []
kbs = me.shape_keys.key_blocks
old_basis = {i: Vector(kbs['Basis'].data[i].co) for i in new}
for kb in kbs:
    for i, q in new.items():
        d = (kb.data[i].co - old_basis[i]) if kb.name != 'Basis' else Vector((0, 0, 0))   # each key keeps its own delta
        kb.data[i].co = q + d
for i, q in new.items():
    me.vertices[i].co = q; moved.append((q - old_basis[i]).length)
me.update()
report['max_move_m'] = round(max(moved), 4)
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
print('ARMS_V20', json.dumps(report))
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
