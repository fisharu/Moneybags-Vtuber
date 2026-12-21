"""repair_v17.py - v16 -> v17 repair pass (open items 1-4 + cap UVs). New outputs only; inputs untouched.

blender -b <rig_v16.blend> --python repair_v17.py -- <out.blend> <out.vrm> <report.json>

Repairs (all measured on rig_v16, see NEXT_SESSION.md):
 1. Monocle glass: the 5 cap faces (1610-1614) that holes_fill laid OVER the tex1 glass fan (grey UV 0,0,
    overlapping, back-facing) are removed and the one wedge the fan really lacks (913,918,916) is added
    with the fan's own UVs and material 1.
 2. Monocle sink: verts 805/806/828 (monocle rim, bottom) were 100% 'spine' (build_rig part 0x21cd0 splits at
    z=1.2). They go 100% 'head'. Ears (islands 16/17) were 100% 'neck'; they go 100% 'head'.
 3. Inside-out islands: the +X hand, +X brow and +X ear have negative signed volume (all faces reversed
    against their -X mirror). They are flipped whole.
 4. Cap UVs: the 159 cap faces added v9-v16 carry stretched / zero UVs (the rainbow-stripe artifacts).
    Re-derive loop UVs from the neighbouring original faces (mirror counterpart first, else nearest-UV
    neighbour), and orient mirror-matched caps like their counterpart.
Vertex count is unchanged (919). No vertex moves. Weights change only for the verts named above.
"""
import bpy, bmesh, sys, json
from collections import deque
from mathutils import Vector, kdtree

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
N_ORIG_FACES = 1456            # faces < this index come from build_rig/v8; >= are caps added v9-v16
MONO_CAPS = {1610, 1611, 1612, 1613, 1614}
FAN_HUB, FAN_BR, FAN_TR = 913, 918, 916
MONO_SPINE_VERTS = [805, 806, 828]

obj = bpy.data.objects['Moneybags']
me = obj.data
report = {}

# ---------------------------------------------------------------- weights (object data, before bmesh)
vg = {g.name: g for g in obj.vertex_groups}
def set_single_group(vi, name):
    for g in obj.vertex_groups:
        try: g.remove([vi])
        except RuntimeError: pass
    vg[name].add([vi], 1.0, 'REPLACE')

# islands (computed on the untouched mesh)
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
isl_of_face = {}; islands = []
for f0 in bm.faces:
    if f0.index in isl_of_face: continue
    st = [f0]; isl_of_face[f0.index] = len(islands); fs = []
    while st:
        f = st.pop(); fs.append(f.index)
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in isl_of_face: isl_of_face[g.index] = len(islands); st.append(g)
    islands.append(fs)
def island_with_vert(vi): return isl_of_face[bm.verts[vi].link_faces[0].index]

# ears / brow / hand identified by geometry, not by hard-coded island numbers
def isl_bbox(i):
    vs = {v for fi in islands[i] for v in bm.faces[fi].verts}
    return (min(v.co.x for v in vs), max(v.co.x for v in vs), min(v.co.y for v in vs), max(v.co.y for v in vs),
            min(v.co.z for v in vs), max(v.co.z for v in vs)), len(vs)
def signed_volume(i):
    vs = {v for fi in islands[i] for v in bm.faces[fi].verts}
    c0 = sum((v.co for v in vs), Vector()) / len(vs); vol = 0.0
    for fi in islands[i]:
        vv = [v.co - c0 for v in bm.faces[fi].verts]
        for k in range(1, len(vv) - 1): vol += vv[0].dot(vv[k].cross(vv[k + 1])) / 6
    return vol
EARS, FLIP = [], []
for i in range(len(islands)):
    (x0, x1, y0, y1, z0, z1), nv = isl_bbox(i)
    if nv == 17 and 1.29 < z0 and z1 < 1.40 and min(abs(x0), abs(x1)) > 0.07:   # the two ear flaps (17 verts each)
        EARS.append(i)
    if signed_volume(i) < 0 and len(islands[i]) >= 20:                           # closed islands that are inside-out
        FLIP.append(i)
report['ear_islands'] = EARS
report['inside_out_islands_flipped'] = {str(i): {'faces': len(islands[i]), 'vol': round(signed_volume(i), 7)} for i in FLIP}
print('EARS', EARS, 'FLIP', FLIP)

for vi in MONO_SPINE_VERTS:
    set_single_group(vi, 'head')
ear_verts = sorted({v.index for i in EARS for fi in islands[i] for v in bm.faces[fi].verts})
for vi in ear_verts: set_single_group(vi, 'head')
report['weights'] = {'monocle_to_head': MONO_SPINE_VERTS, 'ear_verts_to_head': ear_verts}
bm.free()

# ---------------------------------------------------------------- geometry (bmesh, shape keys kept)
bm = bmesh.new(); bm.from_mesh(me)
bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
uv = bm.loops.layers.uv.active
assert len(bm.verts) == 919 and len(bm.faces) == 1615, (len(bm.verts), len(bm.faces))

# (3) flip inside-out islands whole
flip_faces = [bm.faces[fi] for i in FLIP for fi in islands[i]]
bmesh.ops.reverse_faces(bm, faces=flip_faces)
bm.faces.ensure_lookup_table()

# (1) monocle glass: drop overlapping caps, add the one wedge the fan lacks
dead = [bm.faces[i] for i in MONO_CAPS]
assert all(all(v.index in range(911, 919) for v in f.verts) for f in dead)
fan_uv = {}
for fi in range(1450, 1456):
    for l in bm.faces[fi].loops: fan_uv[l.vert.index] = l[uv].uv.copy()
bmesh.ops.delete(bm, geom=dead, context='FACES_ONLY')
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
tri = [bm.verts[FAN_HUB], bm.verts[FAN_BR], bm.verts[FAN_TR]]
nf = bm.faces.new(tri)
nf.normal_update()
if nf.normal.y > 0: nf.normal_flip()
nf.material_index = 1
for l in nf.loops: l[uv].uv = fan_uv[l.vert.index]
report['monocle'] = {'caps_removed': sorted(MONO_CAPS), 'wedge_added': [FAN_HUB, FAN_BR, FAN_TR], 'wedge_normal': [round(x, 3) for x in (nf.normal_update() or nf.normal)]}
bm.faces.ensure_lookup_table()

# the deleted faces were the last caps, so the remaining caps are indices 1456..1609 and nf is last
caps = [f for f in bm.faces if N_ORIG_FACES <= f.index < len(bm.faces) - 1]
# original faces whose UVs the extractor lost (all loops at 0,0) are re-derived the same way as caps
zero_orig = [f for f in bm.faces if f.index < N_ORIG_FACES and f.material_index == 0
             and all(abs(l[uv].uv.x) < 1e-9 and abs(l[uv].uv.y) < 1e-9 for l in f.loops)]
report['zero_uv_original_faces'] = [f.index for f in zero_orig]
UV_MAX = 0.12                     # a face whose longest UV edge exceeds this bridges two atlas islands
def uv_bad(f):
    uvs = [l[uv].uv for l in f.loops]
    return (all(u.length < 1e-9 for u in uvs)
            or max((uvs[i] - uvs[(i + 1) % len(uvs)]).length for i in range(len(uvs))) > UV_MAX)
# only faces whose UVs are provably bad are touched; every other cap keeps its v16 UVs
redo = [f for f in caps if uv_bad(f)] + zero_orig
orig = {f.index for f in bm.faces} - {f.index for f in redo}
report['cap_faces_reuv'] = len(redo)

# (4) cap UVs: mirror counterpart first, else nearest-UV neighbour (BFS from original faces)
kv = kdtree.KDTree(len(bm.verts))
for v in bm.verts: kv.insert(v.co, v.index)
kv.balance()
def mirror_vert(v):
    co, idx, d = kv.find(Vector((-v.co.x, v.co.y, v.co.z)))
    return idx if d < 0.0015 and idx != v.index else None
fkey = {}
for f in bm.faces:
    if f.index in orig: fkey[frozenset(v.index for v in f.verts)] = f
done = set(orig); mirrored = 0
for f in redo:
    mv = [mirror_vert(v) for v in f.verts]
    if None in mv: continue
    g = fkey.get(frozenset(mv))
    if g is None: continue
    guv = {l.vert.index: l[uv].uv.copy() for l in g.loops}
    for l in f.loops: l[uv].uv = guv[mirror_vert(l.vert)]
    # orientation: reflected counterpart normal should match this cap's normal
    if f.index >= N_ORIG_FACES and Vector((-g.normal.x, g.normal.y, g.normal.z)).dot(f.normal) < 0: f.normal_flip()
    f.material_index = g.material_index
    done.add(f.index); mirrored += 1
report['cap_faces_mirror_matched'] = mirrored

queue = deque(); pending = {f.index: f for f in redo if f.index not in done}
def neighbours(f, edge_only):
    out = []
    if edge_only:
        for e in f.edges:
            for g in e.link_faces:
                if g is not f: out.append(g)
    else:
        for v in f.verts:
            for g in v.link_faces:
                if g is not f: out.append(g)
    return out
progress = True; reuv_n = 0; unresolved = []
while pending and progress:
    progress = False
    for edge_only in (True, False):
        for fi in list(pending):
            f = pending[fi]
            nb = [g for g in neighbours(f, edge_only) if g.index in done]
            if not nb: continue
            # anchor: the UV centroid of the neighbour sharing the most vertices with f
            nb.sort(key=lambda g: -len(set(g.verts) & set(f.verts)))
            g0 = nb[0]; anchor = sum((l[uv].uv for l in g0.loops), Vector((0, 0))) / len(g0.loops)
            for l in f.loops:
                cands = [m[uv].uv.copy() for gg in l.vert.link_faces if gg.index in done and gg is not f for m in gg.loops if m.vert == l.vert]
                if cands: l[uv].uv = min(cands, key=lambda c: (c - anchor).length)
            f.material_index = g0.material_index
            done.add(fi); del pending[fi]; progress = True; reuv_n += 1
        if progress: break
report['cap_faces_neighbour_uv'] = reuv_n

# a cap that bridges two atlas islands cannot carry one consistent UV; collapse it to a single texel
# (flat neighbour colour) rather than stretching a rainbow across the atlas.
collapsed = []
for f in redo:
    uvs = [l[uv].uv for l in f.loops]
    if max((uvs[i] - uvs[(i + 1) % len(uvs)]).length for i in range(len(uvs))) > UV_MAX or all(u.length < 1e-9 for u in uvs):
        nbs = [g for e in f.edges for g in e.link_faces if g is not f and g.index in orig]
        ref = max(nbs, key=lambda g: (abs(g.normal.dot(f.normal)), g.calc_area())) if nbs else None
        if ref is None: continue
        c = sum((l[uv].uv for l in ref.loops), Vector((0, 0))) / len(ref.loops)
        for l in f.loops: l[uv].uv = c
        collapsed.append(f.index)
# second chance for a collapsed cap: borrow the UVs of its mirror face if that one kept a coherent mapping.
# Exact vertex mirror first; otherwise the nearest non-redo face to the mirrored centroid (feet are not exactly symmetric).
zero_idx = {z.index for z in zero_orig}
fkey_all = {frozenset(v.index for v in g.verts): g for g in bm.faces}
kf = kdtree.KDTree(len(bm.faces))
for g in bm.faces:
    if g.index not in collapsed and g.index not in zero_idx and g.index != nf.index: kf.insert(g.calc_center_median(), g.index)
kf.balance()
borrowed = []
for fi in list(collapsed):
    f = bm.faces[fi]; mv = [mirror_vert(v) for v in f.verts]
    g = fkey_all.get(frozenset(mv)) if None not in mv else None
    if g is not None and g.index not in collapsed and g.index not in zero_idx:
        guv = {l.vert.index: l[uv].uv.copy() for l in g.loops}
        for l in f.loops: l[uv].uv = guv[mirror_vert(l.vert)]
    else:
        c = f.calc_center_median(); co, gi, d = kf.find(Vector((-c.x, c.y, c.z)))
        g = bm.faces[gi]
        if d > 0.03 or g.material_index != f.material_index or any(l[uv].uv.length < 1e-9 for l in g.loops): continue
        gl = list(g.loops)
        for l in f.loops:
            m = Vector((-l.vert.co.x, l.vert.co.y, l.vert.co.z))
            l[uv].uv = min(gl, key=lambda q: (q.vert.co - m).length)[uv].uv.copy()
    borrowed.append(fi); collapsed.remove(fi)
report['cap_faces_collapsed_to_one_texel'] = collapsed
report['cap_faces_borrowed_from_mirror_after_collapse'] = borrowed
report['cap_faces_unresolved'] = sorted(pending)

# material of mirror-matched / neighbour caps may have changed; the glass fan keeps 1
bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()

# sanity
print('V', len(me.vertices), 'F', len(me.polygons), 'keys', [k.name for k in me.shape_keys.key_blocks])
report['counts'] = {'verts': len(me.vertices), 'faces': len(me.polygons)}
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
print('REPAIR_V17', json.dumps(report))
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
