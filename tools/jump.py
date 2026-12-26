"""Test copy whose "New Game" leads to one scene: python -X utf8 tools/jump.py SC_117 [en|ja] [battle] -> work/jump/<scene>_<version>[_battle]
"battle": that scene goes straight to its (first) battle, and the heroes are made very strong so that a blind run wins (test copy only). Start it with emu.py, click to skip the title picture, choose the first menu line."""
import os, shutil, struct, sys
import game, script
s, v = sys.argv[1].upper().replace('.DAT', ''), (sys.argv[2:] or ['en'])[0]; battle = 'battle' in sys.argv
a = os.path.join(game.WORK, v); b = os.path.join(game.WORK, 'jump', f'{s}_{v}' + '_battle' * battle); shutil.copytree(a, b, dirs_exist_ok=True)
def change(name, f):
    d = open(os.path.join(a, name), 'rb').read(); c = script.load(d); f(c); open(os.path.join(b, name), 'wb').write(script.save(c, d[len(d) // 2 * 2:]))
def new_game(c): [x for x in c if x[1] == 0x11 and x[2] == [1, 110]][0][2][1] = int(s[3:])      # 11 1 110 = load SC_110
def to_battle(c):
    k = next(i for i, x in enumerate(c) if x[1] != 0x20); c.insert(k, ('test', 1, [next(x[0] for x in c if x[1] == 0x12)], []))
change('SC_001.DAT', new_game)
if battle:
    change(s + '.DAT', to_battle); c = bytearray(open(os.path.join(a, 'CHR.DAT'), 'rb').read())
    for k in range(9): c[k * 112 + 20:k * 112 + 30] = struct.pack('<5H', 99, 99, 60, 60, 60)        # hit points, special points, three abilities
    open(os.path.join(b, 'CHR.DAT'), 'wb').write(c)
print(b)
