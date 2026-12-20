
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
            wj = 1.0 if (z < 1.075 and w.y < 0.02) else 0.0
            if 1.075 <= z < 1.10 and w.y < 0.02: wj = (1.10 - z) / 0.025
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
bpy.context.view_layer.objects.active = arm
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
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm); print('EXPORT', r)
