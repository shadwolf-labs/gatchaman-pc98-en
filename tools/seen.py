"""What the automatic player (bot.py) has not shown yet: python -X utf8 tools/seen.py [FOLDER] -> per scene, reachable text boxes in work/en without a picture"""
import os, sys, game, script, reach
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(game.WORK, 'en')          # the folder the players used: places move when texts change
P = {f[:-4] for f in os.listdir(os.path.join(game.ROOT, 'captures', 'bot', os.environ.get('PICS', 'pics')))}
S = {n[:-4]: script.load(open(os.path.join(D, n), 'rb').read()) for n in game.scripts()}
reach.S = S; done = {}; todo = ['SC_000', 'SC_001']
while todo:
    n = todo.pop()
    if n in done or n not in S: continue
    done[n], o = reach.run(n); todo += o
total = hit = 0
for n in sorted(done):
    w = [c for c in S[n] if c[1] in (0x38, 0x3a) and c[0] in done[n]]; m = [c[0] for c in w if f'{n}_{c[0]:05d}' not in P]; total += len(w); hit += len(w) - len(m)
    if m: print(n, f'{len(w) - len(m)}/{len(w)}', *m[:14], '...' if len(m) > 14 else '')
b = {f[7:10] for f in P if f.startswith('BATTLE')}; print('text boxes seen:', hit, 'of', total, '| battles seen in:', *sorted(b), '| not:', *sorted({n[3:] for n in done for c in S[n] if c[1] == 0x12} - b))
