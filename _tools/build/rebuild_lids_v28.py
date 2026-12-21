"""rebuild_lids_v28.py - v27 -> v28: eyelids that cannot overshoot, and that cover the eyeball corners when closed.

blender -b <rig_v27.blend> --python rebuild_lids_v28.py -- <out.blend> <out.vrm> <report.json> [--dry] [--a0=..] ...

Owner report on v25 (Warudo, live tracking, one eye held closed, head turned):
  (1) when the auto blink fires while a lid is already closed the lids bulge out in front of the face;
  (2) with the lids closed a gap shows the eyeball.
Cause of (1), reproduced on the bench: blink, blinkLeft and blinkRight were three shape keys moving THE SAME lid vertices
from open to closed. Weights of different keys add. With blink 1 + blinkLeft 1 + blinkRight 1 the lid vertices were
driven to 3x the open->closed distance, i.e. far past the eyeball (a straight-line extrapolation of a chord), and the
shells flapped out in front of the face. The tracker / auto-blink send those keys together, so it happens in normal use.
Fix: two independent sets of lid shells per eye.
    set BOTH  : moved only by the `blink` key (both eyes),
    set SINGLE: moved only by `blinkLeft` (left eye) / `blinkRight` (right eye).
Each key still saturates at 1.0 (the tracker clamps each weight to 1), so a key can never push a lid past closed. When two
sets are closed together they sit on slightly different radii (RC_B < RC_S) so they do not z-fight; they look identical.
Cause of (2): lid shells were narrower than the visible eyeball (lateral extent from 35 deg), leaving the outer corner
open when seen from an angle. The extent is now a parameter (--a0, deg from the X axis) chosen by a visibility test:
the number of eyeball vertices visible from 15 directions (yaw -50..50, pitch -30..30) must be zero when the lids are closed.
Everything else (skin, eyeball, glass, weights) is left as v27. Lid vertices are 100 % head, normals are the closed shape's.
"""
import bpy, bmesh, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
DRY = '--dry' in argv


def opt(name, default):
    for a in argv:
        if a.startswith('--' + name + '='): return float(a.split('=', 1)[1])
    return default


RC_B = opt('rc', 0.0455)            # closed radius, set BOTH
RC_S = RC_B + 0.0004                # set SINGLE sits just outside
EDGE = opt('edge', 1.5)             # deg overlap past the middle when closed
S = opt('span', 72.0)               # deg extent from the edge
DELTA = opt('delta', 70.0)          # deg rotation open <-> closed
A0 = opt('a0', 22.0)                # deg: lateral cut (from the X axis)
NR, NS = int(opt('nr', 6)), int(opt('ns', 16))
RO = opt('ro', RC_B)                # open radius
report = {'params': dict(RC_B=RC_B, RC_S=RC_S, EDGE=EDGE, S=S, DELTA=DELTA, A0=A0, NR=NR, NS=NS, RO=RO)}

obj = bpy.data.objects['Moneybags']; me = obj.data; arm = bpy.data.objects['Armature']
mats = [m.name for m in me.materials]; I_LID = mats.index('eye_lid'); I_GLASS = mats.index('tex1')
I_SCL, I_IRIS = mats.index('eye_sclera'), mats.index('eye_iris')
vgi = {g.name: g.index for g in obj.vertex_groups}
centre = {1: arm.matrix_world @ arm.pose.bones['eye.L'].head, -1: arm.matrix_world @ arm.pose.bones['eye.R'].head}
kbs = me.shape_keys.key_blocks


def shell_pt(c, alpha_deg, theta_deg, r):
    a, t = math.radians(alpha_deg), math.radians(theta_deg)
    return c + Vector((math.cos(a), -math.cos(t) * math.sin(a), math.sin(t) * math.sin(a))) * r


bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
old = {v for f in bm.faces if f.material_index == I_LID for v in f.verts}
report['old_lid_verts_removed'] = len(old)
bmesh.ops.delete(bm, geom=list(old), context='VERTS')
uvl = bm.loops.layers.uv.active; dl = bm.verts.layers.deform.verify()
recs_all = {}     # (set, side, part) -> [(vert, open, closed)]
for setname, rc in (('B', RC_B), ('S', RC_S)):
    for side in (1, -1):
        c = centre[side]
        for part, sign in (('up', 1), ('lo', -1)):
            grid, recs, kj, closed_of, faces = [], [], {}, {}, []
            for k in range(NR + 1):
                row = []
                th_c = sign * (-EDGE + (S + EDGE) * k / NR); th_o = th_c + sign * DELTA
                for j in range(NS + 1):
                    al = A0 + (180 - 2 * A0) * j / NS
                    pc, po = shell_pt(c, al, th_c, rc), shell_pt(c, al, th_o, RO)
                    v = bm.verts.new(po); v[dl][vgi['head']] = 1.0
                    row.append(v); recs.append((v, po, pc)); kj[v] = (k, j); closed_of[v] = pc
                grid.append(row)
            for k in range(NR):
                for j in range(NS):
                    a, b, cc, d = grid[k][j], grid[k][j + 1], grid[k + 1][j + 1], grid[k + 1][j]
                    for tri in ((a, b, cc), (a, cc, d)):
                        f = bm.faces.new(tri); f.material_index = I_LID; f.smooth = True; faces.append(f)
                        for l in f.loops:
                            kk, jj = kj[l.vert]; l[uvl].uv = (jj / NS, kk / NR)
            for f in faces:
                p0, p1, p2 = (closed_of[v] for v in f.verts)
                if (p1 - p0).cross(p2 - p0).dot((p0 + p1 + p2) / 3 - c) < 0: f.normal_flip()
            recs_all[(setname, side, part)] = recs
bm.verts.index_update()
idx = {k: [(v.index, tuple(po), tuple(pc)) for (v, po, pc) in recs] for k, recs in recs_all.items()}
bm.normal_update(); bm.to_mesh(me); bm.free()

# shape keys: every key carries all lids open; each blink key closes its own set
for kb in kbs:
    for lst in idx.values():
        for i, po, pc in lst: kb.data[i].co = Vector(po)
KEYMAP = {'blink': [('B', 1), ('B', -1)], 'blinkLeft': [('S', 1)], 'blinkRight': [('S', -1)]}
for key, targets in KEYMAP.items():
    for (setname, side) in targets:
        for part in ('up', 'lo'):
            for i, po, pc in idx[(setname, side, part)]: kbs[key].data[i].co = Vector(pc)
for i, v in enumerate(me.vertices): v.co = kbs['Basis'].data[i].co
nrm = [v.normal.copy() for v in me.vertices]
for (setname, side, part), lst in idx.items():
    for i, po, pc in lst: nrm[i] = (Vector(pc) - centre[side]).normalized()
me.normals_split_custom_set_from_vertices(nrm)
me.update()
report['lid_verts'] = sum(len(l) for l in idx.values()); report['total_verts'] = len(me.vertices)

# ---------------------------------------------------------------------------------------------------------------------
# verification
dg = bpy.context.evaluated_depsgraph_get()
eyeball = {s: [] for s in (1, -1)}
for p in me.polygons:
    if p.material_index in (I_SCL, I_IRIS):
        for vi in p.vertices:
            s = 1 if me.vertices[vi].co.x > 0 else -1
            if vi not in eyeball[s]: eyeball[s].append(vi)
dirs = []
for yaw in (-50, -25, 0, 25, 50):
    for pitch in (-30, 0, 30):
        y, p = math.radians(yaw), math.radians(pitch)
        dirs.append(Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))))   # eye -> camera


def set_state(vals):
    for kb in kbs:
        if kb.name != 'Basis': kb.value = 0.0
    for k, w in vals.items(): kbs[k].value = w
    dg.update(); bpy.context.view_layer.update()
    b2 = bmesh.new(); b2.from_object(obj, dg); bmesh.ops.triangulate(b2, faces=b2.faces[:]); b2.verts.ensure_lookup_table(); b2.faces.ensure_lookup_table()
    return b2, BVHTree.FromBMesh(b2)


def visible(b2, tree, P, skip_glass=True):
    """True if P can be seen from at least one direction; glass is see-through (ignored)."""
    seen_dirs = 0
    for dvec in dirs:
        o = P + dvec * 0.5; d = -dvec; dist = 0.5; ok = True
        for _ in range(5):
            h = tree.ray_cast(o, d, dist + 0.01)
            if h[0] is None: break
            if h[3] >= dist - 3e-4: break
            if skip_glass and b2.faces[h[2]].material_index == I_GLASS:
                o = h[0] + d * 1e-4; dist = (P - o).length; continue
            ok = False; break
        seen_dirs += ok
    return seen_dirs


states = {'open': {}, 'blink=1': {'blink': 1}, 'L=1': {'blinkLeft': 1}, 'R=1': {'blinkRight': 1},
          'blink+L+R=3': {'blink': 1, 'blinkLeft': 1, 'blinkRight': 1}, 'blink=.5': {'blink': 0.5}}
ver = {}
for name, vals in states.items():
    b2, tree = set_state(vals)
    res = {}
    for side in (1, -1):
        eyevis = sum(1 for vi in eyeball[side] if visible(b2, tree, b2.verts[vi].co.copy()) > 0)
        lidvis = 0; glassfront = 0
        for (setname, s, part), lst in idx.items():
            if s != side: continue
            for i, po, pc in lst:
                P = b2.verts[i].co.copy()
                if visible(b2, tree, P) > 0: lidvis += 1
        res[str(side)] = {'eyeball_verts_visible': eyevis, 'of': len(eyeball[side]), 'lid_verts_visible': lidvis}
    ver[name] = res; b2.free()
    print('STATE %-12s' % name, res)
for kb in kbs:
    if kb.name != 'Basis': kb.value = 0.0
report['visibility'] = ver
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
if DRY: print('DRY RUN'); sys.exit(0)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('EXPORT', bpy.ops.export_scene.vrm(filepath=out_vrm))
