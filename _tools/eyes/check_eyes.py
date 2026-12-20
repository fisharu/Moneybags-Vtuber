#!/usr/bin/env python3
"""Eye checks for the four eye methods used in the old AI Projects builds.

Pick the method the character's build actually uses (record it in characters/<name>/rules.md).

  morph    Gaze and blink are VRM 1.0 expressions bound to morph targets (lookLeft/Right/Up/Down,
           blink, blinkLeft/Right). No eye bones. Source: Langoliers Vtuber Project (verify_vrm.py).
  bones    Gaze is humanoid leftEye/rightEye bones. Blink is a morph (blinkLeft/Right). Source:
           Fisharu (verify_eyes.py, wink_check.py).
  atlas    Eyes are tiles in one sprite sheet; a driver picks the tile. No eye geometry.
           Source: Fishbowl Robot (FishFaceSpriteDriver.cs, Face-Atlas-Expanded). Needs --config.
  painted  Eyes are painted into the texture only; they cannot move. The check FAILS if the file
           claims gaze or blink. Source: Paul Phoenix (its own report).

Usage:
  python check_eyes.py --method morph   <file.vrm>
  python check_eyes.py --method bones   <file.vrm>
  python check_eyes.py --method painted <file.vrm>
  python check_eyes.py --method atlas   <atlas.png> --config <tile_layout.json>

Exit 0 = PASS, 1 = FAIL. Each check prints one line; a SUMMARY line closes the run.
VRM input is VRM 1.0 only (VRMC_vrm). Use VRM 0.x checks elsewhere; this tool does not read 0.x.
"""
import argparse
import json
import struct
import sys

GAZE_PRESETS = ('lookLeft', 'lookRight', 'lookUp', 'lookDown')
BLINK_PRESETS = ('blink', 'blinkLeft', 'blinkRight')


def load_vrm1(path):
    with open(path, 'rb') as fh:
        data = fh.read()
    if data[:4] != b'glTF':
        raise SystemExit('[eyes] FAIL: %s is not a GLB/VRM file' % path)
    length = struct.unpack('<I', data[12:16])[0]
    gj = json.loads(data[20:20 + length])
    vrm = gj.get('extensions', {}).get('VRMC_vrm')
    if vrm is None:
        raise SystemExit('[eyes] FAIL: no VRMC_vrm extension (VRM 1.0 only)')
    return gj, vrm


def morph_names(gj, bind):
    """Resolve one VRM 1.0 morphTargetBind to a morph target name (or None)."""
    node = gj['nodes'][bind['node']]
    mesh = gj['meshes'][node['mesh']]
    names = mesh.get('extras', {}).get('targetNames', [])
    idx = bind['index']
    return names[idx] if idx < len(names) else None


def preset_morphs(gj, vrm, preset):
    """Return the set of morph names a preset binds (empty if unbound)."""
    expr = vrm.get('expressions', {}).get('preset', {}).get(preset)
    if not expr:
        return set()
    out = set()
    for b in expr.get('morphTargetBinds', []):
        name = morph_names(gj, b)
        if name is not None:
            out.add(name)
    return out


class Report:
    def __init__(self, method):
        self.method = method
        self.failed = []

    def check(self, label, ok, detail):
        print('[eyes] %s %-38s %s' % ('PASS' if ok else 'FAIL', label, detail))
        if not ok:
            self.failed.append(label)

    def finish(self):
        verdict = 'FAIL' if self.failed else 'PASS'
        print('[eyes] SUMMARY verdict=%s method=%s failed=%d' % (verdict, self.method, len(self.failed)))
        return 1 if self.failed else 0


def check_morph(gj, vrm, r):
    presets = vrm.get('expressions', {}).get('preset', {})
    look_type = vrm.get('lookAt', {}).get('type')
    eye_bones = [b for b in ('leftEye', 'rightEye') if b in vrm.get('humanoid', {}).get('humanBones', {})]
    r.check('lookAt type is expression', look_type == 'expression', 'lookAt.type=%s' % look_type)
    r.check('no eye bones', not eye_bones, 'eye bones: %s' % (eye_bones or 'none'))
    for p in GAZE_PRESETS:
        m = preset_morphs(gj, vrm, p)
        r.check('gaze preset %s bound' % p, bool(m), 'morphs=%s' % sorted(m))
    for p in ('blinkLeft', 'blinkRight'):
        m = preset_morphs(gj, vrm, p)
        r.check('blink preset %s bound' % p, bool(m), 'morphs=%s' % sorted(m))
    left = preset_morphs(gj, vrm, 'blinkLeft')
    right = preset_morphs(gj, vrm, 'blinkRight')
    r.check('blinkLeft and blinkRight differ', left and right and left != right,
            'left=%s right=%s' % (sorted(left), sorted(right)))


def check_bones(gj, vrm, r):
    bones = vrm.get('humanoid', {}).get('humanBones', {})
    look_type = vrm.get('lookAt', {}).get('type')
    has_bones = all(b in bones for b in ('leftEye', 'rightEye'))
    r.check('eye bones present', has_bones, 'leftEye/rightEye in humanoid=%s' % has_bones)
    r.check('lookAt type is bone', look_type == 'bone', 'lookAt.type=%s' % look_type)
    look_bound = [p for p in GAZE_PRESETS if preset_morphs(gj, vrm, p)]
    r.check('no look presets bound', not look_bound,
            'bound=%s (bone path wins; these would never fire)' % (look_bound or 'none'))
    left = preset_morphs(gj, vrm, 'blinkLeft')
    right = preset_morphs(gj, vrm, 'blinkRight')
    r.check('blinkLeft and blinkRight differ', left and right and left != right,
            'left=%s right=%s' % (sorted(left), sorted(right)))


def check_painted(gj, vrm, r):
    bones = vrm.get('humanoid', {}).get('humanBones', {})
    eye_bones = [b for b in ('leftEye', 'rightEye') if b in bones]
    r.check('no eye bones', not eye_bones, 'eye bones: %s' % (eye_bones or 'none'))
    claimed = [p for p in GAZE_PRESETS + BLINK_PRESETS if preset_morphs(gj, vrm, p)]
    r.check('no gaze or blink claimed', not claimed,
            'claimed=%s (painted eyes cannot move)' % (claimed or 'none'))


def check_atlas(atlas_path, config_path, r):
    from PIL import Image  # Pillow; the same dependency the Fishbowl builder uses
    with open(config_path, encoding='utf-8') as fh:
        cfg = json.load(fh)
    img = Image.open(atlas_path).convert('RGBA')
    tile = cfg['tile_px']
    cols, rows = img.width // tile, img.height // tile
    r.check('atlas divides into tiles',
            img.width % tile == 0 and img.height % tile == 0,
            '%dx%d at %dpx = %dx%d grid' % (img.width, img.height, tile, cols, rows))
    if (img.width, img.height) != tuple(cfg.get('atlas_size', (img.width, img.height))):
        r.check('atlas size matches config', False, 'size=%s config=%s' % ((img.width, img.height), cfg['atlas_size']))
        return

    def tile_bytes(idx):
        if idx < 0 or idx >= cols * rows:
            return None
        cx, cy = (idx % cols) * tile, (idx // cols) * tile
        return img.crop((cx, cy, cx + tile, cy + tile)).tobytes()

    def opaque_fraction(b):
        alphas = b[3::4]
        return sum(1 for a in alphas if a > 0) / len(alphas)

    for eye in cfg['eyes']:
        name, tiles, center, blink = eye['name'], eye['tiles'], eye['center'], eye['blink']
        in_range = all(0 <= t < cols * rows for t in tiles + [center, blink])
        r.check('%s: tile indices in range' % name, in_range,
                'tiles=%d..%d grid=%d' % (min(tiles), max(tiles), cols * rows))
        if not in_range:
            continue
        blank = [t for t in tiles if opaque_fraction(tile_bytes(t)) == 0]
        r.check('%s: no blank tiles' % name, not blank, 'blank=%s' % (blank or 'none'))
        seen = {}
        dupes = []
        for t in tiles:
            b = tile_bytes(t)
            if b in seen:
                dupes.append((seen[b], t))
            seen[b] = t
        r.check('%s: all tiles distinct' % name, not dupes, 'duplicates=%s' % (dupes or 'none'))
        same = tile_bytes(blink) == tile_bytes(center)
        r.check('%s: blink differs from centre' % name, not same,
                'blink=%d centre=%d (identical means no closed-eye art)' % (blink, center))


def main():
    ap = argparse.ArgumentParser(description='Eye checks for the four eye methods.')
    ap.add_argument('target', help='VRM file (morph/bones/painted) or atlas PNG (atlas)')
    ap.add_argument('--method', required=True, choices=('morph', 'bones', 'atlas', 'painted'))
    ap.add_argument('--config', help='tile layout JSON (atlas method only)')
    args = ap.parse_args()

    r = Report(args.method)
    if args.method == 'atlas':
        if not args.config:
            raise SystemExit('[eyes] FAIL: atlas method needs --config <tile_layout.json>')
        check_atlas(args.target, args.config, r)
    else:
        gj, vrm = load_vrm1(args.target)
        {'morph': check_morph, 'bones': check_bones, 'painted': check_painted}[args.method](gj, vrm, r)
    return r.finish()


if __name__ == '__main__':
    sys.exit(main())
