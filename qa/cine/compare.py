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
    L += _av_sections(a_dir, b_dir, A, B)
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


FPS = 59.7275


def _events(bundle):
    """{key: frame}: scene commands by occurrence ('CinematicFlash #2'), marks, and the first entry into each labelled script. These align two runs by story beat
    even when a revision moves, adds or removes beats."""
    ev, counts = {}, {}
    for f, name in bundle.get('scene_calls', []):
        if f >= bundle.get('window', 0):
            counts[name] = counts.get(name, 0) + 1
            ev['%s #%d' % (name, counts[name])] = f
    for f, lab in bundle.get('script_labels', []):
        b = lab.split('.')[0]
        if f >= bundle.get('window', 0) and 'script ' + b not in ev and not b.startswith(('Jump', '_', 'Script_', 'ShowEmote', 'ChangeDirection')):
            ev['script ' + b] = f
    for f, label in bundle.get('marks', []):
        ev.setdefault('mark: ' + label, f)
    return ev


def _pal_changes(rows, w):
    rs = [r for r in rows if r['f'] >= w]
    return sum(1 for i in range(1, len(rs)) if rs[i]['pal'] != rs[i - 1]['pal'])


def _series(rows, w, key):
    return [(r['f'] - w, r[key]) for r in rows if r['f'] >= w and r.get(key) is not None and not r['battle']]


def _av_sections(a_dir, b_dir, A, B):
    """Alignment by event, audio, light, camera and movement, resources and actors: the parts of a before/after that a beat table does not show."""
    from . import artistic
    ba, bb, ra, rb = A['bundle'], B['bundle'], A['rows'], B['rows']
    wa, wb = ba.get('window', 0), bb.get('window', 0)
    ea, eb = _events(ba), _events(bb)
    shared = sorted((k for k in ea if k in eb), key=lambda k: ea[k])
    L = ['', '## Alignment by story event (scene seconds from each run\'s window start)', '',
         'Shared events are scene commands (by occurrence), marks and scripts entered. A revision may add or remove events: those are listed as only in one run.', '',
         '| event | A s | B s | B - A |', '|---|---|---|---|']
    for k in shared:
        a, b = (ea[k] - wa) / FPS, (eb[k] - wb) / FPS
        L.append('| %s | %.2f | %.2f | %+.2f |' % (k, a, b, b - a))
    only_a, only_b = [k for k in ea if k not in eb], [k for k in eb if k not in ea]
    if only_a or only_b:
        L += ['', '- only in A: %s' % (', '.join('%s (%.1f s)' % (k, (ea[k] - wa) / FPS) for k in sorted(only_a, key=lambda k: ea[k])[:12]) or 'none'),
              '- only in B: %s' % (', '.join('%s (%.1f s)' % (k, (eb[k] - wb) / FPS) for k in sorted(only_b, key=lambda k: eb[k])[:12]) or 'none')]
    la, lb = ra[-1]['f'] - wa, rb[-1]['f'] - wb
    L += ['', 'Length: A %.1f s, B %.1f s (%+.1f s).' % (la / FPS, lb / FPS, (lb - la) / FPS)]
    # segments between consecutive shared events
    if len(shared) > 1:
        L += ['', '| from | to | A s | B s |', '|---|---|---|---|']
        for x, y in zip(shared, shared[1:]):
            da, db = (ea[y] - ea[x]) / FPS, (eb[y] - eb[x]) / FPS
            if abs(da - db) >= 0.1:
                L.append('| %s | %s | %.2f | %.2f |' % (x, y, da, db))
    # light
    import statistics

    def light(rows, w):
        v = _series(rows, w, 'lum')
        return dict(mean=statistics.mean(x for _, x in v), lo=min(x for _, x in v), hi=max(x for _, x in v),
                    steps=sum(1 for i in range(1, len(v)) if abs(v[i][1] - v[i - 1][1]) > 20))
    xa, xb = light(ra, wa), light(rb, wb)
    L += ['', '## Light and palette', '', '| | A | B |', '|---|---|---|', '| mean brightness | %.0f | %.0f |' % (xa['mean'], xb['mean']), '| lowest / highest | %d / %d | %d / %d |' % (xa['lo'], xa['hi'], xb['lo'], xb['hi']),
          '| abrupt steps (more than 20 in one frame) | %d | %d |' % (xa['steps'], xb['steps']),
          '| palette changes | %d | %d |' % (_pal_changes(ra, wa), _pal_changes(rb, wb))]
    # camera and movement
    def cam(rows, w):
        rs = [r for r in rows if r['f'] >= w]
        path = sum(abs(rs[i]['scx'] - rs[i - 1]['scx']) % 256 + abs(rs[i]['scy'] - rs[i - 1]['scy']) % 256 for i in range(1, len(rs)) if abs(rs[i]['scx'] - rs[i - 1]['scx']) < 64 and abs(rs[i]['scy'] - rs[i - 1]['scy']) < 64)
        hidden = sum(1 for r in rs if not r['battle'] and not any(a['role'] == 'player' and a['vis'] == 'visible' for a in r['actors']))
        return path, hidden / FPS
    (pa, ha), (pb, hb) = cam(ra, wa), cam(rb, wb)
    L += ['', '## Camera and movement', '', '| | A | B |', '|---|---|---|', '| camera scroll travelled (px) | %d | %d |' % (pa, pb), '| player not visible (s) | %.1f | %.1f |' % (ha, hb)]
    ma = artistic.measure(ba, ra, [], None).get('choreography', {}).get('actors', [])
    mb = artistic.measure(bb, rb, [], None).get('choreography', {}).get('actors', [])
    da, db = {x['actor']: x for x in ma}, {x['actor']: x for x in mb}
    L += ['', '| actor | tiles walked A / B | turns A / B | relocations A / B |', '|---|---|---|---|']
    for n in sorted(set(da) | set(db)):
        x, y = da.get(n), db.get(n)
        if (x and x['tiles_walked'], x and x['turns'], x and x['relocations']) != (y and y['tiles_walked'], y and y['turns'], y and y['relocations']):
            L.append('| %s | %s / %s | %s / %s | %s / %s |' % (n.replace('SPRITE_', ''), x['tiles_walked'] if x else '-', y['tiles_walked'] if y else '-', x['turns'] if x else '-', y['turns'] if y else '-',
                                                              x['relocations'] if x else '-', y['relocations'] if y else '-'))
    # audio
    if any(r.get('rms') is not None for r in ra) and any(r.get('rms') is not None for r in rb):
        def aud(rows, w):
            v = [r['rms'] for r in rows if r['f'] >= w and r.get('rms') is not None]
            sil = artistic._spans([x < 1 for x in v], [r for r in rows if r['f'] >= w and r.get('rms') is not None], 60)
            return statistics.mean(v), max(v), sum(b - a + 1 for a, b in sil) / FPS, len(sil)
        (m1, x1, s1, n1), (m2, x2, s2, n2) = aud(ra, wa), aud(rb, wb)
        mus_a = sorted({r['music'] for r in ra if r['f'] >= wa}), sorted({r['music'] for r in rb if r['f'] >= wb})
        L += ['', '## Audio (emulator audio, not a console)', '', '| | A | B |', '|---|---|---|', '| mean / peak loudness | %.0f / %d | %.0f / %d |' % (m1, x1, m2, x2),
              '| silence of 1 s or more (total, spans) | %.1f s, %d | %.1f s, %d |' % (s1, n1, s2, n2), '| music ids heard | %s | %s |' % (mus_a[0], mus_a[1]),
              '', 'Listen to both: `audio.wav` in each bundle (the interface plays either side).']
    else:
        L += ['', '## Audio', '', 'Not compared: one or both runs have no audio (launch with `--audio`).']
    return L
