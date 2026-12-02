"""Audiovisual export of a bundle: everything needed to judge a whole cinematic, not isolated screenshots.

`export_av(bundle, dest, full=False)` writes

* `ai/`  (small, for Claude or Codex): README.md (how to read it), timeline.md (story beats, scene commands and script labels with timestamps), contact sheets
  covering the whole scene at a fixed time step, report.md, findings.json, notes.json, staging.json, artistic.json, source.txt, loudness.csv, actors.csv;
* `full/` (with `full=True`, for detailed inspection): every rendered frame in order, `video.mp4` (the frames with the audio, 3x, nearest-neighbour),
  `audio.wav`, trace.json and ops.json.

The frames need a bundle captured with `--shot-every 1` (`launch --full`). A sparser bundle exports what it has and says so in the README.
Timestamps are scene time: seconds from the start of the scene window, at 59.7275 frames per second. All of it is emulator output."""
import csv
import json
import os
import shutil
import subprocess

FPS = 59.7275


def _t(f, window):
    return round((f - window) / FPS, 2)


def timeline(bundle, rows, findings):
    """Ordered events with scene-time stamps: marks, scene commands (PyBoy hooks), labelled scripts the engine entered, findings."""
    w = bundle.get('window', 0)
    ev = [(f, 'mark', label) for f, label in bundle.get('marks', [])]
    counts = {}
    for f, name in bundle.get('scene_calls', []):
        counts[name] = counts.get(name, 0) + 1
        ev.append((f, 'scene command', '%s #%d' % (name, counts[name])))
    seen = set()
    for f, lab in bundle.get('script_labels', []):
        base = lab.split('.')[0]
        if base not in seen:
            seen.add(base)
            ev.append((f, 'script', base))
    for x in findings:
        if x.get('level') != 'context':
            ev.append((x['frames'][0], 'finding', '%s %s' % (x['id'], x['kind'])))
    return sorted((e for e in ev if e[0] >= w), key=lambda e: e[0])


def sheets(bundle_dir, bundle, rows, dest, step_s=0.75, per_sheet=24, cols=6, scale=1):
    """Contact sheets over the whole scene window, one frame every `step_s` seconds, labelled with scene time and the running script."""
    from PIL import Image, ImageDraw
    w = bundle.get('window', 0)
    last = rows[-1]['f']
    shots = sorted((int(k), v) for k, v in bundle['shots'].items() if int(k) >= w)
    if not shots:
        return []
    picks, f = [], w
    while f <= last:
        picks.append(min(shots, key=lambda s: abs(s[0] - f)))
        f += int(step_s * FPS)
    by = {r['f']: r for r in rows}
    out = []
    cw, ch = 160 * scale, 144 * scale
    for n in range(0, len(picks), per_sheet):
        chunk = picks[n:n + per_sheet]
        sheet = Image.new('RGB', (cw * cols, (ch + 12) * ((len(chunk) + cols - 1) // cols)), (24, 24, 28))
        d = ImageDraw.Draw(sheet)
        for i, (fr, name) in enumerate(chunk):
            im = Image.open(os.path.join(bundle_dir, 'frames', name)).convert('RGB')
            if scale != 1:
                im = im.resize((cw, ch), Image.NEAREST)
            x, y = cw * (i % cols), (ch + 12) * (i // cols)
            sheet.paste(im, (x, y + 12))
            r = by.get(fr, {})
            d.text((x + 2, y), '%5.2fs f%d %s' % (_t(fr, w), fr, ((r.get('script') or '')[:14])), fill=(255, 255, 255))
        path = os.path.join(dest, 'sheet-%02d.png' % (n // per_sheet + 1))
        sheet.save(path, optimize=True)
        out.append(os.path.basename(path))
    return out


def _csv_series(rows, window, dest_loud, dest_actors, step=15):
    with open(dest_loud, 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(['scene_s', 'frame', 'loudness_0_100', 'brightness_0_255', 'music_id', 'camera_x', 'camera_y', 'weather', 'script'])
        for r in rows:
            if r['f'] >= window and (r['f'] - window) % step == 0:
                wr.writerow([_t(r['f'], window), r['f'], r.get('rms', ''), r['lum'], r['music'], r['scx'], r['scy'], r.get('weather', ''), r['script'] or ''])
    with open(dest_actors, 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(['scene_s', 'frame', 'actor', 'role', 'tile_x', 'tile_y', 'screen_x', 'screen_y', 'facing', 'state'])
        for r in rows:
            if r['f'] >= window and (r['f'] - window) % step == 0:
                for a in r['actors']:
                    wr.writerow([_t(r['f'], window), r['f'], a['spr'].replace('SPRITE_', ''), a['role'], a['tx'], a['ty'], a['px'], a['py'], a['face'], a['vis']])


def video(bundle_dir, bundle, rows, dest_mp4, scale=3):
    """frames + audio to an mp4 (scene window only). Returns an explanation if it could not be made."""
    if not shutil.which('ffmpeg'):
        return 'ffmpeg is not installed'
    w = bundle.get('window', 0)
    shots = sorted((int(k), v) for k, v in bundle['shots'].items() if int(k) >= w)
    if len(shots) < 2:
        return 'no frames'
    gap = shots[1][0] - shots[0][0]
    if gap > 1:
        return 'frames were captured every %d frames; relaunch with --full for a playable recording' % gap
    tmp = dest_mp4 + '.frames'
    os.makedirs(tmp, exist_ok=True)
    try:
        # the engine can skip a frame number (a missed frame): hold the previous picture so the clock stays true
        have = dict(shots)
        n = 0
        prev = shots[0][1]
        for f in range(shots[0][0], rows[-1]['f'] + 1):
            prev = have.get(f, prev)
            n += 1
            os.symlink(os.path.abspath(os.path.join(bundle_dir, 'frames', prev)), os.path.join(tmp, '%06d.png' % n))
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '%.4f' % FPS, '-i', os.path.join(tmp, '%06d.png')]
        wav = os.path.join(bundle_dir, 'audio.wav')
        if os.path.isfile(wav):
            skip = (shots[0][0] - rows[0]['f']) / FPS
            cmd += ['-ss', '%.4f' % skip, '-i', wav, '-c:a', 'aac', '-b:a', '128k', '-shortest']
        cmd += ['-vf', 'scale=%d:%d:flags=neighbor' % (160 * scale, 144 * scale), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', dest_mp4]
        p = subprocess.run(cmd, capture_output=True, text=True)
        return None if p.returncode == 0 else p.stderr[-300:]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def export_av(bundle_dir, dest, full=False):
    d = json.load(open(os.path.join(bundle_dir, 'trace.json')))
    bundle, rows = d['bundle'], d['rows']
    summary = json.load(open(os.path.join(bundle_dir, 'findings.json')))
    findings = summary['findings']
    w = bundle.get('window', 0)
    ai = os.path.join(dest, 'ai')
    os.makedirs(ai, exist_ok=True)
    notes = summary.get('notes', [])
    json.dump(notes, open(os.path.join(ai, 'notes.json'), 'w'), indent=1)
    json.dump(summary['findings'], open(os.path.join(ai, 'findings.json'), 'w'), indent=1)
    json.dump(summary.get('artistic'), open(os.path.join(ai, 'artistic.json'), 'w'), indent=1)
    json.dump(bundle.get('staging'), open(os.path.join(ai, 'staging.json'), 'w'), indent=1)
    shutil.copy(os.path.join(bundle_dir, 'report.md'), os.path.join(ai, 'report.md'))
    with open(os.path.join(ai, 'source.txt'), 'w') as fh:
        for s in summary.get('source', []):
            fh.write('== %s:%s  %s\n%s\n\n' % (s['file'], s.get('line'), s['why'], s['text'] if s['found'] else 'not found'))
    _csv_series(rows, w, os.path.join(ai, 'loudness.csv'), os.path.join(ai, 'actors.csv'))
    gap = None
    shots = sorted(int(k) for k in bundle['shots'] if int(k) >= w)
    if len(shots) > 1:
        gap = shots[1] - shots[0]
    sh = sheets(bundle_dir, bundle, rows, ai) if shots else []
    tl = timeline(bundle, rows, findings)
    with open(os.path.join(ai, 'timeline.md'), 'w') as fh:
        fh.write('# Timeline: %s\n\nScene time in seconds from the scene start (frame %d), %.4f frames per second. Emulator output.\n\n| scene s | frame | kind | what |\n|---|---|---|---|\n' % (bundle['title'], w, FPS))
        for f, kind, what in tl:
            fh.write('| %.2f | %d | %s | %s |\n' % (_t(f, w), f, kind, what.replace('|', '/')))
    prov = ('ROM `%s` (SHA-1 `%s`), symbols `%s`, commit `%s`%s, backend %s, seed %s, start `%s` (%s), staging: %s' % (
        bundle['rom'], bundle['rom_sha1'][:12], bundle['sym_sha1'][:12], bundle['git']['commit'], ' (+uncommitted)' if bundle['git']['dirty'] else '', bundle['emulator_model'],
        bundle['seed'], bundle['fixture'], bundle['fixture_start'], 'a test staging, not proof of natural reachability: %d injections, %d gameplay inputs' % (len(bundle['injected']), bundle['gameplay_inputs'])))
    last = rows[-1]['f']
    with open(os.path.join(ai, 'README.md'), 'w') as fh:
        fh.write('# %s: review package\n\n%s\n\nScene window: frames %d to %d (%.1f s).\n\n## How to read this\n\n'
                 '1. `sheet-NN.png`: contact sheets over the **whole** scene, one frame every 0.75 s, labelled with scene time, frame and running script. Read them in order first.\n'
                 '2. `timeline.md`: story beats, scene commands and scripts with timestamps; use it to pick frames to look at closely.\n'
                 '3. `loudness.csv` (sound level, brightness, music id, camera, weather every 0.25 s) and `actors.csv` (every actor every 0.25 s) are the traces.\n'
                 '4. `report.md`, `findings.json`: detector candidates (not verdicts), the staging checks, the measured artistic blocks. `notes.json` keeps owner direction, AI proposals and observations apart. `source.txt` is the script text.\n'
                 '5. For frame-by-frame inspection, the full export (`full/`) has every frame, `video.mp4` with sound and the complete trace.\n\n'
                 'Frame capture: %s.\n' % (bundle['title'], prov, w, last, (last - w) / FPS, 'every frame' if gap == 1 else ('every %s frames: relaunch with --full for a full export' % gap if gap else 'none')))
    result = dict(ai=os.path.relpath(ai, dest), sheets=sh, frames_every=gap)
    if full:
        fd = os.path.join(dest, 'full')
        os.makedirs(os.path.join(fd, 'frames'), exist_ok=True)
        for k, name in bundle['shots'].items():
            if int(k) >= w:
                shutil.copy(os.path.join(bundle_dir, 'frames', name), os.path.join(fd, 'frames', 'f%06d.png' % int(k)))
        for fn in ('audio.wav', 'trace.json', 'ops.json'):
            if os.path.isfile(os.path.join(bundle_dir, fn)):
                shutil.copy(os.path.join(bundle_dir, fn), os.path.join(fd, fn))
        result['video'] = video(bundle_dir, bundle, rows, os.path.join(fd, 'video.mp4')) or 'full/video.mp4'
    return result
