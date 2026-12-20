"""build_stage1.py - import rigid parts (parts.json) into a Blender scene with textures.

Runs INSIDE Blender:
    blender -b --python build_stage1.py -- <parts.json> <tex_dir> <out.blend> [--scale S] [--flipv 0|1]

Coordinates: source is Y-up, character faces -Z, character left = source -X.
Blender/VRM mapping used: (x, y, z) -> (-x, z, y) * S   (a pure rotation, det +1)
so the character faces -Y in Blender (VRM exporter turns that into +Z in glTF).
Texture ids: 0x86000002 128x128 atlas, 0x86000001 64x64, 0x06000000 16x16.
"""
import json
import os
import sys

import bpy

TEX_FILES = {0: '06000000.png', 1: '86000001.png', 2: '86000002.png'}
PART_NAMES = {  # by EDB address, from wireframe / bbox reading; roles are provisional
    0x19e20: 'head', 0x23690: 'eye_L_or_R_a', 0x25ee0: 'eye_b', 0x258c0: 'eye_rim_c',
    0x23a80: 'arm_src_posx', 0x262d0: 'arm_src_negx', 0x19440: 'brows',
    0x14fe0: 'body', 0x21cd0: 'hat_or_cape', 0x23480: 'lens',
}


def args():
    a = sys.argv[sys.argv.index('--') + 1:]
    cfg = dict(parts=a[0], tex=a[1], out=a[2], scale=0.357, flipv=1)
    i = 3
    while i < len(a):
        if a[i] == '--scale':
            cfg['scale'] = float(a[i + 1]); i += 2
        elif a[i] == '--flipv':
            cfg['flipv'] = int(a[i + 1]); i += 2
        else:
            raise SystemExit('unknown ' + a[i])
    return cfg


def material(name, png):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Roughness'].default_value = 1.0
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(png)
    tex.interpolation = 'Closest'  # PS2 look
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return m


def main():
    cfg = args()
    data = json.load(open(cfg['parts']))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = {k: material('tex%d' % k, os.path.join(cfg['tex'], f)) for k, f in TEX_FILES.items()}
    S = cfg['scale']
    for p in data['parts']:
        name = 'part_%05x_%s' % (p['addr'], PART_NAMES.get(p['addr'], 'x'))
        verts = [(-x * S, z * S, y * S) for x, y, z in p['verts']]
        me = bpy.data.meshes.new(name)
        used = sorted({f[6] for f in p['faces']})
        faces = [tuple(f[0:3]) for f in p['faces']]
        me.from_pydata(verts, [], faces)
        for k in used:
            me.materials.append(mats[k])
        uv = me.uv_layers.new(name='UVMap')
        for pi, f in enumerate(p['faces']):
            poly = me.polygons[pi]
            poly.material_index = used.index(f[6])
            for li, ui in zip(poly.loop_indices, f[3:6]):
                u, v = p['uvs'][ui]
                uv.data[li].uv = (u, 1.0 - v if cfg['flipv'] else v)
        me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob['edb_addr'] = p['addr']
    bpy.ops.wm.save_as_mainfile(filepath=cfg['out'])
    print('saved', cfg['out'], len(data['parts']), 'parts')


main()
