"""unmap_jaw_v22.py - v21 -> v22: remove the humanoid 'jaw' role (the bone and its weights stay).

blender -b <rig_v21.blend> --python unmap_jaw_v22.py -- <out.blend> <out.vrm> <report.json>

Why: with 'jaw' mapped, Warudo (Unity humanoid) holds the jaw about 10 deg open at muscle 0 (live Jaw bone localEuler
10.2855 for both the 103 deg-rotated v20 bone and the identity-rotated v21 bone; 'Jaw Close' +1 closed it). The mouth
shapes aa/ih/ou/ee/oh are baked shape keys, so nothing needs the humanoid jaw. Unmapping leaves the bone as an
ordinary skeleton node at rest, so the mouth stays in the basis pose (closed smile, as in f008).
"""
import bpy, sys, json

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
arm = bpy.data.objects['Armature']
hb = arm.data.vrm_addon_extension.vrm1.humanoid.human_bones
before = hb.jaw.node.bone_name
hb.jaw.node.bone_name = ''
after = hb.jaw.node.bone_name
rep = {'jaw_before': before, 'jaw_after': after, 'jaw_bone_still_exists': 'jaw' in arm.data.bones}
print('UNMAP', rep)
assert before == 'jaw' and after == '' and rep['jaw_bone_still_exists']
with open(out_report, 'w') as fh: json.dump(rep, fh, indent=1)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
