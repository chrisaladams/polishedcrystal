"""Review-candidate detectors over a trace. These flag frames for a person (or the AI reviewer) to look at; they never decide that something is a bug.
Each finding names its evidence frames. Detector output, source evidence and owner approval are kept apart (see review.py)."""

FADED = 25            # mean brightness (0-255) under which the screen is treated as faded to black
FLASH = 232           # mean brightness over which a frame is a white flash
JUMP_LUM = 45         # brightness change between two frames that counts as a flash edge
FACING = {0: 'down', 4: 'up', 8: 'left', 12: 'right'}
NEAR = 2              # tiles: a follower farther than this from the player is "left behind"


def _ck(a):
    return (a['moi'], a['spr'])


def beats(rows, marks):
    """Story beats: the recipe's named marks, and each running script label's first frame."""
    out = [dict(kind='mark', label=l, start=f) for f, l in marks]
    last = None
    for r in rows:
        if r['script'] and r['script'] != last:
            out.append(dict(kind='script', label=r['script'], start=r['f']))
        last = r['script'] if r['running'] else None
    out.sort(key=lambda b: b['start'])
    return out


def _spans(rows, pred):
    """Maximal runs of consecutive samples where pred(row) holds: [(first index, last index)]."""
    out, start = [], None
    for i, r in enumerate(rows):
        if pred(r):
            start = i if start is None else start
        elif start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(rows) - 1))
    return out


def _player(r):
    for a in r['actors']:
        if a['role'] == 'player':
            return a
    return None


def _follower(r):
    for a in r['actors']:
        if a['role'] == 'follower':
            return a
    return None


def _spans_idx(n, pred):
    out, start = [], None
    for i in range(n):
        if pred(i):
            start = i if start is None else start
        elif start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, n - 1))
    return out


class _Out(list):
    def __init__(self, rows):
        super().__init__()
        self.rows = rows

    def add(self, kind, i0, i1, detail, script=None, **kw):
        f0, f1 = self.rows[i0]['f'], self.rows[i1]['f']
        self.append(dict(id='F%02d' % (len(self) + 1), kind=kind, frames=[f0, f1], script=script or self.rows[i0]['script'], detail=detail,
                         evidence=sorted({f0, f1, (f0 + f1) // 2}), status='detector output, unreviewed', **kw))


def screen_tile(player, tx, ty):
    """Whether map tile (tx, ty) is on the 10x9 tile screen around the player (who stands at column 4, row 4)."""
    return player is not None and -4 <= tx - player['tx'] <= 5 and -4 <= ty - player['ty'] <= 4


def run(bundle, rows):
    # only the scene itself: the setup before it (warps, fades) is staging
    start = bundle.get('window', 0)
    rows = [r for r in rows if r['f'] >= start]
    out = _Out(rows)
    add = out.add

    # ---- the player: visibility and facing
    def overworld(r):
        return not r.get('battle')

    for i0, i1 in _spans(rows, lambda r: overworld(r) and r['lum'] > FADED and (_player(r) is None or _player(r)['vis'] != 'visible')):
        if i1 - i0 + 1 < 3:
            continue
        before = _player(rows[i0 - 1]) if i0 else None
        after = _player(rows[i1 + 1]) if i1 + 1 < len(rows) else None
        states = sorted({(_player(r) or {'vis': 'missing'})['vis'] for r in rows[i0:i1 + 1]})
        detail = 'player %s for %d frames' % ('/'.join(states), i1 - i0 + 1)
        extra = {}
        if before and after:
            extra = dict(facing_before=before['face'], facing_after=after['face'], tile_before=[before['tx'], before['ty']],
                         tile_after=[after['tx'], after['ty']])
            if before['face'] != after['face']:
                detail += '; facing changed %s to %s' % (FACING.get(before['face'], before['face']), FACING.get(after['face'], after['face']))
        pan = {(r['scx'], r['scy']) for r in rows[i0:i1 + 1]}
        if len(pan) > 1:
            detail += '; the camera moved during it (%d scroll positions), so clipping is possible' % len(pan)
        add('player-not-visible', i0, i1, detail, **extra)

    # ---- other actors: abrupt entrances, exits, relocations and jumps
    seen = {}   # key -> (last visible tile, last visible index)
    prev_map = None
    for i, r in enumerate(rows):
        if r['map'] != prev_map:
            seen.clear()
            prev_map = r['map']
        if not overworld(r):
            continue
        here = {_ck(a): a for a in r['actors'] if a['role'] == 'npc' and not a['spr'].endswith('WILD_MON') and not a['spr'].isdigit()}
        for k, a in here.items():
            if a['vis'] != 'visible':
                continue
            if k in seen:
                (tx, ty), j = seen[k]
                dist = max(abs(a['tx'] - tx), abs(a['ty'] - ty))
                gap = i - j
                if gap == 1 and dist > 1:
                    add('actor-jump', j, i, '%s moved %d tiles in one frame, (%d,%d) to (%d,%d)' % (a['spr'][7:], dist, tx, ty, a['tx'], a['ty']),
                        actor=a['spr'])
                elif gap > 1 and dist > 2:
                    add('actor-relocation', j, i, '%s was shown at (%d,%d), absent for %d frames, then shown %d tiles away at (%d,%d)' %
                        (a['spr'][7:], tx, ty, gap - 1, dist, a['tx'], a['ty']), actor=a['spr'], tiles=dict(before=[tx, ty], after=[a['tx'], a['ty']]))
            elif i > 0:   # (what is already there when the window opens is not an entrance)
                pl = _player(r)
                near = max(abs(a['tx'] - pl['tx']), abs(a['ty'] - pl['ty'])) if pl else None
                add('actor-entrance', i, i, '%s first appears in place at (%d,%d)%s' % (a['spr'][7:], a['tx'], a['ty'],
                    '' if near is None else ', %d tiles from the player' % near), actor=a['spr'])
            seen[k] = ((a['tx'], a['ty']), i)
        for k in list(seen):
            (tx, ty), j = seen[k]
            gone = k not in here or here[k]['vis'] != 'visible'
            if gone and j == i - 1:
                add('actor-exit', j, i, '%s was last seen at (%d,%d) and vanishes in place' % (k[1][7:], tx, ty), actor=k[1])

    # ---- map objects moved by a script (moveobject), on screen or not
    mo_prev, mo_i = None, None
    for i, r in enumerate(rows):
        mo = r.get('mo')
        if i and r['map'] != rows[i - 1]['map']:
            mo_prev = None     # another map's objects: the same index is not the same object
        if mo is None:
            continue
        if mo_prev is not None:
            pl = _player(r)
            for k, (spr, tx, ty, sid) in mo.items():
                old = mo_prev.get(k) or mo_prev.get(str(k))
                if old and (old[1], old[2]) != (tx, ty) and max(abs(old[1] - tx), abs(old[2] - ty)) > 2 and old[0] == spr:
                    dest_on = screen_tile(pl, tx, ty)
                    src_on = screen_tile(_player(rows[max(i - 1, 0)]), old[1], old[2])
                    add('object-relocated', max(i - 1, 0), i, '%s (object %s) moved from (%d,%d) to (%d,%d) in one step: %s, %s' % (
                        spr[7:], k, old[1], old[2], tx, ty, 'from on screen' if src_on else 'from off screen',
                        'to a place on screen' if dest_on else 'to a place off screen'), actor=spr, object=k, tiles=dict(before=[old[1], old[2]], after=[tx, ty]),
                        from_on_screen=src_on, to_on_screen=dest_on)
        mo_prev, mo_i = mo, i

    # ---- the screen: white flashes
    flashes = []
    for i in range(1, len(rows)):
        a, b = rows[i - 1], rows[i]
        if not (overworld(a) and overworld(b)):
            continue
        edge = abs(b['lum'] - a['lum']) > JUMP_LUM and b['lum'] > FADED and a['lum'] > FADED
        if (b['lum'] >= FLASH and a['lum'] < FLASH - 20) or edge:
            j = i
            while j + 1 < len(rows) and rows[j + 1]['lum'] >= b['lum'] - 20 and j - i < 60:
                j += 1
            if flashes and rows[i]['f'] - rows[flashes[-1][1]]['f'] < 20:
                flashes[-1][1] = max(flashes[-1][1], j)
            else:
                flashes.append([i, j, a['lum'], b['script'] or a['script']])
    for i, j, before, script in flashes:
        peak = max(r['lum'] for r in rows[i:j + 1])
        add('screen-flash', i, j, 'brightness %.0f to a peak of %.0f over %d frames' % (before, peak, j - i + 1), script=script, before=before, peak=peak)

    # ---- palettes: does the map look as it did when the scene began, once the scene is over?
    calm = [r for r in rows if overworld(r) and not r['running'] and r['lum'] > FADED]
    if len(calm) > 2 and calm[0]['pal'] != calm[-1]['pal'] and tuple(calm[0]['map']) == tuple(calm[-1]['map']):   # another map has its own palettes
        add('palette-not-restored', rows.index(calm[0]), rows.index(calm[-1]),
            'the background palette at the end (%s) differs from the one when the scene began (%s); a changed time of day or map would also do this, so check the frames' %
            (calm[-1]['pal'], calm[0]['pal']))

    # ---- frame pacing and sprites
    lag = [i for i, r in enumerate(rows) if r['lag']]
    runs = []
    for i in lag:
        if runs and i - runs[-1][1] <= 2:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    for a, b in runs:
        if b - a + 1 >= 2:
            add('frame-stall', a, b, '%d missed frames in a row' % (b - a + 1))
    if rows and len(lag) / len(rows) > 0.05:
        add('frame-stall', 0, len(rows) - 1, '%.1f%% of frames missed overall (%d of %d)' % (100 * len(lag) / len(rows), len(lag), len(rows)))
    for i0, i1 in _spans(rows, lambda r: r['line'] > 10 and not r['battle']):
        add('oam-line-limit', i0, i1, 'more than 10 sprites on a scanline (%d at most): sprites drop out' % max(r['line'] for r in rows[i0:i1 + 1]))

    # ---- the follower
    # the follower rests hidden under the player until the player has walked; only an absence after that is a candidate
    steps, last_t, last_map, expected = 0, None, None, []
    for r in rows:
        p = _player(r)
        t = (p['tx'], p['ty']) if p else None
        if r['map'] != last_map:
            steps, last_map = 0, r['map']
        elif t is not None and last_t is not None and t != last_t:
            steps += 1
        last_t = t if t is not None else last_t
        expected.append(steps >= 2)

    def absent_at(i):
        r = rows[i]
        f = _follower(r)
        return overworld(r) and expected[i] and (f is None or f['vis'] != 'visible')
    for i0, i1 in _spans_idx(len(rows), absent_at):
        if i1 - i0 + 1 < 20:
            continue
        pl0, pl1 = _player(rows[i0]), _player(rows[i1])
        moved = bool(pl0 and pl1 and (pl0['tx'], pl0['ty']) != (pl1['tx'], pl1['ty']))
        changed = rows[i0]['map'] != rows[i1]['map']
        states = sorted({(_follower(r) or {'vis': 'missing'})['vis'] for r in rows[i0:i1 + 1]})
        add('follower-absent', i0, i1, 'follower %s for %d frames after the player had walked; the player %s%s' % ('/'.join(states), i1 - i0 + 1,
            'moved' if moved else 'stayed', ' across a map change' if changed else ''), moved=moved, map_changed=changed)

    # the follower at a map change: does it vanish and come back out from under the player?
    for i in range(1, len(rows)):
        if rows[i]['map'] == rows[i - 1]['map'] or not overworld(rows[i]) or not overworld(rows[i - 1]):
            continue
        before = _follower(rows[i - 1])
        if not before or before['vis'] != 'visible':
            continue
        end = next((k for k in range(i, len(rows)) if rows[k]['map'] != rows[i]['map']), len(rows))   # the next map change, or the end of the run
        j = next((k for k in range(i, end) if (_follower(rows[k]) or {}).get('vis') == 'visible'), None)
        if j is None:
            add('follower-respawn', i, max(end - 1, i), 'at the map change the follower vanished and stayed hidden under the player for the rest of the stay (%d frames; '
                'it comes out only after the player has walked, which they did not before leaving)' % (rows[max(end - 1, i)]['f'] - rows[i]['f']), reemerged=False)
            continue
        missing = sum(1 for k in range(i, j) if _follower(rows[k]) is None)
        add('follower-respawn', i, j, 'at the map change the follower had no object for %d frames, rested hidden under the player, and was visible again after %d frames '
            '(struct %s before, %s after)' % (missing, rows[j]['f'] - rows[i]['f'], before['s'], _follower(rows[j])['s']), reemerged=True,
            frames_gone=rows[j]['f'] - rows[i]['f'])

    def far(r):
        f, p = _follower(r), _player(r)
        return bool(overworld(r) and f and p and f['vis'] == 'visible' and max(abs(f['tx'] - p['tx']), abs(f['ty'] - p['ty'])) > NEAR)
    for i0, i1 in _spans(rows, far):
        if i1 - i0 + 1 >= 30:
            add('follower-behind', i0, i1, 'follower more than %d tiles from the player for %d frames' % (NEAR, i1 - i0 + 1))

    # a sprite drawn in near-white: its whole palette is white while it is on screen
    def whites(r):
        return [a for a in r['actors'] if a['vis'] == 'visible' and a.get('white', 0) >= 28 and a['role'] in ('npc', 'effect', 'follower')]
    for i0, i1 in _spans(rows, lambda r: overworld(r) and bool(whites(r))):
        if i1 - i0 + 1 >= 2:
            who = sorted({a['spr'][7:] if not a['spr'].isdigit() else 'unnamed' for r in rows[i0:i1 + 1] for a in whites(r)})
            add('sprite-drawn-white', i0, i1, 'sprite%s %s drawn with an almost white palette for %d frames (palette mean %.0f of 31)' % (
                '' if len(who) == 1 else 's', ', '.join(who), i1 - i0 + 1, max(a['white'] for r in rows[i0:i1 + 1] for a in whites(r))))

    # sprites drawn on top of the text box
    for i0, i1 in _spans(rows, lambda r: overworld(r) and r.get('over', 0) > 0):
        if i1 - i0 + 1 >= 10:
            names = sorted({a['spr'][7:] if not a['spr'].isdigit() else 'unnamed' for r in rows[i0:i1 + 1] for a in r['actors']
                            if a['role'] in ('npc', 'follower') and a['vis'] == 'visible' and a['py'] + 8 > r.get('wy', 255)})
            add('sprite-over-textbox', i0, i1, '%d sprite%s drawn over the open text box for %d frames: %s' % (
                max(r['over'] for r in rows[i0:i1 + 1]), '' if max(r['over'] for r in rows[i0:i1 + 1]) == 1 else 's', i1 - i0 + 1, ', '.join(names) or 'an effect'))

    def on_player(r):
        f, p = _follower(r), _player(r)
        return bool(overworld(r) and f and p and f['vis'] == 'visible' and p['vis'] == 'visible' and (f['tx'], f['ty']) == (p['tx'], p['ty']))
    for i0, i1 in _spans(rows, on_player):
        if i1 - i0 + 1 >= 20:
            add('follower-on-player', i0, i1, "follower drawn on the player's own tile for %d frames, both visible" % (i1 - i0 + 1))

    def overlaps(r):
        f = _follower(r)
        if not overworld(r) or not f or f['vis'] != 'visible':
            return False
        return any(a['role'] == 'npc' and a['vis'] == 'visible' and (a['tx'], a['ty']) == (f['tx'], f['ty']) and not a['spr'].endswith('WILD_MON')
                   for a in r['actors'])
    for i0, i1 in _spans(rows, overlaps):
        if i1 - i0 + 1 >= 10:
            add('follower-overlaps-npc', i0, i1, "follower stands on an NPC's tile for %d frames" % (i1 - i0 + 1))
    return list(out)
