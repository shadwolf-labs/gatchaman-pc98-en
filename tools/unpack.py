"""The [FD] zip -> work/disks/1..5 (each disk's files), work/disk1.img ... and work/ja: all disks in one folder, which runs. Uses the main copies, not alts/."""
import os, struct, zipfile
import game
def fat(b):
    """(path, data) of every file on a FAT12/16 volume"""
    bps, spc, res, nf, root, tot, _, spf = struct.unpack('<HBHBHHBH', b[11:24]); tot = tot or struct.unpack('<I', b[32:36])[0]
    f = b[res * bps:(res + spf) * bps]; rd = (res + nf * spf) * bps; data = rd + root * 32; f16 = (tot - data // bps) // spc >= 4085
    def chain(c):
        o = b''
        while 2 <= c < (0xfff0 if f16 else 0xff0):
            o += b[data + (c - 2) * spc * bps:data + (c - 1) * spc * bps]
            v = struct.unpack('<H', f[c * 2:c * 2 + 2] if f16 else f[c * 3 // 2:c * 3 // 2 + 2])[0]; c = v if f16 else v >> 4 if c & 1 else v & 0xfff
        return o
    def walk(d, p):
        for i in range(0, len(d), 32):
            e = d[i:i + 32]
            if not e[0]: return
            if e[0] in (0xe5, 0x2e) or e[11] & 8: continue
            n = e[:8].decode('cp932').rstrip() + ('.' + e[8:11].decode('cp932').rstrip() if e[8:11].strip() else '')
            c, z = struct.unpack('<HI', e[26:32])
            if e[11] & 16: yield from walk(chain(c), p + n + '/')
            else: yield p + n, chain(c)[:z]
    yield from walk(b[rd:data], '')
if __name__ == '__main__':
    z = zipfile.ZipFile(game.ZIP); l = sorted(n for n in z.namelist() if n.endswith('.hdm') and 'alts/' not in n); assert len(l) == 5; seen = {}
    for k, n in enumerate(l, 1):
        b = z.read(n); c = 0; os.makedirs(game.WORK, exist_ok=True); open(os.path.join(game.WORK, f'disk{k}.img'), 'wb').write(b)
        for f, d in fat(b):
            c += 1
            if seen.get(f, d) != d: print(f'  {f}: disk {k} has another version, that one is used (as the installer does)')
            seen[f] = d
            for o in (os.path.join(game.WORK, 'disks', str(k), f), os.path.join(game.WORK, 'ja', f)): os.makedirs(os.path.dirname(o), exist_ok=True); open(o, 'wb').write(d)
        print('disk', k, c, 'files')
