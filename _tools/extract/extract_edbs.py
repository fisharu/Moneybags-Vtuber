"""Re-extract EDBs from the game's FILELIST.000 container, self-validating every file.

The previous extraction trusted a parsed file list and produced truncated copies
(mnybags.edb was cut to 194,560 of 481,280 bytes, losing all animation data). This tool
takes the size from each EDB's own header instead, and refuses to write a file unless the
header magic and hashcode match the index entry.

Usage:
  python extract_edbs.py                 # the EDBs already in ../EDBs
  python extract_edbs.py --all           # every .edb in the container index
  python extract_edbs.py --verify        # report sizes only, write nothing
"""
import argparse
import os
import struct
import sys

INDEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Data', 'filelist.txt')
ISO = os.environ.get("SPYRO_ISO", os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "sources",
    "Spyro - A Hero's Tail (USA).iso")))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', 'EDBs'))
MAGIC = 0x47454F4D          # 'MOEG'


def dir_entries(lba, size):
    """Parse one ISO directory, returning {NAME: (lba, size, is_dir)}."""
    f = open(ISO, 'rb')
    f.seek(lba * 2048)
    data = f.read(((size + 2047) // 2048) * 2048)
    f.close()
    out = {}
    off = 0
    while off < len(data):
        L = data[off]
        if L == 0:
            off = (off // 2048 + 1) * 2048
            continue
        ext = struct.unpack_from('<I', data, off + 2)[0]
        dlen = struct.unpack_from('<I', data, off + 10)[0]
        flags = data[off + 25]
        nlen = data[off + 32]
        name = data[off + 33:off + 33 + nlen].decode('ascii', 'replace').split(';')[0]
        if nlen > 1:
            out[name.upper()] = (ext, dlen, bool(flags & 2))
        off += L
    return out


def iso_root():
    """Return {name: (lba, size)} for the ISO root directory."""
    f = open(ISO, 'rb')
    f.seek(16 * 2048)
    pvd = f.read(2048)
    root = pvd[156:156 + pvd[156]]
    root_lba = struct.unpack_from('<I', root, 2)[0]
    root_size = struct.unpack_from('<I', root, 10)[0]
    f.close()
    return {k: (v[0], v[1]) for k, v in dir_entries(root_lba, root_size).items()}


def parse_index():
    """Parse the previous tool's file list: idx, path, size, hashcode, ... [(offset, 0)]."""
    entries = []
    with open(INDEX, 'r', errors='replace') as fh:
        for line in fh:
            parts = line.rstrip('\n').split('\t')
            if len(parts) < 7:
                continue
            path = parts[1]
            name = path.replace('\\', '/').rsplit('/', 1)[-1]
            try:
                hashcode = int(parts[3], 16)
                offs = parts[6].strip()
                offset = int(offs.strip('[]() ').split(',')[0])
            except (ValueError, IndexError):
                continue
            if name.lower().endswith('.edb'):
                entries.append(dict(name=name, hashcode=hashcode, offset=offset,
                                    listed_size=int(parts[2])))
    return entries


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--verify', action='store_true')
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--name', action='append', help='extract only these EDB names (repeatable)')
    args = ap.parse_args()

    root = iso_root()
    data_dir = root.get('DATA')
    if not data_dir:
        sys.exit('no /DATA directory in ISO root')
    sub = dir_entries(data_dir[0], data_dir[1])
    if 'FILELIST.000' not in sub:
        sys.exit('/DATA/FILELIST.000 not found (saw %s)' % sorted(sub)[:8])
    ctr_lba, ctr_size = sub['FILELIST.000'][0], sub['FILELIST.000'][1]
    entries = parse_index()
    print('container FILELIST.000: lba=%d size=%d ; indexed EDBs=%d'
          % (ctr_lba, ctr_size, len(entries)))

    have = set()
    if os.path.isdir(args.out):
        have = {n.lower() for n in os.listdir(args.out) if n.lower().endswith('.edb')}
    if args.name:
        wanted = {n.lower() for n in args.name}
        todo = [e for e in entries if e['name'].lower() in wanted]
        missing = wanted - {e['name'].lower() for e in todo}
        if missing:
            print('not in index:', sorted(missing))
    else:
        todo = entries if args.all else [e for e in entries if e['name'].lower() in have]

    f = open(ISO, 'rb')
    base = ctr_lba * 2048
    ok = bad = 0
    print()
    print('%-16s %10s %10s %10s  %s'
          % ('file', 'indexed', 'header', 'stored', 'status'))
    for e in todo:
        f.seek(base + e['offset'])
        head = f.read(32)
        if len(head) < 28 or struct.unpack_from('<I', head, 0)[0] != MAGIC:
            print('%-16s %10d %10s %10s  NO MAGIC at 0x%x'
                  % (e['name'], e['listed_size'], '-', '-', e['offset']))
            bad += 1
            continue
        hc, ver = struct.unpack_from('<II', head, 4)
        hsize = struct.unpack_from('<I', head, 20)[0]
        disk = os.path.join(args.out, e['name'])
        disk_size = os.path.getsize(disk) if os.path.isfile(disk) else None
        status = []
        if hc != e['hashcode']:
            status.append('HASH MISMATCH 0x%08x!=0x%08x' % (hc, e['hashcode']))
        if e['offset'] + hsize > ctr_size:
            status.append('RUNS PAST CONTAINER')
        # the index's size column is known to be wrong for some entries; compare the
        # header against the file on disk, which is what actually matters
        if disk_size is not None and disk_size != hsize:
            status.append('disk %d != header %d' % (disk_size, hsize))
        if args.verify:
            note = 'matches header' if disk_size == hsize else 'NOT on disk'
        else:
            note = 'rewritten' if disk_size != hsize else 'unchanged'
        if status:
            bad += 1
        else:
            ok += 1
        print('%-16s %10d %10d %10s  %s'
              % (e['name'], e['listed_size'], hsize,
                 disk_size if disk_size is not None else '-',
                 '; '.join(status) if status else 'ok (v%d, %s)' % (ver, note)))

        if not args.verify and 'HASH MISMATCH' not in ' '.join(status) \
                and 'RUNS PAST CONTAINER' not in ' '.join(status):
            f.seek(base + e['offset'])
            data = f.read(hsize)
            if len(data) != hsize:
                print('   !! short read (%d of %d)' % (len(data), hsize))
                continue
            with open(os.path.join(args.out, e['name']), 'wb') as o:
                o.write(data)
    f.close()
    print()
    print('verified %d, problems %d%s' % (ok, bad, '' if args.verify else ' (files rewritten)'))


if __name__ == '__main__':
    main()
