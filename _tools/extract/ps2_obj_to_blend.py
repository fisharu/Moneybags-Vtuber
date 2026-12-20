"""ps2_obj_to_blend.py - import an exported OBJ into a clean .blend

Runs INSIDE Blender (headless):
    blender --background --python ps2_obj_to_blend.py -- <obj> <out.blend> [options]

Options after the two required paths:
    --name NAME      object/mesh name (default: stem of out.blend)
    --y-up           source data is Y-up (default: on)
    --no-y-up        source data is already Z-up
    --no-ground      skip centring / grounding / normalising height
    --height N       normalise object height to N blender units (default 2.0)
    --join           join all imported parts into one object (default: on)
    --no-join        keep each group as a separate object
    --spin DEG       extra rotation about world Z after the Y-up fix (default 0)

No model-specific names are hardcoded: everything comes from argv.
"""

import bpy
import os
import sys
import math
from mathutils import Vector


def parse_args():
    argv = sys.argv
    if '--' in argv:
        argv = argv[argv.index('--') + 1:]
    else:
        argv = []
    if len(argv) < 2:
        raise SystemExit('usage: -- <obj> <out.blend> [options]')
    cfg = dict(obj=os.path.abspath(argv[0]), out=os.path.abspath(argv[1]),
               name=None, y_up=True, ground=True, height=2.0, join=True, spin=0.0)
    rest = argv[2:]
    i = 0
    while i < len(rest):
        a = rest[i]
        if a == '--name':
            cfg['name'] = rest[i + 1]; i += 2
        elif a == '--y-up':
            cfg['y_up'] = True; i += 1
        elif a == '--no-y-up':
            cfg['y_up'] = False; i += 1
        elif a == '--no-ground':
            cfg['ground'] = False; i += 1
        elif a == '--height':
            cfg['height'] = float(rest[i + 1]); i += 2
        elif a == '--join':
            cfg['join'] = True; i += 1
        elif a == '--no-join':
            cfg['join'] = False; i += 1
        elif a == '--spin':
            cfg['spin'] = float(rest[i + 1]); i += 2
        else:
            raise SystemExit('unknown option: %s' % a)
    if not cfg['name']:
        cfg['name'] = os.path.splitext(os.path.basename(cfg['out']))[0]
    return cfg


def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for d in list(block):
            if d.users == 0:
                block.remove(d)


def import_obj(path):
    if hasattr(bpy.ops.wm, 'obj_import'):
        bpy.ops.wm.obj_import(filepath=path)
    else:
        bpy.ops.import_scene.obj(filepath=path)
    return [o for o in bpy.context.scene.objects if o.type == 'MESH']


def tidy_materials():
    for mat in bpy.data.materials:
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf is None:
            continue
        bsdf.inputs['Roughness'].default_value = 0.9
        bsdf.inputs['Metallic'].default_value = 0.0
        tex = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None)
        if tex and tex.image:
            tex.interpolation = 'Closest'
            tex.extension = 'REPEAT'
            if not any(l.to_socket == bsdf.inputs['Base Color'] for l in nt.links):
                nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        mat.use_backface_culling = False


def main():
    cfg = parse_args()
    if not os.path.isfile(cfg['obj']):
        raise SystemExit('obj not found: %s' % cfg['obj'])

    clear_scene()
    objs = import_obj(cfg['obj'])
    if not objs:
        raise SystemExit('no mesh imported from %s' % cfg['obj'])

    if cfg['join'] and len(objs) > 1:
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
        objs = [bpy.context.view_layer.objects.active]

    obj = objs[0]
    obj.name = cfg['name']
    obj.data.name = cfg['name'] + '_mesh'

    if cfg['y_up']:
        obj.rotation_euler = (math.pi / 2.0, 0.0, math.radians(cfg['spin']))
        bpy.context.view_layer.update()

    if cfg['ground'] and len(obj.data.vertices):
        coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
        mn = Vector((min(c[i] for c in coords) for i in range(3)))
        mx = Vector((max(c[i] for c in coords) for i in range(3)))
        h = max(mx.z - mn.z, 1e-6)
        s = cfg['height'] / h
        obj.scale = (s, s, s)
        bpy.context.view_layer.update()
        coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
        obj.location.x -= (min(c.x for c in coords) + max(c.x for c in coords)) / 2.0
        obj.location.y -= (min(c.y for c in coords) + max(c.y for c in coords)) / 2.0
        obj.location.z -= min(c.z for c in coords)
        bpy.context.view_layer.update()

    tidy_materials()

    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass

    outdir = os.path.dirname(cfg['out'])
    if outdir:
        os.makedirs(outdir, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=cfg['out'])

    dims = tuple(round(d, 3) for d in obj.dimensions)
    print('SAVED %s' % cfg['out'])
    print('OBJECT %s verts=%d faces=%d materials=%d dims=%s'
          % (obj.name, len(obj.data.vertices), len(obj.data.polygons),
             len(obj.data.materials), dims))


if __name__ == '__main__':
    main()
