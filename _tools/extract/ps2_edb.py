"""ps2_edb.py - generic Eurocom EngineX .edb parser (PS2)

Verified against 11 EDBs from Spyro: A Hero's Tail (119/122 meshes parse clean;
the 3 misses are genuinely empty/degenerate meshes and are reported, not hidden).

File layout
-----------
    header      : magic 'MOEG' (u32 LE 0x47454F4D) at 0x00
    section list: starts 0x54, 15 entries, 8 bytes each
                  count(i16) hsize(i16) rel(i32) ; data at header_off + 4 + rel

Entity section items are 20 bytes:
    +0x00 hashcode(u32)  +0x04 section(u16)  +0x06 debug(u16)
    +0x08 address(u32)   +0x0C ptr(u32)

Entity blocks addressed by `address` begin with a u32 type tag:
    0x601 MESH    0x603 SPLIT (child list)    0x606 TAIL    0x608 BONES

MESH field layout (offsets from the type tag, i.e. entity address):
    +0x04 flags(u32)
    +0x54 texlist_ptr(i32 rel)
    +0x58 strip_ptr(i32 rel)
    +0x5C vert_ptr(i32 rel)
    +0x60 idx_ptr(i32 rel, usually unused)
    +0x68 tcount(u16)  strips
    +0x6A vcount(u16)  vertices
    +0x6C icount(u16)  (not needed for geometry)

    All *ptr fields are self-relative: target = field_offset + i32(field_offset)

Vertex record (16 bytes): x,y,z f32 ; pack u32   (uv = 12-bit u / 12-bit v)
Strip record  (16 bytes): tri_count(u16) tex_idx(u16) ... ; then (tri_count+2)
    vertex refs of 16 bytes: idx(u16, low 10 bits) @+8, rgba @+12
    ADC/hidden-geometry flag = bit 15 of the u16 at +8.
SPLIT block:
    +0x54 count(u32 relative to address+4) ; children i32-rel pointers from +0x58

Triangle winding alternates: even k -> (k+2,k+1,k), odd k -> (k,k+1,k+2).
"""

import struct
import os
import shutil
import math

MESH, SPLIT, TAIL, BONES = 0x601, 0x603, 0x606, 0x608
SECTION_LIST_OFS = 0x54
ENTITY_ITEM_SIZE = 20
SECTION_NAMES = ['section', 'refpointer', 'entity', 'anim', 'animskin', 'animscript',
                 'map', 'animmode', 'animset', 'particle', 'swoosh', 'spreadsheet',
                 'font', 'texture', 'unk']


def u16(b, o):
    return struct.unpack_from('<H', b, o)[0]


def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]


def i32(b, o):
    return struct.unpack_from('<i', b, o)[0]


def f32(b, o):
    return struct.unpack_from('<f', b, o)[0]


def _dist(a, b):
    return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2 + (a[2]-b[2])**2)


class MeshError(Exception):
    pass


class EDB(object):
    def __init__(self, path):
        with open(path, 'rb') as fh:
            self.b = fh.read()
        self.path = path
        if len(self.b) < 0x54 or self.b[:4] != b'MOEG':
            raise ValueError('not an EDB file (bad magic): %s' % path)
        self.hashcode = u32(self.b, 0x04)
        self.version = u32(self.b, 0x08)
        self.sections = {}
        off = SECTION_LIST_OFS
        for name in SECTION_NAMES:
            self.sections[name] = self._read_hash_array(off, ENTITY_ITEM_SIZE)
            off += 8
        self.sections['texture'] = self._read_hash_array(off, 28)

    # -- section table ------------------------------------------------
    def _read_hash_array(self, at, elem_size):
        b = self.b
        count = struct.unpack_from('<h', b, at)[0]
        hsize = struct.unpack_from('<h', b, at + 2)[0]
        rel = i32(b, at + 4)
        data_off = at + 4 + rel
        items = []
        if count > 0:
            for i in range(count):
                p = data_off + i * elem_size
                if p + 16 > len(b):
                    break
                items.append(dict(hashcode=u32(b, p), section=u16(b, p + 4),
                                  debug=u16(b, p + 6), address=u32(b, p + 8),
                                  ptr=u32(b, p + 12)))
        return dict(count=count, hsize=hsize, data_off=data_off, items=items)

    def rel(self, p):
        return p + i32(self.b, p)

    # -- entity graph -------------------------------------------------
    def top_level_addresses(self):
        out = []
        for it in self.sections['entity']['items']:
            a = it['address']
            if 0 < a < len(self.b) - 4:
                out.append((a, it['hashcode']))
        return out

    def iter_meshes(self, max_depth=6):
        """Yield dict(address=..., hashcode=..., path=...) for every MESH,
        recursing through SPLIT nodes. Cycle-safe."""
        seen = set()
        out = []

        def walk(addr, hc, path, depth):
            if depth > max_depth or addr in seen:
                return
            if not (0 < addr < len(self.b) - 4):
                return
            seen.add(addr)
            ty = u32(self.b, addr)
            if ty == MESH:
                out.append(dict(address=addr, hashcode=hc, path=path))
            elif ty == SPLIT:
                base = addr + 4
                try:
                    # top-level SPLITs carry the child count at +0x54 (+0x50 is 0 there), while
                    # some nested ones only fill +0x50. Take whichever looks like a count.
                    c54 = u32(self.b, base + 0x54)
                    c50 = u32(self.b, base + 0x50)
                    count = c54 if 0 < c54 < 512 else c50
                except struct.error:
                    return
                for i in range(min(count, 512)):
                    p = base + 0x58 + 4 * i
                    if p + 4 > len(self.b):
                        break
                    child = self.rel(p)
                    walk(child, None, '%s/split%d' % (path, i), depth + 1)

        for addr, hc in self.top_level_addresses():
            walk(addr, hc, 'entity', 0)
        return out

    def entity_hash_map(self):
        """hashcode -> entity address, as referenced by animskin part records."""
        return {it['hashcode']: it['address'] for it in self.sections['entity']['items']}

    def meshes_under(self, addr, max_depth=6):
        """MESH addresses reachable from one entity (expands SPLIT groups)."""
        return [m['address'] for m in self.iter_meshes() if m['address'] == addr] or                [m['address'] for m in self._walk_entity(addr, max_depth)]

    def _walk_entity(self, addr, max_depth=6):
        out, seen = [], set()

        def walk(a, depth):
            if depth > max_depth or a in seen or not (0 < a < len(self.b) - 4):
                return
            seen.add(a)
            ty = u32(self.b, a)
            if ty == MESH:
                out.append(dict(address=a, hashcode=None, path='entity'))
            elif ty == SPLIT:
                base = a + 4
                try:
                    c54 = u32(self.b, base + 0x54)
                    c50 = u32(self.b, base + 0x50)
                    count = c54 if 0 < c54 < 512 else c50
                except struct.error:
                    return
                for i in range(min(count, 512)):
                    p = base + 0x58 + 4 * i
                    if p + 4 > len(self.b):
                        break
                    walk(self.rel(p), depth + 1)
        walk(addr, 0)
        return out

    def mesh_header(self, addr):
        b = self.b
        return dict(
            addr=addr,
            type=u32(b, addr),
            flags=u32(b, addr + 0x04),
            texptr=self.rel(addr + 0x54),
            strip_ptr=self.rel(addr + 0x58),
            vert_ptr=self.rel(addr + 0x5C),
            idx_ptr=self.rel(addr + 0x60),
            tcount=u16(b, addr + 0x68),
            vcount=u16(b, addr + 0x6A),
            icount=u16(b, addr + 0x6C),
        )

    # -- geometry -----------------------------------------------------
    def model_extent(self):
        """Robust model scale: the largest per-mesh bounding-box diagonal.

        Using the union box fails for scene EDBs (shop/startup spread their meshes
        across hundreds of units) and for meshes carrying a stray far vertex, so
        each mesh's own box is trimmed to its 5th..95th percentile and the biggest
        surviving box is used.
        """
        b = self.b
        best = 0.0
        for info in self.iter_meshes():
            try:
                h = self.mesh_header(info['address'])
            except struct.error:
                continue
            vbase, vcount = h['vert_ptr'], h['vcount']
            if not (0 < vbase < len(b)) or not (1 <= vcount <= 20000):
                continue
            if vbase + vcount * 16 > len(b):
                continue
            pts = [(f32(b, vbase + i * 16), f32(b, vbase + i * 16 + 4),
                    f32(b, vbase + i * 16 + 8)) for i in range(vcount)]
            lo, hi = [], []
            for a in range(3):
                vals = sorted(q[a] for q in pts)
                n = len(vals)
                lo.append(vals[max(0, int(n * 0.05))])
                hi.append(vals[min(n - 1, int(n * 0.95))])
            d = math.sqrt(sum((hi[i] - lo[i]) ** 2 for i in range(3)))
            if d > best:
                best = d
        return best

    def extract_mesh(self, addr, adc_filter=False, uv_shift=0, uv_max_span=None,
                     uv_align_tiles=False, max_edge=None, max_aspect=None,
                     seam_split=True, uv_repair=False):
        """Decode one MESH into verts/uvs/faces.

        adc_filter: when True, drop triangles whose completing strip vertex has
        bit 15 of its index word set (the game's hidden-geometry suppression).
        uv_shift: rotate which strip corner's UV is used per triangle corner
                  (diagnostic; 0 = each corner uses its own UV).
        uv_max_span: drop triangles whose UV bounding box exceeds this size
                  (culls corrupted strip UVs that smear the texture).
        uv_align_tiles: pull every triangle's corners into the same texture tile
                  (removes whole-tile offsets that otherwise smear across the
                  wrapping atlas).
        max_edge: drop triangles whose longest 3D edge exceeds this many units
                  (kills the long needle triangles from strip seams).
        max_aspect: drop triangles whose longest/shortest edge ratio exceeds this
                  (kills needle-thin slivers of any length).
        """
        b, L = self.b, len(self.b)
        h = self.mesh_header(addr)
        if h['type'] != MESH:
            raise MeshError('not a MESH at 0x%x' % addr)
        vbase, strip, tcount, vcount = h['vert_ptr'], h['strip_ptr'], h['tcount'], h['vcount']
        if not (0 < vbase < L) or not (0 < strip < L):
            raise MeshError('pointer out of range')
        if not (1 <= vcount <= 20000) or not (1 <= tcount <= 2048):
            raise MeshError('bad counts t=%d v=%d' % (tcount, vcount))
        if vbase + vcount * 16 > L:
            raise MeshError('vertex block overruns file')

        # texture id list
        texlist = []
        tp = h['texptr']
        if 0 < tp < L - 4:
            n = u16(b, tp)
            texlist = [u16(b, tp + 2 + 2 * i) for i in range(min(n, 1024))]

        # raw vertices: position only. The 4th dword is not UV (verified: it has
        # no spatial coherence) so it is kept out of the geometry export.
        raw = []
        for i in range(vcount):
            p = vbase + i * 16
            raw.append((f32(b, p), f32(b, p + 4), f32(b, p + 8)))

        # strips -> triangles. Each strip vertex entry is 16 bytes:
        #   +0x00 f32 u   +0x04 f32 v   +0x08 u16 index(low 10 bits)
        #   +0x0A u16 pad +0x0C rgba
        # UVs are per corner and may fall outside [0,1] (the texture tiles).
        faces = []          # ((v0,v1,v2), (uv0,uv1,uv2), mat)
        suppressed = 0
        degenerate = 0
        culled_uv = 0
        culled_geom = 0
        p = strip
        for si in range(tcount):
            if p + 16 > L:
                break
            tri_count = u16(b, p)
            tex_idx = u16(b, p + 2)
            p += 16
            if tri_count < 1 or tri_count > 2048 or p + (tri_count + 2) * 16 > L:
                break
            sv = []
            for k in range(tri_count + 2):
                word = u16(b, p + 8)
                sv.append(((word & 0x03FF, bool(word & 0x8000)),
                           (f32(b, p), f32(b, p + 4)),
                           (word >> 12) & 0xF))
                p += 16
            if any(idx >= vcount for (idx, _), _uv, _n in sv):
                continue
            mat = texlist[tex_idx] if (h['flags'] & 1) and tex_idx < len(texlist) else tex_idx

            # Corner bits 12|14 mark a strip RESTART: the corner begins a new run and
            # the triangles bridging the old and new run are never rasterised. Splitting
            # there removes every seam connector exactly (measured: 0 of 1411 triangles
            # have an anomalous UV span, vs 119 of 1930 when the run is joined up).
            if seam_split:
                runs = []
                cur = []
                for k in range(len(sv)):
                    if (sv[k][2] & 0x5) == 0x5 and cur:
                        runs.append(cur)
                        cur = []
                    cur.append(k)
                if cur:
                    runs.append(cur)
                tri_pairs = []
                for run in runs:
                    for i in range(len(run) - 2):
                        k0, k1, k2 = run[i], run[i + 1], run[i + 2]
                        # a strip's triangles must alternate index order to keep one facing:
                        # (v0,v1,v2), (v1,v3,v2), (v2,v3,v4) ... Swapping the last two on odd
                        # triangles is what flips them; swapping the first two (as this used
                        # to) leaves neighbour triangles facing opposite ways
                        tri_pairs.append((k0, k1, k2) if i % 2 == 0 else (k0, k2, k1))
            else:
                tri_pairs = [((k, k + 1, k + 2) if k % 2 == 0 else (k, k + 2, k + 1))
                             for k in range(tri_count)]

            for i0, i1, i2 in tri_pairs:
                if adc_filter and sv[i0][0][1]:
                    suppressed += 1
                    continue
                a, bb, c = sv[i0][0][0], sv[i1][0][0], sv[i2][0][0]
                if a == bb or bb == c or a == c:
                    degenerate += 1
                    continue
                uv3 = (sv[(i0 + uv_shift) % len(sv)][1],
                       sv[(i1 + uv_shift) % len(sv)][1],
                       sv[(i2 + uv_shift) % len(sv)][1])
                if uv_align_tiles:
                    # pull each corner to the tile nearest corner 0, so a triangle
                    # never spans a whole texture tile
                    bu, bv = uv3[0]
                    uv3 = tuple((u - round(u - bu), v - round(v - bv)) for (u, v) in uv3)
                if uv_max_span is not None:
                    us = [p[0] for p in uv3]
                    vs = [p[1] for p in uv3]
                    if max(max(us) - min(us), max(vs) - min(vs)) > uv_max_span:
                        culled_uv += 1
                        continue
                if max_edge is not None or max_aspect is not None:
                    p3 = [raw[a], raw[bb], raw[c]]
                    e = sorted((_dist(p3[0], p3[1]), _dist(p3[1], p3[2]), _dist(p3[0], p3[2])))
                    if max_edge is not None and e[2] > max_edge:
                        culled_geom += 1
                        continue
                    if max_aspect is not None and e[0] > 1e-9 and (e[2] / e[0]) > max_aspect:
                        culled_geom += 1
                        continue
                faces.append(((a, bb, c), uv3, mat))

        # dedupe positions and UVs separately (UV seams need distinct vt entries)
        vmap, uvmap = {}, {}
        verts, uvs, out_faces = [], [], []
        for (a, bb, c), uv3, mat in faces:
            vi = []
            for i in (a, bb, c):
                j = vmap.get(i)
                if j is None:
                    j = len(verts)
                    vmap[i] = j
                    verts.append(raw[i])
                vi.append(j)
            ti = []
            for uv in uv3:
                j = uvmap.get(uv)
                if j is None:
                    j = len(uvs)
                    uvmap[uv] = j
                    uvs.append(uv)
                ti.append(j)
            out_faces.append((vi[0], vi[1], vi[2], ti[0], ti[1], ti[2], mat))

        if uv_repair and out_faces:
            # Triangles that stitch two strips carry UVs from different texture tiles, so
            # they smear across the whole atlas if kept. Dropping them punches holes in the
            # model instead. Keep the geometry and flatten their UVs onto a neighbouring
            # good triangle: the surface stays closed and the patch reads as flat colour.
            def span(f):
                us = [uvs[i][0] for i in (f[3], f[4], f[5])]
                vs = [uvs[i][1] for i in (f[3], f[4], f[5])]
                return max(max(us) - min(us), max(vs) - min(vs))

            good = [span(f) <= 0.5 for f in out_faces]
            vgood = {}
            for idx, f in enumerate(out_faces):
                if good[idx]:
                    for v in (f[0], f[1], f[2]):
                        vgood.setdefault(v, []).append(idx)
            repaired = 0
            new_faces = []
            for idx, f in enumerate(out_faces):
                if good[idx]:
                    new_faces.append(f)
                    continue
                cand = []
                for v in (f[0], f[1], f[2]):
                    cand.extend(vgood.get(v, ()))
                if not cand:
                    new_faces.append(f)
                    continue
                us, vs = [], []
                for i in cand[:8]:
                    g = out_faces[i]
                    for t in (g[3], g[4], g[5]):
                        us.append(uvs[t][0])
                        vs.append(uvs[t][1])
                u, v = sum(us) / len(us), sum(vs) / len(vs)
                bu, bv = uvs[f[3]]
                u -= round(u - bu)
                v -= round(v - bv)
                uvs.append((u, v))
                ti = len(uvs) - 1
                new_faces.append((f[0], f[1], f[2], ti, ti, ti, f[6]))
                repaired += 1
            out_faces = new_faces
            uvs_repaired = repaired
        else:
            uvs_repaired = 0


        # output vertex index -> original vertex-buffer index (for skin weights)
        src_index = [0] * len(verts)
        for raw_i, j in vmap.items():
            src_index[j] = raw_i

        return dict(header=h, verts=verts, uvs=uvs, faces=out_faces, src_index=src_index,
                    texlist=texlist, suppressed=suppressed, degenerate=degenerate,
                    culled_uv=culled_uv, culled_geom=culled_geom, uvs_repaired=uvs_repaired,
                    raw_vcount=vcount, raw_tcount=tcount)


# -- generic mesh cleanup ---------------------------------------------
def weld_parts(parts, eps=1e-5, name='model'):
    """Weld vertices across all parts, drop duplicate/degenerate faces and
    unreferenced vertices. Purely geometric, so it applies to any EDB model.

    Welding is global (parts share one vertex pool), which is what removes the
    duplicated rim vertices left where mesh parts meet. The result is a single
    merged mesh; per-face material ids are preserved.
    """
    if not parts:
        return parts, dict(welded=0, dup_faces=0, degen=0, unused=0)

    allV = [v for p in parts for v in p['mesh']['verts']]
    lo = [min(v[i] for v in allV) for i in range(3)]
    hi = [max(v[i] for v in allV) for i in range(3)]
    diag = math.sqrt(sum((hi[i] - lo[i]) ** 2 for i in range(3))) or 1.0
    tol = eps * diag

    grid = {}
    verts = []
    uvs = []
    faces = []
    seen = set()
    st = dict(welded=0, dup_faces=0, degen=0, unused=0)

    for part in parts:
        m = part['mesh']
        vmap = {}
        for i, v in enumerate(m['verts']):
            key = (round(v[0] / tol), round(v[1] / tol), round(v[2] / tol))
            j = grid.get(key)
            if j is None:
                j = len(verts)
                grid[key] = j
                verts.append(v)
            else:
                st['welded'] += 1
            vmap[i] = j
        off_t = len(uvs)
        uvs.extend(m['uvs'])
        for f in m['faces']:
            a, b, c = vmap[f[0]], vmap[f[1]], vmap[f[2]]
            if a == b or b == c or a == c:
                st['degen'] += 1
                continue
            key = (frozenset((a, b, c)), f[6])
            if key in seen:
                st['dup_faces'] += 1
                continue
            seen.add(key)
            faces.append((a, b, c, f[3] + off_t, f[4] + off_t, f[5] + off_t, f[6]))

    used = set()
    for f in faces:
        used.update((f[0], f[1], f[2]))
    if len(used) != len(verts):
        keep = sorted(used)
        st['unused'] += len(verts) - len(keep)
        k2 = {old: new for new, old in enumerate(keep)}
        verts = [verts[i] for i in keep]
        faces = [(k2[a], k2[b], k2[c], ta, tb, tc, mat)
                 for a, b, c, ta, tb, tc, mat in faces]

    # drop UVs no face references
    useduv = set()
    for f in faces:
        useduv.update((f[3], f[4], f[5]))
    if len(useduv) != len(uvs):
        keepuv = sorted(useduv)
        u2 = {old: new for new, old in enumerate(keepuv)}
        uvs = [uvs[i] for i in keepuv]
        faces = [(a, b, c, u2[ta], u2[tb], u2[tc], mat)
                 for a, b, c, ta, tb, tc, mat in faces]

    merged = dict(parts[0]['mesh'])
    merged.update(verts=verts, uvs=uvs, faces=faces)
    return [dict(name=name, mesh=merged)], st


def cull_bridges(parts, k=3.5, aspect=6.0, min_len=0.0):
    """Remove strip-seam "bridge" triangles by local scale.

    A triangle is treated as a seam bridge only when ALL of these hold:
      * its longest edge exceeds `k` x the median edge length at its own vertices
        (real faces sit near 1.0-1.6x, seam connectors at 4-30x),
      * it is needle-shaped: longest/shortest edge > `aspect`,
      * it is not tiny in absolute terms (longer than `min_len`).

    The comparison is local, so no per-model scale constant is needed for the main
    test; the absolute floor only protects small detailed features.
    """
    stats = dict(bridges=0)
    out = []
    for part in parts:
        m = part['mesh']
        V, faces = m['verts'], m['faces']
        if not V or not faces:
            out.append(part)
            continue
        inc = [[] for _ in V]
        edges = []
        for f in faces:
            p = (V[f[0]], V[f[1]], V[f[2]])
            e = (_dist(p[0], p[1]), _dist(p[1], p[2]), _dist(p[0], p[2]))
            edges.append(e)
            for i, (a, b) in enumerate(((0, 1), (1, 2), (0, 2))):
                inc[f[a]].append(e[i])
                inc[f[b]].append(e[i])
        local = []
        for lst in inc:
            if not lst:
                local.append(0.0)
            else:
                s = sorted(lst)
                local.append(s[len(s) // 2])
        keep = []
        for f, e in zip(faces, edges):
            ls = sorted((local[f[0]], local[f[1]], local[f[2]]))[1]
            longest = max(e)
            shortest = min(e)
            if ls <= 0 or longest <= min_len:
                keep.append(f)
                continue
            if longest / ls > k and (aspect <= 0 or shortest <= 1e-9
                                     or longest / shortest > aspect):
                stats['bridges'] += 1
                continue
            keep.append(f)
        nm = dict(m)
        nm['faces'] = keep
        out.append(dict(name=part['name'], mesh=nm))
    return out, stats


def cull_islands(parts, pad=0.02, max_frac=0.01, max_abs=24, margin=0.10):
    """Drop floating debris: small connected components that are *far* from the main
    component.

    A component is dropped only when it is small (<= max_abs faces or <= max_frac of the
    mesh) AND its bounding box is separated from the main box by more than `margin` of
    the model diagonal. Splitting strips at restart markers legitimately fragments a
    shell into several components, so mere non-overlap is not enough evidence of debris.
    """
    stats = dict(islands=0, faces=0)
    out = []
    for part in parts:
        m = part['mesh']
        V, faces = m['verts'], m['faces']
        if not V or len(faces) < 2:
            out.append(part)
            continue
        parent = {}

        def find(x):
            parent.setdefault(x, x)
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra

        for f in faces:
            union(f[0], f[1])
            union(f[1], f[2])
        comps = {}
        for f in faces:
            comps.setdefault(find(f[0]), []).append(f)
        if len(comps) <= 1:
            out.append(part)
            continue

        diag = math.sqrt(sum((max(v[i] for v in V) - min(v[i] for v in V)) ** 2
                             for i in range(3))) or 1.0
        tol = pad * diag

        def bbox(fl):
            ids = set()
            for f in fl:
                ids.update((f[0], f[1], f[2]))
            lo = [min(V[i][a] for i in ids) for a in range(3)]
            hi = [max(V[i][a] for i in ids) for a in range(3)]
            return lo, hi

        ranked = sorted(comps.values(), key=len, reverse=True)
        mLo, mHi = bbox(ranked[0])
        keep = list(ranked[0])
        size_cap = max(max_abs, int(len(faces) * max_frac))
        for fl in ranked[1:]:
            lo, hi = bbox(fl)
            gaps = [max(0.0, max(mLo[a] - hi[a], lo[a] - mHi[a])) for a in range(3)]
            dist = math.sqrt(sum(g * g for g in gaps))
            if dist <= margin * diag or len(fl) > size_cap:
                keep.extend(fl)
            else:
                stats['islands'] += 1
                stats['faces'] += len(fl)
        if len(keep) != len(faces):
            nm = dict(m)
            nm['faces'] = keep
            out.append(dict(name=part['name'], mesh=nm))
        else:
            out.append(part)
    return out, stats


def bbox_iou(a, b):
    """Intersection-over-union of two axis-aligned boxes, each (lo3, hi3)."""
    def vol(box):
        return (max(0.0, box[1][0] - box[0][0]) *
                max(0.0, box[1][1] - box[0][1]) *
                max(0.0, box[1][2] - box[0][2]))
    inter = 1.0
    for i in range(3):
        inter *= max(0.0, min(a[1][i], b[1][i]) - max(a[0][i], b[0][i]))
    union = vol(a) + vol(b) - inter
    return (inter / union) if union > 0 else 0.0


def mesh_bbox(m):
    V = m['verts']
    if not V:
        return None
    lo = tuple(min(v[i] for v in V) for i in range(3))
    hi = tuple(max(v[i] for v in V) for i in range(3))
    return (lo, hi)


# -- decal detection --------------------------------------------------
def is_ground_decal(mesh):
    """True for the flat full-tile quads the game uses as fake ground shadows.

    These are a handful of coplanar faces at the character's feet whose UVs span the whole
    texture. Exported as opaque geometry they render as a black rectangle (the atlas is
    mostly unused), and an avatar should not carry a baked shadow anyway.
    """
    faces = mesh.get('faces') or []
    verts = mesh.get('verts') or []
    if not faces or len(faces) > 8 or not verts:
        return False
    # flat in some axis (spyro's is a camera-facing sprite, flat in z, not in y)
    extents = [max(v[i] for v in verts) - min(v[i] for v in verts) for i in range(3)]
    if min(extents) > 1e-3:
        return False
    for f in faces:
        us = [mesh['uvs'][f[3 + i]] for i in range(3)]
        du = max(u[0] for u in us) - min(u[0] for u in us)
        dv = max(u[1] for u in us) - min(u[1] for u in us)
        if du < 0.9 or dv < 0.9:
            return False
    # a 1-2 triangle quad that spans the whole texture is a sprite whatever its orientation
    # (some characters use a camera-facing billboard shadow, not a flat one under the feet)
    if len(faces) <= 2:
        return True
    # otherwise require it to sit under the feet, so eye/gem billboards survive
    cx = sum(v[0] for v in verts) / len(verts)
    cy = sum(v[1] for v in verts) / len(verts)
    return abs(cx) < 0.25 and abs(cy) < 0.25


# -- texture lookup ---------------------------------------------------
def index_textures(texdir):
    """Map integer texture ids -> png filename found in texdir."""
    table = {}
    if not texdir or not os.path.isdir(texdir):
        return table
    for fn in sorted(os.listdir(texdir)):
        stem, ext = os.path.splitext(fn)
        if ext.lower() not in ('.png', '.jpg', '.bmp'):
            continue
        try:
            h = int(stem, 16)
        except ValueError:
            continue
        table[h] = fn
        table.setdefault(h & 0x00FFFFFF, fn)
    return table


def resolve_texture(tex_id, table):
    if not table:
        return None
    return table.get(tex_id) or table.get(tex_id & 0x00FFFFFF)


# -- OBJ/MTL writer ---------------------------------------------------
def write_obj(model, outdir, name, texdir=None, quiet=False, uv_fit=False, uv_flip_v=False):
    """model = dict(parts=[dict(name=, mesh=extract_mesh result)], ...)

    uv_fit    : normalise the model's UV bounding box into [0,1]
    uv_flip_v : mirror V (1 - v) before writing
    """
    os.makedirs(outdir, exist_ok=True)
    obj_path = os.path.join(outdir, name + '.obj')
    mtl_path = os.path.join(outdir, name + '.mtl')
    table = index_textures(texdir)
    texlist = model.get("textures") or []

    u0 = v0 = 0.0
    du = dv = 1.0
    if uv_fit:
        allu, allv = [], []
        for part in model['parts']:
            for uv in part['mesh']['uvs']:
                allu.append(uv[0])
                allv.append(uv[1])
        if allu:
            u0, u1 = min(allu), max(allu)
            v0, v1 = min(allv), max(allv)
            du = (u1 - u0) or 1.0
            dv = (v1 - v0) or 1.0

    def xf(uv):
        u = (uv[0] - u0) / du if uv_fit else uv[0]
        v = (uv[1] - v0) / dv if uv_fit else uv[1]
        if uv_flip_v:
            v = 1.0 - v
        return (u, v)

    all_verts, all_uvs, all_faces = [], [], []
    groups = []
    used_mats = set()
    dup_faces = 0
    for part in model['parts']:
        m = part['mesh']
        off_v = len(all_verts)
        off_t = len(all_uvs)
        all_verts.extend(m['verts'])
        all_uvs.extend([xf(uv) for uv in m['uvs']])
        fstart = len(all_faces)
        seen = set()
        for a, b, c, ta, tb, tc, mat in m['faces']:
            # the game data contains coincident triangles (double-sided strips);
            # keep one of each so OBJ and Blender agree on the face count
            key = frozenset((a, b, c))
            if key in seen:
                dup_faces += 1
                continue
            seen.add(key)
            all_faces.append((a + off_v, b + off_v, c + off_v,
                              ta + off_t, tb + off_t, tc + off_t, mat))
            used_mats.add(mat)
        groups.append((part['name'], fstart, len(all_faces)))

    with open(obj_path, 'w') as f:
        f.write('# generated by ps2_edb.py from %s\n' % os.path.basename(model['source']))
        f.write('mtllib %s.mtl\n' % name)
        for v in all_verts:
            f.write('v %.6f %.6f %.6f\n' % v)
        for uv in all_uvs:
            f.write('vt %.6f %.6f\n' % uv)
        for gname, fstart, fend in groups:
            f.write('g %s\n' % gname.replace('/', '_'))
            for i in range(fstart, fend):
                a, b, c, ta, tb, tc, mat = all_faces[i]
                f.write('usemtl tex%d\n' % mat)
                f.write('f %d/%d %d/%d %d/%d\n'
                        % (a + 1, ta + 1, b + 1, tb + 1, c + 1, tc + 1))

    missing = []
    copied = []
    with open(mtl_path, 'w') as f:
        for mat in sorted(used_mats):
            f.write('newmtl tex%d\n' % mat)
            f.write('Kd 1.000000 1.000000 1.000000\n')
            f.write('Ka 0.000000 0.000000 0.000000\n')
            f.write('Ks 0.000000 0.000000 0.000000\n')
            f.write('d 1.0\n')
            f.write('illum 1\n')
            fn = None
            if 0 <= mat < len(texlist):
                # material ids index the file's texture array (authoritative)
                fn = resolve_texture(texlist[mat][0], table)
            if not fn:
                fn = resolve_texture(mat, table)
            if fn:
                # copy beside the OBJ so the .mtl resolves and the .blend packs
                src = os.path.join(texdir, fn)
                dst = os.path.join(outdir, fn)
                if os.path.isfile(src):
                    if not (os.path.isfile(dst) and os.path.samefile(src, dst)):
                        shutil.copyfile(src, dst)
                    copied.append(fn)
                f.write('map_Kd %s\n' % fn)
            else:
                missing.append(mat)
            f.write('\n')

    if not quiet:
        print('  obj: %s  (verts %d, faces %d, materials %d)'
              % (obj_path, len(all_verts), len(all_faces), len(used_mats)))
        if dup_faces:
            print('  dropped %d coincident duplicate triangle(s)' % dup_faces)
        if copied:
            print('  textures copied: %s' % ', '.join(copied))
        if missing:
            print('  note: no texture file found for material id(s): %s'
                  % ', '.join(str(x) for x in missing[:12]))
    return dict(obj=obj_path, mtl=mtl_path, verts=len(all_verts),
                faces=len(all_faces), materials=sorted(used_mats), missing=missing,
                dup_faces=dup_faces, textures=copied)


def skin_groups(edb):
    """Return one entry per skin: {'index', 'bones', 'addresses'} of the entities it drives.

    Entity binding verified on mnybags (9 entities, 9 bindings) and spyro (42 entities, three
    skins binding disjoint sets of 11). `entity_index & 0xFF` indexes the mesh-entity list.
    Useful where a file holds several skinned characters (spyro.edb) so they can be exported
    separately instead of merged into one mesh.
    """
    b = edb.b
    sec = edb.sections.get('animskin')
    if not sec or not sec.get('count'):
        return []
    STRIDE = 28                                    # version 240 animskin entry size
    meshes = [m['address'] for m in edb.iter_meshes()]
    out = []
    for s in range(sec['count']):
        o = sec['data_off'] + s * STRIDE
        if o + STRIDE > len(b):
            break
        base = u32(b, o + 8)
        if base + 0x80 > len(b) or u32(b, base) != 0x200:
            continue
        bones = u32(b, base + 4)
        if not (1 <= bones <= 512):
            continue
        addrs = set()
        for off in (0x68, 0x70):
            f = base + off
            cnt = i32(b, f)
            if not (0 < cnt < 256):
                continue
            t = f + 4 + i32(b, f + 4)
            if t + 20 * cnt > len(b):
                continue
            for k in range(cnt):
                ent = u32(b, t + 20 * k + 12) & 0xFF
                if ent < len(meshes):
                    addrs.add(meshes[ent])
        out.append(dict(index=s, bones=bones, addresses=addrs))
    return out


def texture_list(edb):
    """Return [(hash, width, height)] for the file's textures.

    The texture array is not always the entry named 'texture' in the section table — for
    this game (v240) it sits one entry later (we mislabelled it 'unk'), so the array is
    identified by validating its contents instead of trusting the name: 28-byte entries
    whose first items carry power-of-two dimensions and a non-zero hash.

    Material ids on a mesh are *indices into this array* (verified: mnybags uses id 2 and
    the array's [2] is 0x86000002, the texture that model already used).
    """
    b = edb.b
    best = None
    for i in range(16):
        eo = 0x54 + 8 * i
        if eo + 8 > len(b):
            break
        cnt, _hsz, rel = struct.unpack_from('<Hhi', b, eo)
        if not (0 < cnt <= 4096):
            continue
        data = eo + 4 + rel
        if not (0 < data < len(b) - 28):
            continue
        score = 0
        for k in range(min(cnt, 4)):
            o = data + 28 * k
            if o + 20 > len(b):
                break
            hc = u32(b, o)
            w, h = struct.unpack_from('<2H', b, o + 16)
            if hc and w and h and (w & (w - 1)) == 0 and (h & (h - 1)) == 0 and w <= 1024 and h <= 1024:
                score += 1
        if best is None or score > best[0]:
            best = (score, cnt, data)
    if not best or best[0] == 0:
        return []
    _score, cnt, data = best
    out = []
    for k in range(cnt):
        o = data + 28 * k
        if o + 20 > len(b):
            break
        out.append((u32(b, o),) + struct.unpack_from('<2H', b, o + 16))
    return out
