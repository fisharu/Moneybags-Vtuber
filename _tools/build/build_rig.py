
"""build_rig.py - rig stage1 parts into one skinned mesh with VRM humanoid + jaw/eye bones, export VRM 1.0.
blender -b <stage1.blend> --python build_rig.py -- <out.blend> <out.vrm>
Bone positions are hand-placed from part bounding boxes (the game's 29-bone rig is not decoded)."""
import bpy, sys, bmesh
from mathutils import Vector
out_blend, out_vrm = sys.argv[sys.argv.index('--') + 1:][:2]
objs = [o for o in bpy.data.objects if o.type == 'MESH']
def addr(o):
    import re
    m = re.search(r'([0-9a-f]{5})', o.name); return int(m.group(1), 16) if m else None
byaddr = {addr(o): o for o in objs}
print('PARTS', {hex(k): v.name for k, v in byaddr.items()})
# fix eyeball winding: face -Y (character front)
for a in (0x23690, 0x25ee0):
    o = byaddr[a]; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    wn = sum((o.matrix_world.to_3x3() @ f.normal).y for f in bm.faces)
    if wn > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(o.data); bm.free(); print('eyeball', hex(a), 'flipped' if wn > 0 else 'ok')

# Upper-lip rim fix: partner verts 126-138 (even) were decoded hanging below the upper inner ring and show as orange
# wedges when the mouth opens. Snap them onto the matching upper lip arc vertices (108-114).
RIM_SNAP = {132:111, 130:110, 134:112, 128:109, 136:113, 126:108, 138:114}
hv = byaddr[0x19e20].data.vertices
for a_, b_ in RIM_SNAP.items(): hv[a_].co = hv[b_].co.copy()
import os
DEL_VERTS = {int(x) for x in os.environ.get('DEL_VERTS','208').split(',') if x}
if DEL_VERTS:
    _bm = bmesh.new(); _bm.from_mesh(byaddr[0x19e20].data); _bm.verts.ensure_lookup_table()
    bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if any(v.index in DEL_VERTS for v in f.verts)], context='FACES_ONLY')
    _bm.to_mesh(byaddr[0x19e20].data); _bm.free()
# armature
arm_d = bpy.data.armatures.new('Armature'); arm = bpy.data.objects.new('Armature', arm_d)
bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
B = {}
def bone(n, head, tail, parent=None):
    e = arm_d.edit_bones.new(n); e.head = head; e.tail = tail
    if parent: e.parent = B[parent]
    B[n] = e
bone('hips', (0,0,.38), (0,0,.55))
bone('spine', (0,0,.55), (0,0,.72), 'hips')
bone('chest', (0,0,.72), (0,0,.88), 'spine')
bone('neck', (0,0,.88), (0,0,.97), 'chest')
bone('head', (0,0,.97), (0,0,1.36), 'neck')
bone('jaw', (0,0.0,1.09), (0,-0.25,1.03), 'head')
for s, sx in (('L', 1), ('R', -1)):
    bone('eye.'+s, (sx*.06,-.16,1.235), (sx*.06,-.22,1.235), 'head')
    bone('shoulder.'+s, (sx*.12,0,.80), (sx*.34,0,.74), 'chest')
    bone('upperArm.'+s, (sx*.34,0,.74), (sx*.50,0,.60), 'shoulder.'+s)
    bone('lowerArm.'+s, (sx*.50,0,.60), (sx*.58,0,.52), 'upperArm.'+s)
    bone('hand.'+s, (sx*.58,0,.52), (sx*.62,0,.44), 'lowerArm.'+s)
    bone('upperLeg.'+s, (sx*.15,0,.36), (sx*.15,0,.20), 'hips')
    bone('lowerLeg.'+s, (sx*.15,0,.20), (sx*.15,0,.07), 'upperLeg.'+s)
    bone('foot.'+s, (sx*.15,0,.07), (sx*.15,-.12,.03), 'lowerLeg.'+s)
bpy.ops.object.mode_set(mode='OBJECT')
# join parts -> one mesh, weights by part / position
for o in objs: o.select_set(False)

# Jaw split follows the game's lip topology (head-mesh vertex indices from export_parts_v4 order):
# lower lip arc 80-84 + lower half of the inner mouth ring + tongue piece -> jaw;
# upper lip arc 108-114 + upper half of the inner ring -> head; mouth corners 43/79 half.
JAW_IDX = {80,81,82,83,84, 115,116,117,118,119,120,121,122,123,139,140,141,142, 193,194,195,196,197,198,199,200,201,202,203,204,215}
HEAD_IDX = {108,109,110,111,112,113,114, 124,125,126,127,128,129,130,131,132,133,134,135,136,137,138}
CORNER_IDX = {43, 79}
def zcut(x):
    x = abs(x)
    return 1.075 - min(x, .11) * 0.07 / 0.11 * 1.0 if x < .11 else 1.068
def jaw_weight(i, w):
    if i in CORNER_IDX: return 0.5
    if i in JAW_IDX: return 1.0
    if i in HEAD_IDX: return 0.0
    return 1.0 if (w.z < zcut(w.x) and w.y < 0.02) else 0.0
def weights(o, a):
    me = o.data; names = {}
    def vg(n):
        if n not in names: names[n] = o.vertex_groups.new(name=n)
        return names[n]
    for v in me.vertices:
        w = o.matrix_world @ v.co; x, z = w.x, w.z
        side = 'L' if x > 0 else 'R'
        if a in (0x23690, 0x25ee0, 0x258c0 , 0x23480, 0x19440):
            if a == 0x23690: vg('eye.R').add([v.index], 1, 'REPLACE')   # source -x is char right? resolved below by x sign
            elif a == 0x25ee0: vg('eye.L').add([v.index], 1, 'REPLACE')
            else: vg('head').add([v.index], 1, 'REPLACE')
        elif a == 0x19e20:
            wj = jaw_weight(v.index, w)
            if wj > 0: vg('jaw').add([v.index], wj, 'REPLACE')
            if wj < 1: vg('head').add([v.index], 1 - wj, 'REPLACE')
        elif a in (0x23a80, 0x262d0): vg('hand.'+side).add([v.index], 1, 'REPLACE')
        elif a == 0x21cd0:
            vg('head' if z > 1.2 else 'spine').add([v.index], 1, 'REPLACE')
        else:  # body
            if abs(x) > .40 and .45 < z < .80:
                t = min(1, (abs(x) - .40) / .12)
                vg('upperArm.'+side).add([v.index], t, 'REPLACE')
                if t < 1: vg('chest').add([v.index], 1 - t, 'REPLACE')
            elif z > .9: vg('neck' if z > .92 else 'chest').add([v.index], 1, 'REPLACE')
            elif z > .72: vg('chest').add([v.index], 1, 'REPLACE')
            elif z > .45: vg('spine').add([v.index], 1, 'REPLACE')
            elif z > .30: vg('hips').add([v.index], 1, 'REPLACE')
            elif z > .12: vg('upperLeg.'+side).add([v.index], 1, 'REPLACE')
            elif z > .05: vg('lowerLeg.'+side).add([v.index], 1, 'REPLACE')
            else: vg('foot.'+side).add([v.index], 1, 'REPLACE')
for a, o in byaddr.items(): weights(o, a)
bpy.ops.object.select_all(action='DESELECT')
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = byaddr[0x19e20]
bpy.ops.object.join()
mesh = bpy.context.view_layer.objects.active; mesh.name = 'Moneybags'
mesh.parent = arm; mod = mesh.modifiers.new('Armature', 'ARMATURE'); mod.object = arm

# Mouth shape keys baked from jaw rotation (VRM aa/ih/ou/ee/oh); jaw bone stays for bone-driven rigs.
import math
bpy.context.view_layer.objects.active = mesh
mesh.shape_key_add(name='Basis', from_mix=False)
MOUTH = {'aa': 32, 'oh': 22, 'ou': 14, 'ih': 10, 'ee': 7}
pb = arm.pose.bones['jaw']; pb.rotation_mode = 'XYZ'
for _n, _deg in MOUTH.items():
    pb.rotation_euler = (math.radians(_deg), 0, 0); bpy.context.view_layer.update()
    _ev = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); _m = _ev.to_mesh()
    _k = mesh.shape_key_add(name=_n, from_mix=False)
    for _i, _v in enumerate(_m.vertices): _k.data[_i].co = _v.co
    _ev.to_mesh_clear()
pb.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()

# Blink keys: squash each eyeball (vertex group eye.L / eye.R) vertically about its centre so the fur surface closes over it.
def _blink(name, groups):
    k = mesh.shape_key_add(name=name, from_mix=False)
    for _g in groups:
        gi = mesh.vertex_groups[_g].index
        ids = [v.index for v in mesh.data.vertices if any(x.group == gi and x.weight > .5 for x in v.groups)]
        cz = sum(mesh.data.vertices[i].co.z for i in ids) / len(ids)
        for i in ids:
            c = mesh.data.vertices[i].co; k.data[i].co = (c.x, c.y, cz + (c.z - cz) * 0.06)
_blink('blink', ['eye.L', 'eye.R']); _blink('blinkLeft', ['eye.L']); _blink('blinkRight', ['eye.R'])
bpy.context.view_layer.objects.active = arm

# Alpha: head/body atlas (tex2, 128px) is alpha 254 everywhere (PS2 half-alpha) -> opaque, else BLEND sorting punches see-through holes.
for _m in bpy.data.materials:
    if _m.use_nodes and _m.name.startswith('tex'):
        _bs = next((n for n in _m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if _m.name == 'tex2' and _bs:
            for _l in list(_bs.inputs['Alpha'].links): _m.node_tree.links.remove(_l)
            _bs.inputs['Alpha'].default_value = 1.0; _m.blend_method = 'OPAQUE'
        elif _bs:
            _m.blend_method = 'CLIP'; _m.alpha_threshold = 0.5

# Orient faces outward per connected island (strip parity from the PS2 decode is not reliable for winding).
import bmesh as _bm
_b = _bm.new(); _b.from_mesh(mesh.data); _b.faces.ensure_lookup_table()
_seen = set(); _flipped = 0
for _f0 in _b.faces:
    if _f0.index in _seen: continue
    _isl = []; _st = [_f0]; _seen.add(_f0.index)
    while _st:
        _f = _st.pop(); _isl.append(_f)
        for _e in _f.edges:
            for _g in _e.link_faces:
                if _g.index not in _seen: _seen.add(_g.index); _st.append(_g)
    _vs = {v for f in _isl for v in f.verts}
    _c = sum((v.co for v in _vs), type(_f0.calc_center_median())()) / len(_vs)
    for _f in _isl:
        if _f.normal.dot(_f.calc_center_median() - _c) < 0: _f.normal_flip(); _flipped += 1
_b.to_mesh(mesh.data); _b.free(); print('FLIPPED', _flipped)
# VRM humanoid
ext = arm_d.vrm_addon_extension; ext.spec_version = '1.0'
hb = ext.vrm1.humanoid.human_bones
M = {'hips':'hips','spine':'spine','chest':'chest','neck':'neck','head':'head','jaw':'jaw',
     'left_eye':'eye.L','right_eye':'eye.R',
     'left_shoulder':'shoulder.L','left_upper_arm':'upperArm.L','left_lower_arm':'lowerArm.L','left_hand':'hand.L',
     'right_shoulder':'shoulder.R','right_upper_arm':'upperArm.R','right_lower_arm':'lowerArm.R','right_hand':'hand.R',
     'left_upper_leg':'upperLeg.L','left_lower_leg':'lowerLeg.L','left_foot':'foot.L',
     'right_upper_leg':'upperLeg.R','right_lower_leg':'lowerLeg.R','right_foot':'foot.R'}
for k, v in M.items(): getattr(hb, k).node.bone_name = v

ex = ext.vrm1.expressions.preset
for _n in list(MOUTH) + ['blink', 'blinkLeft', 'blinkRight']:
    _e = getattr(ex, {'blinkLeft':'blink_left','blinkRight':'blink_right'}.get(_n, _n)); _b = _e.morph_target_binds.add()
    _b.node.mesh_object_name = mesh.name; _b.index = _n; _b.weight = 1.0
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm); print('EXPORT', r)
