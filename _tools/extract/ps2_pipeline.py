"""ps2_pipeline.py - generic PS2 (.edb) -> OBJ/MTL -> Blender pipeline

No model-specific names or paths are baked in: the model name defaults to the
EDB filename stem, and every path is passed in or derived with os.path.join.

Usage
-----
    # everything (OBJ + MTL + .blend)
    python ps2_pipeline.py all  --edb <path.edb> --out <dir> [--name NAME]

    # step 1 only
    python ps2_pipeline.py obj   --edb <path.edb> --out <dir> [--name NAME]
    # step 2 only
    python ps2_pipeline.py blend --obj <path.obj> --out <dir> [--name NAME]

Common options
--------------
    --adc            drop triangles the game suppresses (hidden geometry, bit 15)
    --skip-lod       drop meshes flagged 0x40000000 (low detail variants)
    --texdir DIR     directory of <hash>.png textures to reference from the MTL
    --height N       normalised object height in Blender (default 2.0)
    --no-y-up        source data already Z-up
    --blender PATH   explicit blender.exe
    --report         print a per-mesh breakdown

Path handling note: path components are validated and every path is built with
os.path.join. A component containing a backslash is rejected, which is what
previously produced a stray "Spyro - A Hero/<'s Tail (USA)>" folder tree.
"""

import argparse
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import ps2_edb  # noqa: E402

LOD_FLAG = 0x40000000


# ------------------------------------------------------------------ paths
def checked_join(*parts):
    """os.path.join with a guard against the malformed-path bug.

    Windows treats the backslash in `A Hero\\'s Tail` as a separator, which
    silently creates a stray `A Hero/<'s Tail (USA)>` tree. Any component that
    contains a backslash immediately before a quote is therefore rejected.
    """
    for p in parts:
        if p is None:
            continue
        s = str(p)
        if "\\'" in s or "\\'" in s.replace('/', '\\'):
            raise ValueError(
                "path component has a backslash before an apostrophe: %r\n"
                'this is the quoting bug that creates a stray folder. '
                'Pass the path in double quotes, e.g. "D:/.../A Hero\'s Tail (USA)/..."' % (p,))
        if s != s.strip():
            raise ValueError('path component has leading/trailing whitespace: %r' % (p,))
    return os.path.abspath(os.path.join(*parts))


def find_blender(explicit=None):
    if explicit:
        p = checked_join(explicit)
        if os.path.isfile(p):
            return p
        raise SystemExit('blender not found at %s' % p)
    env = os.environ.get('BLENDER_EXE')
    if env and os.path.isfile(env):
        return env
    pat = 'C:/Program Files/Blender Foundation/Blender */blender.exe'
    found = glob.glob(pat)

    def ver(p):
        m = re.search(r'Blender ([0-9.]+)[/\\\\]', p.replace('\\', '/'))
        try:
            return tuple(int(x) for x in m.group(1).split('.'))
        except Exception:
            return (0,)

    if found:
        found.sort(key=ver)
        return found[-1].replace('\\', '/')
    raise SystemExit('blender.exe not found; pass --blender PATH')


# ------------------------------------------------------------------ stage 1
def stage_obj(args):
    edb_path = checked_join(args.edb)
    if not os.path.isfile(edb_path):
        raise SystemExit('edb not found: %s' % edb_path)
    model = os.path.splitext(os.path.basename(edb_path))[0]
    name = args.name or model
    outdir = checked_join(args.out)

    edb = ps2_edb.EDB(edb_path)
    print('EDB: %s (version %d, %d bytes)' % (edb_path, edb.version, len(edb.b)))

    diag = edb.model_extent()
    # the local bridge test (later) is the primary geometry filter; the old global
    # length/aspect cull stays available behind --legacy-edge-cull
    if args.no_geom_cull or not getattr(args, 'legacy_edge_cull', False):
        max_edge = max_aspect = None
    else:
        max_edge = args.max_edge_frac * diag
        max_aspect = args.max_aspect
        print('  legacy cull: edges > %.3f (frac %.2f), aspect > %.1f'
              % (max_edge, args.max_edge_frac, max_aspect))

    texlist = ps2_edb.texture_list(edb)

    parts = []
    skipped = []
    for info in edb.iter_meshes():
        addr = info['address']
        try:
            hdr = edb.mesh_header(addr)
            if args.skip_lod and (hdr['flags'] & LOD_FLAG):
                skipped.append((addr, 'lod flag'))
                continue
            m = edb.extract_mesh(info['address'], adc_filter=args.adc,
                                 uv_align_tiles=not args.no_uv_align,
                                 uv_max_span=args.uv_max_span,
                                 max_edge=max_edge, max_aspect=max_aspect,
                                 seam_split=not args.no_seam_split)
            if not m['faces']:
                skipped.append((addr, 'no faces'))
                continue
            parts.append(dict(name='%s_%06x' % (model, addr), mesh=m))
        except ps2_edb.MeshError as exc:
            skipped.append((addr, str(exc)))

    if not parts:
        raise SystemExit('no usable geometry found in %s' % edb_path)

    # drop LOD meshes that just duplicate an existing part's volume
    if not args.keep_lod_dupes:
        boxes = [(p['name'], ps2_edb.mesh_bbox(p['mesh']), p['mesh']['header']) for p in parts]
        drop = set()
        for i, (n1, b1, h1) in enumerate(boxes):
            if not (h1['flags'] & LOD_FLAG) or b1 is None:
                continue
            for j, (n2, b2, h2) in enumerate(boxes):
                if i == j or b2 is None or (h2['flags'] & LOD_FLAG):
                    continue
                if ps2_edb.bbox_iou(b1, b2) >= 0.5:
                    drop.add(n1)
                    break
        if drop:
            parts = [p for p in parts if p['name'] not in drop]
            print('  dropped %d LOD duplicate mesh(es): %s'
                  % (len(drop), ', '.join(sorted(drop))))

    if getattr(args, 'split_skins', False):
        groups = ps2_edb.skin_groups(edb)
        if groups:
            # LOD-flagged parts are lower-detail copies of the same character and would
            # overlap the real one; keep them out unless explicitly requested
            if not args.keep_lod_dupes:
                parts = [p for p in parts if not (p['mesh']['header']['flags'] & LOD_FLAG)]
            tex = checked_join(args.texdir) if args.texdir else None
            results = []
            claimed = set()
            for g in groups:
                sub = [p for p in parts if p['mesh']['header']['addr'] in g['addresses']]
                if not sub:
                    continue
                claimed |= g['addresses']
                if not args.no_clean:
                    sub, _ = ps2_edb.weld_parts(sub, name='%s_skin%d' % (name, g['index']))
                nm = '%s_skin%d' % (name, g['index'])
                results.append(ps2_edb.write_obj(
                    dict(source=edb_path, parts=sub, textures=texlist), outdir, nm, texdir=tex,
                    uv_fit=args.uv_fit, uv_flip_v=(not args.no_uv_flip)))
                print('  skin %d: %d bone(s), %d mesh group(s) -> %s.obj'
                      % (g['index'], g['bones'], len(sub), nm))
            rest = [p for p in parts if p['mesh']['header']['addr'] not in claimed]
            if rest:
                if not args.no_clean:
                    rest, _ = ps2_edb.weld_parts(rest, name=name + '_unskinned')
                results.append(ps2_edb.write_obj(
                    dict(source=edb_path, parts=rest, textures=texlist), outdir, name + '_unskinned', texdir=tex,
                    uv_fit=args.uv_fit, uv_flip_v=(not args.no_uv_flip)))
                print('  unskinned: %d mesh group(s) -> %s_unskinned.obj' % (len(rest), name))
            if results:
                results[0]['name'] = '{}_skin0'.format(name)
                results[0]['outdir'] = outdir
                return results[0]

    if not args.no_clean:
        parts, cstats = ps2_edb.weld_parts(parts, name=name)
        print('  cleanup: welded %d verts, %d duplicate faces, %d degenerate, %d unused'
              % (cstats['welded'], cstats['dup_faces'], cstats['degen'], cstats['unused']))
        if args.bridge_cull:
            parts, bstats = ps2_edb.cull_bridges(
                parts, k=args.bridge_ratio, aspect=args.bridge_aspect,
                min_len=args.bridge_min_frac * diag)
            print('  cleanup: removed %d seam bridge triangle(s) '
                  '(local ratio > %.1f, aspect > %.1f, len > %.3f)'
                  % (bstats['bridges'], args.bridge_ratio, args.bridge_aspect,
                     args.bridge_min_frac * diag))
        if args.cull_islands:
            parts, istats = ps2_edb.cull_islands(parts, pad=args.island_pad)
            if istats['islands']:
                print('  cleanup: removed %d detached island(s), %d face(s)'
                      % (istats['islands'], istats['faces']))

    if args.report:
        print('%-10s %-8s %-6s %-6s %-6s %-8s %s'
              % ('address', 'flags', 'tstrp', 'vtcs', 'faces', 'suppr', 'material ids'))
        for p in parts:
            h = p['mesh']['header']
            mats = sorted(set(f[6] for f in p['mesh']['faces']))
            print('0x%08x 0x%08x %-6d %-6d %-6d %-8d %s'
                  % (h['addr'], h['flags'], h['tcount'], p['mesh']['raw_vcount'],
                     len(p['mesh']['faces']), p['mesh']['suppressed'], mats))

    res = ps2_edb.write_obj(dict(source=edb_path, parts=parts, textures=texlist), outdir, name,
                            texdir=checked_join(args.texdir) if args.texdir else None,
                            uv_fit=args.uv_fit,
                            uv_flip_v=(not args.no_uv_flip))
    if skipped:
        print('  skipped %d entit(ies): %s' % (len(skipped),
              ', '.join('0x%x(%s)' % (a, r) for a, r in skipped[:8])))
    res['name'] = name
    res['outdir'] = outdir
    return res


# ------------------------------------------------------------------ stage 2
def stage_blend(obj_path, outdir, name, args):
    blender = find_blender(args.blender)
    script = checked_join(HERE, 'ps2_obj_to_blend.py')
    blend = checked_join(outdir, name + '.blend')
    cmd = [blender, '--background', '--factory-startup',
           '--python', script, '--',
           obj_path, blend, '--name', name, '--height', str(args.height),
           '--spin', str(args.spin)]
    if args.no_y_up:
        cmd.append('--no-y-up')
    print('blender: %s' % blender)
    print('running: %s' % ' '.join('"%s"' % c if ' ' in c else c for c in cmd))
    proc = subprocess.run(cmd, capture_output=True, text=True)
    tail = [l for l in proc.stdout.splitlines() if l.startswith(('SAVED', 'OBJECT'))]
    for l in tail:
        print('  ' + l)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout[-4000:])
        sys.stderr.write(proc.stderr[-4000:])
        raise SystemExit('blender failed (exit %d)' % proc.returncode)
    if not os.path.isfile(blend):
        raise SystemExit('blender reported success but %s is missing' % blend)
    return blend


# ------------------------------------------------------------------ cli
def build_parser():
    ap = argparse.ArgumentParser(description='PS2 EDB -> OBJ -> Blender pipeline')
    sub = ap.add_subparsers(dest='cmd', required=True)

    def common(p):
        p.add_argument('--out', required=True, help='output directory')
        p.add_argument('--name', default=None, help='model name (default: edb stem)')
        p.add_argument('--adc', action='store_true', help='apply ADC hidden-geometry filter')
        p.add_argument('--skip-lod', action='store_true', help='drop 0x40000000 meshes')
        p.add_argument('--texdir', default=None, help='texture directory')
        p.add_argument('--uv-fit', action='store_true',
                       help='normalise UV bbox into [0,1] (raw UVs can fall outside)')
        p.add_argument('--no-uv-flip', dest='no_uv_flip', action='store_true',
                       help='do not flip V (PS2 textures need V flipped vs OBJ)')
        p.add_argument('--no-uv-align', dest='no_uv_align', action='store_true',
                       help='do not tile-align each triangle (leaves whole-tile UV offsets)')
        p.add_argument('--uv-max-span', type=float, default=None,
                       help='drop triangles whose UV span exceeds this (culls corrupt UVs)')
        p.add_argument('--no-seam-split', dest='no_seam_split', action='store_true',
                       help='do not split strips at bits 12|14 restart markers')
        p.add_argument('--bridge-cull', dest='bridge_cull', action='store_true',
                       help='also apply the local-scale bridge heuristic (off by default; '
                            'the exact seam split already removes seam connectors, and the '
                            'heuristic can cut legitimate thin props such as swords)')
        p.add_argument('--no-geom-cull', dest='no_geom_cull', action='store_true',
                       help='accepted for compatibility; culling is already off by default')
        p.add_argument('--legacy-edge-cull', dest='legacy_edge_cull', action='store_true',
                       help='also apply the older global edge-length/aspect cull')
        p.add_argument('--max-aspect', dest='max_aspect', type=float, default=12.0,
                       help='cull triangles whose longest/shortest edge ratio exceeds this')
        p.add_argument('--no-clean', dest='no_clean', action='store_true',
                       help='skip vertex welding / duplicate-face removal')
        p.add_argument('--split-skins', dest='split_skins', action='store_true',
                       help='write one OBJ per skinned character (files that hold several)')
        p.add_argument('--keep-lod-dupes', dest='keep_lod_dupes', action='store_true',
                       help='keep LOD meshes that duplicate an existing part volume')
        p.add_argument('--bridge-ratio', dest='bridge_ratio', type=float, default=3.5,
                       help='drop triangles whose longest edge exceeds this multiple of '
                            'the local edge scale (seam bridges); default 3.5')
        p.add_argument('--bridge-aspect', dest='bridge_aspect', type=float, default=0.0,
                       help='bridge triangles must also be this needle-shaped')
        p.add_argument('--bridge-min-frac', dest='bridge_min_frac', type=float, default=0.02,
                       help='ignore bridges shorter than this fraction of the model diagonal')
        p.add_argument('--cull-islands', dest='cull_islands', action='store_true',
                       help='also drop small far-away components (off by default: it can remove detached parts like ears)')
        p.add_argument('--island-pad', dest='island_pad', type=float, default=0.02,
                       help='tolerance for keeping components that overlap the main body')

        p.add_argument('--height', type=float, default=2.0)
        p.add_argument('--spin', type=float, default=180.0,
                       help='rotation about Z after Y-up fix (degrees, default 180)')
        p.add_argument('--no-y-up', action='store_true')
        p.add_argument('--blender', default=None)
        p.add_argument('--report', action='store_true')

    p_obj = sub.add_parser('obj')
    p_obj.add_argument('--edb', required=True)
    common(p_obj)

    p_bl = sub.add_parser('blend')
    p_bl.add_argument('--obj', required=True)
    common(p_bl)

    p_all = sub.add_parser('all')
    p_all.add_argument('--edb', required=True)
    common(p_all)
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.cmd in ('obj', 'all'):
        res = stage_obj(args)
        obj_path, name, outdir = res['obj'], res['name'], res['outdir']
        print('stage 1 done: %d verts, %d faces' % (res['verts'], res['faces']))
    else:
        obj_path = checked_join(args.obj)
        name = args.name or os.path.splitext(os.path.basename(obj_path))[0]
        outdir = checked_join(args.out)
    if args.cmd in ('blend', 'all'):
        blend = stage_blend(obj_path, outdir, name, args)
        print('stage 2 done: %s' % blend)
    return 0


if __name__ == '__main__':
    sys.exit(main())
