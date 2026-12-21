"""rebuild_lids_v24.py - v23 -> v24: upper + lower eyelids that meet in the middle (replaces the single sliding dome).

blender -b <rig_v23.blend> --python rebuild_lids_v24.py -- <out.blend> <out.vrm> <report.json> [--dry]

Owner report on v23 (Warudo): (1) only one lid came down, from the top; (2) when the eye is open a thin line of lid
hovered above both eyes; (3) the lid above the monocle passed in front of the monocle glass.
Cause: v19's lid was one flat dome parked at the top of the eye on a plane 4.4 cm in front of the eye centre (in front
of the skin rim, hence the line), and the monocle glass sits only 3.8 cm from the eye centre on the monocle side.

New lids, per eye: two spherical shells centred on the eyeball centre.
  closed state  : radius RC_UP / RC_LO (just inside the glass distance, just outside the eyeball R = 0.037), the upper
                  shell spans elevation -EDGE..S deg, the lower +EDGE..-S, so the edges overlap slightly at the middle.
  open state    : each shell rotated by DELTA deg about the eye's X axis (up / down, away from the middle) and pushed out
                  to radius ro, so the straight-line (linear shape key) path never dips inside the eyeball and the open
                  shell sits behind the skin rim. ro is solved numerically from the path, not guessed.
Shape keys blink / blinkLeft / blinkRight move the lid vertices from the open state to the closed state; every other key
carries the open state. Lid vertices are weighted 100% to head. The eye_lid texture is repainted (dark crease at the
lid edge, orange skin elsewhere). Nothing else in the mesh changes.
v24 -> v25 fix: lid normals are set from the closed shape (see below); the v24 file is kept as evidence of the dark lower lid.
Verification (printed + in the report): per state (blink 0 .. 1) how many lid vertices are visible from the front and
four oblique directions, and whether any visible lid vertex of the monocle eye lies in front of the glass.
"""
import bpy, bmesh, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
DRY = '--dry' in argv

R_EYE = 0.037                    # eyeball radius (rebuild_eyes_v19)


def opt(name, default):
    """--name=value on the command line overrides a parameter (used by the parameter search)."""
    for a in argv:
        if a.startswith('--' + name + '='): return float(a.split('=', 1)[1])
    return default


RC_UP = opt('rc', 0.0376); RC_LO = RC_UP + 0.0001   # closed-lid radius; just outside the eyeball (0.037)
EDGE = opt('edge', 1.5)          # deg: lids overlap this far past the middle when closed
S = opt('span', 72.0)            # deg: shell extent from the edge
DELTA = opt('delta', 57.0)       # deg: open <-> closed rotation
A0 = opt('a0', 30.0)             # deg: lateral extent (colatitude from the X axis); 30 deg = the eyeball's own width
NR, NS = 8, 20                   # rings along elevation, segments across
MIN_PATH_R = opt('minr', 0.0375) # the linear blink path must stay outside the eyeball up to w = W_MAX
W_MAX = opt('wmax', 0.6)
GLASS_DZ = opt('glassdz', 0.006) # monocle glass moved this far towards the camera (-Y), glass vertices only
report = {'params': dict(RC_UP=RC_UP, RC_LO=RC_LO, EDGE=EDGE, S=S, DELTA=DELTA, A0=A0, NR=NR, NS=NS, MIN_PATH_R=MIN_PATH_R, W_MAX=W_MAX, GLASS_DZ=GLASS_DZ)}

obj = bpy.data.objects['Moneybags']; me = obj.data
arm = bpy.data.objects['Armature']
mats = [m.name for m in me.materials]
I_LID = mats.index('eye_lid')
vgi = {g.name: g.index for g in obj.vertex_groups}
centre = {1: arm.matrix_world @ arm.pose.bones['eye.L'].head, -1: arm.matrix_world @ arm.pose.bones['eye.R'].head}


def shell_pt(c, alpha_deg, theta_deg, r):
    a, t = math.radians(alpha_deg), math.radians(theta_deg)
    return c + Vector((math.cos(a), -math.cos(t) * math.sin(a), math.sin(t) * math.sin(a))) * r


def solve_ro(rc, delta_deg):
    """smallest open radius so the path edge-vertex point stays >= MIN_PATH_R from the centre for w in [0, W_MAX]."""
    d = math.radians(delta_deg)
    ro = rc
    while ro < 0.2:
        ok = True
        for k in range(0, 101):
            w = W_MAX * k / 100
            # point at elevation 0 (closed) and elevation delta (open), same lateral direction (alpha = 90)
            pc = Vector((0, -rc, 0)); po = Vector((0, -math.cos(d) * ro, math.sin(d) * ro))
            if ((1 - w) * po + w * pc).length < MIN_PATH_R: ok = False; break
        if ok: return ro
        ro += 0.0002
    raise RuntimeError('no ro')


RO_OPT = opt('ro', 0.0)
RO_UP, RO_LO = (RO_OPT, RO_OPT) if RO_OPT > 0 else (solve_ro(RC_UP, DELTA), solve_ro(RC_LO, DELTA))
report['ro'] = {'up': round(RO_UP, 4), 'lo': round(RO_LO, 4)}
print('RO', report['ro'])

# ---- paint the lid texture (v = 0 at the lid edge) ------------------------------------------------------------------
img = bpy.data.images['eye_lid_tex']
SZ = 64
if img.size[0] != SZ: img.scale(SZ, SZ)
px = []
for j in range(SZ):
    v = j / (SZ - 1)        # image row j <-> uv v
    for i in range(SZ):
        top = (0.93, 0.55, 0.15); deep = (0.78, 0.43, 0.11)
        t = min(1.0, v / 0.6); c = [top[k] + (deep[k] - top[k]) * t for k in range(3)]
        if v < 0.10:                                  # dark crease / lash line at the lid edge
            k = 1 - v / 0.10; c = [c[q] * (1 - 0.8 * k) + 0.05 * k for q in range(3)]
        px.extend(c + [1.0])
img.pixels = px; img.pack()

# ---- remove the old lids, add the new shells ------------------------------------------------------------------------
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
old = {v for f in bm.faces if f.material_index == I_LID for v in f.verts}
report['old_lid_verts_removed'] = len(old)
bmesh.ops.delete(bm, geom=list(old), context='VERTS')
uvl = bm.loops.layers.uv.active
dl = bm.verts.layers.deform.verify()
new_info = {}      # (side, 'up'/'lo') -> list of (vert, open_pos, closed_pos)
for side in (1, -1):
    c = centre[side]
    for part, sign in (('up', 1), ('lo', -1)):
        rc = RC_UP if part == 'up' else RC_LO
        ro = RO_UP if part == 'up' else RO_LO
        grid = []
        recs = []
        kj = {}; closed_of = {}; part_faces = []
        for k in range(NR + 1):
            row = []
            th_c = sign * (-EDGE + (S + EDGE) * k / NR)            # closed elevation of this ring
            th_o = th_c + sign * DELTA                              # open elevation
            for j in range(NS + 1):
                al = A0 + (180 - 2 * A0) * j / NS
                pc, po = shell_pt(c, al, th_c, rc), shell_pt(c, al, th_o, ro)
                v = bm.verts.new(po); v[dl][vgi['head']] = 1.0
                row.append(v); recs.append((v, po, pc)); kj[v] = (k, j); closed_of[v] = pc
            grid.append(row)
        for k in range(NR):
            for j in range(NS):
                a, b, cc, d = grid[k][j], grid[k][j + 1], grid[k + 1][j + 1], grid[k + 1][j]
                for tri in ((a, b, cc), (a, cc, d)):
                    f = bm.faces.new(tri); f.material_index = I_LID; f.smooth = True
                    part_faces.append(f)
                    for l in f.loops:
                        kk, jj = kj[l.vert]; l[uvl].uv = (jj / NS, kk / NR)
        # outward winding: normals must point away from the eye centre (judged on the CLOSED positions)
        for f in part_faces:
            p0, p1, p2 = (closed_of[v] for v in f.verts)
            if (p1 - p0).cross(p2 - p0).dot((p0 + p1 + p2) / 3 - c) < 0: f.normal_flip()
        new_info[(side, part)] = recs
bm.verts.index_update()
idx = {k: [(v.index, tuple(po), tuple(pc)) for (v, po, pc) in recs] for k, recs in new_info.items()}
bm.normal_update(); bm.to_mesh(me); bm.free()

# ---- shape keys -----------------------------------------------------------------------------------------------------
kbs = me.shape_keys.key_blocks; basis = kbs['Basis']
lid_all = [i for k in idx for (i, _, _) in idx[k]]
for kb in kbs:                                         # reset every key on the lid vertices to the open state first
    for (side, part), lst in idx.items():
        for i, po, pc in lst: kb.data[i].co = Vector(po)
for name, sides in (('blink', (1, -1)), ('blinkLeft', (1,)), ('blinkRight', (-1,))):
    kb = kbs[name]
    for (side, part), lst in idx.items():
        if side in sides:
            for i, po, pc in lst: kb.data[i].co = Vector(pc)
for i, v in enumerate(me.vertices): v.co = basis.data[i].co
me.update()

# ---- monocle glass: move its vertices towards the camera so the closed lid sits behind it ---------------------------
gverts = sorted({v for p in me.polygons if p.material_index == mats.index('tex1') for v in p.vertices})
for kb in kbs:
    for i in gverts: kb.data[i].co.y -= GLASS_DZ
for i in gverts: me.vertices[i].co.y -= GLASS_DZ
me.update()
report['glass_verts_moved'] = len(gverts)

# ---- lid normals: the basis (open) lids are rotated away from the camera, so their own normals would light the closed lid
# as if it faced up / down (v24: lower lid rendered dark olive in Warudo). Use the CLOSED shape's outward normals.
nrm = [v.normal.copy() for v in me.vertices]
for (side, part), lst in idx.items():
    for i, po, pc in lst: nrm[i] = (Vector(pc) - centre[side]).normalized()
me.normals_split_custom_set_from_vertices(nrm)
report['new_lid_verts'] = len(lid_all); report['total_verts'] = len(me.vertices)

# ---- verification: visibility of the lid vertices per blink state --------------------------------------------------
dg = bpy.context.evaluated_depsgraph_get()
def state_bvh(w):
    for kb in kbs:
        if kb.name != 'Basis': kb.value = 0.0
    kbs['blink'].value = w
    dg.update(); bpy.context.view_layer.update()
    ev = obj.evaluated_get(dg)
    b2 = bmesh.new(); b2.from_object(obj, dg)
    bmesh.ops.triangulate(b2, faces=b2.faces[:])
    b2.verts.ensure_lookup_table(); b2.faces.ensure_lookup_table()
    return b2, BVHTree.FromBMesh(b2), [v.co.copy() for v in b2.verts]


dirs = [Vector((0, -1, 0)), Vector((0.27, -1, 0)).normalized(), Vector((-0.27, -1, 0)).normalized(),
        Vector((0, -1, 0.27)).normalized(), Vector((0, -1, -0.27)).normalized()]     # front and +-15 deg
ver = {}
lid_mat = I_LID; glass_mat = mats.index('tex1')
for w in (0.0, 0.25, 0.5, 0.75, 1.0):
    b2, tree, _ = state_bvh(w)
    # lid vertex positions in this state, by matching vertex index of the *mesh* (bmesh from_object keeps order)
    res = {}
    for side in (1, -1):
        vis = 0; tot = 0; glass_viol = 0; rowvis = {}; viol_list = []
        for part in ('up', 'lo'):
            for n_, (i, po, pc) in enumerate(idx[(side, part)]):
                P = b2.verts[i].co.copy(); tot += 1; seen = False; viol = False
                for dvec in dirs:
                    o = P + dvec * 1.0; d = -dvec; glass_front = False; blocked = False   # dvec points from the eye to the camera
                    for _ in range(6):
                        h = tree.ray_cast(o, d, (P - o).length + 0.01)
                        if h[0] is None or h[3] > (P - o).length - 1e-4: break
                        m = b2.faces[h[2]].material_index
                        if m == glass_mat: glass_front = True; o = h[0] + d * 1e-4; continue
                        blocked = True; break
                    if not blocked:
                        seen = True
                        # is the glass BEHIND this visible lid vertex along the ray?
                        h2 = tree.ray_cast(P + d * 1e-4, d, 0.05)
                        if h2[0] is not None and b2.faces[h2[2]].material_index == glass_mat and not glass_front: viol = True
                vis += seen; glass_viol += viol
                if seen:
                    rowvis[(part, n_ // (NS + 1))] = rowvis.get((part, n_ // (NS + 1)), 0) + 1
                    if '--vis' in argv and w == 0.0: print('   VIS side', side, part, 'k', n_ // (NS + 1), 'j', n_ % (NS + 1), 'rel', tuple(round(x, 4) for x in (P - centre[side])))
                if viol: viol_list.append((part, n_ // (NS + 1), n_ % (NS + 1), tuple(round(x, 4) for x in (P - centre[side]))))
        res[side] = {'visible': vis, 'of': tot, 'lid_in_front_of_glass': glass_viol}
        if '--vis' in argv and w == 0.0:
            print('  VISLIST side', side, [(part, n_ // (NS + 1), n_ % (NS + 1)) for part in ('up', 'lo') for n_, (i, po, pc) in enumerate(idx[(side, part)]) if (part, n_ // (NS + 1)) in rowvis and False])
        if '--rows' in argv: print('  ROWS side', side, 'w', w, sorted(rowvis.items()), 'VIOL', viol_list[:8])
    ver[str(w)] = res
    b2.free()
    print('STATE blink=%.2f' % w, res)
for kb in kbs:
    if kb.name != 'Basis': kb.value = 0.0
report['visibility'] = ver
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
if DRY: print('DRY RUN'); sys.exit(0)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('EXPORT', bpy.ops.export_scene.vrm(filepath=out_vrm))
