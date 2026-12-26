"""Plays a battle blindly in a run of emu.py: python -X utf8 tools/fight.py NAME ROUNDS [PICTURE-PREFIX] [FIGHTER-Y]
One round: choose the fighter (portrait at FIGHTER-Y: 40 Ken, 112 Joe, 184 Jun, 256 Jinpei, 328 Ryu), P (normal attack), each enemy place in turn, clicks through the messages; one picture a round."""
import sys
import emu
if len(sys.argv) < 3: sys.exit(__doc__)
n, r = sys.argv[1:3]; p = (sys.argv[3:] or ['fight'])[0]; y = (sys.argv[4:] or ['40'])[0]
ENEMY = (112, 34), (210, 34), (112, 84), (210, 84)
s = []
for k in range(int(r)):
    s += [f'move:568:{y}', 'click', 'wait:.2', 'move:460:28', 'click', 'wait:.2']
    for x, q in ENEMY[k % 4:] + ENEMY[:k % 4]: s += [f'move:{x}:{q}', 'click']
    s += ['clicks:5:.25', f'shot:{p}{k:02d}']
emu.ask(n, s)
