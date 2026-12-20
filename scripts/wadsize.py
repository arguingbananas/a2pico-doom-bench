"""Summarise a WAD's lumps by category: python3 -I wadsize.py FILE.wad"""
import struct, sys, collections
data = open(sys.argv[1], 'rb').read()
kind, n, off = struct.unpack_from('<4sii', data, 0)
lumps = [struct.unpack_from('<ii8s', data, off + 16 * i) for i in range(n)]
cat = collections.Counter(); cnt = collections.Counter(); section = 'misc'
maplumps = {b'THINGS', b'LINEDEFS', b'SIDEDEFS', b'VERTEXES', b'SEGS', b'SSECTORS', b'NODES', b'SECTORS', b'REJECT', b'BLOCKMAP'}
maps = collections.Counter()
cur_map = None
for pos, size, name in lumps:
    name = name.rstrip(b'\0')
    if name in (b'S_START', b'SS_START'): section = 'sprites'; continue
    if name in (b'F_START', b'FF_START'): section = 'flats'; continue
    if name in (b'P_START', b'PP_START'): section = 'patches'; continue
    if name.endswith(b'_END'): section = 'misc'; continue
    if len(name) == 4 and name[0:1] == b'E' and name[2:3] == b'M':
        cur_map = name.decode(); continue
    if name in maplumps:
        maps[cur_map] += size; cat['maps'] += size; cnt['maps'] += 1; continue
    k = section
    if section == 'misc':
        if name.startswith(b'D_'): k = 'music'
        elif name.startswith(b'DS') or name.startswith(b'DP'): k = 'sounds'
        elif name.startswith(b'DEMO'): k = 'demos'
        else: k = 'graphics/other'
    cat[k] += size; cnt[k] += 1
print(f'{kind.decode()} {n} lumps, {len(data):,} bytes')
for k, v in cat.most_common():
    print(f'  {k:16s} {v:>11,} B  ({cnt[k]} lumps)')
eps = collections.Counter()
for m, v in maps.items(): eps[m[:2]] += v
print('  map data by episode:', ', '.join(f'{e} {v:,}' for e, v in sorted(eps.items())))
print('  demos:', [l[2].rstrip(b'\0').decode() for l in lumps if l[2].startswith(b'DEMO')])
