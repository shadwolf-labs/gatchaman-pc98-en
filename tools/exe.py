"""MAIN.EXE (not packed): our program changes. Every change keeps the length. Positions are inside the program (the file's header, 1000h bytes, comes before).
The code is in english.asm and number.asm; without nasm (work/nasm) the ready-made english.bin and number.bin are used."""
import glob, os, shutil, subprocess
import game
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = ('english', 0x2baf, 0x2cfa, '558bec579c06'), ('number', 0x3632, 0x366e, '558bec568b7606')      # file, start, end, first bytes of the original there
PATCHES = ((0x384b, '7436', '9090'),            # BTLMES.DAT: plain letters are text too, not skipped
           (0x3899, '81ff0001', '81ff7f00'),    # and only its 127 lines are read (the original goes on through whatever lies behind the file)
           (0x2791, '058902', '05a302'), (0x27b4, '058d02', '059702'))      # "Please insert disk N in drive N" (pics.py, ARAM): new places of the numbers
DATA, E = 0x8e60, '\x1b['                       # messages for the DOS screen: place in the data segment -> English, never longer than the Japanese (the /d test messages stay)
MESSAGES = {0x86: 'Uses the MS-DOS function "message" to show 2-byte letters.', 0xd0: '/d : show messages\n', 0xee: '/h : start from hard disk\n', 0x10f: 'The options are not set correctly.\n',
    0x135: 'Start cancelled.\n', 0x150: 'Not enough memory for scenario data.\n', 0x1a4: 'The disk is not inserted properly!!\n', 0x1ce: 'Please check the disk.\n',
    0x1f0: 'The game is not installed properly.\n', 0x21a: '%s cannot be opened.\n', 0x232: '%d : opening %s\n', 0x248: 'No memory for packed data of plane %d.\n', 0x276: 'The memory size asked for is not valid.\n',
    0x2a4: 'Data in memory was damaged.\n', 0x2c4: 'There is no memory left.\n', 0x2e2: 'Not enough memory (attempt %d).\n', 0x304: 'Please change your device drivers and start again.\n',
    0x33a: 'Data in memory was damaged.\n', 0x35a: 'Memory was not reserved.\n', 0x376: 'GET: the width is over the limit.\n', 0x3a2: 'GET: the height is over the limit.\n',
    0x3ce: 'GET: area too large.\n', 0x3e6: 'GET: not enough memory.\n', 0x402: 'MASKGET: the width is over the limit.\n', 0x432: 'MASKGET: the height is over the limit.\n',
    0x462: 'MASKGET: area too large.\n', 0x47e: 'MASKGET: not enough memory.\n', 0x65e: 'No memory for MRAM [%d].\n', 0x67e: 'No memory for BRAM [%d].\n', 0x69e: 'No memory for CRAM [%d].\n',
    0x6be: 'No memory for object data area [%d].\n', 0x6f0: 'Error: command %d does not exist.'}
INSTALL = {0x432c: E + '31mStart from the hard disk, then install.' + E + '37m\n', 0x4372: 'The folder name is too long or not valid.\n', 0x43a6: 'Please create the folder again, then start INSTALL again.\n',
    0x43e4: 'Please choose a folder closer to the root.\n', 0x4422: E + '31mInstallation cancelled.' + E + '37m\n', 0x444a: E + '31mWrong drive for installing.' + E + '37m\n', 0x4478: E + '31mPlease start INSTALL again.' + E + '37m\n',
    0x44a7: 'Installing to the hard disk.\n\n', 0x44cc: '  Hard disk drive number   ' + E + '43m%s' + E + '37m\n', 0x44fc: '  Folder on the hard disk  ' + E + '43m%s' + E + '37m\n', 0x452c: 'Installation complete.\n',
    0x4548: 'Change to drive ' + E + '43m%s' + E + '37m\n', 0x4570: 'and to the folder ' + E + '43m%s' + E + '37m\n\n', 0x45a5: E + '43m%s' + E + '37m  starts it.\n',
    0x45d0: 'Drive ' + E + '36m%s' + E + '37m: insert ' + E + '33mdisk %s' + E + '37m\n', 0x4604: 'Drive ' + E + '36m%s' + E + '37m: insert ' + E + '33mdisk %s' + E + '37m\n', 0x4638: 'Then press any key.\n',
    0x4650: '\n' + E + '5;41mCopying...\n', 0x4676: '\x1bM' + E + '37mCopied.   ', 0x4690: '\nIs this all right? (Y: yes / N: change / E: stop)\n', 0x46c8: 'Change the hard disk drive number? (Y/N)\n',
    0x4700: 'Which hard disk drive number?\n', 0x4722: 'A:1  B:2  C:3  D:4  E:5  F:6  G:7  H:8  I:9\n\n', 0x476b: 'Hard disk number ' + E + '42m%s' + E + '37m\n\n', 0x478d: '\nChange the folder to install to? (Y/N)\n\n',
    0x47c7: 'Type the whole folder name, from the root (\\).\n', 0x47fb: 'At most 9 deep.\n', 0x4810: '\n' + E + '31mPlease leave out the drive.' + E + '37m\n',
    0x483b: '\n' + E + '31mThe folder name must begin with the root sign \\.' + E + '37m\n', 0x4884: '\n' + E + '31mThe folder is too deep.' + E + '37m\n'}
def say(b, a, t):
    """put the English in place of the message at a; same number of %s / %d, in the same order"""
    e = b.index(0, a); old = bytes(b[a:e]); new = t.encode('ascii'); assert any(c > 127 for c in old) and len(new) <= len(old), (hex(a), t, len(old))
    f = lambda x: [x[i:i + 2] for i in range(len(x)) if x[i] == 37]; assert f(old) == f(new), hex(a); assert b[a - 1] in (0, 10, 255) or a == 0x86, hex(a); return old, new.ljust(len(old), b'\0')
def install(b):
    b = bytearray(b)
    for a, t in INSTALL.items(): old, new = say(b, a, t); b[a:a + len(old)] = new
    return bytes(b)
def code(name):
    b = os.path.join(HERE, name + '.bin'); n = shutil.which('nasm') or next(iter(glob.glob(os.path.join(game.WORK, 'nasm', '*', 'nasm.exe'))), None)
    if n: subprocess.check_call([n, '-f', 'bin', '-o', b, os.path.join(HERE, name + '.asm')])
    else: print('nasm not found: using the ready-made', name + '.bin')
    return open(b, 'rb').read()
def patch(b):
    b = bytearray(b); h = (b[8] | b[9] << 8) * 16; n = int.from_bytes(b[6:8], 'little'); o = int.from_bytes(b[24:26], 'little'); w = lambda i: int.from_bytes(b[i:i + 2], 'little')
    moved = {w(o + i * 4) + w(o + i * 4 + 2) * 16 for i in range(n)}                     # places the loader changes: never write there
    def put(a, old, new):
        assert b[h + a:h + a + len(old)] == old, hex(a); assert not moved & set(range(a - 1, a + len(new))), hex(a); b[h + a:h + a + len(new)] = new
    for name, a, e, old in CODE: c = code(name); assert len(c) == e - a, (name, len(c), e - a); put(a, bytes.fromhex(old), c)
    for a, old, new in PATCHES: put(a, bytes.fromhex(old), bytes.fromhex(new))
    for a, t in MESSAGES.items(): put(DATA + a, *say(b[h + DATA:], a, t))
    return bytes(b)
