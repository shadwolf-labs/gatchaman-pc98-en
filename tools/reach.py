"""Which parts of the script can the game reach? python -X utf8 tools/reach.py -> scenes and texts that no path leads to (flags are ignored: every test may go both ways)."""
import extract, game, script
S = {}
for n in game.scripts(): S[n[:-4]] = script.load(game.original(n))
def run(name, start=0):
    c = S[name]; at = {x[0]: i for i, x in enumerate(c)}; seen = set(); todo = [at.get(start, 0)]; out = set()
    while todo:
        i = todo.pop()
        while i < len(c) and i not in seen:
            seen.add(i); s, op, a, t = c[i]
            if op in script.TARGET: todo.append(at[a[script.TARGET[op]]])
            if op == 0x11: out.add(f'SC_{a[1]:03d}')
            if op in (1, 0x11, 0x53, 0x6a, 0x78, 0x79): break              # jump, load, wait for a choice (52 / 69 give the ways on), end
            i += 1
    return {c[i][0] for i in seen}, out
if __name__ == '__main__':
    done = {}; todo = ['SC_000', 'SC_001']
    while todo:
        n = todo.pop()
        if n in done or n not in S: continue
        done[n], o = run(n); todo += o
    print('scenes never reached:', *[n for n in S if n not in done])
    for f, p, k, w, t in extract.rows():
        if f[:-4] in done and k != 'char' and p not in done[f[:-4]] and k in ('say', 'menu'): print(f'{f[:-4]}:{p} {w}: {t[:40]}')
    for n in done:
        for s, op, a, t in S[n]:
            if op == 0x11 and s in done[n] and f'SC_{a[1]:03d}' not in S: print('missing scene', n, a)
