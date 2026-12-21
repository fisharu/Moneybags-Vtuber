"""mouth_keys_v23.py - v22 -> v23: rebuild the oh / ou / ih / ee shape keys from the working aa key.

blender -b <rig_v22.blend> --python mouth_keys_v23.py -- <out.blend> <out.vrm> <report.json>

Found on the Warudo bench (v22): ih at 1.0 collapsed the chin. In the blend (v20..v22 identical) the key deltas were
aa max 0.333 m, oh 0.391, ou 0.540, ih 0.894, ee 1.705 (ee moved verts down to chest height) although build_rig intended
jaw angles aa 32, oh 22, ou 14, ih 10, ee 7 degrees, i.e. keys SMALLER than aa. Only aa is sane.
Fix: key = basis + f * (aa - basis) over every vertex, f = angle / 32 (oh .6875, ou .4375, ih .3125, ee .21875).
These are jaw-opening-only shapes: no lip pucker (ou/oh) or spread (ee) yet. Not compared against the game mouth
set beyond the opening size. Basis, aa and the blink keys are untouched. No vertex added or removed.
"""
import bpy, sys, json

argv = sys.argv[sys.argv.index('--') + 1:]
out_blend, out_vrm, out_report = argv[:3]
FRAC = {'oh': 22 / 32, 'ou': 14 / 32, 'ih': 10 / 32, 'ee': 7 / 32}
obj = bpy.data.objects['Moneybags']; kbs = obj.data.shape_keys.key_blocks
b, aa = kbs['Basis'], kbs['aa']
n = len(b.data)
delta = [aa.data[i].co - b.data[i].co for i in range(n)]
rep = {'aa_max': round(max(d.length for d in delta), 4), 'keys': {}}
for name, f in FRAC.items():
    k = kbs[name]
    before = max((k.data[i].co - b.data[i].co).length for i in range(n))
    for i in range(n):
        k.data[i].co = b.data[i].co + delta[i] * f
    after = max((k.data[i].co - b.data[i].co).length for i in range(n))
    rep['keys'][name] = {'fraction': round(f, 5), 'max_before': round(before, 4), 'max_after': round(after, 4)}
    print('KEY', name, rep['keys'][name])
with open(out_report, 'w') as fh: json.dump(rep, fh, indent=1)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
r = bpy.ops.export_scene.vrm(filepath=out_vrm)
print('EXPORT', r)
