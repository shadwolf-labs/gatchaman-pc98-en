"""work/en -> work/en_disks/disk1.img ... disk5.img: copies of the original floppies with our changed files written in (everything else stays as it is). Read back and compared."""
import os, struct
import game
from unpack import fat
def put(b, name, new, folder=None):
    bps, spc, res, nf, root, tot, _, spf = struct.unpack('<HBHBHHBH', b[11:24]); rd = (res + nf * spf) * bps; data = rd + root * 32; cl = bps * spc; n = (len(b) - data) // cl
    def get(c): v = b[res * bps + c * 3 // 2] | b[res * bps + c * 3 // 2 + 1] << 8; return v >> 4 if c & 1 else v & 0xfff
    def set_(c, x):
        for k in range(nf):
            i = (res + k * spf) * bps + c * 3 // 2; v = b[i] | b[i + 1] << 8; v = v & 0xf | x << 4 if c & 1 else v & 0xf000 | x; b[i:i + 2] = v.to_bytes(2, 'little')
    def key(n): x, _, ext = n.partition('.'); return x.ljust(8).encode('cp932') + ext.ljust(3).encode('cp932')
    places = range(rd, data, 32)
    if folder:                                                    # a folder's list of files is a chain of clusters like a file
        d = next(i for i in places if b[i:i + 11] == key(folder) and b[i + 11] & 0x10); c = struct.unpack('<H', b[d + 26:d + 28])[0]; places = []
        while 2 <= c < 0xff0: places += range(data + (c - 2) * cl, data + (c - 1) * cl, 32); c = get(c)
    e = next(i for i in places if b[i:i + 11] == key(name) and not b[i + 11] & 0x18)
    c = struct.unpack('<H', b[e + 26:e + 28])[0]; old = []
    while 2 <= c < 0xff0: old.append(c); c = get(c)
    for c in old: set_(c, 0)
    free = old + [c for c in range(2, n + 2) if c not in old and get(c) == 0]; use = free[:-(-len(new) // cl)]; assert len(use) * cl >= len(new), f'{name}: the disk is full'
    for k, c in enumerate(use): p = new[k * cl:(k + 1) * cl]; o = data + (c - 2) * cl; b[o:o + len(p)] = p; set_(c, use[k + 1] if k + 1 < len(use) else 0xfff)
    b[e + 26:e + 28] = struct.pack('<H', use[0]); b[e + 28:e + 32] = struct.pack('<I', len(new))
if __name__ == '__main__':
    out = os.path.join(game.WORK, 'en_disks'); os.makedirs(out, exist_ok=True)
    for k in range(1, 6):
        b = bytearray(open(os.path.join(game.WORK, f'disk{k}.img'), 'rb').read()); before = dict(fat(bytes(b))); new = {}
        for f in before:
            j, e = (open(os.path.join(game.WORK, v, f), 'rb').read() for v in ('ja', 'en'))
            if e != j: new[f] = e; put(b, f, e)                       # BTLMES.DAT (disk 1) and SC_117.DAT (disk 1) are older versions there: the newer one goes on both disks, as after installing
        assert dict(fat(bytes(b))) == {**before, **new}; open(os.path.join(out, f'disk{k}.img'), 'wb').write(b); print('disk', k, len(new), 'of', len(before), 'files changed')
