"""render_visemes.py - front close render of the mouth for each viseme key (and rest), as one contact sheet.

blender -b <rig.blend> --python render_visemes.py -- <out_dir>/frames.png   (writes <out_dir>/_vis_<name>.png; compose a sheet with PIL outside Blender)
Flat textured Workbench render, orthographic, backface culling on (like Warudo). Not a Warudo capture: judge in Warudo afterwards.
"""
import bpy, sys, math

out = sys.argv[sys.argv.index('--') + 1]
obj = bpy.data.objects['Moneybags']; kbs = obj.data.shape_keys.key_blocks
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'TEXTURE'; sh.show_backface_culling = True
sc.render.resolution_x, sc.render.resolution_y = 600, 450
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 0.62
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -3, 1.04); co.rotation_euler = (math.radians(90), 0, 0)
import tempfile, os
tmp = os.path.dirname(out)
shots = []
for label in ('rest', 'aa', 'oh', 'ou', 'ee', 'ih'):
    for k in kbs:
        if k.name != 'Basis': k.value = 0.0
    if label != 'rest': kbs[label].value = 1.0
    p = os.path.join(tmp, '_vis_%s.png' % label); sc.render.filepath = p
    bpy.ops.render.render(write_still=True); shots.append((label, p))
print('FRAMES', [p for _, p in shots])
