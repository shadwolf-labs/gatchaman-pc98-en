"""Disassembly of MAIN.EXE for study: python -X utf8 tools/disasm.py START END (hex, positions inside the program); `find REGEX` searches the whole listing. Needs capstone."""
import re, sys
import capstone, game
def program(b=None): b = b or game.original('MAIN.EXE'); return b[(b[8] | b[9] << 8) * 16:]
def listing(b, a, e):
    m = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_16); m.skipdata = True
    for i in m.disasm(b[a:e], a): yield f'{i.address:5x}  {i.bytes.hex():16} {i.mnemonic} {i.op_str}'
if __name__ == '__main__':
    b = program()
    if sys.argv[1] == 'find':
        for l in listing(b, 0, 0x8e00):
            if re.search(sys.argv[2], l): print(l)
    else: print('\n'.join(listing(b, int(sys.argv[1], 16), int(sys.argv[2], 16))))
