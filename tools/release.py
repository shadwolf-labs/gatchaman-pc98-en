"""Release patches: python -X utf8 tools/release.py 1.0 -> work/release/*.xdelta and tables.md (checksums). First build.py, floppies.py, harddisk.py.
Makes each patch with smallpatch.py (folder "_patch tool" next to this project, needs xdelta3.exe) and applies it once with xdelta3 to a copy of the original."""
import glob, hashlib, os, subprocess, sys, zipfile, zlib
import game
def images():
    """-> name in the patch, file name, original bytes, English image"""
    for kind in 'FD', 'HD':
        z = zipfile.ZipFile(glob.glob(os.path.join(game.ROOT, f'*[[]{kind}[]].zip'))[0])
        for i, n in enumerate(sorted(n for n in z.namelist() if 'alts/' not in n and n.endswith(('.hdm', '.hdi'))), 1):
            yield (f'Disk.{i}', n, z.read(n), f'disk{i}.img') if kind == 'FD' else ('Hard.Disk', n, z.read(n), 'hd.hdi')
if __name__ == '__main__':
    v = sys.argv[1]; out = os.path.join(game.WORK, 'release'); tool = os.path.join(os.path.dirname(game.ROOT), '_patch tool'); os.makedirs(os.path.join(out, 'orig'), exist_ok=True)
    rows = {'before': [], 'after': []}
    for k, n, b, t in images():
        t = os.path.join(game.WORK, 'en_disks', t); o = os.path.join(out, 'orig', k + '.bin'); open(o, 'wb').write(b); p = os.path.join(out, f'Gatchaman.Taose.Galactor.PC-98.{k}.English.{v}.xdelta')
        r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(tool, 'smallpatch.py'), 'make', o, t, p], capture_output=True, text=True, encoding='utf-8')
        assert r.returncode == 0 and 'exactly: YES' in r.stdout and 'WARNING' not in r.stdout, r.stdout + r.stderr
        a = o + '.applied'; subprocess.run([os.path.join(tool, 'xdelta3.exe'), '-d', '-f', '-s', o, p, a], check=True); e = open(t, 'rb').read(); assert open(a, 'rb').read() == e
        print(f'{os.path.basename(p)}: {os.path.getsize(p):,} bytes, applied and compared')
        for w, x in ('before', b), ('after', e): rows[w].append(f"| {k.replace('Disk.', '').replace('Hard.Disk', 'Hard disk')} | {len(x):,} | {zlib.crc32(x):08X} | {hashlib.md5(x).hexdigest()} | {hashlib.sha1(x).hexdigest()} |")
    head = '| Disk | Size | CRC32 | MD5 | SHA-1 |\n|---|---|---|---|---|\n'
    open(os.path.join(out, 'tables.md'), 'w', newline='\n').write(f'Checksums before patching:\n\n{head}' + '\n'.join(rows['before']) + f'\n\nAfter patching (English {v}):\n\n{head}' + '\n'.join(rows['after']) + '\n')
