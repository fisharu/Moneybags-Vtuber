"""close_rest_mouth_v11.py - close the rest mouth to match the in-game rest pose (f069), v10 -> v11.

blender -b <rig_v10.blend> --python close_rest_mouth_v11.py -- <out.blend> <out.vrm> <report.json>

Method: only the Basis (rest) shape key changes. Front lower-lip verts (jaw-owned, |x|<0.115,
-0.30<y<-0.08, z<1.07) are raised onto the upper-rim line z=1.07 in Basis. Open-mouth keys
(aa, oh, ou, ih, ee) keep their absolute open positions, so at full weight they restore the open
mouth exactly. Corners and the head-owned upper rim are not moved. No vertices added or removed.
"""
import bpy, sys, json

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
UPPER_RIM_Z = 1.07

obj = bpy.data.objects['Moneybags']
me = obj.data
kb = me.shape_keys.key_blocks
basis = kb['Basis']
moved = []
for v in me.vertices:
    c = basis.data[v.index].co
    if abs(c.x) < 0.115 and -0.30 < c.y < -0.08 and c.z < UPPER_RIM_Z:
        if not any(obj.vertex_groups[g.group].name == 'jaw' and g.weight > 0.5 for g in v.groups):
            continue
        before = [round(x, 4) for x in c]
        basis.data[v.index].co = (c.x, c.y, UPPER_RIM_Z)
        moved.append({'i': v.index, 'from': before, 'to': [round(c.x, 4), round(c.y, 4), UPPER_RIM_Z]})

report = {'basis_verts_moved': len(moved), 'upper_rim_z': UPPER_RIM_Z, 'moved': moved}
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
print('CLOSE_V11', len(moved))

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
