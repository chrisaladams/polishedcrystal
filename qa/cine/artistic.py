"""Artistic evidence from a run: measurements of pacing, composition, choreography and atmosphere, each tied to frames.

This module measures; it does not rate. There is no beauty score and nothing here says a scene is good or bad. Each block lists what was measured
(with the frames it came from) and, separately, what only a person can judge from the pictures (`needs_a_person`). A proposal that uses these
numbers cites them and the rendered frames next to them, and stays labelled as a proposal (see `notes/`)."""
import bisect

FPS = 59.73
SCREEN_W, SCREEN_H = 160, 144
SAFE = (24, 136, 20, 112)     # x0, x1, y0, y1: the middle of the picture, clear of the edges and of the text box that opens along the bottom


def _sec(frames):
    return round(frames / FPS, 2)


def _spans(flags, rows, min_frames):
    """Runs of consecutive rows where `flags[i]` is true and last at least `min_frames`: [(first frame, last frame)]."""
    out, start = [], None
    for i, on in enumerate(flags):
        if on and start is None:
            start = i
        if (not on or i == len(flags) - 1) and start is not None:
            end = i if on and i == len(flags) - 1 else i - 1
            if rows[end]['f'] - rows[start]['f'] + 1 >= min_frames:
                out.append((rows[start]['f'], rows[end]['f']))
            start = None
    return out


def measure(bundle, rows, beats, start_label=None):
    """`start_label`: measure from the first frame whose running script starts with this label (a scene inside a longer recipe)."""
    window = bundle.get('window', 0)
    if start_label:
        window = next((r['f'] for r in rows if r['f'] >= window and (r['script'] or '').startswith(start_label)), window)
        beats = [b for b in beats if b['start'] >= window]
    rs = [r for r in rows if r['f'] >= window and not r['battle']]
    if not rs:
        return dict(note='no overworld frames in the scene window')
    first, last = rs[0]['f'], rs[-1]['f']
    out = dict(frames=[first, last], seconds=_sec(last - first + 1))

    # ---- pacing: what is changing on screen, and when nothing is
    def sig(r):
        return (r['scx'], r['scy'], r['pal'], round(r['lum']), tuple((a['role'], a['tx'], a['ty'], a['face'], a['vis'], a['px'], a['py']) for a in r['actors']))
    changing = [False] + [sig(rs[i]) != sig(rs[i - 1]) for i in range(1, len(rs))]
    # a window of 30 frames with no change anywhere: the picture is still
    still = []
    flags = [not any(changing[max(0, i - 29):i + 1]) for i in range(len(rs))]
    for a, b in _spans(flags, rs, 90):
        still.append(dict(frames=[a, b], seconds=_sec(b - a + 1), text_open=any(r['wy'] != 255 for r in rs if a <= r['f'] <= b), script=next((r['script'] for r in rs if r['f'] == a), '')))
    textual = sum(1 for r in rs if r['wy'] != 255)           # wy is 96 when the text box is on screen (the picture shows its frame line)
    out['pacing'] = dict(
        beats=[dict(label=b['label'], kind=b.get('kind'), start=b['start'], seconds=_sec(b['end'] - b['start'] + 1) if 'end' in b else None) for b in beats],
        still_spans=still, text_box_open_seconds=_sec(textual), moving_seconds=_sec(sum(changing)),
        player_input_presses=bundle.get('gameplay_inputs'),
        needs_a_person='whether a still span is a held beat or dead air; whether the pace suits the music')

    # ---- atmosphere: light, palettes, music, sound
    lum = [r['lum'] for r in rs]
    pal_changes = [rs[i]['f'] for i in range(1, len(rs)) if rs[i]['pal'] != rs[i - 1]['pal']]
    music = [(rs[0]['f'], rs[0]['music'])] + [(rs[i]['f'], rs[i]['music']) for i in range(1, len(rs)) if rs[i]['music'] != rs[i - 1]['music']]
    big = [rs[i]['f'] for i in range(1, len(rs)) if abs(rs[i]['lum'] - rs[i - 1]['lum']) > 20]
    fades, run_start = [], None
    for i in range(1, len(rs)):
        step = rs[i]['lum'] - rs[i - 1]['lum']
        if abs(step) >= 1.5 and (run_start is None or (step > 0) == (rs[i - 1]['lum'] - rs[run_start]['lum'] > 0)):
            run_start = i - 1 if run_start is None else run_start
        elif run_start is not None:
            span = rs[i - 1]['f'] - rs[run_start]['f']
            delta = rs[i - 1]['lum'] - rs[run_start]['lum']
            if span >= 8 and abs(delta) >= 25:
                fades.append(dict(frames=[rs[run_start]['f'], rs[i - 1]['f']], seconds=_sec(span), direction='up' if delta > 0 else 'down', lum=[round(rs[run_start]['lum']), round(rs[i - 1]['lum'])]))
            run_start = None
    mus = [dict(frame=f, music=m) for f, m in music]
    atm = dict(brightness=dict(min=round(min(lum)), max=round(max(lum)), start=round(lum[0]), end=round(lum[-1])), palette_changes=len(pal_changes),
               first_palette_changes=pal_changes[:8], fades=fades[:12], abrupt_brightness_steps=big[:12], music_changes=mus)
    rms = [r.get('rms') for r in rs]
    if any(v is not None for v in rms):
        vals = [v for v in rms if v is not None]
        atm['audio'] = dict(rms_min=min(vals), rms_max=max(vals),
                            silent_spans=[dict(frames=list(s), seconds=_sec(s[1] - s[0] + 1)) for s in _spans([(r.get('rms') or 0) < 1 for r in rs], rs, 60)][:6])
        # sync: how far each visual event is from the nearest change in loudness
        jumps = [rs[i]['f'] for i in range(1, len(rs)) if rs[i].get('rms') is not None and rs[i - 1].get('rms') is not None and abs(rs[i]['rms'] - rs[i - 1]['rms']) >= 8]
        vis = sorted(set(pal_changes + big))
        if jumps and vis:
            near = []
            for f in vis[:20]:
                i = bisect.bisect_left(jumps, f)
                c = [jumps[j] for j in (i - 1, i) if 0 <= j < len(jumps)]
                near.append(dict(visual_event=f, nearest_sound_change=min(c, key=lambda x: abs(x - f)), frames_apart=min(abs(x - f) for x in c)))
            atm['audio']['visual_vs_sound'] = near
    atm['needs_a_person'] = 'whether the colours and music suit the moment; whether a flash or fade lands on the sound as intended'
    out['atmosphere'] = atm

    # ---- composition: where the actors are in the picture at each beat
    comp = []
    for b in beats:
        r = min(rs, key=lambda r: abs(r['f'] - b['start']))
        vis = [a for a in r['actors'] if a['vis'] == 'visible']
        focus = [a for a in vis if a['role'] == 'player'] + [a for a in vis if a['role'] != 'player'][:3]
        comp.append(dict(beat=b['label'], frame=r['f'], visible=len(vis), actors=[dict(spr=a['spr'], role=a['role'], x=a['px'], y=a['py'], in_safe_area=SAFE[0] <= a['px'] <= SAFE[1] and SAFE[2] <= a['py'] <= SAFE[3]) for a in focus],
                         offscreen=[a['spr'] for a in r['actors'] if a['vis'] != 'visible' and a['role'] != 'player'][:4], text_box=r['wy'] != 255))
    out['composition'] = dict(beats=comp, safe_area_px=dict(x=SAFE[:2], y=SAFE[2:]),
                              needs_a_person='whether the framing directs the eye to the right subject; balance, negative space, depth between figures')

    # ---- choreography: who moves, how far, how fast, and how much at once
    names = {}
    for r in rs:
        for a in r['actors']:
            if a['vis'] != 'hidden':
                names.setdefault((a['moi'], a['spr']), []).append((r['f'], a['tx'], a['ty'], a['face'], a['vis']))
    actors = []
    for (moi, spr), tr in names.items():
        steps = sum(1 for i in range(1, len(tr)) if (tr[i][1], tr[i][2]) != (tr[i - 1][1], tr[i - 1][2]) and abs(tr[i][1] - tr[i - 1][1]) + abs(tr[i][2] - tr[i - 1][2]) <= 1)
        jumps_ = sum(1 for i in range(1, len(tr)) if abs(tr[i][1] - tr[i - 1][1]) + abs(tr[i][2] - tr[i - 1][2]) > 1)
        turns = sum(1 for i in range(1, len(tr)) if tr[i][3] != tr[i - 1][3])
        moving = [tr[i][0] for i in range(1, len(tr)) if (tr[i][1], tr[i][2]) != (tr[i - 1][1], tr[i - 1][2])]
        actors.append(dict(actor=spr, object=moi, tiles_walked=steps, relocations=jumps_, turns=turns, first_move=moving[0] if moving else None, last_move=moving[-1] if moving else None,
                           first_to_last_move_seconds=_sec(moving[-1] - moving[0]) if moving else 0, frames_seen=len(tr)))
    mv_by_frame = {}
    for (moi, spr), tr in names.items():
        for i in range(1, len(tr)):
            if (tr[i][1], tr[i][2]) != (tr[i - 1][1], tr[i - 1][2]):
                mv_by_frame.setdefault(tr[i][0], set()).add(spr)
    peak = max((len(v) for v in mv_by_frame.values()), default=0)
    out['choreography'] = dict(actors=sorted(actors, key=lambda a: -a['tiles_walked']), most_actors_moving_at_once=peak,
                               still_actors=[a['actor'] for a in actors if not a['tiles_walked'] and not a['relocations'] and not a['turns']],
                               needs_a_person='whether the movement reads as intention (a gesture, a reaction) or as logistics; timing between a line of text and a movement')
    return out


def md(art):
    """The block that goes into report.md."""
    if not art or 'pacing' not in art:
        return ''
    p, a, c, ch = art['pacing'], art['atmosphere'], art['composition'], art['choreography']
    L = ['## Artistic evidence (measured; not a rating)', '',
         'Scene window: frames %d-%d, %.1f s. These are measurements with frame references; what only a person can judge is listed under each heading.' % (art['frames'][0], art['frames'][1], art['seconds']), '',
         '### Pacing', '',
         '* the text box is open for %.1f s and something on screen is changing for %.1f s of the %.1f s' % (p['text_box_open_seconds'], p['moving_seconds'], art['seconds']),
         '* player presses during the scene: %s' % p['player_input_presses']]
    for s in p['still_spans'][:6]:
        L.append('* nothing on screen changes for %.1f s, frames %d-%d%s (`%s`)' % (s['seconds'], s['frames'][0], s['frames'][1], ' (text open)' if s['text_open'] else ' (no text)', s['script']))
    L += ['* judge by eye: ' + p['needs_a_person'], '', '### Atmosphere', '',
          '* brightness %d to %d (start %d, end %d); %d palette changes; music ids: %s' % (a['brightness']['min'], a['brightness']['max'], a['brightness']['start'], a['brightness']['end'], a['palette_changes'],
                                                                                    ', '.join('%s@%d' % (m['music'], m['frame']) for m in a['music_changes'][:8]))]
    for f in a['fades'][:6]:
        L.append('* fade %s over %.1f s, frames %d-%d (brightness %d to %d)' % (f['direction'], f['seconds'], f['frames'][0], f['frames'][1], f['lum'][0], f['lum'][1]))
    if a.get('abrupt_brightness_steps'):
        L.append('* abrupt brightness steps (more than 20 in one frame) at frames: %s' % ', '.join(map(str, a['abrupt_brightness_steps'][:8])))
    if 'audio' in a:
        L.append('* audio: loudness %s to %s; silent for 1 s or more: %s' % (a['audio']['rms_min'], a['audio']['rms_max'], ', '.join('%d-%d' % tuple(s['frames']) for s in a['audio']['silent_spans']) or 'never'))
        for v in a['audio'].get('visual_vs_sound', [])[:6]:
            L.append('  * visual event at frame %d, nearest change in loudness at %d (%d frames apart)' % (v['visual_event'], v['nearest_sound_change'], v['frames_apart']))
    L += ['* judge by eye and ear: ' + a['needs_a_person'], '', '### Composition at each beat', '', '| frame | beat | visible | where (screen px) | outside the middle area |', '|---|---|---|---|---|']
    for b in c['beats']:
        L.append('| %d | %s | %d | %s | %s |' % (b['frame'], b['beat'], b['visible'], '; '.join('%s %d,%d' % (x['spr'].replace('SPRITE_', ''), x['x'], x['y']) for x in b['actors']) or '-',
                                                 ', '.join(x['spr'].replace('SPRITE_', '') for x in b['actors'] if not x['in_safe_area']) or 'none'))
    L += ['', '* judge by eye: ' + c['needs_a_person'], '', '### Choreography', '', '| actor | tiles walked | relocations | turns | first move | last move | seconds from first to last move |', '|---|---|---|---|---|---|---|']
    for x in ch['actors'][:12]:
        L.append('| %s | %d | %d | %d | %s | %s | %s |' % (x['actor'].replace('SPRITE_', ''), x['tiles_walked'], x['relocations'], x['turns'], x['first_move'], x['last_move'], x['first_to_last_move_seconds']))
    L += ['', '* most actors moving in one frame: %d; never move: %s' % (ch['most_actors_moving_at_once'], ', '.join(s.replace('SPRITE_', '') for s in ch['still_actors']) or 'none'), '* judge by eye: ' + ch['needs_a_person'], '']
    return '\n'.join(L)
