"""ROM/symbol pinning: a test must never run a ROM against another build's .sym (addresses silently drift: hooks fire in the
wrong place, writes land on the wrong variable, and tests fail or pass for the wrong reason).

  python3 -m qa.gb.pin write ROM     record ROM and symbol SHA-256 beside the ROM (ROM.pin, JSON)
  python3 -m qa.gb.pin check ROM     verify them

emu.Game calls check() on every ROM it loads. With a pin file the hashes must match. Without one the symbol file must exist
and not be older than the ROM (a ROM copied without its .sym is the usual way a stale pair arises)."""
import hashlib
import json
import os
import sys


def _sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def sym_path(rom):
    return rom[:-4] + '.sym'


def write(rom):
    sym = sym_path(rom)
    info = {'rom': os.path.basename(rom), 'rom_sha256': _sha(rom), 'sym': os.path.basename(sym), 'sym_sha256': _sha(sym)}
    with open(rom + '.pin', 'w') as f:
        json.dump(info, f, indent=1)
    return info


def check(rom, sym=None):
    """Raises RuntimeError on a mismatched or stale pair."""
    sym = sym or sym_path(rom)
    if not os.path.exists(sym):
        raise RuntimeError('no symbol file beside %s (expected %s)' % (rom, sym))
    pin = rom + '.pin'
    if os.path.exists(pin):
        info = json.load(open(pin))
        if info['rom_sha256'] != _sha(rom):
            raise RuntimeError('%s differs from the ROM recorded in %s' % (rom, pin))
        if info['sym_sha256'] != _sha(sym):
            raise RuntimeError('%s differs from the symbol file recorded in %s (stale .sym?)' % (sym, pin))
        return 'pinned'
    if os.path.getmtime(sym) + 2 < os.path.getmtime(rom):
        raise RuntimeError('%s is older than %s: a stale symbol file (pin with `python3 -m qa.gb.pin write`)' % (sym, rom))
    return 'unpinned'


if __name__ == '__main__':
    cmd, rom = sys.argv[1], os.path.abspath(sys.argv[2])
    if cmd == 'write':
        print(json.dumps(write(rom), indent=1))
    else:
        print(check(rom))
