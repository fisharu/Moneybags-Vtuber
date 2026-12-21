"""mirror_x_v18.py - v17 -> v18: mirror the whole character in X so it matches the game's handedness.

blender -b <rig_v17.blend> --python mirror_x_v18.py -- <out.blend> <out.vrm> <report.json>

Evidence (game frames f008/f288 vs the v17 front render): the monocle, the fez tassel, the belt pouch and the
vest colour split are all on the opposite side in the build (the decode is X-mirrored). Bones are symmetric,
so only the mesh changes: every vertex x -> -x (basis and every shape key), all faces reversed, and the
L/R vertex-group names swapped so each group stays on its own side (eye.L, hand.L, upperArm.L ... stay at +X).
Vertex count, topology, UVs, materials and shape-key names are unchanged.
"""
import bpy, bmesh, sys, json

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
obj = bpy.data.objects['Moneybags']; me = obj.data

# 1. mirror positions (basis + every key block)
for v in me.vertices: v.co.x = -v.co.x
for kb in me.shape_keys.key_blocks:
    for d in kb.data: d.co.x = -d.co.x

# 2. restore outward winding
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
bm.to_mesh(me); bm.free()

# 3. swap L/R group names so groups follow their bone side
swapped = []
names = [g.name for g in obj.vertex_groups]
for n in names:
    if n.endswith('.L'): other = n[:-2] + '.R'
    elif n.endswith('.R'): other = n[:-2] + '.L'
    else: continue
    swapped.append(n)
tmp = {}
for g in obj.vertex_groups:
    if g.name in swapped: tmp[g.index] = g.name
for idx, n in tmp.items():
    obj.vertex_groups[idx].name = '__tmp_%d' % idx
for idx, n in tmp.items():
    other = n[:-2] + ('.R' if n.endswith('.L') else '.L')
    obj.vertex_groups[idx].name = other
# 4. shape keys follow the geometry: blinkLeft closed the +X eye before the mirror, now it would close the -X eye
kb = me.shape_keys.key_blocks
kb['blinkLeft'].name = '__tmpL'; kb['blinkRight'].name = 'blinkLeft'; kb['__tmpL'].name = 'blinkRight'
me.update()

rep = {'verts': len(me.vertices), 'faces': len(me.polygons), 'groups_swapped': sorted(swapped),
       'keys_now': [k.name for k in me.shape_keys.key_blocks], 'groups_now': sorted(g.name for g in obj.vertex_groups)}
with open(out_report, 'w') as fh: json.dump(rep, fh, indent=1)
print('MIRROR_V18', json.dumps(rep))
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
