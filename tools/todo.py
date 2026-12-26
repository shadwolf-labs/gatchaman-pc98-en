"""What is still Japanese: python -X utf8 tools/todo.py [PREFIX ...] (e.g. SC_12 SC_13) lists each untranslated text once, as PLACE speaker: text."""
import os, re, sys
import extract, game
rows = extract.rows(); place = {(r[0], r[1]): r[4] for r in rows}; done = set()
for l in open(os.path.join(game.ROOT, 'text', 'english.tsv'), encoding='utf-8'):
    m = re.match(r'([A-Z]+_?\d*):(\d+)!?\t', l)
    if m: done.add(place[m[1] + '.DAT', int(m[2])])
n = 0
for f, p, k, w, t in rows:
    if t in done or (sys.argv[1:] and not f.startswith(tuple(sys.argv[1:]))): continue
    done.add(t); n += 1; print(f'{f[:-4]}:{p} {w if k == "say" else k}: {t}')
print(n, 'texts')
