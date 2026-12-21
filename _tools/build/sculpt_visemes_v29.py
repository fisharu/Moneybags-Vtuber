"""sculpt_visemes_v29.py - v28 -> v29: real mouth shapes for oh / ou / ee / ih (aa unchanged).

blender -b <rig_v28.blend> --python sculpt_visemes_v29.py -- <out.blend> <out.vrm> <report.json> [--dry] [--<viseme>_<param>=value ...]

Owner report (v23, Warudo): the mouth only opens and closes; it never changes shape. Measured: aa / oh / ou / ih / ee were
the same jaw rotation at five heights (v23 made them fractions of the aa jaw drop). The game (frames 070 closed, 030 wide open,
080 rounded O, 110 narrow E) changes width and roundness.
Method: every key = Basis + f * (aa - Basis)   (the jaw drop, f = fraction of the aa opening)
              then a lip transform T about the mouth centre C = (0, -0.19, 1.068) (Blender frame: x lateral, -y forward, z up):
                  x' = x * (1 - (1 - sx) * w)          width squeeze (<1) or stretch (>1)
                  y' = y - fy * w                        lips pushed forward (funnel / pucker) or back
                  z' = z + dz * w * k                    corner lift (smile), k = how far out the vertex is (corners only)
              w = flat-core weight on the BASIS position: 1 for |x| < 0.17 and |z - 1.068| < 0.05, smooth fade to 0 by |x| 0.29 / |dz| 0.14.
Parameters per viseme are listed in PARAMS; a value on the command line (e.g. --oh_sx=0.6) overrides it, for tuning.
aa, the blink keys and every vertex outside the mouth region are untouched (the transform only moves vertices with w > 1e-3).
Evidence: front renders of every key are made by render_visemes.py (separate script) before export.
"""
import bpy, sys, json, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
DRY = '--dry' in argv

C = Vector((0.0, -0.19, 1.068))
SX, SZ = 0.19, 0.075
# viseme: (f jaw fraction, sx width, fy forward, dz corner lift)
PARAMS = {
    'oh': dict(f=0.55, sx=0.50, fy=0.050, dz=0.0),
    'ou': dict(f=0.28, sx=0.30, fy=0.070, dz=0.0),
    'ee': dict(f=0.10, sx=1.12, fy=-0.010, dz=0.030),
    'ih': dict(f=0.18, sx=1.05, fy=0.000, dz=0.012),
}
for name in PARAMS:
    for p in PARAMS[name]:
        for a in argv:
            if a.startswith('--%s_%s=' % (name, p)): PARAMS[name][p] = float(a.split('=', 1)[1])

obj = bpy.data.objects['Moneybags']; me = obj.data; kbs = me.shape_keys.key_blocks
basis, aa = kbs['Basis'], kbs['aa']
n = len(basis.data)
bco = [basis.data[i].co.copy() for i in range(n)]
jd = [aa.data[i].co - bco[i] for i in range(n)]       # jaw drop delta (aa)


def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


# lip structure (vertex ids of the v28 mesh): lower lip arc, upper lip arc, inner rings, corners. The transform only reaches
# vertices within LIP_R of one of these, so cheeks / jowls / chin silhouette do not follow the squeeze.
LIP_IDS = list(range(80, 85)) + list(range(108, 115)) + list(range(115, 124)) + list(range(124, 139)) + list(range(139, 143)) \
    + list(range(193, 205)) + [215, 43, 79, 42, 78, 36, 12]
LIP_R = 0.075
lip_pts = [bco[i] for i in LIP_IDS]


def lip_w(p0):
    d = min((p0 - q).length for q in lip_pts)
    return 1.0 - smooth((d - 0.025) / (LIP_R - 0.025))


report = {'params': PARAMS, 'moved': {}}
for name, P in PARAMS.items():
    key = kbs[name]; moved = 0; maxd = 0.0
    for i in range(n):
        p0 = bco[i]
        p = p0 + jd[i] * P['f']                          # jawed position
        # mouth-region weight from the BASIS x and the jawed z relative to the jawed mouth line
        # (the mouth line itself moves by about half the jaw drop at the lips; use basis z for the weight so verts keep their region)
        wx = 1.0 - smooth((abs(p0.x) - 0.17) / 0.12)             # full effect across the mouth, fades over the cheeks (0.17 .. 0.29)
        wz = 1.0 - smooth((abs(p0.z - C.z) - 0.05) / 0.09)       # full effect within +-0.05 of the mouth line, fades by +-0.14
        in_face = abs(p0.x) < 0.30 and 0.86 < p0.z < 1.20 and p0.y < 0.0
        wo = 1.0 - smooth((abs(p0.x) - 0.17) / 0.05)             # pin the face outline (|x| >= 0.22) so the silhouette does not notch
        w = wx * wz * lip_w(p0) * wo if in_face else 0.0
        if w > 0.0:
            k = smooth((abs(p0.x) - 0.10) / 0.10)        # corners only for the lift
            p = Vector((p.x * (1 - (1 - P['sx']) * w), p.y - P['fy'] * w, p.z + P['dz'] * w * k))
        key.data[i].co = p
        d = (p - p0).length
        if d > 1e-6: moved += 1; maxd = max(maxd, d)
    report['moved'][name] = {'verts': moved, 'max_m': round(maxd, 4)}
    print('KEY', name, report['moved'][name])
me.update()
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
if DRY: print('DRY RUN'); sys.exit(0)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('EXPORT', bpy.ops.export_scene.vrm(filepath=out_vrm))
