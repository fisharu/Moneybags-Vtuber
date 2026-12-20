"""Order-aware, same-topology per-vertex comparison - correct replacement for compare_rest.py.

Loads the largest mesh from each of two artifacts and requires them to share the SAME vertex count
and order, then reports the per-vertex displacement (vertex i of A against vertex i of B) in
millimetres. Unlike the old compare_rest.py - which compared a 934-vertex blend against a
12,964-vertex VRM, order-blind, and returned identical numbers for matching, mismatched and
vertex-scrambled input - this refuses any pair whose topologies differ, so a mismatched or scrambled
pair is caught instead of averaged away.

Usage:
  blender -b --factory-startup --python-exit-code 1 --python vertex_compare.py -- <a> <b>
  (each of <a>/<b> may be a .blend, .glb or .vrm)

Exit codes:
  0  max per-vertex displacement within tolerance (matching input)
  1  displacement over tolerance (mismatched or vertex-scrambled input)
  2  the two meshes do not share topology - refused, a per-vertex comparison would be meaningless

Environment:
  VC_MAX_MM   max allowed per-vertex displacement in millimetres (default 1.0)
  VC_TOL_MM   per-vertex tolerance counted in the outlier tally (default 0.1)
"""
import os
import sys

import bpy

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(argv) < 2:
    raise SystemExit('usage: vertex_compare.py -- <a.(blend|glb|vrm)> <b.(blend|glb|vrm)>')
MAX_MM = float(os.environ.get('VC_MAX_MM', '1.0'))
TOL_MM = float(os.environ.get('VC_TOL_MM', '0.1'))


def largest_mesh(path):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    if path.lower().endswith('.blend'):
        bpy.ops.wm.open_mainfile(filepath=path)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    if not meshes:
        raise SystemExit('[vc] no mesh in %s' % path)
    mesh = max(meshes, key=lambda o: len(o.data.vertices))
    return [v.co.copy() for v in mesh.data.vertices], mesh.name


A, aname = largest_mesh(os.path.abspath(argv[0]))
B, bname = largest_mesh(os.path.abspath(argv[1]))
print('[vc] A %s (%s) verts %d' % (aname, argv[0], len(A)))
print('[vc] B %s (%s) verts %d' % (bname, argv[1], len(B)))

if len(A) != len(B):
    print('[vc] REFUSED: %d vs %d vertices - different topologies; a per-vertex comparison is '
          'meaningless (this is exactly the case the old compare_rest.py silently averaged away)'
          % (len(A), len(B)))
    print('[vc] SUMMARY verdict=REFUSED verts_a=%d verts_b=%d' % (len(A), len(B)))
    raise SystemExit(2)

dists = sorted((A[i] - B[i]).length * 1000.0 for i in range(len(A)))    # mm
n = len(dists)
mx = dists[-1]
mean = sum(dists) / n
p99 = dists[min(n - 1, int(n * 0.99))]
outliers = sum(1 for d in dists if d > TOL_MM)
print('[vc] per-vertex displacement (mm): mean %.4f  p99 %.4f  max %.4f  >%.2fmm %d/%d'
      % (mean, p99, mx, TOL_MM, outliers, n))

order = sorted(range(len(A)), key=lambda i: (A[i] - B[i]).length, reverse=True)[:10]
for i in order:
    d = (A[i] - B[i]).length * 1000.0
    if d <= TOL_MM:
        break
    print('[vc] worst vert %d  %.3f mm  A(%.4f,%.4f,%.4f) B(%.4f,%.4f,%.4f)'
          % (i, d, A[i].x, A[i].y, A[i].z, B[i].x, B[i].y, B[i].z))

if mx > MAX_MM:
    print('[vc] FAIL: max displacement %.3f mm > %.3f mm (mismatched or scrambled geometry)'
          % (mx, MAX_MM))
    print('[vc] SUMMARY verdict=FAIL max_mm=%.3f p99_mm=%.3f verts=%d' % (mx, p99, n))
    raise SystemExit(1)

print('[vc] PASS: meshes match vertex-for-vertex within %.3f mm' % MAX_MM)
print('[vc] SUMMARY verdict=PASS max_mm=%.3f p99_mm=%.3f verts=%d' % (mx, p99, n))
raise SystemExit(0)
