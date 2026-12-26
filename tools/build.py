"""text/english.tsv -> work/en, a folder that runs. Each line: PLACE <tab> English. "|" = new line; long lines wrap by themselves.
PLACE = file:position as in work/script.tsv (SC_110:143, CHR:0, BTLMES:5), so that no Japanese gets into git. It counts for the same Japanese text everywhere;
with "!" behind it (SC_110:143!) only for that file. trial.tsv has the Japanese itself in the first column, and the file (optional) in a third.
The third column may also be CHR.DAT, WEPON.DAT (names) or BTLMES.DAT:number (battle message, number of the line from 0).
Limits: speech 4 lines of 36 letters; names, menu lines, characters and weapons 20 letters; battle messages 3 lines of 30."""
import struct, os, re, shutil, sys, textwrap
import exe, extract, game, pics, script
WIDTH, LINES, NAME, MEMORY, BWIDTH, BLINES = 36, 4, 20, 32000, 30, 3
SPEAKERS = {('SC_142.DAT', 292): 3, ('SC_220.DAT', 371): 1, ('SC_270.DAT', 630): 1, ('SC_270.DAT', 748): 4, ('SC_273.DAT', 95): 6, ('SC_273.DAT', 408): 6, ('SC_289.DAT', 645): 4}   # wrong name plates of the original: place of the command -> right speaker
CLOSE = {('SC_140.DAT', 1174), ('SC_160.DAT', 282), ('SC_163.DAT', 1197)}      # the original forgets to wait and empty the box after these lines (3B or 38 instead of 3A): the next name could be printed over this one (docs/DECISIONS.md)
OWN_LINES = True                        # False = heroes say each other's battle lines, as in the original (docs/DECISIONS.md)
def cells(t):
    """two letters in one 16-bit cell (tools/english.asm)"""
    t += ' ' * (len(t) % 2); return [(ord(a) | 0x80) << 8 | ord(b) for a, b in zip(t[::2], t[1::2])]
def names(file, size, en, used):
    """CHR.DAT, WEPON.DAT: records of a fixed size, the name is the first 10 cells"""
    d = bytearray(game.original(file))
    if file == 'CHR.DAT' and OWN_LINES:                                 # the original's mistake: entrance and knocked-out lines of the 9 heroes point one line too far
        for k in range(9):
            for p in (k * 112 + 108, k * 112 + 110): n = int.from_bytes(d[p:p + 2], 'little'); assert n in (71 + k, 81 + k); d[p:p + 2] = (n - 1).to_bytes(2, 'little')
    for i in range(0, len(d), size):
        t = extract.name(d[i:i + 20]); key = next((k for k in ((t, file), (t, '')) if k in en), None)
        if not t or not key: continue
        e = en[key]; assert len(e) <= NAME, f'name too long: {e}'; c = cells(e); c += [0] * (10 - len(c)); d[i:i + 20] = b''.join(x.to_bytes(2, 'little') for x in c); used.add(key)
    return bytes(d)
def messages(en, used):
    """BTLMES.DAT: lines; a new line on the screen is made with spaces, as in the original"""
    r = game.original('BTLMES.DAT').split(b'\r\n')
    for i, b in enumerate(r[:-1]):
        t = b.decode('cp932'); key = next((k for k in ((t, f'BTLMES.DAT:{i}'), (t, 'BTLMES.DAT'), (t, '')) if k in en), None)
        if not t or not key: continue
        ls = en[key].split('|'); assert len(ls) <= BLINES and all(len(x) <= BWIDTH for x in ls), f'does not fit ({BWIDTH} letters, {BLINES} lines): {en[key]}'
        e = ''.join(x.ljust(BWIDTH) for x in ls[:-1]) + ls[-1]; r[i] = (e + ' ' * (len(e) % 2)).encode('ascii'); used.add(key)
    even = lambda t: len(t) + len(t) % 2
    for k in (0, 5, 6, 7, 8, 9, 13):                                    # the game joins them to a name: both together must stay within one line
        for t in (extract.name(d[i:i + 20]) for d in [game.original('CHR.DAT')] for i in range(0, len(d), 112)):
            for u in (en.get((t, 'CHR.DAT')) or en.get((t, '')) or '',): assert not u or even(u) + len(r[k]) <= BWIDTH, f'name and message together are too long: {u}{r[k].decode("cp932")}'
    return b'\r\n'.join(r)
def main(tsv=None):
    en = {}; place = {(r[0], r[1]): r[4] for r in extract.rows()}
    for l in open(tsv or os.path.join(game.ROOT, 'text', 'english.tsv'), encoding='utf-8'):
        if not l.strip() or l.startswith('#'): continue
        f = l.rstrip('\n').split('\t'); m = re.fullmatch(r'([A-Z]+_?\d*):(\d+)(!?)', f[0]); assert len(f) > 1 and f[1], f'no English: {l}'
        if m:
            t = place.get((m[1] + '.DAT', int(m[2]))); assert t, f'no text at {f[0]}'; key = t, (m[1] + '.DAT' if m[3] else '')
        else: key = f[0], f[2] if len(f) > 2 else ''
        assert en.get(key, f[1]) == f[1], f'two translations: {l}'; en[key] = f[1]
    out = os.path.join(game.WORK, 'en'); shutil.copytree(os.path.join(game.WORK, 'ja'), out, dirs_exist_ok=True); used = set(); files = 0; bad = {}; closed = set(); moved = {}; labels = {}
    for n in game.scripts():
        d = game.original(n); c = script.load(d); new = {}
        for i, j, kind, _, t in extract.units(c):
            key = (t, n) if (t, n) in en else (t, '')
            if key not in en: continue
            e = en[key]; e.encode('ascii'); used.add(key); s, op, a, _t = c[i]; ls = [y for x in e.split('|') for y in textwrap.wrap(x, WIDTH, break_on_hyphens=False) or ['']]
            if kind != 'say': assert len(e) <= NAME, f'{kind} too long: {e}'; labels[tuple(_t)] = cells(e); new[i] = j, [(s, op, a, cells(e))]; continue
            keep = '|' if t.endswith('|') else ''                      # the original ends with "new line": more text follows on the next line
            if keep and ls[-1] == '': ls.pop()
            if len(ls) > LINES or not all(0 < len(x) <= WIDTH for x in ls): bad[e] = ls; continue
            r = []
            for k, x in enumerate(ls):
                r.append((s if not r else ('new', i, k), None, [], cells(x)))
                if (k < len(ls) - 1 or keep) and len(x) < WIDTH - 1: r.append((('nl', i, k), 0x3b, [], []))      # a full line wraps by itself
            if (n, c[j - 1][0]) in CLOSE: assert c[j - 1][1] == r[-1][1] == 0x3b; r[-1] = r[-1][0], 0x3a, [], []; closed.add((n, c[j - 1][0]))
            new[i] = j, r
        for i, (s, op, a, t) in enumerate(c):
            if (n, s) in CLOSE and op == 0x38: c[i] = s, 0x3a, a, t; closed.add((n, s))
            if (n, s) in SPEAKERS: assert op == 0x21 and any(x[1] == 0x20 and x[2] == [SPEAKERS[n, s]] for x in c); c[i] = s, op, [SPEAKERS[n, s]], t
        r = []; i = 0
        while i < len(c):
            if i in new: r += new[i][1]; i = new[i][0]
            else: r.append(c[i]); i += 1
        b = script.save(r, d[len(d) // 2 * 2:]); assert len(b) <= MEMORY, f'{n} is too big'; script.save(script.load(b)); files += b != d      # every jump checked twice
        open(os.path.join(out, n), 'wb').write(b)
        moved[n] = script.places(r)
    if bad: print(*('|'.join(x) for x in bad.values()), sep='\n'); sys.exit(f'{len(bad)} texts do not fit ({WIDTH} letters, {LINES} lines)')
    assert closed == CLOSE
    for f, b in ('CHR.DAT', names('CHR.DAT', 112, en, used)), ('WEPON.DAT', names('WEPON.DAT', 64, en, used)), ('BTLMES.DAT', messages(en, used)): open(os.path.join(out, f), 'wb').write(b)
    for n in ('SAVE_000.DAT', 'SAVE_001.DAT', 'SAVE_002.DAT'): b = old_save(game.original(n), moved, labels); open(os.path.join(out, n), 'wb').write(b)
    open(os.path.join(out, 'MAIN.EXE'), 'wb').write(exe.patch(game.original('MAIN.EXE')))
    open(os.path.join(out, 'INSTALL.EXE'), 'wb').write(exe.install(game.original('INSTALL.EXE'))); pics.main()
    print(len(used), 'of', len(en), 'lines used, in', files, 'files; every jump checked')
    if set(en) - used: print('not in the game:', list(set(en) - used)[:5])
def old_save(b, moved, labels):
    """One of the three used save slots that come with the game: its names, menu lines and places in the script made to fit the English scene."""
    w = list(struct.unpack('<1309H', b)); to = moved[f'SC_{w[1307]:03d}.DAT']
    for i in (*range(640, 1152, 16), *range(1164, 1260, 16)):                    # names, menu lines: 16 cells each, ended by 0
        t = w[i:i + 16]; t = tuple(t[:t.index(0)])
        if t: w[i:i + 16] = labels[t] + [0] * (16 - len(labels[t]))
    for i in (*range(1260, 1266), 1308):       # where menu lines lead to; where the game goes on. (1158-1163, the faces, are left from an earlier scene; the next one sets them anew)
        if w[i]: w[i] = to[w[i]]
    return struct.pack('<1309H', *w)
if __name__ == '__main__': main(*sys.argv[1:])
