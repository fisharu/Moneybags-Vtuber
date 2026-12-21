"""rebuild_eyes_v19.py - v18 -> v19: real eyes (named sclera / iris materials) and sliding eyelids.

blender -b <rig_v18.blend> --python rebuild_eyes_v19.py -- <out.blend> <out.vrm> <report.json>

Why: the eyes were a thin painted lens (iris and pupil baked into the head atlas), so the eye gate had no
sclera/iris material to find, and 'blink' squashed the eyeball under the skin (brown smudge). Game frames
(f034/f036/f096) show the closed eye as an orange lid with a dark crease sliding down from the top, round
white eyeball with a green iris and black pupil sitting low in the eye.

What changes (verts 919 -> more; nothing else moves):
 * the two lens islands (verts weighted eye.L / eye.R) are deleted;
 * per eye: a UV sphere (R = 0.033 m, front half + rim) with the iris cap on a tilted axis (12 deg down)
   -> materials eye_sclera (flat white) and eye_iris (generated 256 px texture: green ring, black pupil, glint);
   weighted 100% to the eye bone; the eye bone head is moved to the sphere centre so gaze rotates about it;
 * per eye: a shallow orange eyelid dome (material eye_lid, generated texture with the crease) weighted to head.
   Open = dome collapsed vertically to the eye's top rim (zero-area, invisible); blink / blinkLeft / blinkRight
   shape keys restore the dome height, so the lid slides down.
 * old squash blink keys are rewritten; mouth keys are untouched (new verts sit at basis position in them).
"""
import bpy, bmesh, sys, json, math
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
R = 0.037                       # eyeball radius
IRIS_DEG, TILT_DEG = 24.0, 12.0  # iris cap half-angle; iris axis tilted this far below straight ahead
SEG = 16
RINGS_DEG = [0, 8, 16, 24, 36, 50, 65, 80, 95, 110]
LID_R, LID_BULGE = 0.0375, 0.005  # lid dome footprint radius and forward bulge
report = {}

obj = bpy.data.objects['Moneybags']; me = obj.data
arm = bpy.data.objects['Armature']
vg = {g.name: g.index for g in obj.vertex_groups}
n_old = len(me.vertices)

# ---- measure the old lenses (eye.L / eye.R weighted verts) --------------------------------------------------
lens = {'eye.L': [], 'eye.R': []}
for v in me.vertices:
    for g in v.groups:
        n = obj.vertex_groups[g.group].name
        if n in lens and g.weight > 0.5: lens[n].append(v.index)
centres = {}
for n, ids in lens.items():
    cs = [me.vertices[i].co for i in ids]
    cx = sum(c.x for c in cs) / len(cs); cz = sum(c.z for c in cs) / len(cs)
    fy = min(c.y for c in cs)
    centres[n] = Vector((cx, fy + R - 0.006, cz)); report[n + '_lens'] = {'verts': len(ids), 'front_y': round(fy, 4), 'cx': round(cx, 4), 'cz': round(cz, 4)}
print('LENS', report)
assert len(lens['eye.L']) == 17 and len(lens['eye.R']) == 17, 'unexpected eyeball vertex counts'

# ---- materials ------------------------------------------------------------------------------------------------
def make_image(name, size, painter):
    img = bpy.data.images.new(name, size, size, alpha=False)
    px = []
    for j in range(size):
        for i in range(size):
            px.extend(painter(i / (size - 1), j / (size - 1)) + (1.0,))
    img.pixels = px; img.pack(); img.colorspace_settings.name = 'sRGB'
    return img

def iris_paint(u, v):
    x, y = (u - 0.5) * 2, (v - 0.5) * 2; r = math.hypot(x, y)
    if r > 1.0: return (0.05, 0.16, 0.06)
    if r > 0.88: return (0.05, 0.18, 0.07)                      # dark outline ring
    if r < 0.36: base = (0.01, 0.01, 0.02)                        # pupil
    else:
        t = (r - 0.36) / 0.52; low = max(0.0, -y)                  # lighter towards the bottom of the iris
        base = (0.10 + 0.08 * t + 0.08 * low, 0.52 + 0.22 * (1 - t) + 0.1 * low, 0.16 + 0.05 * low)
    if math.hypot(x + 0.28, y - 0.30) < 0.14: return (0.97, 0.99, 1.0)   # glint
    return base

def lid_paint(u, v):                                              # v: 1 = top edge of lid, 0 = bottom
    top = (0.90, 0.52, 0.13); bot = (0.74, 0.40, 0.10)
    t = 1 - v; c = [top[k] + (bot[k] - top[k]) * t for k in range(3)]
    d = abs(v - 0.42)                                             # crease, a little below the middle
    if d < 0.035: k = 1 - d / 0.035; c = [c[i] * (1 - 0.55 * k) for i in range(3)]
    return tuple(c)

def mat_solid(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = 1.0
    m.diffuse_color = (*rgb, 1)      # Workbench / viewport display
    return m

def mat_image(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.extension = 'EXTEND'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1.0
    return m

m_sclera = mat_solid('eye_sclera', (0.93, 0.95, 1.0))
m_iris = mat_image('eye_iris', make_image('eye_iris_tex', 256, iris_paint))
m_lid = mat_image('eye_lid', make_image('eye_lid_tex', 64, lid_paint))
base_mats = len(me.materials)
for m in (m_sclera, m_iris, m_lid): me.materials.append(m)
I_SCL, I_IRIS, I_LID = base_mats, base_mats + 1, base_mats + 2

# ---- geometry ---------------------------------------------------------------------------------------------------
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for ids in lens.values() for i in ids], context='VERTS')
uvl = bm.loops.layers.uv.active
bm.faces.ensure_lookup_table()
inside = []
for f in bm.faces:
    if f.material_index >= base_mats: continue
    for c_ in centres.values():
        if min((v.co - c_).length for v in f.verts) < R * 0.95 and f.calc_center_median().y > c_.y - R:
            inside.append(f); break
report['socket_floor_faces_deleted'] = len(inside)
bmesh.ops.delete(bm, geom=inside, context='FACES_ONLY')
dl = bm.verts.layers.deform.verify()
tilt = Matrix.Rotation(math.radians(TILT_DEG), 3, 'X')          # +angle about X lowers -Y direction: (0,-1,0) -> (0,-cos,-sin)
axis = tilt @ Vector((0, -1, 0))
# check the sign: iris axis must point forward and DOWN
if axis.z > 0: axis = Vector((0, -math.cos(math.radians(TILT_DEG)), -math.sin(math.radians(TILT_DEG))))
axis.normalize()
# orthonormal frame around the axis: right = +X, up_t = axis x right ... (so texture 'up' is world up on the iris)
right = Vector((1, 0, 0)); up_t = right.cross(axis).normalized()
if up_t.z < 0: up_t = -up_t

def add_eye(side, centre):
    name = 'eye.L' if side > 0 else 'eye.R'
    verts = {}; rings = []
    pole = bm.verts.new(centre + axis * R); rings.append([pole])
    for deg in RINGS_DEG[1:]:
        th = math.radians(deg); ring = []
        for k in range(SEG):
            ph = 2 * math.pi * k / SEG
            d = axis * math.cos(th) + (right * math.cos(ph) + up_t * math.sin(ph)) * math.sin(th)
            ring.append(bm.verts.new(centre + d * R))
        rings.append(ring)
    def tri(a, b, c, th_deg, centre_uv_scale=True):
        f = bm.faces.new((a, b, c)); f.smooth = True; return f
    faces = []
    for k in range(SEG):
        faces.append(((pole, rings[1][(k + 1) % SEG], rings[1][k]), RINGS_DEG[1]))
    for r in range(1, len(rings) - 1):
        for k in range(SEG):
            a, b = rings[r][k], rings[r][(k + 1) % SEG]; c, d = rings[r + 1][k], rings[r + 1][(k + 1) % SEG]
            faces.append(((a, b, d), RINGS_DEG[r + 1])); faces.append(((a, d, c), RINGS_DEG[r + 1]))
    nfaces = []
    for vs, outer_deg in faces:
        f = bm.faces.new(vs); f.smooth = True
        iris = outer_deg <= IRIS_DEG + 1e-6
        f.material_index = I_IRIS if iris else I_SCL
        for l in f.loops:
            rel = (l.vert.co - centre).normalized(); th = math.acos(max(-1, min(1, rel.dot(axis))))
            if iris:
                lat = rel - axis * rel.dot(axis); L = lat.length
                ux = lat.dot(right) / L if L > 1e-9 else 0; uy = lat.dot(up_t) / L if L > 1e-9 else 0
                rr = th / math.radians(IRIS_DEG)
                l[uvl].uv = (0.5 + 0.5 * rr * ux, 0.5 + 0.5 * rr * uy)
            else:
                l[uvl].uv = (0.5, 0.5)
        nfaces.append(f)
    # outward winding
    for f in nfaces:
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - centre) < 0: f.normal_flip()
    allv = [pole] + [v for ring in rings[1:] for v in ring]
    for v in allv: v[dl][vg[name]] = 1.0
    return allv

def add_lid(side, centre):
    """shallow dome in front of the eye; returns (verts, open_positions, closed_positions)."""
    nr, ns = 4, 16
    zc = centre.z; y_front = centre.y - R - 0.0015
    def pos(r, k):
        if r == 0: rho, ph = 0.0, 0.0
        else: rho, ph = r / nr, 2 * math.pi * k / ns
        return Vector((centre.x + LID_R * rho * math.cos(ph), y_front - LID_BULGE * (1 - rho * rho), zc + LID_R * rho * math.sin(ph)))
    rows = [[bm.verts.new(pos(0, 0))]]
    for r in range(1, nr + 1): rows.append([bm.verts.new(pos(r, k)) for k in range(ns)])
    fs = []
    for k in range(ns): fs.append((rows[0][0], rows[1][k], rows[1][(k + 1) % ns]))
    for r in range(1, nr):
        for k in range(ns):
            a, b = rows[r][k], rows[r][(k + 1) % ns]; cc, d = rows[r + 1][k], rows[r + 1][(k + 1) % ns]
            fs.append((a, d, b)); fs.append((a, cc, d))
    allv = [rows[0][0]] + [v for ring in rows[1:] for v in ring]
    idx = {v: (r, k) for r, ring in enumerate(rows) for k, v in enumerate(ring)}
    for t in fs:
        f = bm.faces.new(t); f.material_index = I_LID; f.smooth = True
        f.normal_update()
        if f.normal.y > 0: f.normal_flip()          # lid faces look towards -Y (front)
        for l in f.loops:
            p = pos(*idx[l.vert]); l[uvl].uv = (0.5 + 0.5 * (p.x - centre.x) / LID_R * 0.999, 0.5 + 0.5 * (p.z - zc) / LID_R * 0.999)
    top = zc + LID_R
    openp = {}; closep = {}
    for v in allv:
        p = pos(*idx[v]); closep[v] = p; openp[v] = Vector((p.x, p.y, top))
        v.co = openp[v]; v[dl][vg['head']] = 1.0
    return allv, openp, closep

eye_verts = {}; lid_data = {}
for side in (1, -1):
    cen = centres['eye.L' if side > 0 else 'eye.R']
    # lens x sign: eye.L verts sit at +x in this build; guard it
    assert (cen.x > 0) == (side > 0), (side, cen)
    eye_verts[side] = add_eye(side, cen)
    lid_data[side] = add_lid(side, cen)
bm.normal_update()
# keep index order stable: record new vertex indices after to_mesh via positions
keep_old = n_old - 34
bm.verts.index_update()
eye_idx = {s: [v.index for v in eye_verts[s]] for s in eye_verts}
lid_idx = {s: [v.index for v in lid_data[s][0]] for s in lid_data}
lid_open = {s: [tuple(lid_data[s][1][v]) for v in lid_data[s][0]] for s in lid_data}
lid_closed = {s: [tuple(lid_data[s][2][v]) for v in lid_data[s][0]] for s in lid_data}
bm.to_mesh(me); bm.free()

# ---- shape keys: every key block gets the new verts at their basis position ------------------------------------
kbs = me.shape_keys.key_blocks
basis = kbs['Basis']
for kb in kbs:
    if kb.name == 'Basis': continue
    for s in (1, -1):
        for i in eye_idx[s] + lid_idx[s]:
            kb.data[i].co = basis.data[i].co
# lid basis = collapsed/open; blink keys = closed
for s in (1, -1):
    for j, i in enumerate(lid_idx[s]): basis.data[i].co = Vector(lid_open[s][j])
for kb in kbs:                                                    # make every non-blink key carry the open lid
    if kb.name in ('Basis', 'blink', 'blinkLeft', 'blinkRight'): continue
    for s in (1, -1):
        for j, i in enumerate(lid_idx[s]): kb.data[i].co = Vector(lid_open[s][j])
# blink keys: start from basis everywhere (old squash is gone with the old verts), then close the right lids
for name, sides in (('blink', (1, -1)), ('blinkLeft', (1,)), ('blinkRight', (-1,))):
    kb = kbs[name]
    for i, v in enumerate(me.vertices): kb.data[i].co = basis.data[i].co
    for s in sides:
        for j, i in enumerate(lid_idx[s]): kb.data[i].co = Vector(lid_closed[s][j])
for v in me.vertices: pass
me.update()
# the mesh's own vertex positions follow the basis key
for i, v in enumerate(me.vertices): v.co = basis.data[i].co

# lid normals: the basis lid is a zero-area sliver, so give it its closed dome's normals (front-facing) explicitly
nrm = [v.normal.copy() for v in me.vertices]
for s_ in (1, -1):
    cen_ = centres['eye.L' if s_ > 0 else 'eye.R']
    for j_, i_ in enumerate(lid_idx[s_]):
        p_ = Vector(lid_closed[s_][j_]); d_ = Vector((p_.x - cen_.x, 0.0, p_.z - cen_.z))
        nrm[i_] = Vector((d_.x * 6.0, -1.0, d_.z * 6.0)).normalized()
me.normals_split_custom_set_from_vertices(nrm)
# ---- eye bones to the eyeball centres ----------------------------------------------------------------------------
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for n in ('eye.L', 'eye.R'):
    eb = arm.data.edit_bones[n]; c = centres[n]
    eb.head = c; eb.tail = c + Vector((0, -0.05, 0))
bpy.ops.object.mode_set(mode='OBJECT')

report.update({'old_verts': n_old, 'new_verts': len(me.vertices), 'faces': len(me.polygons),
               'materials': [m.name if m else None for m in me.materials],
               'eye_verts': {str(s): len(eye_idx[s]) for s in eye_idx}, 'lid_verts': {str(s): len(lid_idx[s]) for s in lid_idx},
               'keys': [k.name for k in kbs], 'iris_axis': [round(x, 4) for x in axis]})
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
print('EYES_V19', json.dumps(report))
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
