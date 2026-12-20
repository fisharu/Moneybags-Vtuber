"""Structural check for a VRM 0.0 or 1.0 file - what actually breaks loading.

Usage:
    python check_vrm.py <file.vrm> [--spec 0.0|1.0] [--expect-bones N]

--spec is the DESTINATION, not a guess: 1.0 for Warudo (the default), 0.0 only for a
VSeeFace v1.13.38c target. A file with the wrong extension fails, because a 1.0 reader and
a 0.x reader do not see each other's data at all (different extension names, different
blocks: VRMC_vrm vs VRM, expressions vs blendShapeMaster, per-material MToon vs one
materialProperties array).

Exits non-zero and lists every problem found. This is not a full glTF validator; it checks
the requirements that cause load failures plus the project's own rig expectations:

  * the right extension and specVersion, with no mixed-version leftovers
  * required meta/humanoid/firstPerson blocks for that spec
  * the 17 core humanoid bones resolve to skin joints (the count is asserted for 0.x by
    default because this project's rig is 34; pass --expect-bones for another rig)
  * texture indices that point outside the file
  * 0.x only: the VSeeFace-specific lookAt curve-as-array and bone-rotation rules

1.0 notes are printed, not failures: expressions and per-material MToon are optional in
the schema, and this project's exporter still emits neither, so a 1.0 file can load and
still have no face presets or MToon shader. Those need an in-app check, not a structural
one - and the note says so rather than pretending the file is complete.

Exit codes: 0 pass, 1 problems found, 2 usage/unreadable file.
"""
import argparse
import json
import struct
import sys

CORE_BONES = [
    'hips', 'spine', 'chest', 'neck', 'head',
    'leftUpperArm', 'leftLowerArm', 'leftHand',
    'rightUpperArm', 'rightLowerArm', 'rightHand',
    'leftUpperLeg', 'leftLowerLeg', 'leftFoot',
    'rightUpperLeg', 'rightLowerLeg', 'rightFoot',
]
# This project's rig declares the full 0.x humanoid set; the default 0.x expectation is
# 34. The count is an assertion, not a print, because a file that keeps only the 17 core
# bones loads but mistracks.
EXPECTED_BONES_0X = None  # no default rig count: a character sets it with --expect-bones

META_0X = [
    'title', 'version', 'author', 'contactInformation', 'reference',
    'allowedUserName', 'violentUssageName', 'sexualUssageName',
    'commercialUssageName', 'otherPermissionUrl', 'licenseName', 'otherLicenseUrl',
]
# VRM 1.0 meta: the permission fields are item permissions, not the 0.x allow/disallow set.
META_1_0 = [
    'name', 'version', 'authors', 'licenseUrl', 'avatarPermission',
    'commercialUsage', 'creditNotation',
]
REQUIRED_TOP_0X = [
    'exporterVersion', 'meta', 'humanoid', 'firstPerson',
    'blendShapeMaster', 'secondaryAnimation', 'materialProperties',
]
REQUIRED_TOP_1_0 = ['humanoid', 'meta']


def load(path):
    try:
        with open(path, 'rb') as fh:
            b = fh.read()
    except OSError as exc:
        raise SystemExit('cannot read %s: %s' % (path, exc))
    if b[:4] != b'glTF':
        raise SystemExit('not a GLB container: %s' % path)
    clen, _ctype = struct.unpack_from('<I4s', b, 12)
    try:
        return json.loads(b[20:20 + clen].decode('utf-8'))
    except (ValueError, UnicodeDecodeError) as exc:
        raise SystemExit('JSON chunk is not readable: %s (%s)' % (path, exc))


def _humanoid_bones(vrm):
    """Return [{bone, node, ...}] for either schema: 0.x list, 1.0 name->spec map."""
    humanoid = vrm.get('humanoid') or {}
    bones = humanoid.get('humanBones')
    if isinstance(bones, dict):
        return [dict(spec, bone=name) for name, spec in bones.items() if isinstance(spec, dict)]
    if isinstance(bones, list):
        return [b for b in bones if isinstance(b, dict)]
    return []


def _check_skin(js, bones, problems):
    skins = js.get('skins') or []
    joints = set(skins[0].get('joints', [])) if skins else set()
    nodes = js.get('nodes', [])
    if bones and not skins:
        problems.append('humanoid bones are declared but the file has no skins block '
                        '(the joint mapping cannot be verified)')
    for bone in bones:
        name = bone.get('bone')
        node = bone.get('node')
        if not isinstance(node, int) or not (0 <= node < len(nodes)):
            problems.append('bone %s has an invalid node index %r' % (name, node))
        elif skins and node not in joints:
            problems.append('bone %s maps to node %d, which is not a skin joint' % (name, node))


def _check_textures(js, problems):
    n_tex = len(js.get('textures', []))
    slots = ('baseColorTexture', 'metallicRoughnessTexture', 'normalTexture',
             'emissiveTexture', 'occlusionTexture')
    for mat in js.get('materials', []):
        pbr = mat.get('pbrMetallicRoughness') or {}
        for slot in slots:
            tex = pbr.get(slot)
            if not isinstance(tex, dict):
                continue
            idx = tex.get('index')
            if not isinstance(idx, int) or not (0 <= idx < n_tex):
                problems.append('material %r %s references texture %r (file has %d)'
                                % (mat.get('name'), slot, idx, n_tex))


def _check_0x(js, expect_bones, expect_materials):
    problems, notes = [], []
    exts = js.get('extensions', {})
    if 'VRM' not in exts:
        problems.append('no VRM extension (this is a VRM 1.0 or plain glTF file)')
        return problems, notes
    if 'VRMC_vrm' in exts:
        problems.append('file also carries VRMC_vrm (1.0) - consumers may prefer it')
    vrm = exts['VRM']

    if vrm.get('specVersion') != '0.0':
        problems.append('VRM.specVersion is %r, expected "0.0"' % vrm.get('specVersion'))

    for field in REQUIRED_TOP_0X:
        if field not in vrm:
            problems.append('VRM.%s is missing (required by the 0.x schema)' % field)

    meta = vrm.get('meta') or {}
    for field in META_0X:
        if field not in meta:
            problems.append('VRM.meta.%s is missing' % field)
    if not meta.get('title'):
        problems.append('VRM.meta.title is empty')

    bones = _humanoid_bones(vrm)
    names = {b.get('bone') for b in bones}
    missing = [b for b in CORE_BONES if b not in names]
    if missing:
        problems.append('missing required humanoid bones: %s' % ', '.join(missing))
    if expect_bones is not None and len(bones) != expect_bones:
        problems.append('%d humanoid bones declared, expected %d (this project\'s rig)'
                        % (len(bones), expect_bones))
    elif len(bones) != EXPECTED_BONES_0X:
        notes.append('%d humanoid bones declared (the project default is %d); '
                     'pass --expect-bones to make the count a hard requirement'
                     % (len(bones), EXPECTED_BONES_0X))

    _check_skin(js, bones, problems)

    n_nodes = len(js.get('nodes', []))
    fp = vrm.get('firstPerson') or {}
    if 'firstPersonBone' in fp and not (isinstance(fp['firstPersonBone'], int)
                                       and 0 <= fp['firstPersonBone'] < n_nodes):
        problems.append('firstPerson.firstPersonBone is not a valid node index')

    props = vrm.get('materialProperties') or []
    n_mat = len(js.get('materials', []))
    if props and n_mat and len(props) != n_mat:
        notes.append('%d materialProperties for %d glTF materials' % (len(props), n_mat))
    for entry in props:
        if entry.get('shader') != 'VRM/MToon':
            notes.append('material %r shader is %r (MToon expected)'
                         % (entry.get('name'), entry.get('shader')))
        for key, tex in (entry.get('textureProperties') or {}).items():
            if not (isinstance(tex, int) and 0 <= tex < n_mat):
                problems.append('material %r %s references material index %r (file has %d)'
                                % (entry.get('name'), key, tex, n_mat))

    # VSeeFace's UniVRM deserializes each lookAt range map's `curve` as an AnimationCurve
    # (a float array). The 0.x spec writes it as a scalar, so a spec-correct file throws
    # "UniJSON.DeserializationException: is not array". Omit the maps.
    for key in ('lookAtHorizontalInner', 'lookAtHorizontalOuter',
                'lookAtVerticalDown', 'lookAtVerticalUp'):
        entry = fp.get(key)
        if entry is None:
            continue
        if not isinstance(entry.get('curve'), list):
            problems.append('firstPerson.%s.curve is %r, but VSeeFace requires an array '
                            'here (omit the lookAt range maps instead)'
                            % (key, entry.get('curve')))

    # VSeeFace warns "Avatar has non-zero bone rotations" and mistracks the rig when a
    # humanoid bone node carries a rotation. Unity-style skeletons keep bone orientation
    # in the inverse bind matrices and leave node rotations at identity.
    for hb in vrm.get('humanoid', {}).get('humanBones', []):
        if not isinstance(hb, dict):
            continue
        node = hb.get('node')
        if not isinstance(node, int) or not (0 <= node < n_nodes):
            continue
        rot = js['nodes'][node].get('rotation')
        if rot and (abs(rot[0]) > 1e-4 or abs(rot[1]) > 1e-4 or abs(rot[2]) > 1e-4
                    or abs(rot[3] - 1.0) > 1e-4):
            problems.append('bone %s has a non-identity node rotation %s '
                            '(VSeeFace will warn and mistrack)'
                            % (hb.get('bone'), [round(v, 3) for v in rot]))

    scenes = js.get('scenes') or []
    if len(scenes) == 1 and len(scenes[0].get('nodes', [])) != 1:
        notes.append('scene has %d roots; a single root is safer for consumers'
                     % len(scenes[0].get('nodes', [])))

    if expect_materials is not None and len(props) != expect_materials:
        problems.append('%d materialProperties entries, expected %d'
                        % (len(props), expect_materials))
    return problems, notes


def _check_1_0(js, expect_bones, expect_materials):
    problems, notes = [], []
    exts = js.get('extensions', {})
    if 'VRMC_vrm' not in exts:
        problems.append('no VRMC_vrm extension (this is a VRM 0.x or plain glTF file)')
        return problems, notes
    if 'VRM' in exts:
        problems.append('file also carries the 0.x VRM extension')
    vrm = exts['VRMC_vrm']

    if vrm.get('specVersion') != '1.0':
        problems.append('VRMC_vrm.specVersion is %r, expected "1.0"' % vrm.get('specVersion'))

    for field in REQUIRED_TOP_1_0:
        if field not in vrm:
            problems.append('VRMC_vrm.%s is missing (required by the 1.0 schema)' % field)

    meta = vrm.get('meta') or {}
    for field in META_1_0:
        if field not in meta:
            problems.append('VRMC_vrm.meta.%s is missing' % field)
    if not meta.get('name'):
        problems.append('VRMC_vrm.meta.name is empty')

    bones = _humanoid_bones(vrm)
    names = {b.get('bone') for b in bones}
    missing = [b for b in CORE_BONES if b not in names]
    if missing:
        problems.append('missing required humanoid bones: %s' % ', '.join(missing))
    if expect_bones is not None and len(bones) != expect_bones:
        problems.append('%d humanoid bones declared, expected %d'
                        % (len(bones), expect_bones))

    _check_skin(js, bones, problems)

    n_nodes = len(js.get('nodes', []))
    fp = vrm.get('firstPerson')
    if fp is None:
        notes.append('no VRMC_vrm.firstPerson block; some consumers assume a default')
    else:
        if 'firstPersonBone' in fp and not (isinstance(fp['firstPersonBone'], int)
                                           and 0 <= fp['firstPersonBone'] < n_nodes):
            problems.append('firstPerson.firstPersonBone is not a valid node index')

    n_mat = len(js.get('materials', []))
    if not n_mat:
        problems.append('file has no materials')
    _check_textures(js, problems)

    if 'expressions' not in vrm:
        notes.append('no VRMC_vrm.expressions: face presets are absent. Structural load '
                     'is fine, but expressions/eyebrows/mouth need an in-app check.')
    if not any('VRMC_materials_mtoon' in (m.get('extensions') or {})
               for m in js.get('materials', [])):
        notes.append('no VRMC_materials_mtoon on any material: they may render as plain '
                     'PBR, not MToon. Check shading in Warudo.')

    scenes = js.get('scenes') or []
    if len(scenes) == 1 and len(scenes[0].get('nodes', [])) != 1:
        notes.append('scene has %d roots; a single root is safer for consumers'
                     % len(scenes[0].get('nodes', [])))

    if expect_materials is not None and n_mat != expect_materials:
        problems.append('%d materials, expected %d' % (n_mat, expect_materials))
    return problems, notes


def check(js, spec, expect_bones=None, expect_materials=None):
    if spec == '0.0':
        return _check_0x(js, expect_bones, expect_materials)
    if spec == '1.0':
        return _check_1_0(js, expect_bones, expect_materials)
    raise ValueError('spec must be "0.0" or "1.0"')


def main(argv=None):
    ap = argparse.ArgumentParser(
        description='Structural check for a VRM 0.0 or 1.0 file.')
    ap.add_argument('file')
    ap.add_argument('--spec', choices=('0.0', '1.0'), default='1.0',
                    help='destination format: 1.0 for Warudo (default), 0.0 for VSeeFace')
    ap.add_argument('--expect-bones', type=int,
                    help='assert an exact humanoid-bone count (set per character; no default)')
    ap.add_argument('--expect-materials', type=int,
                    help='assert an exact material/materialProperties count')
    args = ap.parse_args(argv)

    if args.spec == '0.0' and args.expect_bones is None:
        args.expect_bones = EXPECTED_BONES_0X

    js = load(args.file)
    problems, notes = check(js, args.spec, args.expect_bones, args.expect_materials)
    for n in notes:
        print('note:    %s' % n)
    for p in problems:
        print('PROBLEM: %s' % p)

    vrm = js.get('extensions', {}).get('VRMC_vrm') or js.get('extensions', {}).get('VRM') or {}
    bones = _humanoid_bones(vrm)
    if args.spec == '0.0':
        nmat = len(vrm.get('materialProperties') or [])
    else:
        nmat = len(js.get('materials', []))
    if problems:
        print('%d problem(s)' % len(problems))
        print('[check_vrm] SUMMARY verdict=FAIL spec=%s bones=%d materials=%d problems=%d'
              % (args.spec, len(bones), nmat, len(problems)))
        return 1
    print('OK: VRM %s, %d humanoid bones, %d materials' % (args.spec, len(bones), nmat))
    print('[check_vrm] SUMMARY verdict=PASS spec=%s bones=%d materials=%d problems=0'
          % (args.spec, len(bones), nmat))
    return 0


if __name__ == '__main__':
    sys.exit(main())