"""render_views.py - Workbench textured renders of the scene from several views.

    blender -b <file.blend> --python render_views.py -- <out_dir> [view ...]
views: front back left right head_front head_left head_3q eyes
env HIDE=substr,substr hides objects whose name contains it   (default: front head_front left)
Workbench, flat texture colour, no AA smoothing of textures. Objects of type MESH only.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

out = sys.argv[sys.argv.index('--') + 1]
views = sys.argv[sys.argv.index('--') + 2:] or ['front', 'head_front', 'left']
os.makedirs(out, exist_ok=True)

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'FLAT'
sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x = sc.render.resolution_y = 768
sc.render.film_transparent = False
sc.world = bpy.data.worlds.new('w') if sc.world is None else sc.world
sc.world.color = (0.35, 0.35, 0.4)
sc.display.render_aa = 'OFF'

meshes = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr = (lo + hi) / 2
H = hi.z - lo.z

head_c = Vector((0, 0, lo.z + H * 0.84))
VIEWS = {  # name: (target, yaw_deg (0 = from front, i.e. camera at -Y), ortho_scale)
    'front': (ctr, 0, H * 1.1), 'back': (ctr, 180, H * 1.1),
    'left': (ctr, 90, H * 1.1), 'right': (ctr, -90, H * 1.1),
    'head_front': (head_c, 0, H * 0.35), 'head_left': (head_c, 90, H * 0.35),
    'head_3q': (head_c, 35, H * 0.35),
    'eyes': (Vector((0, 0, lo.z + H * 0.855)), 0, H * 0.12),
}
for h in [s for s in os.environ.get('HIDE','').split(',') if s]:
    for o in sc.objects:
        if h in o.name:
            o.hide_render = True

cam_d = bpy.data.cameras.new('c')
cam_d.type = 'ORTHO'
cam = bpy.data.objects.new('c', cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
for v in views:
    tgt, yaw, sc_ = VIEWS[v]
    cam_d.ortho_scale = sc_
    a = math.radians(yaw)
    d = 20
    cam.location = tgt + Vector((math.sin(a) * d, -math.cos(a) * d, 0))
    cam.rotation_euler = (math.pi / 2, 0, a)
    sc.render.filepath = os.path.join(out, v + '.png')
    bpy.ops.render.render(write_still=True)
    print('rendered', sc.render.filepath)
