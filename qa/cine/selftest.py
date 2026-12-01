"""Checks the detectors on synthetic traces (no ROM needed): each must flag what it should and stay quiet about what it should not.
Run: python3 -m qa.cine selftest"""
from . import detect


def actor(role='npc', spr='SPRITE_X', moi=1, s=1, tx=5, ty=5, vis='visible', face=0, py=64):
    return dict(s=s, moi=moi, spr=spr, role=role, tx=tx, ty=ty, px=64, py=py, face=face, vis=vis)


def row(f, actors, lum=150, pal='aa', lag=False, battle=False, running=True, mo=None, map=(1, 1), script='S'):
    return dict(f=f, map=map, xy=(5, 5), script=script, running=running, scx=0, scy=0, bgx=0, bgy=0, pal=pal, lum=lum, spr=5, line=2, lag=lag, music=0, cin=0,
                battle=battle, actors=actors, mo=mo)


def kinds(rows, window=0):
    return {f['kind'] for f in detect.run(dict(window=window), rows)}


def _fake_source(text):
    """A stage.Source holding one script body (no repository scan), to test the condition walker."""
    from . import stage
    src = stage.Source.__new__(stage.Source)
    lines, locs = [], {}
    for n, line in enumerate(text.strip('\n').split('\n')):
        if line and not line[0].isspace() and line.startswith('.'):
            locs[line.rstrip(':')] = len(lines)
        lines.append((n + 1, line))
    src.bodies = {'S': dict(file='x', line=1, lines=lines, locals=locs, label='S')}
    return src


def stage_checks(check):
    from . import stage
    body = '''	checkevent EVENT_A
	iftruefwd .Go
	end
.Go:
	advflagcheck ADVF_B
	iffalse_jumptext NoText
	checkitem FRESH_WATER
	iffalse_jumptext NoWater
	readvar VAR_TIMEOFDAY
	ifnotequal NITE, .Late
	scene_begin
	end
.Late:
	end'''
    c = _fake_source(body).conditions('S', goal=r'^\s*scene_begin')
    check('the walker finds the event polarity that reaches the scene', c and ('event', 'EVENT_A', True) in c)
    check('iffalse_jumptext means the flag must be set to carry on', c and ('advflag', 'ADVF_B', True) in c)
    check('an item check becomes an item requirement', c and ('item', 'FRESH_WATER', True) in c)
    check('ifnotequal NITE must not jump: the time has to be night', c and ('time', 'NITE', True) in c or c and ('time', 'NITE', False) in c)
    check('a scene command no path reaches gives None, not an empty list', _fake_source('\tend\n\tscene_begin').conditions('S', goal=r'^\s*scene_begin') is None)
    check('an hour that is night is chosen for NITE, and one that is not for not-NITE', stage.hour_for('NITE', True) >= 18 and stage.hour_for('NITE', False) < 18)
    pl = dict(label='S', chain=['S'], tier='interaction', problems=[], unresolved=[], conditions=[], expected_objects={'X_NPC': 'SPRITE_NPC'}, scene_commands=['scene_begin'])
    rows = [row(i, [me_(), actor(spr='SPRITE_NPC')], script='S' if i < 5 else None, running=i < 5) for i in range(10)]
    b = dict(window=0, script_labels=[(0, 'S')], scene_calls=[(1, 'CinematicBegin')])
    check('a run whose checks all pass is validated', stage.validate(pl, b, rows)['status'] == 'validated')
    check('a run whose scene command never ran is only entered', stage.validate(pl, dict(b, scene_calls=[]), rows)['status'] == 'entered')
    rows2 = [row(i, [me_()], script='S' if i < 5 else None, running=i < 5) for i in range(10)]
    check('a missing expected actor stops it being validated', stage.validate(pl, b, rows2)['status'] == 'entered')
    check('an injected script is validated only as an injected script', stage.validate(dict(pl, tier='injected-script'), b, rows)['status'] == 'validated (injected script)')
    check('a script that never ran is not entered', stage.validate(pl, dict(window=0, script_labels=[], scene_calls=[]), rows)['status'] == 'not entered')


def me_():
    return actor('player', 'SPRITE_KRIS', 0, 0)


def main():
    me = lambda **k: actor('player', 'SPRITE_KRIS', 0, 0, **k)
    ok = []

    def check(name, cond):
        ok.append((name, bool(cond)))
    # the player hidden while the screen is lit, and the facing it comes back with
    rows = [row(i, [me(face=8)]) for i in range(3)] + [row(3 + i, [me(vis='hidden')]) for i in range(5)] + [row(8 + i, [me(face=12)]) for i in range(3)]
    f = [x for x in detect.run(dict(window=0), rows) if x['kind'] == 'player-not-visible']
    check('player hidden is flagged', f)
    check('facing change is reported', f and 'facing changed left to right' in f[0]['detail'])
    # hidden while faded to black is not a finding; nor is a battle
    rows = [row(i, [me(vis='hidden')], lum=0) for i in range(8)]
    check('hidden while faded is quiet', 'player-not-visible' not in kinds(rows))
    rows = [row(i, [me(vis='not drawn')], battle=True) for i in range(8)]
    check('overworld detectors skip battles', 'player-not-visible' not in kinds(rows))
    # a map object moved between places in one step
    rows = [row(0, [me()], mo={1: ['SPRITE_LYRA', 5, 5, 1]}), row(1, [me()], mo={1: ['SPRITE_LYRA', 5, 5, 1]}), row(2, [me()], mo={1: ['SPRITE_LYRA', 12, 9, 255]})]
    rows[1]['mo'] = None
    check('object relocation is flagged', 'object-relocated' in kinds(rows))
    rows = [row(0, [me()], mo={1: ['SPRITE_LYRA', 5, 5, 1]}), row(1, [me()], map=(2, 2), mo={1: ['SPRITE_LYRA', 12, 9, 255]})]
    check('same index in another map is not a relocation', 'object-relocated' not in kinds(rows))
    # entrances: what is there at the start is not one
    rows = [row(i, [me(), actor(spr='SPRITE_LYRA')]) for i in range(4)] + [row(4 + i, [me(), actor(spr='SPRITE_LYRA'), actor(spr='SPRITE_ASH', moi=2, s=2)]) for i in range(2)]
    f = [x for x in detect.run(dict(window=0), rows) if x['kind'] == 'actor-entrance']
    check('only the new actor enters', len(f) == 1 and f[0]['actor'] == 'SPRITE_ASH')
    # a white flash
    rows = [row(i, [me()], lum=120) for i in range(5)] + [row(5 + i, [me()], lum=250) for i in range(3)] + [row(8 + i, [me()], lum=120) for i in range(4)]
    check('white flash is flagged', 'screen-flash' in kinds(rows))
    rows = [row(i, [me()], lum=120 + (i % 3)) for i in range(20)]
    check('steady brightness is quiet', 'screen-flash' not in kinds(rows))
    # the follower rests hidden under the player until the player walks
    fol = lambda vis, tx=5, ty=5: actor('follower', 'SPRITE_FOLLOWER_MON', 20, 2, tx=tx, ty=ty, vis=vis)
    rows = [row(i, [me(), fol('hidden')]) for i in range(60)]
    check('a resting hidden follower is quiet', 'follower-absent' not in kinds(rows))
    rows = [row(i, [me(tx=5 + i // 6, ty=5), fol('visible', tx=4 + i // 6)]) for i in range(30)] + [row(30 + i, [me(tx=10 + i // 6, ty=5), fol('hidden', tx=10 + i // 6)]) for i in range(60)]
    check('a follower that vanishes while the player walks is flagged', 'follower-absent' in kinds(rows))
    # the follower left behind
    rows = [row(i, [me(tx=5 + i // 10, ty=5), fol('visible', tx=5)]) for i in range(80)]
    check('a follower left behind is flagged', 'follower-behind' in kinds(rows))
    # a sprite drawn white
    rows = [row(i, [me(), dict(actor(spr='SPRITE_X'), white=31)]) for i in range(6)]
    check('a white sprite is flagged', 'sprite-drawn-white' in kinds(rows))
    check('a coloured sprite is quiet', 'sprite-drawn-white' not in kinds([row(i, [me(), dict(actor(spr='SPRITE_X'), white=12)]) for i in range(6)]))
    # a sprite over the text box
    rows = [row(i, [me()]) for i in range(5)] + [dict(row(5 + i, [me(), actor(spr='SPRITE_X', py=0)]), over=1, wy=96) for i in range(15)]
    check('a sprite over the text box is flagged', 'sprite-over-textbox' in kinds(rows))
    check('no sprite over the text box is quiet', 'sprite-over-textbox' not in kinds([row(i, [me()]) for i in range(30)]))
    # drawn on the player's tile
    rows = [row(i, [me(tx=5), fol('visible', tx=5)]) for i in range(40)]
    check('a follower drawn on the player is flagged', 'follower-on-player' in kinds(rows))
    rows = [row(i, [me(tx=5), fol('visible', tx=4)]) for i in range(40)]
    check('a follower beside the player is quiet', 'follower-on-player' not in kinds(rows))
    # respawn at a map change
    rows = [row(i, [me(tx=5 + i // 6), fol('visible', tx=4 + i // 6)]) for i in range(12)]
    rows += [row(12 + i, [me(tx=0)], map=(2, 2)) for i in range(3)] + [row(15 + i, [me(tx=0), fol('hidden', tx=0)], map=(2, 2)) for i in range(10)]
    rows += [row(25 + i, [me(tx=1 + i // 6), fol('visible', tx=i // 6)], map=(2, 2)) for i in range(20)]
    f = [x for x in detect.run(dict(window=0), rows) if x['kind'] == 'follower-respawn']
    check('a follower respawn is flagged and timed', f and f[0].get('reemerged') and 'no object for 3 frames' in f[0]['detail'])
    # lag and the scene window
    rows = [row(i, [me()], lag=(10 <= i < 14)) for i in range(30)]
    check('four missed frames in a row are flagged', 'frame-stall' in kinds(rows))
    rows = [row(i, [me(vis='hidden')]) for i in range(10)] + [row(10 + i, [me()]) for i in range(10)]
    check('the window skips setup', 'player-not-visible' not in kinds(rows, window=10))
    stage_checks(check)
    bad = [n for n, c in ok if not c]
    for n, c in ok:
        print('%s  %s' % ('ok  ' if c else 'FAIL', n))
    print('%d of %d checks passed' % (len(ok) - len(bad), len(ok)))
    return 1 if bad else 0
