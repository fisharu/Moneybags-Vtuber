"""Measure skinning distortion: how far edges stretch when bones move - FAIL-CLOSED.

Usage: STRETCH_REF=<approved.vrm> blender -b --factory-startup --python-exit-code 1 --python stretch_probe.py -- <vrm>

Poses a battery of bones - head+neck turn/up/down, shoulders+arms, spine+chest, and hips+legs -
then measures, for every mesh edge, the ratio of its posed length to its rest length. Reports the
worst pose and that pose's worst edges. The earlier version only posed head+neck, so arm, torso and
leg defects were invisible to it, and it never failed.

FAILS (non-zero exit) when any pose breaches its threshold. Thresholds are per pose, derived from
the reference VRM named by STRETCH_REF (per character; no built-in table). Thresholds are that reference x MARGIN (default
1.25 = +25%) plus a small absolute pad. Baseline -> threshold (max | p99 | %edges over +15%):

(No numbers are carried here: a character supplies its own reference VRM.)

Override per model (the pipeline must stay generic):

    POSE            all (default) | turn | pitch_up | pitch_down | arms | torso | legs
    STRETCH_REF     path to a reference VRM of this character (required; no built-in table)
    STRETCH_MARGIN  multiplier applied to the reference (default 1.25)

Run it with `--python-exit-code 1` so an unhandled error also fails the gate.
"""
import math
import sys

import addon_utils
import bpy
from mathutils import Euler

addon_utils.enable('bl_ext.blender_org.vrm', default_set=True, persistent=True)
vrm = sys.argv[sys.argv.index('--') + 1]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=vrm)

# Bone rotations in DEGREES (XYZ euler) per pose. Names are the VRM humanoid bone names.
POSES = {
    'turn':       {'head': (21, 0, -18), 'neck': (14, 0, -12)},
    'pitch_up':   {'head': (-30, 0, 0), 'neck': (-20, 0, 0)},
    'pitch_down': {'head': (30, 0, 0), 'neck': (20, 0, 0)},
    'arms':       {'leftShoulder': (0, 0, -10), 'leftUpperArm': (0, -55, 0),
                   'leftLowerArm': (0, -40, 0),
                   'rightShoulder': (0, 0, 10), 'rightUpperArm': (0, 55, 0),
                   'rightLowerArm': (0, 40, 0)},
    'torso':      {'spine': (20, 0, 0), 'chest': (15, 0, 0), 'upperChest': (12, 0, 0)},
    'legs':       {'leftUpperLeg': (-45, 0, 0), 'leftLowerLeg': (50, 0, 0),
                   'rightUpperLeg': (-45, 0, 0), 'rightLowerLeg': (50, 0, 0)},
}

import os
MARGIN = float(os.environ.get('STRETCH_MARGIN', '1.25'))
PAD_MAX, PAD_P99, PAD_FRAC = 0.20, 0.10, 0.50


def load_rig(path):
    """(Re)import path and return (arm, mesh, me, gi, rest, edges)."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    mesh = next(o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 1000)
    me = mesh.data
    gi = {g.index: g.name for g in mesh.vertex_groups}
    rest = [v.co.copy() for v in me.vertices]
    edges = [(e.vertices[0], e.vertices[1]) for e in me.edges]
    return arm, mesh, me, gi, rest, edges


def clear_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')


def measure(arm, mesh, rest, edges, bone_rotations):
    """Apply a pose (bone -> degrees XYZ); return (max, p99, over15, n, worst[:12])."""
    clear_pose(arm)
    for bone, deg in bone_rotations.items():
        pb = arm.pose.bones.get(bone)
        if pb is None:
            print('[st] WARNING: pose bone %r not present in this rig' % bone)
            continue
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = Euler((math.radians(deg[0]), math.radians(deg[1]),
                                   math.radians(deg[2])), 'XYZ')
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg)
    posed_me = ev.to_mesh()
    posed = [v.co.copy() for v in posed_me.vertices]
    ev.to_mesh_clear()
    if len(posed) != len(rest):
        raise SystemExit('[st] FAIL: posed vertex count %d != rest %d' % (len(posed), len(rest)))
    worst = []
    for a, b in edges:
        l0 = (rest[a] - rest[b]).length
        if l0 < 1e-5:
            continue
        l1 = (posed[a] - posed[b]).length
        worst.append((l1 / l0, a, b, l0, l1))
    worst.sort(reverse=True)
    n = len(worst)
    if n == 0:
        raise SystemExit('[st] FAIL: no usable edges (rest lengths all < 1e-5)')
    return (worst[0][0], worst[min(n - 1, int(n * 0.01))][0],
            sum(1 for w in worst if w[0] > 1.15), n, worst[:12])


def run_poses(arm, mesh, rest, edges, names):
    out = {}
    for name in names:
        out[name] = measure(arm, mesh, rest, edges, POSES[name])
    return out


mode = os.environ.get('POSE', os.environ.get('POSE_MODE', 'all'))
pose_names = list(POSES) if mode == 'all' else [mode]
for name in pose_names:
    if name not in POSES:
        raise SystemExit('[st] FAIL: unknown POSE %r (have: %s)' % (name, ', '.join(POSES)))

arm, mesh, me, gi, rest, edges = load_rig(vrm)
results = run_poses(arm, mesh, rest, edges, pose_names)
for name in pose_names:
    mx, p99, over, n, _ = results[name]
    print('[st] pose %-11s edges %d  max %.3f  p99 %.3f  over+15%% %d (%.2f%%)'
          % (name, n, mx, p99, over, 100.0 * over / n))

# thresholds: per-pose reference x margin + pad
# No built-in reference: thresholds come only from an approved reference VRM supplied by the
# character. Without one this gate cannot judge, so it fails closed rather than guessing.
ref_path = os.environ.get('STRETCH_REF')
if not ref_path or not os.path.exists(ref_path):
    raise SystemExit('[st] FAIL: no reference. Set STRETCH_REF to an approved VRM of this character '
                     '(the first approved candidate becomes the reference).')
a2, m2, _, _, r2, e2 = load_rig(ref_path)
ref = run_poses(a2, m2, r2, e2, pose_names)
ref_src = ref_path
arm, mesh, me, gi, rest, edges = load_rig(vrm)      # restore target for the weight printout
results = run_poses(arm, mesh, rest, edges, pose_names)
print('[st] thresholds = per-pose reference (%s) x %.2f + pad(max %.2f, p99 %.2f, frac %.2fpp)'
      % (ref_src, MARGIN, PAD_MAX, PAD_P99, PAD_FRAC))

breaches = []
for name in pose_names:
    mx, p99, over, n, _ = results[name]
    frac = 100.0 * over / n
    rmax, rp99, rfrac = ref[name][0], ref[name][1], ref[name][2]
    tmax = rmax * MARGIN + PAD_MAX
    tp99 = rp99 * MARGIN + PAD_P99
    tfrac = rfrac * MARGIN + PAD_FRAC
    ok = mx <= tmax and p99 <= tp99 and frac <= tfrac
    print('[st] pose %-11s max %.3f<%.3f  p99 %.3f<%.3f  frac %.2f%%<%.2f%%  %s'
          % (name, mx, tmax, p99, tp99, frac, tfrac, 'PASS' if ok else 'FAIL'))
    if mx > tmax:
        breaches.append('%s: max %.3f > %.3f' % (name, mx, tmax))
    if p99 > tp99:
        breaches.append('%s: p99 %.3f > %.3f' % (name, p99, tp99))
    if frac > tfrac:
        breaches.append('%s: frac %.2f%% > %.2f%%' % (name, frac, tfrac))

g_max = max(results[k][0] for k in results)
g_p99 = max(results[k][1] for k in results)
g_frac = max(100.0 * results[k][2] / results[k][3] for k in results)
worst_name = max(results, key=lambda k: results[k][0])

print('[st] worst pose %s, its worst edges:' % worst_name)
for r, a, b, l0, l1 in results[worst_name][4]:
    wa = {gi[g.group]: round(g.weight, 2) for g in me.vertices[a].groups if g.weight > 0.01}
    wb = {gi[g.group]: round(g.weight, 2) for g in me.vertices[b].groups if g.weight > 0.01}
    print('[st] x%.2f  verts %d/%d  len %.4f->%.4f  restZ %.3f  A%s  B%s'
          % (r, a, b, l0, l1, rest[a].z, wa, wb))

if breaches:
    print('[st] FAIL: %s' % '; '.join(breaches))
    print('[st] SUMMARY verdict=FAIL max=%.3f p99=%.3f over15_pct=%.2f poses=%d'
          % (g_max, g_p99, g_frac, len(results)))
    raise SystemExit(1)

print('[st] PASS: all poses within per-pose threshold')
print('[st] SUMMARY verdict=PASS max=%.3f p99=%.3f over15_pct=%.2f poses=%d'
      % (g_max, g_p99, g_frac, len(results)))
raise SystemExit(0)
