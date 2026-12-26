"""All scene texts -> work/script.tsv (file, position, kind, speaker, Japanese) and work/unique.tsv (kind, times, Japanese). "|" = new line.
kind: say = speech, name = speaker's name, menu = menu line; char, weapon = names in battles, battle = battle message."""
import collections, os
import game, script
def name(b):
    """the name at the start of a CHR.DAT or WEPON.DAT record: up to 10 letters"""
    w = [b[i] | b[i + 1] << 8 for i in range(0, len(b), 2)]; return ''.join(map(script.jis, w[:w.index(0)] if 0 in w else w))
def units(c):
    """[(first, last+1, kind, speaker, text)]: pieces of the command list that hold one text. A piece never contains a jump target."""
    goal = {a[script.TARGET[op]] for _, op, a, _ in c if op in script.TARGET}; out = []; names = {}; who = ''; i = 0
    s = lambda t: ''.join(map(script.jis, t))
    while i < len(c):
        _, op, a, t = c[i]
        if op == 0x20: names[a[0]] = s(t); out.append((i, i + 1, 'name', '', s(t)))
        elif op == 0x68: out.append((i, i + 1, 'menu', '', s(t)))
        elif op == 0x21: who = names.get(a[0], '?')
        elif op is None:
            j = i + 1; x = s(t)
            while j < len(c) and c[j][1] in (None, 0x3b) and c[j][0] not in goal: x += '|' if c[j][1] == 0x3b else s(c[j][3]); j += 1
            out.append((i, j, 'say', who, x)); i = j; continue
        i += 1
    return out
def rows():
    rows = [(n, c[u[0]][0], *u[2:]) for n in game.scripts() for c in [script.load(game.original(n))] for u in units(c)]
    for f, z, k in ('CHR.DAT', 112, 'char'), ('WEPON.DAT', 64, 'weapon'): d = game.original(f); rows += [(f, i // z, k, '', name(d[i:i + 20])) for i in range(0, len(d), z) if any(d[i:i + 2])]
    rows += [('BTLMES.DAT', i, 'battle', '', t) for i, t in enumerate(game.original('BTLMES.DAT').decode('cp932').split('\r\n')[:-1]) if t]
    return rows
if __name__ == '__main__':
    rows = rows(); q = collections.Counter((r[2], r[4]) for r in rows)
    open(os.path.join(game.WORK, 'script.tsv'), 'w', encoding='utf-8').write('\n'.join('\t'.join(map(str, r)) for r in rows))
    open(os.path.join(game.WORK, 'unique.tsv'), 'w', encoding='utf-8').write('\n'.join(f'{k}\t{n}\t{t}' for (k, t), n in q.items()))
    for k in ('say', 'name', 'menu', 'char', 'weapon', 'battle'): l = [t for (x, t) in q if x == k]; print(k, sum(r[2] == k for r in rows), 'texts,', len(l), 'different,', sum(len(t.replace('|', '')) for t in l), 'characters')
