"""The 16 pictures with Japanese lettering, in English: `pics.py` -> work/pics_en/*.png and work/en/*.APR (build.py calls it too). Needs Pillow and numpy, Windows fonts.
Works only with the picture's own 16 colours. Under the title logo lies the game's own clean picture (BASE_002); elsewhere the old letters are filled from their surroundings.
Staff names: readings are the usual ones, not confirmed (docs/GLOSSARY.md)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import apr, game
NAVY, BLACK, MAROON, RED, ORANGE, YELLOW, PINK, SKIN, GREEN, LGREEN, PURPLE, BLUE, CYAN, DGREY, GREY, WHITE = range(16)
F = lambda n, s: ImageFont.truetype('C:/Windows/Fonts/' + n, s)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
S = 6
def load(n):
    w, h, p, x = apr.unpack(game.original(n + '.APR')); return np.frombuffer(apr.pixels(w, h, p), np.uint8).reshape(h, w * 8).copy()
def word(t, font, h, w=None, slant=0.2, track=0):
    """smooth letters, S times too large: height h, at most w wide"""
    f = F(font, 200); im = Image.new('L', (int(f.getlength(t)) + 400 + 60 * len(t), 400), 0); d = ImageDraw.Draw(im); x = 100
    for c in t: d.text((x, 60), c, font=f, fill=255); x += f.getlength(c) + track
    im = im.crop(im.getbbox()); sh = int(im.height * slant)
    im = im.transform((im.width + sh, im.height), Image.AFFINE, (1, slant, -sh, 0, 1, 0), Image.BICUBIC); k = h * S / im.height; W = round(im.width * k)
    return im.resize((min(W, w * S) if w else W, h * S), Image.LANCZOS)
def at(shape, m, x, y):
    """-> True where the letters are, in picture pixels"""
    H, W = shape; c = Image.new('L', (W * S, H * S), 0); c.paste(m, (int(x * S), int(y * S)), m); return np.array(c.resize((W, H), Image.BOX)) > 127
def shift(m, dx, dy):
    o = np.zeros_like(m); H, W = m.shape; o[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)] = m[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):W + min(-dx, 0)]; return o
def grow(m, r): return np.any([shift(m, x, y) for x in range(-r, r + 1) for y in range(-r, r + 1) if x * x + y * y <= r * r + 1], 0)
def fade(p, m, stops):
    """vertical colour run with the picture's own kind of dots: [(row, colour), ...]"""
    for y, x in zip(*np.where(m)):
        for (a, c), (b, e) in zip(stops, stops[1:]):
            if a <= y <= b: p[y, x] = e if (y - a) / max(1, b - a) > BAYER[y % 4, x % 4] else c; break
def heal(p, mask, steps=None, never=()):
    """old letters away: take the nearest untouched pixel an even number of steps off (keeps the dot patterns)"""
    H, W = p.shape; o = p.copy(); st = steps or sorted(((x, y) for x in range(-60, 61, 2) for y in range(-60, 61, 2)), key=lambda v: v[0] ** 2 + v[1] ** 2)
    for y, x in zip(*np.where(mask)):
        for dx, dy in st:
            if 0 <= x + dx < W and 0 <= y + dy < H and not mask[y + dy, x + dx] and p[y + dy, x + dx] not in never: o[y, x] = p[y + dy, x + dx]; break
    return o
def plain(p, t, x, y, font, size, colour, cell=0):
    """small letters without smoothing; cell = fixed step from letter to letter"""
    im = Image.new('1', (p.shape[1], p.shape[0]), 0); d = ImageDraw.Draw(im); d.fontmode = '1'; f = F(font, size)
    if cell:
        for i, c in enumerate(t): d.text((x + i * cell + (cell - f.getlength(c)) / 2, y), c, font=f, fill=1)
    else: d.text((x, y), t, font=f, fill=1)
    m = np.array(im); p[m] = colour; return m
def edged(p, t, x, y, font, size, colour, edge):
    q = np.zeros_like(p); m = plain(q, t, x, y, font, size, 1); p[grow(m, 1)] = edge; p[m] = colour
def title():
    p = load('BASE_002'); sh = p.shape
    g = at(sh, word('G', 'impact.ttf', 138, slant=.3), 60, 174); rest = word('ATCHAMAN', 'impact.ttf', 88, 392, .3, 6); r = at(sh, rest, 158, 224); m = g | r
    for k in range(1, 7): p[shift(m, k, k // 2) & ~m] = BLACK
    p[grow(m, 1) & ~m & (p != BLACK)] = BLACK
    fade(p, m, [(172, ORANGE), (205, ORANGE), (306, RED), (400, RED)])
    s = at(sh, word('SCIENCE NINJA TEAM', 'ariblk.ttf', 25, 352, .2, 4), 214, 184); p[grow(s, 2) | shift(grow(s, 2), 2, 2)] = WHITE; p[s] = BLACK
    edged(p, 'Translation by shadwolf-labs', 12, 376, 'arialbd.ttf', 15, BLACK, WHITE); return p
def small():
    p = load('CG_000'); H, W = p.shape; y, x = np.mgrid[:H, :W]
    old = grow(p == RED, 1) & (y > 72) & (y < 130) & (x > 40); old |= (p == RED) & (y > 72) & (y < 130); old |= (y >= 66) & (y < 87) & (x >= 128) & (x < 230) & np.isin(p, (WHITE, GREY, DGREY)); p = heal(p, old)
    m = at((H, W), word('G', 'impact.ttf', 49, slant=.3), 44, 77) | at((H, W), word('ATCHAMAN', 'impact.ttf', 33, 158, .3, 8), 77, 93)
    p[grow(m, 1)] = BLACK; p[m] = RED; plain(p, 'SCIENCE NINJA TEAM', 104, 75, 'arialbd.ttf', 12, WHITE, 0); return p
def bevel(p, m, light, dark, edge=None):
    if edge is not None: p[grow(m, 1)] = edge
    p[shift(m, 1, 1) & ~m] = dark; p[m] = YELLOW; p[m & ~shift(m, 1, 1)] = light; p[m & ~shift(m, 2, 2) & (np.indices(m.shape).sum(0) % 2 == 0)] = light
def king():
    p = load('CG_012'); H, W = p.shape; y, x = np.mgrid[:H, :W]; old = np.isin(p, (YELLOW, WHITE, ORANGE, GREY, DGREY)) & (y > 22) & (y < 166) & (x > 10) & (x < 238); p = heal(p, old)
    for t, h, w, X, Y in (('GATCHAMAN', 42, 192, 14, 29), ('VS.', 30, None, 98, 81), ('TURTLE KING', 42, 208, 24, 121)): bevel(p, at((H, W), word(t, 'impact.ttf', h, w, .25, 10), X, Y), WHITE, ORANGE, BLACK)
    return p
def facility():
    p = load('CG_079'); H, W = p.shape; y, x = np.mgrid[:H, :W]
    top = (y >= 36) & (y < 80) & (x >= 8) & (x < 212); head = top & (x > 106 - (y - 37) * .58) & (x < 163 + (y - 37) * .12); streak = [(k * s, -k * s) for k in range(2, 120, 2) for s in (1, -1)]
    p = heal(p, top & ~head, streak, (BLACK, RED, MAROON)); p[head] = BLACK; low = (y >= 92) & (y < 134) & (x >= 144) & (x < 252) & (p != BLACK) & ((x < 183) & (y > 102 - (183 - x) * 1.6) | (x >= 183) & (y > 103 - (x - 183) * .29)) & ((x < 243) | (y < 106)); p[low] = BLACK
    for t, h, w, X, Y in (('DEFEND THE', 34, 172, 12, 40), ('UE FACILITY!', 34, 196, 50, 108)): bevel(p, at((H, W), word(t, 'impact.ttf', h, w, .25, 14), X, Y), WHITE, ORANGE, BLACK)
    return p
CREDITS = {201: ('Producer', ['Takaaki Kidani'], 288), 202: ('Production & Key Art', ['Kazuma Kimura'], 288), 203: ('Scenario', ['Yoshinobu Oshima'], 281), 204: ('Program', ['Shiro Yamaoka'], 289),
    205: ('Graphics', ['Takayuki Komori', 'Iwao Otsuka', 'Tsutomu Okochi'], 305), 206: ('Graphics', ['Shinya Shirakawa', 'Shigeto Fujino', 'Hiroshi Fujita'], 289),
    207: ('Graphics', ['Shout Design Works', 'Yoshinori Hashimoto'], 289), 208: ('Special Thanks', ['Kotaro Kanazawa', 'Masakatsu Nakamori', 'Katsuhiro Yamashita'], 289),
    209: ('Special Thanks', ['Makiko Yamada', 'Emiko Shindo', 'Hiroshi Igarashi'], 289), 210: ('Planning', ['Impulse'], 289)}
def credit(n):
    p = load(f'BASE_{n}'); role, names, y = CREDITS[n]; p[272:] = BLACK
    plain(p, role, 100, y - 2, 'georgiab.ttf', 20, WHITE)
    for i, t in enumerate(names): plain(p, t, 350, y - 2 + 24 * i, 'georgiab.ttf', 20, WHITE)
    return p
def last():
    p = load('BASE_211'); a = p[336:396, 250:]; a[a == WHITE] = BLACK; a[np.isin(a, (GREY, DGREY))] = BLACK
    plain(p, '\u00a9 Tatsunoko Production   \u00a9 Yutaka', 256, 341, 'arial.ttf', 15, WHITE); plain(p, '\u00a9 Family Soft', 256, 368, 'arial.ttf', 15, WHITE); return p
def disk():
    """the numbers are put in by the program: disk at x 184, drive at x 280 (exe.py)"""
    p = load('ARAM')
    for y, w, t in (8, 352, [(32, 'Please insert disk'), (200, ' in drive'), (296, '.')]), (40, 336, [(28, 'The game is not installed properly.')]):
        p[y:y + 16, 8:w - 8] = CYAN
        for x, s in t: plain(p, s, x, y + 1, 'lucon.ttf', 13, WHITE, 8)
    return p
ALL = {'BASE_003': title, 'CG_000': small, 'CG_012': king, 'CG_079': facility, 'BASE_211': last, 'ARAM': disk, **{f'BASE_{n}': (lambda n=n: credit(n)) for n in CREDITS}}
def main():
    d = os.path.join(game.WORK, 'pics_en'); os.makedirs(d, exist_ok=True)
    for n, f in ALL.items():
        p = f(); h, w = p.shape; raw = p.tobytes(); png = os.path.join(d, n + '.png'); out = os.path.join(d, n + '.APR')
        if not (os.path.exists(out) and os.path.exists(png) and Image.open(png).tobytes() == raw):
            x = apr.unpack(game.original(n + '.APR'))[3]; b = apr.pack(w // 8, h, apr.planes(w // 8, h, raw), x); W, H, q, _ = apr.unpack(b); assert apr.pixels(W, H, q) == raw
            im = Image.frombytes('P', (w, h), raw); im.putpalette(apr.palette()); im.save(png); open(out, 'wb').write(b)
        b = open(out, 'rb').read(); open(os.path.join(game.WORK, 'en', n + '.APR'), 'wb').write(b)
if __name__ == '__main__': main()
