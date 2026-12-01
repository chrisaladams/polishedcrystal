"""Replay checks and bundle comparison.

replay: re-run a bundle's op log on a ROM and compare the traces frame by frame: the same ROM must give an identical run.
compare: two bundles of the same scene (before/after a change, or two builds), by story beat, with resource deltas and a frame strip."""
import hashlib
import json
import os

from . import core, detect, recipes, registry, review


def digest(rows):
    """Per-frame hashes of what a run looked like: map, position, script, palette, brightness, actors."""
    out = []
    for r in rows:
        key = json.dumps([r['f'], r['map'], r['xy'], r['script'], r['pal'], r['lum'], r['scx'], r['scy'],
                          [(a['moi'], a['spr'], a['tx'], a['ty'], a['px'], a['py'], a['face'], a['vis']) for a in r['actors']]], separators=(',', ':'))
        out.append(hashlib.md5(key.encode()).hexdigest()[:10])
    return out


def replay(bundle_dir, rom, out_dir, cache):
    """Replay `bundle_dir`'s op log; returns (new bundle dir result dict). identical=True means every frame's state matched."""
    data = json.load(open(os.path.join(bundle_dir, 'trace.json')))
    old_b, old_rows = data['bundle'], data['rows']
    ops = json.load(open(os.path.join(bundle_dir, 'ops.json')))
    recipe = dict(registry.find(old_b['id']))
    recipe['replay_frames'] = old_b['frames']
    b, rows = core.run_recipe(recipe, rom, out_dir, cache, shot_every=old_b['shot_every'], ops=ops)
    findings = detect.run(b, rows)
    review.write(out_dir, b, rows, findings)
    a, c = digest(old_rows), digest(rows)
    first = next((i for i, (x, y) in enumerate(zip(a, c)) if x != y), None)
    same_rom = old_b['rom_sha1'] == b['rom_sha1']
    return dict(identical=first is None and len(a) == len(c), frames=(len(a), len(c)), first_difference=None if first is None else old_rows[first]['f'],
                same_rom=same_rom, old_rom=old_b['rom_sha1'], new_rom=b['rom_sha1'])


def _beat_starts(b, rows):
    """{label: first frame} relative to the scene window, for marks and script labels."""
    w = b.get('window', 0)
    out = {}
    for x in detect.beats([r for r in rows if r['f'] >= w], b['marks']):
        out.setdefault(x['label'], x['start'] - w)
    return out


def compare(a_dir, b_dir, out_path):
    """Write a markdown comparison and a frame strip next to it; returns the markdown text."""
    A, B = (json.load(open(os.path.join(d, 'trace.json'))) for d in (a_dir, b_dir))
    ba, bb = A['bundle'], B['bundle']
    if ba['id'] != bb['id']:
        raise SystemExit('these are bundles of different scenes (%s, %s)' % (ba['id'], bb['id']))
    fa, fb = json.load(open(os.path.join(a_dir, 'findings.json'))), json.load(open(os.path.join(b_dir, 'findings.json')))
    sa, sb = _beat_starts(ba, A['rows']), _beat_starts(bb, B['rows'])
    L = ['# Comparison: %s' % ba['id'], '', '| | A (`%s`) | B (`%s`) |' % (os.path.basename(a_dir), os.path.basename(b_dir)), '|---|---|---|',
         '| ROM SHA-1 | `%s` | `%s` |' % (ba['rom_sha1'][:12], bb['rom_sha1'][:12]), '| commit | `%s`%s | `%s`%s |' % (
             ba['git']['commit'], '+' if ba['git']['dirty'] else '', bb['git']['commit'], '+' if bb['git']['dirty'] else ''),
         '| frames | %d | %d |' % (ba['frames'], bb['frames'])]
    ma, mb = fa['metrics'], fb['metrics']
    for k, label in (('max_sprites', 'most sprites'), ('max_per_line', 'most per scanline'), ('lag_frames', 'missed frames')):
        L.append('| %s | %s | %s |' % (label, ma[k], mb[k]))
    L += ['', '## Beats (frames from the scene window start)', '', '| beat | A | B | change |', '|---|---|---|---|']
    for k in sorted(set(sa) | set(sb), key=lambda k: min(sa.get(k, 1e9), sb.get(k, 1e9))):
        x, y = sa.get(k), sb.get(k)
        L.append('| %s | %s | %s | %s |' % (k, '-' if x is None else x, '-' if y is None else y,
                 'only in A' if y is None else 'only in B' if x is None else ('same' if x == y else '%+d' % (y - x))))

    # what was on screen at each shared beat: a difference here is a real difference between the runs, whatever the finding counts say
    def snap(rows, f):
        r = min(rows, key=lambda x: abs(x['f'] - f))
        return sorted((a['spr'][7:] if not a['spr'].isdigit() else 'unnamed', a['tx'], a['ty'], a['face'] & 12, a['vis']) for a in r['actors']
                      if a['role'] != 'effect' and not a['spr'].endswith('WILD_MON'))
    shared = [k for k in sa if k in sb]
    L += ['', '## Actors at each shared beat (name, tile, facing, state)', '', '| beat | result |', '|---|---|']
    for k in shared:
        x, y = snap(A['rows'], sa[k] + ba.get('window', 0)), snap(B['rows'], sb[k] + bb.get('window', 0))
        L.append('| %s | %s |' % (k, 'same' if x == y else 'differs: A %s / B %s' % ([t for t in x if t not in y], [t for t in y if t not in x])))

    def key(f):
        return (f['kind'], f.get('actor'), f['script'])
    ka, kb = {key(f) for f in fa['findings']}, {key(f) for f in fb['findings']}
    L += ['', '## Findings', '', '- in both: %d' % len(ka & kb), '- only in A (gone in B): %d' % len(ka - kb), '- only in B (new in B): %d' % len(kb - ka), '']
    for tag, ks in (('gone in B', ka - kb), ('new in B', kb - ka)):
        for k in sorted(ks, key=str):
            L.append('  - %s: %s %s%s' % (tag, k[0], k[1] or '', ' (%s)' % k[2] if k[2] else ''))
    # a frame strip: each beat in A above the same beat in B
    from PIL import Image
    beats = [k for k in sa if k in sb][:8]
    if beats:
        fa_, fb_ = [sa[k] + ba.get('window', 0) for k in beats], [sb[k] + bb.get('window', 0) for k in beats]
        top, bot = review.strip(a_dir, fa_, cols=len(beats)), review.strip(b_dir, fb_, cols=len(beats))
        sheet = Image.new('RGB', (top.width, top.height + bot.height + 6), (60, 60, 70))
        sheet.paste(top, (0, 0))
        sheet.paste(bot, (0, top.height + 6))
        sp = os.path.splitext(out_path)[0] + '-strip.png'
        sheet.save(sp)
        L += ['', 'Frame strip (A above B, one column per shared beat): `%s`' % os.path.basename(sp)]
    text = '\n'.join(L) + '\n'
    open(out_path, 'w').write(text)
    return text
