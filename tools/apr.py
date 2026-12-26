"""Pictures (.APR): `apr.py out FILE.APR ...` -> work/pics/*.png, `apr.py in FILE.png` -> work/en/FILE.APR (same size and 16 colours). Needs Pillow.
Format (read from MAIN.EXE 0:38FB): 7 words: 0, width in bytes, height, packed size of the 4 colour planes (blue, red, green, brightness).
Each plane runs down the columns. Its first byte is the marker byte M; then plain bytes, or M c n: c & 20 = n is a word, else a byte;
c & C0 = C0: repeat n times (c & F: 0 = M itself, 1 = the next byte, 2 = the next two bytes); otherwise copy n bytes from plane c >> 6, same place, c & F = inverted."""
import glob, os, struct, sys
def plane(b, size, before):
    m = b[0]; i = 1; o = bytearray()
    while i < len(b):
        if b[i] != m: o.append(b[i]); i += 1; continue
        c = b[i + 1]; n = b[i + 2] | (b[i + 3] << 8 if c & 0x20 else 0); i += 4 if c & 0x20 else 3; k = c & 15
        if c & 0xc0 == 0xc0:
            v = bytes([m]) if k == 0 else b[i:i + 1] if k == 1 else b[i:i + 2]; i += 0 if k == 0 else len(v); o += v * n
        else: s = before[c >> 6][len(o):len(o) + n]; o += bytes(x ^ 255 for x in s) if k else s
    if len(o) != size: raise ValueError(f'{len(o)} bytes instead of {size}')
    return bytes(o)
def unpack(d):
    """-> width in bytes, height, [4 planes, column by column]"""
    x, w, h, *z = struct.unpack('<7H', d[:14]); p = []; i = 14
    for n in z: p.append(plane(d[i:i + n], w * h, p)); i += n
    return w, h, p, x
def pack(w, h, planes, x=0):
    out = []
    for k, p in enumerate(planes):
        m = min(range(256), key=p.count); o = bytearray([m]); i = 0
        while i < len(p):
            best = (0, b'')
            for q in range(k):
                for inv in (0, 1):
                    n = 0
                    while i + n < len(p) and n < 65535 and p[i + n] == planes[q][i + n] ^ (255 * inv): n += 1
                    if n > best[0]: best = (n, bytes([q << 6 | inv]))
            for u in (1, 2):
                v = p[i:i + u]; n = 1
                if len(v) < u: continue
                while n < 65535 and p[i + n * u:i + n * u + u] == v: n += 1
                if n * u > best[0] + u: best = (n * u, bytes([0xc0 | u]) + v)
            n, c = best; r = n // (len(c) - 1 or 1)
            if n > 5: o += bytes([m, c[0] | (0x20 if r > 255 else 0)]) + (struct.pack('<H', r) if r > 255 else bytes([r])) + c[1:]; i += r * (len(c) - 1 or 1)
            elif p[i] == m: o += bytes([m, 0xc0, 1]); i += 1
            else: o.append(p[i]); i += 1
        out.append(bytes(o))
    return struct.pack('<7H', x, w, h, *map(len, out)) + b''.join(out)
def pixels(w, h, p):
    return bytes(sum((p[k][X * h + y] >> (7 - b) & 1) << k for k in range(4)) for y in range(h) for X in range(w) for b in range(8))
def planes(w, h, px):
    return [bytes(sum((px[y * w * 8 + X * 8 + b] >> k & 1) << (7 - b) for b in range(8)) for X in range(w) for y in range(h)) for k in range(4)]
def palette():
    import game
    d = open(os.path.join(game.WORK, 'ja', 'RGB_000.RGB'), 'rb').read(); return [min(v, 15) * 17 for v in d]
if __name__ == '__main__':
    from PIL import Image
    import game
    for f in sys.argv[2:]:
        n = os.path.basename(f).rsplit('.', 1)[0].upper(); src = os.path.join(game.WORK, 'ja', n + '.APR'); w, h, p, x = unpack(open(src, 'rb').read())
        if sys.argv[1] == 'out':
            im = Image.frombytes('P', (w * 8, h), pixels(w, h, p)); im.putpalette(palette()); os.makedirs(os.path.join(game.WORK, 'pics'), exist_ok=True); im.save(os.path.join(game.WORK, 'pics', n + '.png'))
        else:
            im = Image.open(f); assert im.mode == 'P' and im.size == (w * 8, h) and max(im.tobytes()) < 16, 'keep size and palette'
            os.makedirs(os.path.join(game.WORK, 'en'), exist_ok=True); open(os.path.join(game.WORK, 'en', n + '.APR'), 'wb').write(pack(w, h, planes(w, h, im.tobytes()), x))
