"""Gate: the mouth throat must be ONE welded shell.

Why: the flat-image aperture component count measures throat that is visible and split by skin
sitting in front of the cavity. The round-28 raycast map proved the 2,917 px pocket is ringed
entirely by skin blocks (240 of 240 ring blocks), so that count is an occlusion metric, not a
hole count. This gate checks the topology the count was standing in for: after welding duplicate
seam vertices, the throat material must be a single connected shell. A split throat island is a
real hidden hole and fails. The other mouth materials are reported per material but not held to
one shell - the tongue and teeth are separate patches by design.

Usage: blender -b --python mouth_shells.py -- <file.vrm>
Summary keys: verdict, throat_shells, throat_faces, mouth_materials, mouth_shells
"""
import sys
from collections import defaultdict

import addon_utils
import bpy
import bmesh

argv = sys.argv[sys.argv.index('--') + 1:]
src = argv[0]

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.blender_org.vrm', default_set=True, persistent=True)
bpy.ops.import_scene.gltf(filepath=src)
mesh = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
me = mesh.data

bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()

mat_names = [m.name if m else None for m in me.materials]


def mat_of(f):
    mi = f.material_index
    return mat_names[mi] if mi is not None and 0 <= mi < len(mat_names) else None


def shell_count(faces):
    """Flood fill over shared vertices (edge adjacency) -> (shells, faces)."""
    vset = set()
    for f in faces:
        vset.update(f.verts)
    parent = {v: v for v in vset}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    edge_faces = defaultdict(list)
    for f in faces:
        for e in f.edges:
            edge_faces[e].append(f)
    for e, fs in edge_faces.items():
        if len(fs) > 1:
            union(fs[0].verts[0], fs[1].verts[0])
    roots = defaultdict(int)
    for f in faces:
        roots[find(f.verts[0])] += 1
    return len(roots), len(faces)


bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.faces.ensure_lookup_table()

throat = [f for f in bm.faces if (mat_of(f) or '').lower().startswith('mouth_throat')]
mouth = [f for f in bm.faces if (mat_of(f) or '').lower().startswith('mouth_')]
n_mouth_materials = len({(mat_of(f) or '').lower() for f in mouth})

if not throat:
    print('[mouth_shells] no mouth_throat material - gate not applicable')
    print('SUMMARY verdict=SKIP throat_shells=0 throat_faces=0 mouth_materials=%d mouth_shells=0'
          % n_mouth_materials)
    sys.exit(0)

n_shells, n_faces = shell_count(throat)

per_mat = {}
for f in mouth:
    per_mat.setdefault((mat_of(f) or '').lower(), []).append(f)
parts = []
for m in sorted(per_mat):
    s, _ = shell_count(per_mat[m])
    parts.append('%s=%d' % (m.replace('mouth_', ''), s))
print('[mouth_shells] throat faces=%d shells=%d | %s' % (n_faces, n_shells, ' '.join(parts)))

ok = n_shells == 1
print('SUMMARY verdict=%s throat_shells=%d throat_faces=%d mouth_materials=%d mouth_shells=%s'
      % ('PASS' if ok else 'FAIL', n_shells, n_faces, n_mouth_materials, '/'.join(p.split('=')[1] for p in parts)))
sys.exit(0 if ok else 1)