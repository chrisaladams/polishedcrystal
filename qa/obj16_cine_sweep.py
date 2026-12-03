"""Runs every authored cinematic recipe on a hybrid ROM through qa.obj16_trace and prints one line each: frames, frames
with an odd tile in an 8x16 frame, frames over 10 OBJs on a hardware line, frames with a live sprite-animation
struct in an 8x16 frame, 8x16 frames, size flips.     python3 -m qa.obj16_cine_sweep ROM OUTDIR [jobs] [name ...]"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor


def scenes():
    out = subprocess.run([sys.executable, '-m', 'qa.cine', 'list'], capture_output=True, text=True).stdout
    return [l.split()[0] for l in out.splitlines() if len(l.split()) > 1 and l.split()[1] == 'recipe']


def one(args):
    name, rom, out = args
    path = '%s/%s.json' % (out, name)
    subprocess.run([sys.executable, '-m', 'qa.obj16_trace', name, rom, path], capture_output=True, timeout=1800,
                   env=dict(os.environ, PYTHONPATH='.'))
    try:
        r = json.load(open(path))
    except Exception:
        return '%-34s NO TRACE' % name
    return '%-34s frames %5d odd %4d line>10 %4d mixed %4d 8x16 %5d flips %3d' % (
        name, len(r), sum(1 for x in r if x['odd']), sum(1 for x in r if x['hw_line'] > 10), sum(x['mixed'] for x in r),
        sum(x['lcdc16'] for x in r), sum(1 for a, b in zip(r, r[1:]) if a['lcdc16'] != b['lcdc16']))


if __name__ == '__main__':
    rom, out = sys.argv[1], sys.argv[2]
    jobs = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    names = sys.argv[4:] or scenes()
    os.makedirs(out, exist_ok=True)
    with ThreadPoolExecutor(jobs) as ex:
        for line in ex.map(one, [(n, rom, out) for n in names]):
            print(line, flush=True)
