"""Finds lines whose name plate does not match the portrait on the screen (a mistake of the original): python -X utf8 tools/faces.py
Portrait = second argument of command 19; the character it belongs to = the name that most lines give it."""
import collections, sys
import extract, game, script
def lines():
    for n in game.scripts():
        c = script.load(game.original(n)); units = {c[i][0]: (w, t) for i, j, k, w, t in extract.units(c) if k == 'say'}; face = None; sp = None
        for s, op, a, t in c:
            if op == 0x19: face = a[1]
            elif op in (0x1a, 0x18): face = None
            elif op == 0x21: sp = s, a[0]
            elif op is None and s in units and face is not None: yield n, s, face, sp, *units[s]
if __name__ == '__main__':
    L = list(lines()); m = collections.defaultdict(collections.Counter); same = {'リュウ': '竜'}
    for n, s, f, sp, w, t in L: m[f][same.get(w, w)] += 1
    for f in sorted(m): print(f, dict(m[f].most_common(4)), end='; ')
    print()
    for n, s, f, sp, w, t in L:
        b = m[f].most_common(1)[0][0]
        if same.get(w, w) != b: print(f'{n[:-4]}:{s} speaker command {sp} portrait {f} = {b}, name {w}: {t[:44]}')
