"""The scene scripts (SC_*.DAT, PASS000.DAT): decompiler and compiler.
A file is a row of 16-bit words. Word 0 = "a command follows"; any other word is one letter to draw: its JIS code (not Shift-JIS), low byte first.
Command = 0, number, arguments. Addresses count WORDS from the start of the file. Read from the program: MAIN.EXE 0:4820 (commands; jump table 0:4ED2).
01 a: jump | 02/03 n a: jump if flag n is set / not set | 48/49 a: jump on yes / no | 52 k a: menu line k goes to a | 69 k a: the same for the other menu
20 k NAME: name of speaker k | 21 k: speaker k talks (letters follow) | 3B: new line | 3A: wait for a click and clear | 68 k TEXT: menu line k
50 k n / 51 / 53: choice buttons | 6A n: show menu with n lines | 10 / 18 / 40-43 / 70-7C: pictures, fades, music, sound | 44 n: wait | 11 a b: load another script | 78, 79: end"""
import struct
ARGS = {1: 1, 2: 2, 3: 2, 8: 0, 9: 1, 0xa: 1, 0x10: 3, 0x11: 2, 0x12: 2, 0x15: 1, 0x17: 1, 0x18: 2, 0x19: 2, 0x1a: 1, 0x1b: 2, 0x1c: 1, 0x1d: 3, 0x20: 1,
        0x21: 1, 0x38: 0, 0x39: 0, 0x3a: 0, 0x3b: 0, 0x3c: 0, 0x40: 2, 0x41: 1, 0x42: 2, 0x43: 2, 0x44: 1, 0x48: 1, 0x49: 1, 0x50: 2, 0x51: 0, 0x52: 2,
        0x53: 0, 0x68: 1, 0x69: 2, 0x6a: 1, 0x70: 2, 0x71: 2, 0x72: 0, 0x73: 0, 0x74: 1, 0x75: 0, 0x78: 0, 0x79: 0, 0x7a: 1, 0x7b: 1, 0x7c: 0}
TARGET = {1: 0, 2: 1, 3: 1, 0x48: 0, 0x49: 0, 0x52: 1, 0x69: 1}      # command -> which argument is an address
def jis(w): return (b'\x1b$B' + bytes([w >> 8, w & 255]) + b'\x1b(B').decode('iso2022_jp')
def load(d):
    """-> [(position in words, command or None for letters, [arguments], [letters])]"""
    w = struct.unpack(f'<{len(d) // 2}H', d[:len(d) // 2 * 2]); out = []; i = 0
    while i < len(w):
        s = i
        if w[i]:
            while i < len(w) and w[i]: i += 1
            out.append((s, None, [], list(w[s:i]))); continue
        if i + 1 >= len(w): out.append((s, 'pad', [], [])); break
        op = w[i + 1]
        if op not in ARGS: raise ValueError(f'{s:x}: unknown command {op:x}')
        i += 2 + ARGS[op]; a = list(w[s + 2:i]); t = []
        if op in (0x20, 0x68):
            e = w.index(0, i); t = list(w[i:e]); i = e + 1
        out.append((s, op, a, t))
    return out
def places(cmds):
    """old position -> new position of every command"""
    new = {}; n = 0
    for s, op, a, t in cmds: new.setdefault(s, n); n += len(t) if op is None else 1 if op == 'pad' else 2 + len(a) + (len(t) + 1 if op in (0x20, 0x68) else 0)
    new.setdefault('end', n); return new
def save(cmds, tail=b''):
    """[(old position, command, arguments, letters)] -> bytes; addresses follow their commands"""
    new = places(cmds); w = []
    for s, op, a, t in cmds:
        if op is None: w += t; continue
        if op == 'pad': w.append(0); continue
        a = list(a)
        if op in TARGET:
            k = TARGET[op]
            if a[k] not in new: raise ValueError(f'{s:x}: jump to {a[k]:x}, which is not the start of a command')
            a[k] = new[a[k]]
        w += [0, op, *a] + (t + [0] if op in (0x20, 0x68) else [])
    return struct.pack(f'<{len(w)}H', *w) + tail
