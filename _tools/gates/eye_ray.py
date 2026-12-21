"""Is anything in front of the eyes in a VRM? Ray-cast test - FAIL-CLOSED.

Imports the VRM into an empty scene, takes the centroid of the sclera faces, then casts a ray from
2 units in front of it towards the eye. The hit face's material and distance say whether the eye is
exposed (sclera/iris hit) or occluded (anything else hit first).

This gate FAILS (non-zero exit) when:
  * there is no sclera material or no sclera faces (SCLERA_VERTS == 0) - an earlier version
    silently exited 0 here, so a renamed material read as a pass;
  * a side has no sclera faces to aim at;
  * the ray misses entirely; or
  * the first OPAQUE face hit on either side is NOT an iris or sclera face (the eye is occluded - e.g.
    the atlas `mat_86000002` in front of it).

Alpha-BLEND materials are skipped (up to 4 per ray) and every skip is printed. Reason (owner decision (a),
Moneybags v20): the monocle glass `tex1` is alpha-BLEND, see-through in the engine, and sits in front of the
viewer-left eye by design; counting it made a visible eye FAIL. Only alphaMode BLEND is exempt - OPAQUE and MASK
materials still occlude (falsified: the same file with tex1 set to OPAQUE fails again). A BLEND material that
is actually opaque in its texture would be exempted too, so check the glass texture's alpha when changing it.

The camera side follows the VRM spec of the file under test (VRM_SPEC, passed by gates.py from --vrm-spec):
a 0.x file imports facing +Y in Blender, a 1.0 file imports facing -Y, so the ray starts 2 units out on
that side. VRM_SPEC unset or any other value is a FAIL, never a guess.

Usage:
    VRM_SPEC=1.0 blender -b --factory-startup --python-exit-code 1 --python eye_ray.py -- <file.vrm>

Always run it with `--python-exit-code 1`: without it a crash (even on a nonexistent input file)
exits 0 and reads as a pass.
"""
import os
import sys

import bpy
from mathutils import Vector

# Character-specific material names come from the caller (gates.py reads them from the character
# rules). No names are built in here, so the tool stays generic. Unset means FAIL, never a guess.
SCLERA_MATERIAL = os.environ.get('SCLERA_MATERIAL', '').strip()
IRIS_MATERIAL = os.environ.get('IRIS_MATERIAL', '').strip()
if not SCLERA_MATERIAL or not IRIS_MATERIAL:
    raise SystemExit('[eye_ray] FAIL: set SCLERA_MATERIAL and IRIS_MATERIAL (material names from the character rules)')

VRM_SPEC = os.environ.get('VRM_SPEC', '').strip()
if VRM_SPEC not in ('0.0', '1.0'):
    raise SystemExit('[eye_ray] FAIL: set VRM_SPEC to 0.0 or 1.0 (the spec of the file under test); got %r' % VRM_SPEC)
FRONT_SIGN = 1.0 if VRM_SPEC == '0.0' else -1.0   # which side of the head faces the camera after Blender import

MAX_BLEND_SKIPS = 4


def is_blend(mat):
    """True when the imported glTF material is alpha-BLEND (Blender 4.2+ surface_render_method, older blend_method)."""
    return (getattr(mat, 'surface_render_method', None) == 'BLENDED'
            or getattr(mat, 'blend_method', None) == 'BLEND')


argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not argv:
    raise SystemExit('usage: eye_ray.py -- <file.vrm>')
path = argv[0]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)

mesh = None
for o in bpy.data.objects:
    if o.type == 'MESH' and len(o.data.polygons) > 100:
        mesh = o
        break

if mesh is None:
    print('[eye_ray] FAIL: no mesh with >100 faces imported from %s' % path)
    print('[eye_ray] SUMMARY verdict=FAIL reason=no_mesh')
    raise SystemExit(1)

dg = bpy.context.evaluated_depsgraph_get()
ob = mesh.evaluated_get(dg)
me = ob.to_mesh()

mats = [m.name if m else '' for m in mesh.data.materials]
sclera_idx = [i for i, n in enumerate(mats) if SCLERA_MATERIAL in n]

pts = []
for p in me.polygons:
    if p.material_index in sclera_idx:
        pts.extend(me.vertices[i].co.copy() for i in p.vertices)

print('EYE_MATS', mats)
print('SCLERA_VERTS', len(pts))
if not pts:
    print('[eye_ray] FAIL: no sclera material/faces found (SCLERA_VERTS=0) - eye gate cannot run')
    print('[eye_ray] SUMMARY verdict=FAIL sclera_verts=0')
    raise SystemExit(1)

fails = []
hits = {}
# split left/right by x sign, use each side's centroid
for side, sign in (('left', 1), ('right', -1)):
    side_pts = [p for p in pts if (p.x * sign) > 0]
    if not side_pts:
        print('RAY %s -> NO SCLERA VERTS ON THIS SIDE' % side)
        fails.append('%s: no sclera verts' % side)
        continue
    c = Vector((sum(p.x for p in side_pts) / len(side_pts),
                sum(p.y for p in side_pts) / len(side_pts),
                sum(p.z for p in side_pts) / len(side_pts)))
    world = mesh.matrix_world @ c
    # camera-side origin: +Y for a 0.x file, -Y for a 1.0 file (see VRM_SPEC above)
    origin = world + Vector((0.0, 2.0 * FRONT_SIGN, 0.0))
    direction = (world - origin).normalized()
    # Alpha-BLEND materials (e.g. the monocle glass) are see-through in the engine: skip them and keep
    # casting, but print every skip so the exemption is visible. Opaque/MASK materials still occlude.
    skipped = []
    ray_origin = origin
    for _ in range(MAX_BLEND_SKIPS + 1):
        hit, loc, nrm, idx, obj, mw = bpy.context.scene.ray_cast(
            bpy.context.view_layer.depsgraph, ray_origin, direction)
        if not hit:
            break
        poly = obj.data.polygons[idx]
        mat = obj.data.materials[poly.material_index] if obj.data.materials else None
        if mat is not None and is_blend(mat) and len(skipped) < MAX_BLEND_SKIPS:
            skipped.append('%s@%.4f' % (mat.name, (loc - world).length))
            ray_origin = loc + direction * 1e-4
            continue
        break
    if skipped:
        print('RAY %s skipped alpha-BLEND (see-through) hits: %s' % (side, ', '.join(skipped)))
    if not hit:
        print('RAY %s centre %s -> NO HIT' % (side, [round(v, 3) for v in world]))
        fails.append('%s: ray did not hit anything' % side)
        continue
    mname = obj.data.materials[poly.material_index].name if obj.data.materials else '?'
    dist = (loc - world).length
    print('RAY %s centre %s hit %s material=%s dist=%.4f' % (
        side, [round(v, 3) for v in world], obj.name, mname, dist))
    hits[side] = '%s@%.4f' % (mname, dist)
    if not (IRIS_MATERIAL in mname or SCLERA_MATERIAL in mname):
        fails.append('%s: first hit is %s (eye is occluded)' % (side, mname))

if fails:
    print('[eye_ray] FAIL: %s' % '; '.join(fails))
    print('[eye_ray] SUMMARY verdict=FAIL sclera_verts=%d left=%s right=%s'
          % (len(pts), hits.get('left', 'none'), hits.get('right', 'none')))
    raise SystemExit(1)

print('[eye_ray] PASS: iris/sclera is the first hit on both sides')
print('[eye_ray] SUMMARY verdict=PASS sclera_verts=%d left=%s right=%s'
      % (len(pts), hits['left'], hits['right']))
ob.to_mesh_clear()
raise SystemExit(0)
