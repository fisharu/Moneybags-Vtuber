"""fix_winding_v8.py - repair face winding on the joined Moneybags mesh (rig v7 -> v8).

blender -b <rig_v7.blend> --python fix_winding_v8.py -- <out.blend> <out.vrm> <report.json>

Method (no edits to ps2_edb.py, no change to vertices, UVs, weights or shape keys):
1. Edge-propagation: faces sharing a mesh edge get a consistent traversal direction (BFS per
   connected component). Non-manifold edges are counted, not forced.
2. Per component, two independent votes on the single outward sign:
   a. centroid vote  - sum of sign(n . (face_centre - component_centre)) on the consistent normals
   b. UV vote        - sign of the UV signed area on the consistent loop order; coherence =
                       |mean sign|. The UV->outward convention is calibrated on the large,
                       high-coherence components where the centroid vote is trusted.
3. Decision: when the votes agree, use them. When they disagree and UV coherence >= 0.9 with
   >= 20 faces, use UV. Otherwise keep the centroid vote and flag the component.
4. Apply by reversing loop order where the target differs from the v7 state. Exports the VRM.
"""
import bpy, bmesh, sys, json, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]

obj = bpy.data.objects['Moneybags']
mesh = obj.data
bm = bmesh.new(); bm.from_mesh(mesh)
bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
uv = bm.loops.layers.uv.active

raw_vs = []  # raw loop vertex indices per face (v7 order)
raw_dirs = []
for f in bm.faces:
    vs = [l.vert.index for l in f.loops]
    raw_vs.append(vs)
    raw_dirs.append({(vs[i], vs[(i + 1) % len(vs)]) for i in range(len(vs))})

# undirected edge -> faces
edge_faces = {}
for f in bm.faces:
    for e in f.edges:
        edge_faces.setdefault(e.index, []).append(f.index)
nonmanifold_edges = sum(1 for e in bm.edges if len(e.link_faces) > 2)

# 1. BFS consistent orientation per component
flip = {}
comp_of = {}
comps = []
for seed in range(len(bm.faces)):
    if seed in comp_of: continue
    cid = len(comps); comp_of[seed] = cid; flip[seed] = False
    members = [seed]; stack = [seed]; conflicts = 0
    while stack:
        f = stack.pop()
        eff = raw_vs[f][::-1] if flip[f] else raw_vs[f]
        eff_dirs = {(eff[i], eff[(i + 1) % len(eff)]) for i in range(len(eff))}
        for e in bm.faces[f].edges:
            for g in edge_faces[e.index]:
                if g == f: continue
                a, b = e.verts[0].index, e.verts[1].index
                # neighbour must traverse the shared edge opposite to f
                want = (b, a) if (a, b) in eff_dirs else (a, b)
                if g in comp_of:
                    g_eff = raw_vs[g][::-1] if flip[g] else raw_vs[g]
                    g_dirs = {(g_eff[i], g_eff[(i + 1) % len(g_eff)]) for i in range(len(g_eff))}
                    if want not in g_dirs: conflicts += 1
                    continue
                gd = raw_dirs[g]
                flip[g] = (want not in gd)
                comp_of[g] = cid; members.append(g); stack.append(g)
    comps.append({'faces': members, 'conflicts': conflicts})

# effective normals / UV areas on the consistent loop order
def eff_vs(f): return raw_vs[f][::-1] if flip[f] else raw_vs[f]
def uv_area(f):
    loops = list(bm.faces[f].loops)
    uvs = [l[uv].uv for l in loops]
    if flip[f]: uvs = uvs[::-1]
    k = len(uvs)
    return sum(uvs[i].x * uvs[(i + 1) % k].y - uvs[(i + 1) % k].x * uvs[i].y for i in range(k))
def eff_normal(f):
    fc = bm.faces[f]
    n = fc.normal.copy()
    return -n if flip[f] else n

stats = []
for c in comps:
    fs = c['faces']
    cen = Vector((0, 0, 0)); cnt = 0
    for f in fs:
        for vi in raw_vs[f]: cen += bm.verts[vi].co; cnt += 1
    cen /= max(cnt, 1)
    cvote = 0.0; uvsum = 0.0; uvn = 0
    for f in fs:
        fc = bm.faces[f]
        cvote += 1 if eff_normal(f).dot(fc.calc_center_median() - cen) > 0 else -1
        a = uv_area(f)
        if abs(a) > 1e-9:
            uvsum += 1 if a > 0 else -1; uvn += 1
    n = len(fs)
    stats.append({'n': n, 'cvote': cvote / n, 'uvcoh': (uvsum / uvn) if uvn else 0.0,
                  'conflicts': c['conflicts'], 'cen': list(cen)})

# 2. calibrate UV convention on large, coherent components where centroid is trusted
big = [s for s in stats if s['n'] >= 20 and abs(s['cvote']) >= 0.6 and abs(s['uvcoh']) >= 0.9]
k_sign = 0
if big:
    k_sign = 1 if sum((1 if (s['cvote'] > 0) == (s['uvcoh'] > 0) else -1) * s['n'] for s in big) >= 0 else -1
for s in stats:
    centroid_out = 1 if s['cvote'] >= 0 else -1
    uv_out = k_sign * (1 if s['uvcoh'] >= 0 else -1)
    coherent = abs(s['uvcoh']) >= 0.9 and s['n'] >= 20
    if centroid_out == uv_out or not coherent:
        s['outward'] = centroid_out; s['basis'] = 'agree' if centroid_out == uv_out else 'centroid(uv-incoherent)'
    else:
        s['outward'] = uv_out; s['basis'] = 'uv(coherent, overrode centroid)'
    s['disagree'] = centroid_out != uv_out

# 3. apply: target loop order = consistent order * outward sign; raw order is v7.
#    v7 raw normal is what v7 shipped; reverse where the target differs.
flipped_faces = 0
per_region = {'head_z>1.0': 0, 'body_other': 0}
for c, s in zip(comps, stats):
    comp_flip = (s['outward'] < 0)
    for f in c['faces']:
        target_reversed = flip[f] != comp_flip
        if target_reversed:
            bm.faces[f].normal_flip(); flipped_faces += 1
            per_region['head_z>1.0' if bm.faces[f].calc_center_median().z > 1.0 else 'body_other'] += 1
bm.to_mesh(mesh); bm.free()

report = {
    'faces': len(raw_vs), 'components': len(comps), 'nonmanifold_edges': nonmanifold_edges,
    'k_uv_sign': k_sign, 'faces_reversed_vs_v7': flipped_faces, 'reversed_by_region': per_region,
    'components_detail': [{'n': s['n'], 'cvote': round(s['cvote'], 3), 'uvcoh': round(s['uvcoh'], 3),
                           'conflicts': s['conflicts'], 'basis': s['basis'], 'outward': s['outward'],
                           'cen': [round(x, 3) for x in s['cen']]} for s in sorted(stats, key=lambda x: -x['n'])],
}
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
print('WINDING_REPORT', json.dumps({k: v for k, v in report.items() if k != 'components_detail'}))

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
