"""Copy for playing by hand in Neko Project 21/W: python -X utf8 tools/play_neko.py [en|ja] -> work/play/neko_<version> (emulator, five floppies, sound on) and work/play/Play <version> in Neko.bat.
An existing copy keeps its saved games (SAVE_* on disk 1); everything else is refreshed. Close the emulator first."""
import os, re, shutil, sys
import game, np21
from floppies import put
from unpack import fat
v = (sys.argv[1:] or ['en'])[0]; d = os.path.join(game.WORK, 'play'); t = os.path.join(d, 'neko_' + v); os.makedirs(t, exist_ok=True); one = os.path.join(t, 'disk1.hdm')
saves = {f: b for f, b in fat(open(one, 'rb').read()) if f.startswith('SAVE_')} if os.path.exists(one) else {}
for f in os.listdir(np21.EMU):
    if f.startswith('np21x64w') or f.endswith('.rom'): shutil.copy2(os.path.join(np21.EMU, f), t)
for k in range(1, 6):
    b = bytearray(open(os.path.join(game.WORK, *(['en_disks'] if v == 'en' else []), f'disk{k}.img'), 'rb').read())
    if k == 1:
        for f, s in saves.items(): put(b, f, s)
    open(os.path.join(t, f'disk{k}.hdm'), 'wb').write(b)
ini = os.path.join(t, 'np21x64w.ini')
if not os.path.exists(ini):
    s = np21.INI.replace('READONLY=true', 'READONLY=false').replace('SNDboard=0', 'SNDboard=4'); s = re.sub(r'(?m)^(volume_[MFSAPR])=0$', r'\1=64', s); open(ini, 'w').write(re.sub(r'(?m)^volume_V=0$', 'volume_V=100', s))
open(os.path.join(d, f'Play {v} in Neko.bat'), 'w', newline='\r\n').write(f'@echo off\ncd /d "%~dp0neko_{v}"\nstart "" np21x64w.exe /inp21x64w.ini disk1.hdm disk2.hdm\n'); print(t, len(saves), 'saves kept')
