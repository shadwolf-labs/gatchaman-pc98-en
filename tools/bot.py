"""Plays the game by itself, invisibly: python -X utf8 tools/bot.py NAME FOLDER MINUTES [quick]   (FOLDER same = go on with this run's last save)
It reads in the game's memory where the script is (ds:06EE position, ds:19DE script) and clicks, chooses and fights accordingly. At every choice it takes the way taken least often
so far (captures/bot/ways.json, shared by all runs). After a game over: "Continue" with the last save, or a new game.
quick = the emulator runs as fast as it can. Results: captures/bot/NAME.log, a picture of every text box in captures/bot/pics/SCENE_POSITION.png (first time only).
The file captures/bot/stop ends all runs. Stops with STUCK if the script does not move for 20 seconds."""
import json, os, random, struct, sys, time
import emu, game, script
OUT = os.path.join(game.ROOT, 'captures', 'bot'); PICS = os.path.join(OUT, os.environ.get('PICS', 'pics')); WAYS = os.path.join(OUT, os.environ.get('PICS', '') + 'ways.json')
BUTTON = (384, 80), (462, 80), (542, 80), (384, 175), (462, 175), (542, 175)
ENEMY = (112, 34), (210, 34), (112, 84), (210, 84)
def ways(k=None):
    for _ in range(50):
        try:
            d = json.load(open(WAYS)) if os.path.exists(WAYS) else {}
            if k: d[k] = d.get(k, 0) + 1; open(WAYS + str(os.getpid()), 'w').write(json.dumps(d)); os.replace(WAYS + str(os.getpid()), WAYS)
            return d
        except (OSError, ValueError): time.sleep(.05)
    return {}
class Bot:
    def __init__(self, name, folder, minutes, quick=False):
        os.makedirs(PICS, exist_ok=True); self.name = name; self.log = open(os.path.join(OUT, name + '.log'), 'a', encoding='utf-8'); self.end = time.time() + 60 * minutes; self.quick = quick
        if quick: os.environ['CONF'] = os.environ.get('CONF', 'cpu|turbo=true')
        self.files = {n[:-4]: open(os.path.join(os.path.join(emu.RUNS, name, 'game') if folder == 'same' else folder, n), 'rb').read() for n in game.scripts()}; self.cmds = {n: script.load(d) for n, d in self.files.items()}; self.known = {}; self.saved = folder == 'same'; self.scene = None
        self.e = emu.Emu(name, folder); self.say('start', folder, 'emulator', self.e.p.pid); self.fights = 0
    def say(self, *a): print(f'{time.strftime("%H:%M:%S")}', *a, file=self.log, flush=True)
    def state(self):
        """-> scene, position"""
        e = self.e
        if not e.find(): return None, 0
        p = struct.unpack('<H', e.data(0x6ee, 2))[0]; o, s = struct.unpack('<HH', e.data(0x19de, 4)); m = e.read(e.ram + s * 16 + o, 32000); k = hash(m[:20000])
        if k not in self.known:
            f = [n for n, d in self.files.items() if m.startswith(d[:32000])]; self.known[k] = max(f, key=lambda n: len(self.files[n])) if f else None
        n = self.known[k]
        if n: self.scene = n
        elif self.scene and (self.at(self.scene, p) or [0, 0])[1] == 0x12: return 'BATTLE', p      # a battle uses the script's memory
        return n, p
    def at(self, n, p):
        """the command the game is working on"""
        r = None
        for c in self.cmds[n]:
            if c[0] >= p: break
            r = c
        return r
    def press(self, x=None, y=None):
        if x is not None: self.e.move(x, y); time.sleep(.03 if self.quick else .1)
        self.e.poke(0x659, b'\1'); time.sleep(.04 if self.quick else .12); self.e.poke(0x659, b'\0'); time.sleep(.05 if self.quick else .2)
    def pick(self, n, p, opts):
        who = [x for x in (1183, 1297, 1413, 1528, 1644) if n == 'SC_262' and abs(x - p) < 25]
        if who: return (3, 0, 1, 2, 2)[(1183, 1297, 1413, 1528, 1644).index(who[0])]      # the patrol puzzle: sky, land, sea, undersea, undersea
        d = ways(); low = min(d.get(f'{n}:{p}:{o}', 0) for o in opts); o = random.choice([o for o in opts if d.get(f'{n}:{p}:{o}', 0) == low]); ways(f'{n}:{p}:{o}'); return o
    def picture(self, n, p, again=False):
        f = os.path.join(PICS, f'{n}_{p:05d}')
        if again or not os.path.exists(f + '.png'): time.sleep(.08); old = self.e.out; self.e.out = PICS; g = f'tmp{os.getpid()}'; self.e.shot(g); self.e.out = old; os.replace(os.path.join(PICS, g + '.png'), f + '.png')
    def fight(self, n):
        self.fights += 1; self.say('battle in', n); k = 0; t = time.time()
        while time.time() - t < 240 and self.e.p.poll() is None:
            y = (40, 112, 184, 256, 328)[k % 5]; self.press(568, y); self.press(460, 28)
            if k and k % 8 == 0:                                    # frozen in a battle?
                self.asleep()
            for x, q in ENEMY[k // 5 % 4:] + ENEMY[:k // 5 % 4]: self.press(x, q)
            for _ in range(4): self.press()
            if k in (0, 3, 9): self.picture('BATTLE_' + n[3:], k, True)
            k += 1; a, p = self.state()
            if a and a != 'BATTLE' and (a != n or self.at(a, p)[1] != 0x12): self.say('battle over after', k, 'turns'); return True
        self.say('BATTLE DOES NOT END', n); return False
    def asleep(self):
        """The emulator sometimes falls asleep on the hidden desktop until its window gets a message (any): wake it with an empty one."""
        r = lambda: self.e.read(self.e.ram + self.e.prog + 0x39fa, 2); a = r(); time.sleep(.5)
        if r() != a: return False
        for what, f in (('nothing', lambda: 0), ('an empty message', lambda: self.e.post(0)), ('a picture', lambda: self.e.shot('asleep')), ('nothing again', lambda: time.sleep(3)), ('a repaint', lambda: self.e.post(0xf)), ('a key message', lambda: (self.e.post(0x100, 0x10), self.e.post(0x101, 0x10)))):
            b = r(); f(); time.sleep(.4)
            if r() != b: self.say('ASLEEP, awake after', what); return True
        self.say('ASLEEP, does not wake'); return False
    def frozen(self, n, p, c):
        """HOLD=1: a frozen game stays open for a closer look until captures/bot/release exists"""
        r = lambda: self.e.read(self.e.ram + self.e.prog + 0x39fa, 2).hex(); a = r(); time.sleep(.3)
        self.say('STUCK', n, p, c and c[:3], 'screen timer runs' if r() != a else 'SCREEN TIMER STOPPED'); self.e.shot(f'stuck_{n}_{p}')
        while os.environ.get('HOLD') and not os.path.exists(os.path.join(OUT, 'release')): time.sleep(.5)
        return r() == a                                             # the emulator's freeze: start again; anything else is worth a look
    def play(self):
        last = None; t = time.time(); scene = None; trail = []
        while time.time() < self.end and not os.path.exists(os.path.join(OUT, 'stop')):
            if self.e.p.poll() is not None: self.say('the emulator has ended'); return
            n, p = self.state()
            if n is None: time.sleep(.2); continue
            if n == 'BATTLE':
                f = self.fight(self.scene)
                if not f: self.e.shot(f'fight_{self.scene}'); return
                last = None; t = time.time(); continue
            if (n, p) != last:
                if n != scene: self.say('scene', n); scene = n
                last = n, p; t = time.time(); time.sleep(.03 if self.quick else .1); continue
            c = self.at(n, p); op = c and c[1]
            if time.time() - t > 3 and self.asleep(): last = None; continue
            if time.time() - t > 20:
                if not self.frozen(n, p, c): return
                self.e.stop(); time.sleep(1); self.e = emu.Emu(self.name, 'same'); self.scene = scene = last = None; t = time.time(); self.say('started again,', 'with the last save' if self.saved else 'from the beginning'); continue
            if op == 0x12:
                if not self.fight(n): self.e.shot(f'fight_{n}'); return
                last = None
            elif op == 0x53:
                go = {}                                              # button -> where it leads, from the commands above
                for x in self.cmds[n]:
                    if x[0] >= p: break
                    if x[1] == 0x52: go[x[2][0]] = x[2][1]
                face = struct.unpack('<6H', self.e.data(0x18a6, 12)); opts = [k for k in range(6) if face[k] and k in go]
                if not opts: self.say('NO BUTTONS', n, p, face); self.e.shot(f'nobuttons_{n}'); return
                self.picture(n, p); k = self.pick(n, p, opts); self.say('  face', n, p, k); self.press(*BUTTON[k]); time.sleep(.2)
            elif op in (0x48, 0x49):
                self.picture(n, p); k = self.pick(n, p, ['y', 'n']); self.say('  yes/no', n, p, k); self.press(500 if k == 'y' else 550, 315); time.sleep(.2)
            elif op == 0x6a:
                if n == 'SC_001': k = (1 if self.saved else 0) if c[0] < 60 else 0
                else:
                    text = lambda t: ''.join(chr(w >> 8 & 127) + chr(w & 127) if w & 0x8000 else script.jis(w) for w in t).strip().replace('ゲームを終了する', 'Quit').replace('データ０にセーブ', 'Save to Slot 0').replace('データ１', 'Slot 1').replace('データ２', 'Slot 2'); lines = {x[2][0]: text(x[3]) for x in self.cmds[n] if x[1] == 0x68 and x[0] < p}; opts = [i for i in range(c[2][0]) if 'Quit' not in lines[i] and 'Slot 1' not in lines[i] and 'Slot 2' not in lines[i]]
                    if 'Save to Slot 0' in lines.values(): k = max(opts) if (n, 'saved') in trail else 0; trail = [(n, 'saved')]; self.saved = True
                    else: k = self.pick(n, p, opts)
                self.picture(n, p); self.say('  menu', n, p, k); self.press(40, 58 + 16 * k); time.sleep(.3)
            elif op in (0x38, 0x3a) or op in (None, 0x3b) and time.time() - t > .4: self.picture(n, c[0]); self.press()      # letters: only when the box is full and waits
            elif n == 'SC_001' or op == 0x44: self.press()                # opening, waits
            time.sleep(.02 if self.quick else .08)
        self.say('time is up')
if __name__ == '__main__':
    if len(sys.argv) < 4: sys.exit(__doc__)
    b = Bot(sys.argv[1], sys.argv[2], float(sys.argv[3]), 'quick' in sys.argv)
    try: b.play()
    finally: b.say('scenes and boxes seen so far:', len(os.listdir(PICS))); b.e.stop()
