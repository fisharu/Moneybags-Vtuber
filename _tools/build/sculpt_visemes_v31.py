"""sculpt_visemes_v31.py - v29 -> v31 (v30 + aa at game size, opening ladder from the references).

blender -b <rig_v29.blend> --python sculpt_visemes_v31.py -- <out.blend> <out.vrm> <report.json> [--dry] [--<viseme>_<param>=value ...]

Owner live test on v29: oh and ou pinch the mouth too much; ee does not open enough; aa brings the lip corners in too much.
Reference review (frames f070 / f030 / f080 / f110, same crop scale, `01_capture/output/frames`):
  * the game mouth is always about as wide as the muzzle; it changes by opening vertically, never by pinching. f070 closed wide
    crescent smile (corners up); f030 wide open: crescent opening, h/w ~0.30, cheek to cheek; f080 (labelled "rounded O") is a thin pink
    slit along the lower lip; f110 (labelled "narrow E") is a nearly closed lip line. No round O and no narrow E exist in the game.
  * measured on v29: oh moved the lip corner vertex to x 0.114 (rest 0.185) and ou to 0.086, i.e. 38 % / 54 % narrower; aa dropped the
    corner vertices 43/79 by 28 mm (z 1.083 -> 1.055) and pulled the lower corner verts back, so the mouth corners read as coming in/down.
    ee opened the mouth by 11 mm only.
Changes:
  aa  : the jaw-drop delta is faded out towards the lip corners (full effect inside |x| 0.10, none from |x| 0.19, only for vertices
        near the lips) so the corners stay where they are at rest. The opening becomes a crescent like f030.
  oh/ou/ee/ih : rebuilt from the NEW aa delta: key = Basis + f * delta_aa, then a lip transform (width sx, forward fy, corner lift dz).
        oh   f .55 sx .90 fy .030   (about 10 % narrower, medium opening)
        ou   f .30 sx .82 fy .045   (about 18 % narrower, small opening, lips pushed forward)
        ee   f .32 sx 1.06 dz .030  (thin wide opening, corners up)
        ih   f .22 sx 1.03 dz .012  (small opening)
Everything else (blink keys, vertices outside the lip zone) is untouched.

v31 (owner follow-up on v30): (1) aa opening is scaled to the game size: the model's opening, measured with the same colour segmentation
as the game frames, must be about h/w 0.30 like f030 (v30: ~0.41) -> --aa_scale. (2) A search of the reference frames (every 4th frame,
f016..f444, contact sheets) found NO round/pursed mouth: the game mouth is always a wide crescent at about muzzle width and only the
opening changes (closed line, thin slit with tongue edge, medium opening with tongue, wide open with teeth). So oh and ou are separated
by opening LEVEL, not by a squeezed shape: opening ladder (centre lip gap, rest 0.031 m): aa game size > oh > ee ~ ih > ou, with only a
small width difference (oh sx .94, ou sx .88) and ou's lips pushed a little forward. ee / ih are kept as in v30 (owner: fine if they match
the references). aa_scale only scales the aa key; the other keys keep the unscaled (corner-pinned) jaw delta with their own fraction f.
"""
import bpy, sys, json, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
DRY = '--dry' in argv

C = Vector((0.0, -0.19, 1.068))
PARAMS = {
    'oh': dict(f=0.38, sx=0.94, fy=0.020, dz=0.0),
    'ou': dict(f=0.17, sx=0.88, fy=0.040, dz=0.0),
    'ee': dict(f=0.32, sx=1.06, fy=-0.005, dz=0.030),
    'ih': dict(f=0.22, sx=1.03, fy=0.000, dz=0.012),
}
AA_SCALE = 0.70                                            # aa opening scale (game size), --aa_scale=
CORNER_X0, CORNER_X1 = 0.10, 0.19                         # aa jaw-drop fades out between these |x| (near the lips only)
for name in PARAMS:
    for p in PARAMS[name]:
        for a in argv:
            if a.startswith('--%s_%s=' % (name, p)): PARAMS[name][p] = float(a.split('=', 1)[1])
for a in argv:
    if a.startswith('--aa_scale='): AA_SCALE = float(a.split('=', 1)[1])
    if a.startswith('--cx0='): CORNER_X0 = float(a.split('=', 1)[1])
    if a.startswith('--cx1='): CORNER_X1 = float(a.split('=', 1)[1])

obj = bpy.data.objects['Moneybags']; me = obj.data; kbs = me.shape_keys.key_blocks
basis, aa = kbs['Basis'], kbs['aa']
n = len(basis.data)
bco = [basis.data[i].co.copy() for i in range(n)]
jd_raw = [aa.data[i].co - bco[i] for i in range(n)]


def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


LIP_IDS = list(range(80, 85)) + list(range(108, 115)) + list(range(115, 124)) + list(range(124, 139)) + list(range(139, 143)) \
    + list(range(193, 205)) + [215, 43, 79, 42, 78, 36, 12]
LIP_R = 0.075
lip_pts = [bco[i] for i in LIP_IDS]


def lip_w(p0):
    d = min((p0 - q).length for q in lip_pts)
    return 1.0 - smooth((d - 0.025) / (LIP_R - 0.025))


report = {'params': PARAMS, 'corner_fade': [CORNER_X0, CORNER_X1], 'aa_scale': AA_SCALE, 'moved': {}}

# --- aa: keep the corners where they are ---------------------------------------------------------------------------
jd = []
pinned = 0
for i in range(n):
    p0 = bco[i]
    cw = smooth((abs(p0.x) - CORNER_X0) / (CORNER_X1 - CORNER_X0)) * lip_w(p0) if abs(p0.x) > CORNER_X0 else 0.0
    jd.append(jd_raw[i] * (1.0 - cw))
    if cw > 1e-3 and jd_raw[i].length > 1e-6: pinned += 1
    aa.data[i].co = p0 + jd[i] * AA_SCALE
report['aa_pinned_verts'] = pinned
print('AA pinned verts', pinned)

# --- oh / ou / ee / ih ---------------------------------------------------------------------------------------------
for name, P in PARAMS.items():
    key = kbs[name]; moved = 0; maxd = 0.0
    for i in range(n):
        p0 = bco[i]
        p = p0 + jd[i] * P['f']
        wx = 1.0 - smooth((abs(p0.x) - 0.17) / 0.12)
        wz = 1.0 - smooth((abs(p0.z - C.z) - 0.05) / 0.09)
        in_face = abs(p0.x) < 0.30 and 0.86 < p0.z < 1.20 and p0.y < 0.0
        wo = 1.0 - smooth((abs(p0.x) - 0.17) / 0.05)
        w = wx * wz * lip_w(p0) * wo if in_face else 0.0
        if w > 0.0:
            k = smooth((abs(p0.x) - 0.10) / 0.10)
            p = Vector((p.x * (1 - (1 - P['sx']) * w), p.y - P['fy'] * w, p.z + P['dz'] * w * k))
        key.data[i].co = p
        d = (p - p0).length
        if d > 1e-6: moved += 1; maxd = max(maxd, d)
    report['moved'][name] = {'verts': moved, 'max_m': round(maxd, 4)}
    print('KEY', name, report['moved'][name])
me.update()

# --- numbers for the log: corner vertex positions and opening growth per key ---------------------------------------
def stat(key):
    P = kbs[key].data
    return {'corner43_x': round(abs(P[43].co.x), 3), 'corner43_z': round(P[43].co.z, 3),
            'rim_half_width': round(max(abs(P[i].co.x) for i in list(range(124, 139)) + [115, 116, 117, 118, 119, 120, 121, 122, 123, 139, 140, 141, 142]), 3),
            'gap_centre': round(P[131].co.z - (P[117].co.z + P[118].co.z) / 2, 3)}
report['stats'] = {k: stat(k) for k in ('Basis', 'aa', 'oh', 'ou', 'ee', 'ih')}
for k, v in report['stats'].items(): print('STAT', k, v)
with open(out_report, 'w') as fh: json.dump(report, fh, indent=1)
if DRY: print('DRY RUN'); sys.exit(0)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('EXPORT', bpy.ops.export_scene.vrm(filepath=out_vrm))
