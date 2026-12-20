"""Find needle/spike triangles and detached sliver-fragment clusters - FAIL-CLOSED.

Usage: blender -b --factory-startup --python-exit-code 1 --python spikes.py -- <glb|vrm> [xmin xmax ymin ymax zmin zmax]

Reports:
  * every zero-area face (area <= 1e-12) - the earlier version silently skipped these, i.e. exactly
    the worst slivers;
  * the most needle-like faces, ranked by longest_edge^2 / area;
  * the number of **sliver-fragment clusters**: welded mesh islands of at most FRAG_MAX faces in
    which every face is a sliver (longest_edge^2 / area > SLIVER_RATIO). These are the detached
    socket fragments the mouth/eye surgery can leave behind.

FAILS (non-zero exit) when any sliver-fragment cluster exists - the runbook's "0 clusters" gate.
Run it with `--python-exit-code 1` so a crash also fails.

Environment (the pipeline must stay generic):
  SLIVER_RATIO  thinness threshold longest^2/area (default 50; an equilateral triangle is ~2.31)
  FRAG_MAX      largest island still counted as a fragment, in faces (default 6)
  WELD_DIST     vertex weld distance before islanding (default 1e-4)
  SPIKES_TOP    how many faces/clusters to print (default 20)
"""
import os
import sys

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
if not argv:
    raise SystemExit('usage: spikes.py -- <glb|vrm> [xmin xmax ymin ymax zmin zmax]')
src = argv[0]
box = [float(v) for v in argv[1:7]] if len(argv) >= 7 else None

SLIVER_RATIO = float(os.environ.get('SLIVER_RATIO', '50'))
FRAG_MAX = int(os.environ.get('FRAG_MAX', '6'))
WELD_DIST = float(os.environ.get('WELD_DIST', '1e-4'))
TOP = int(os.environ.get('SPIKES_TOP', '20'))

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=src)
mesh = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
bm = bmesh.new()
bm.from_mesh(mesh.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=WELD_DIST)
bm.faces.ensure_lookup_table()
bm.faces.index_update()
print('[sp] mesh verts %d faces %d (welded at %g)' % (len(bm.verts), len(bm.faces), WELD_DIST))


def needle(f):
    """(longest_edge^2 / area, area, longest_edge, shortest_edge) - area guarded against 0."""
    vs = [v.co for v in f.verts]
    el = [(vs[i] - vs[(i + 1) % len(vs)]).length for i in range(len(vs))]
    a = f.calc_area()
    return (max(el) ** 2) / max(a, 1e-30), a, max(el), min(el)


rows = []
degen = []
sliver_total = 0
for f in bm.faces:
    spike, area, longest, shortest = needle(f)
    if spike > SLIVER_RATIO:
        sliver_total += 1
    c = f.calc_center_median()
    if area <= 1e-12:
        degen.append((f.index, c.copy(), spike))
    if box and not (box[0] <= c.x <= box[1] and box[2] <= c.y <= box[3] and box[4] <= c.z <= box[5]):
        continue
    rows.append((spike, longest, shortest, area, c.copy(), f.index))

rows.sort(reverse=True, key=lambda r: r[0])
print('[sp] degenerate faces (area <= 1e-12): %d (reported, not skipped)' % len(degen))
for idx, c, sp in degen[:TOP]:
    print('[sp] DEGENERATE face %4d spike %.1f centre (%.3f, %.3f, %.3f)'
          % (idx, sp, c.x, c.y, c.z))

print('[sp] most needle-like faces%s:' % ('' if not box else ' in the given box'))
for spike, longest, shortest, area, c, idx in rows[:TOP]:
    print('[sp] face %4d spike %8.1f  edges %.3f/%.3f  area %.6f  centre (%.3f, %.3f, %.3f)'
          % (idx, spike, longest, shortest, area, c.x, c.y, c.z))

# sliver-fragment clusters: welded islands of <= FRAG_MAX faces, every face a sliver
seen = set()
clusters = []
for f in bm.faces:
    if f in seen:
        continue
    stack = [f]
    comp = []
    while stack:
        g = stack.pop()
        if g in seen:
            continue
        seen.add(g)
        comp.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h not in seen:
                    stack.append(h)
    if 1 <= len(comp) <= FRAG_MAX and all(needle(x)[0] > SLIVER_RATIO for x in comp):
        cs = [x.calc_center_median() for x in comp]
        ctr = Vector((sum(v.x for v in cs) / len(cs),
                      sum(v.y for v in cs) / len(cs),
                      sum(v.z for v in cs) / len(cs)))
        clusters.append((len(comp), ctr, max(needle(x)[1] for x in comp)))

print('[sp] sliver threshold longest^2/area > %.1f   fragment max %d faces' % (SLIVER_RATIO, FRAG_MAX))
print('[sp] sliver-fragment clusters: %d' % len(clusters))
for n, ctr, ma in clusters[:TOP]:
    print('[sp] CLUSTER faces=%d centre (%.3f, %.3f, %.3f) maxarea %.3e'
          % (n, ctr.x, ctr.y, ctr.z, ma))
bm.free()

if clusters:
    print('[sp] FAIL: %d sliver-fragment cluster(s) found' % len(clusters))
    print('[sp] SUMMARY verdict=FAIL clusters=%d degenerate=%d sliver_faces=%d'
          % (len(clusters), len(degen), sliver_total))
    raise SystemExit(1)

print('[sp] PASS: no sliver-fragment clusters')
print('[sp] SUMMARY verdict=PASS clusters=0 degenerate=%d sliver_faces=%d'
      % (len(degen), sliver_total))
raise SystemExit(0)
