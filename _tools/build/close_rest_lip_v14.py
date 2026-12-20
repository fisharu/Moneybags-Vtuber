"""close_rest_lip_v14.py - close the rest lip gap by moving the front lower-lip verts onto the upper-rim plane (rest/Basis only), v13 -> v14.

blender -b <rig_v13.blend> --python close_rest_lip_v14.py -- <out.blend> <out.vrm> <report.json>

Only the Basis shape key changes. Front lower-lip verts (jaw-owned, |x|<0.12, -0.30<y<-0.08, z<1.08)
get y=-0.242 and z=1.07 (the upper-rim plane measured on v12/v13). Open-mouth keys keep their absolute
open positions, so aa/oh/ou/ih/ee are unchanged at full weight. No vertices added or removed.
"""
import bpy, sys, json

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
RIM_Y, RIM_Z = -0.242, 1.07

obj = bpy.data.objects['Moneybags']
me = obj.data
basis = me.shape_keys.key_blocks['Basis']
moved = []
for v in me.vertices:
    c = basis.data[v.index].co
    if abs(c.x) < 0.12 and -0.30 < c.y < -0.08 and c.z < 1.08:
        if not any(obj.vertex_groups[g.group].name == 'jaw' and g.weight > 0.5 for g in v.groups):
            continue
        basis.data[v.index].co = (c.x, RIM_Y, RIM_Z)
        moved.append({'i': v.index, 'from': [round(c.x, 4), round(c.y, 4), round(c.z, 4)]})

with open(out_report, 'w') as fh: json.dump({'moved': len(moved), 'rim_y': RIM_Y, 'rim_z': RIM_Z, 'verts': moved}, fh, indent=1)
print('CLOSE_V14', len(moved))

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
