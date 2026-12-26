"""Invisible runs of the private DOSBox-X copy (captures/dosbox-x) on a hidden desktop, without sound output.

  python -X utf8 tools/emu.py NAME start FOLDER     start the game from a copy of FOLDER (work/ja, work/en, a jump.py folder); stays running: start it
                                                    in the background. The copy is captures/runs/NAME/game; "start same" goes on with that copy (saves!)
  python -X utf8 tools/emu.py NAME do STEP [STEP ...]   steps for the running game; prints pointer and answers
Steps: wait:S | shot:NAME | every:S:N:NAME | move:X:Y | click[:X:Y] | rclick[:X:Y] | clicks:N[:S] (N clicks, S seconds apart) |
peek:HEX:N (N bytes of the game's data segment) | peekc:HEX:N (from the start of the program) | poke:HEX:HEXBYTES (data segment) | stop
find:NUMBER (where this 16-bit number stands in the machine's memory) | find:NUMBER:again (which of those hold it now) | set:ADDRESS:NUMBER (test aid, e.g. hit points)
Pictures: captures/runs/NAME/*.png. Coordinates are the game's own (as "pointer" prints them).
DOSBox-X passes mouse movement on only when it holds the real mouse, which must not happen here. So the pointer is moved through the game's own
mouse routine: its 'last counter' bytes are changed in the running copy's memory. Buttons and keys don't arrive either: click and rclick set
the flags that the game's own keyboard routine sets for Space and Esc (NOTES).
Environment for start: WAV=1 records the sound to a file in the run's folder; CONF="section|key=value;..." adds settings; RUN="line;line" = other DOS commands; SOUND=1 emulates the sound, silently."""
import ctypes, ctypes.wintypes as wt, json, os, shutil, struct, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'capture'))
import game, hidden_desktop as hd
SIG = 0x3f08                                    # the mouse routine: found by its bytes (no addresses in it that the loader changes)
DS = 0x8e60                                    # the game's data segment inside the program
from PIL import Image
user32, gdi32, k32 = ctypes.windll.user32, ctypes.windll.gdi32, ctypes.WinDLL('kernel32', use_last_error=True)
ctypes.windll.shcore.SetProcessDpiAwareness(2)
for f in (user32.GetDC, gdi32.CreateCompatibleDC, gdi32.CreateCompatibleBitmap, gdi32.SelectObject): f.restype = ctypes.c_void_p
k32.OpenProcess.restype = wt.HANDLE
EMU = os.path.join(game.ROOT, 'captures', 'dosbox-x', 'bin', 'x64', 'Release'); RUNS = os.path.join(game.ROOT, 'captures', 'runs')
CONF = {'sdl': {'output': 'surface', 'autolock': 'false', 'mouse_emulation': 'always', 'showmenu': 'false', 'priority': 'normal,normal', 'windowresolution': 'original',
                'usescancodes': 'false'},
        'dosbox': {'machine': 'pc98', 'memsize': '8', 'quit warning': 'false', 'startbanner': 'false', 'fastbioslogo': 'true'},
        'render': {'scaler': 'none', 'aspect': 'false', 'doublescan': 'false'},
        'cpu': {'core': 'normal', 'cputype': '486', 'cycles': 'fixed 20000'},
        'pc98': {'pc-98 fm board': 'board86', 'pc-98 bus mouse': 'true'}, 'mixer': {'nosound': 'true'}}
class MBI(ctypes.Structure):
    _fields_ = [('base', ctypes.c_ulonglong), ('abase', ctypes.c_ulonglong), ('aprot', wt.DWORD), ('part', wt.DWORD), ('size', ctypes.c_ulonglong), ('state', wt.DWORD), ('prot', wt.DWORD), ('type', wt.DWORD), ('pad', wt.DWORD)]
class BIH(ctypes.Structure):
    _fields_ = [('size', wt.DWORD), ('w', wt.LONG), ('h', wt.LONG), ('planes', wt.WORD), ('bits', wt.WORD), ('rest', wt.DWORD * 6)]

class Emu:
    def __init__(self, name, folder):
        self.out = os.path.join(RUNS, name); g = os.path.join(self.out, 'game'); os.makedirs(self.out, exist_ok=True)
        if folder != 'same':
            if os.path.isdir(g): shutil.rmtree(g)
            shutil.copytree(folder, g)
        conf = {k: dict(v) for k, v in CONF.items()}; conf['dosbox']['captures'] = self.out
        for x in filter(None, os.environ.get('CONF', '').split(';')): s, _, kv = x.partition('|'); k, _, v = kv.partition('='); conf.setdefault(s, {})[k] = v
        if os.environ.get('SOUND'): conf['mixer']['nosound'] = 'false'; os.environ['SDL_AUDIODRIVER'] = 'dummy'      # the sound is worked out, but goes nowhere
        c = os.path.join(self.out, 'run.conf')
        with open(c, 'w') as f:
            for s, kv in conf.items(): f.write(f'[{s}]\n' + ''.join(f'{k}={v}\n' for k, v in kv.items()))
            f.write(f'[autoexec]\n@echo off\nmount c "{g}"\nc:\n' + ('dx-capture /-V /A ' if os.environ.get('WAV') else '') + os.environ.get('RUN', 'pmd.com /m8 /e2 /v0 /k;main.exe /h').replace(';', '\n') + '\n')
        self.p = hd.HiddenProcess([os.path.join(EMU, 'dosbox-x.exe'), '-conf', c, '-log-file', os.path.join(self.out, 'dosbox.log')], cwd=self.out)
        self.h = k32.OpenProcess(0x1F0FFF, False, self.p.pid); self.hwnd = None; self.ram = None
        end = time.time() + 20
        while not self.hwnd and time.time() < end:
            time.sleep(.3); w = [x for x in self.windows() if x[2] >= 640]
            if w: self.hwnd = w[0][0]
        assert self.hwnd, f'no emulator window (exit code {self.p.poll()}) {self.windows()}'
        m = game.original('MAIN.EXE'); self.sig = m[(m[8] | m[9] << 8) * 16:][SIG:SIG + 0x6c]
    def windows(self):
        def f():
            r = []
            @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
            def cb(h, _):
                pid = wt.DWORD(); user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
                if pid.value == self.p.pid and user32.IsWindowVisible(h):
                    t = ctypes.create_unicode_buffer(200); user32.GetWindowTextW(h, t, 200); c = ctypes.create_unicode_buffer(200); user32.GetClassNameW(h, c, 200)
                    q = wt.RECT(); user32.GetClientRect(h, ctypes.byref(q)); r.append((h, t.value, q.right, q.bottom, c.value))
                return True
            user32.EnumDesktopWindows(ctypes.c_void_p(hd.desktop_handle()), cb, 0); return r
        return hd.on_desktop(f)
    # --- the machine's memory
    def read(self, a, n):
        b = ctypes.create_string_buffer(n); g = ctypes.c_size_t(); k32.ReadProcessMemory(self.h, ctypes.c_ulonglong(a), b, ctypes.c_size_t(n), ctypes.byref(g)); return b.raw[:g.value]
    def find(self):
        """where the emulated memory starts (self.ram) and where the game's program is in it (self.prog)"""
        if self.ram:
            if self.read(self.ram + self.prog + SIG, len(self.sig)) == self.sig: return True
            self.ram = None
        a, m = 0, MBI()
        while k32.VirtualQueryEx(self.h, ctypes.c_ulonglong(a), ctypes.byref(m), ctypes.c_size_t(ctypes.sizeof(m))):
            if m.state == 0x1000 and m.prot & 0x44 and 0x100000 <= m.size < 1 << 28:
                d = self.read(m.base, m.size); i = d.find(self.sig)
                while i >= 0:
                    p = i - SIG
                    if p >= 0:
                        seg = struct.unpack('<H', d[p + 1:p + 3])[0] - 0x8e6          # the loader has added the program's segment here
                        if seg > 0 and p - seg * 16 >= 0: self.ram, self.prog = m.base + p - seg * 16, seg * 16; return True
                    i = d.find(self.sig, i + 1)
            a = m.base + m.size
        return False
    def data(self, o, n): return self.read(self.ram + self.prog + DS + o, n)
    def pointer(self): return struct.unpack('<hh', self.data(0x4b2, 4)) if self.find() else None
    # --- mouse and keyboard
    def post(self, m, w=0, l=0): hd.on_desktop(lambda: user32.PostMessageW(self.hwnd, m, w, wt.LPARAM(l)))
    def poke(self, o, b): k32.WriteProcessMemory(self.h, ctypes.c_ulonglong(self.ram + self.prog + DS + o), b, ctypes.c_size_t(len(b)), None)
    def move(self, x, y):
        for _ in range(60):
            p = self.pointer()
            if not p: return 'the game is not running'
            dx, dy = x - p[0], y - p[1]
            if not dx and not dy: return ''
            # the game: movement = counter now - counter last time (4B8, 4B9). No real movement arrives, so "last time" = now - wanted.
            now = self.data(0x4b8, 2); c = lambda v: max(-100, min(100, v))
            self.poke(0x4b8, bytes([(now[0] - c(dx)) & 255, (now[1] - c(dy)) & 255])); time.sleep(.05)
        return f'pointer stays at {self.pointer()} instead of {x},{y}'
    def click(self, right=False):
        """the flags the game's own keyboard routine sets for Space / Enter (left button) and Esc (right button)"""
        o = 0x65b if right else 0x659; self.poke(o, b'\1'); time.sleep(.12); self.poke(o, b'\0'); time.sleep(.2)
    def shot(self, name):
        def grab():
            h = self.hwnd; r = wt.RECT(); user32.GetClientRect(h, ctypes.byref(r)); w, t = r.right, r.bottom
            dc = ctypes.c_void_p(user32.GetDC(h)); m = ctypes.c_void_p(gdi32.CreateCompatibleDC(dc)); b = ctypes.c_void_p(gdi32.CreateCompatibleBitmap(dc, w, t))
            o = ctypes.c_void_p(gdi32.SelectObject(m, b)); user32.PrintWindow(h, m, 3); buf = ctypes.create_string_buffer(w * t * 4)
            gdi32.SelectObject(m, o); gdi32.GetDIBits(m, b, 0, t, buf, ctypes.byref(BIH(40, w, -t, 1, 32)), 0)
            gdi32.DeleteObject(b); gdi32.DeleteDC(m); user32.ReleaseDC(h, dc); return w, t, buf.raw
        w, t, d = hd.on_desktop(grab); im = Image.frombuffer('RGB', (w, t), d, 'raw', 'BGRX', 0, 1); im.save(os.path.join(self.out, name + '.png'))
    def step(self, st):
        k, *v = st.split(':'); say = ''
        if k == 'wait': time.sleep(float(v[0]))
        elif k == 'shot': self.shot(v[0])
        elif k == 'every':
            for i in range(int(v[1])): self.shot(f'{v[2]}_{i:02d}'); time.sleep(float(v[0]))
        elif k == 'move': say = self.move(int(v[0]), int(v[1]))
        elif k in ('click', 'rclick'):
            assert self.find()
            if v: say = self.move(int(v[0]), int(v[1])); time.sleep(.1)
            self.click(k == 'rclick')
        elif k == 'clicks':
            assert self.find()
            for _ in range(int(v[0])): self.click(); time.sleep(float((v + ['.5'])[1]))
        elif k in ('peek', 'peekc'): assert self.find(); say = self.read(self.ram + self.prog + (DS if k == 'peek' else 0) + int(v[0], 16), int(v[1])).hex(' ')
        elif k == 'find':
            assert self.find(); d = self.read(self.ram, 0xa0000); w = struct.pack('<H', int(v[0])); old = getattr(self, 'found', None) if len(v) > 1 else None
            self.found = [i for i in (old if old is not None else range(len(d) - 1)) if d[i:i + 2] == w]; say = f'{len(self.found)}: ' + ' '.join(f'{i:x}' for i in self.found[:12])
        elif k == 'set': assert self.find(); k32.WriteProcessMemory(self.h, ctypes.c_ulonglong(self.ram + int(v[0], 16)), struct.pack('<H', int(v[1])), ctypes.c_size_t(2), None)
        elif k == 'poke':
            assert self.find(); self.poke(int(v[0], 16), bytes.fromhex(v[1]))
        else: raise ValueError('unknown step ' + st)
        return say
    def stop(self):
        if self.p.poll() is None: self.post(0x10)
        if self.p.wait(5) is None: print('had to force the emulator to stop'); self.p.terminate(); self.p.wait(5)

def patient(f):
    """another program (virus scanner, the other side) may hold the file for a moment"""
    for _ in range(100):
        try: return f()
        except PermissionError: time.sleep(.05)
    return f()
def serve(name, folder):
    d = os.path.join(RUNS, name); q, a = os.path.join(d, 'steps.json'), os.path.join(d, 'answer.json')
    for f in (q, a):
        if os.path.exists(f) and time.time() - os.path.getmtime(f) > 10: os.remove(f)      # left over; steps sent while the run starts are kept
    e = Emu(name, folder)
    print('running', flush=True); last = time.time()
    try:
        while e.p.poll() is None and time.time() - last < 3600:                  # nobody asks for an hour: close
            if not os.path.exists(q): time.sleep(.05); continue
            steps = json.loads(patient(lambda: open(q, encoding='utf-8').read())); patient(lambda: os.remove(q)); out = []; last = time.time()
            for st in steps:
                if st == 'stop': break
                try: r = e.step(st)
                except Exception as x: out.append(f'{st}: {x!r}'); break
                if r: out.append(f'{st}: {r}')
                if e.p.poll() is not None: out.append('the emulator has ended'); break
            if e.p.poll() is None: out.append(f'pointer {e.pointer()} window {[w[1:4] for w in e.windows()]}')
            open(a + '~', 'w', encoding='utf-8').write(json.dumps(out)); patient(lambda: os.replace(a + '~', a))
            if 'stop' in steps: break
    finally: e.stop()
def ask(name, steps):
    d = os.path.join(RUNS, name); q, a = os.path.join(d, 'steps.json'), os.path.join(d, 'answer.json')
    if not os.path.isdir(d): sys.exit(f'no run named {name}')
    open(q + '~', 'w', encoding='utf-8').write(json.dumps(steps)); patient(lambda: os.replace(q + '~', q)); t = time.time()
    while not os.path.exists(a):
        if os.path.exists(q) and time.time() - t > 25: os.remove(q); sys.exit(f'{name} is not running')          # a starting run needs a few seconds
        time.sleep(.05)
    time.sleep(.05); print('\n'.join(json.loads(patient(lambda: open(a, encoding='utf-8').read())))); patient(lambda: os.remove(a))
if __name__ == '__main__':
    if len(sys.argv) < 4: print(__doc__); sys.exit(2)
    n, what, *r = sys.argv[1:]
    serve(n, r[0]) if what == 'start' else ask(n, r)
