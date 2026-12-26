"""The [HD] zip's image -> work/hd.hdi (copy of the original) and work/en_disks/hd.hdi: the same with our changed files written into its folder GACCHA. Read back and compared."""
import glob, os, struct, zipfile
import game
from floppies import put
from unpack import fat
if __name__ == '__main__':
    z = zipfile.ZipFile(glob.glob(os.path.join(game.ROOT, '*[[]HD[]].zip'))[0]); o = z.read(next(n for n in z.namelist() if n.endswith('.hdi'))); open(os.path.join(game.WORK, 'hd.hdi'), 'wb').write(o)
    head = struct.unpack('<I', o[8:12])[0]; s = next(i for i in range(head, len(o), 256) if o[i] == 0xeb and o[i + 3:i + 6] == b'NEC')   # the DOS partition's first sector
    b = bytearray(o[s:]); before = dict(fat(bytes(b))); new = {}
    for f in before:
        if not f.startswith('GACCHA/'): continue
        n = f[7:]; j, e = (open(p, 'rb').read() if os.path.exists(p) else None for p in (os.path.join(game.WORK, v, n) for v in ('ja', 'en')))
        if j != e: assert before[f] == j, f; new[f] = e; put(b, n, e, 'GACCHA')
    assert dict(fat(bytes(b))) == {**before, **new}; out = o[:s] + bytes(b); assert len(out) == len(o)
    open(os.path.join(game.WORK, 'en_disks', 'hd.hdi'), 'wb').write(out); print('hard disk', len(new), 'of', len(before), 'files changed')
