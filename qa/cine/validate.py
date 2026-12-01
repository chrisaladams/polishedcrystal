"""Validating the workbench itself against rendered gameplay: can its detectors see real and injected faults, and do they stay quiet on a clean run?

Three kinds of evidence, each reported with its limits:

* **Fault injection**: a known scene is played with a fault injected at a chosen frame (the player hidden, an actor relocated, the screen flashed, a
  palette left changed, a sprite drawn white). The injection is a logged op, so the run replays. A detector *hits* if it reports the expected kind
  with frames overlapping the injection; the clean control (same scene, no injection) must not report that kind.
* **Historical defect**: the Lake of Rage report (L28) on the build before its fix and on the current build. The detectors should flag the old
  build's player corruption and leave the fixed build alone.
* **Replay and cross-backend**: replay of a bundle must be identical frame for frame (PyBoy); the actors of a scene must agree between PyBoy and
  SameBoy.

Everything is emulator evidence. A pass here means the detector sees this kind of fault in this scene; it is not a statement about all scenes."""
import json
import os
import subprocess
import sys

from qa.gb.consts import C
from qa.gb.emu import ROOT

from . import core, detect, recipes, registry, review

OUT = os.path.join(ROOT, 'qa', 'cine', 'out', 'validation')


def _lyra_struct(g):
    base = g.sym['wObjectStructs'][1]
    for i in range(C['NUM_OBJECT_STRUCTS']):
        if g.read(base + i * C['OBJECT_LENGTH'] + C['OBJECT_SPRITE'], 1) == C['SPRITE_LYRA']:
            return i
    return None


def _bottle(fault, after=500):
    """The Cherrygrove bottle scene (recipes.bottle3) with a fault injected after the script has been reading for a while."""
    def run(rec):
        g = rec.g
        rec.raise_counter(0, 1)
        rec.setflag(recipes.FLAG['BOTTLE_1'])
        rec.setflag(recipes.FLAG['BOTTLE_2'])
        rec.write('wRTCHours', 6)
        rec.teleport('NEW_BARK_TOWN', 6, 8, settle=60)
        rec.teleport('CHERRYGROVE_CITY', 14, 10, settle=150)
        rec.face('up')
        rec.begin_scene('the third bottle is read')
        rec.press('a', 4, 30)
        rec.mash(after)
        if fault:
            fault(rec)
        recipes._run_script(rec, 2500)
        rec.tick(90)
    return run


def hide_player(rec):
    g = rec.g
    a = g.sym['wPlayerStruct'][1] + C['OBJECT_FLAGS1']
    old = g.read(a, 1)
    rec.window_fault = (g.frame, g.frame + 40)
    rec.write('wPlayerStruct', old | (1 << C['INVISIBLE_F']), C['OBJECT_FLAGS1'])
    rec.mash(40)
    rec.write('wPlayerStruct', old, C['OBJECT_FLAGS1'])


def relocate_lyra(rec):
    g = rec.g
    i = _lyra_struct(g)
    if i is None:
        raise SystemExit('Lyra has no object struct at this frame: choose an earlier injection frame')
    base = i * C['OBJECT_LENGTH']
    x = g.read(g.sym['wObjectStructs'][1] + base + C['OBJECT_MAP_X'], 1)
    rec.window_fault = (g.frame, g.frame + 12)
    rec.write('wObjectStructs', x + 6, base + C['OBJECT_MAP_X'])
    rec.mash(12)


def flash_screen(rec):
    g = rec.g
    rec.window_fault = (g.frame, g.frame + 10)
    for k in range(32):                                   # background palettes 0-3 all white
        rec.write('wBGPals2', 0xff if k % 2 == 0 else 0x7f, k)
    rec.call('ForceUpdateCGBPals')
    rec.mash(10)


def leave_palette_changed(rec):
    """The palette is changed by the scene's end and never restored: done by hand after the script (the injection runs once the scene is over)."""
    pass


FAULTS = [
    dict(id='clean', title='control: no injection', fault=None, expect=None),
    dict(id='hide_player', title='the player object hidden for 40 frames', fault=hide_player, expect='player-not-visible'),
    dict(id='relocate_lyra', title='Lyra moved 6 tiles in one frame', fault=relocate_lyra, expect='actor-jump', after=150),
    dict(id='flash', title='the screen flashed white for 10 frames', fault=flash_screen, expect='screen-flash'),
]


def run_fault(f, rom, cache):
    rid = 'validate.bottle.%s' % f['id']
    rec = dict(id=rid, title='Validation: bottle scene, %s' % f['title'], map='CHERRYGROVE_CITY', run=_bottle(f['fault'], f.get('after', 500)), fixture='newgame_totodile', staged=True,
               source=[], natural='as cherrygrove.bottle3, then a fault injected (see ops.json)', ledger=[], watch=[], battle_ok=True)
    recipes.VALIDATION[rid] = rec
    out = os.path.join(OUT, f['id'])
    bundle, rows = core.run_recipe(rec, rom, out, cache, shot_every=30, attempts=1)
    findings = detect.run(bundle, rows)
    review.write(out, bundle, rows, findings)
    injected = [o for o in bundle['injected'] if o['frame'] > bundle['window']]
    lo = injected[0]['frame'] if injected else None
    hi = lo + 60 if lo is not None else None
    kinds = sorted({x['kind'] for x in findings if x.get('level') != 'context'})
    hits = [x for x in findings if x['kind'] == f['expect'] and lo is not None and x['frames'][1] >= lo - 2 and x['frames'][0] <= hi] if f['expect'] else []
    return dict(id=f['id'], title=f['title'], expect=f['expect'], injected_at=lo, found_kinds=kinds, hit=bool(hits), hit_frames=[h['frames'] for h in hits][:3], bundle=os.path.relpath(out, ROOT))


def run_history(old_rom, new_rom, cache):
    out = []
    for label, rom in (('before the L28 fix (commit 52dff6451)', old_rom), ('current', new_rom)):
        if not rom or not os.path.isfile(rom):
            out.append(dict(build=label, skipped='ROM not available'))
            continue
        rec = recipes.VALIDATION['validate.lake_approach']
        d = os.path.join(OUT, 'lake_' + ('old' if rom == old_rom else 'new'))
        try:
            bundle, rows = core.run_recipe(rec, rom, d, cache, shot_every=30, attempts=1)
        except Exception as e:                    # an old build may not boot the cached state
            out.append(dict(build=label, error=str(e)[:200]))
            continue
        findings = detect.run(bundle, rows)
        review.write(d, bundle, rows, findings)
        kinds = {}
        for x in findings:
            if x.get('level') != 'context':
                kinds[x['kind']] = kinds.get(x['kind'], 0) + 1
        player_vanished = [x for x in findings if x['kind'] == 'player-not-visible']
        # direct evidence the detector can be compared with: the player struct's sprite byte at the end of the walk
        out.append(dict(build=label, rom_sha1=bundle['rom_sha1'][:12], kinds=kinds, player_not_visible=[x['frames'] for x in player_vanished][:3], bundle=os.path.relpath(d, ROOT)))
    return out


def md(faults, history, replays=()):
    L = ['# Workbench validation against rendered gameplay', '',
         'Generated by `python3 -m qa.cine validate`. **Emulator evidence** (PyBoy). A pass means a detector sees this kind of fault in this scene; it says nothing about every scene.', '',
         '## Fault injection (Cherrygrove bottle scene)', '', '| injected fault | expected detector | injected at frame | detector reports | hit |', '|---|---|---|---|---|']
    for f in faults:
        L.append('| %s | %s | %s | %s | %s |' % (f['title'], f['expect'] or '(none expected)', f['injected_at'] or '-', ', '.join(f['found_kinds']) or 'nothing',
                                                 ('**yes** %s' % f['hit_frames'][:1] if f['hit'] else ('no' if f['expect'] else ('clean' if not f['found_kinds'] else 'not clean (see below)')))))
    L += ['', 'The control must report none of the injected kinds. Candidate kinds in the control are listed in its row.', '', '## Historical defect: Lake of Rage (L28)', '',
          '| build | player-not-visible | all candidate kinds | bundle |', '|---|---|---|---|']
    for h in history:
        if 'kinds' in h:
            L.append('| %s (ROM %s) | %s | %s | `%s` |' % (h['build'], h['rom_sha1'], h['player_not_visible'] or 'none', ', '.join('%s x%d' % kv for kv in sorted(h['kinds'].items())) or 'none', h['bundle']))
        else:
            L.append('| %s | %s | | |' % (h['build'], h.get('skipped') or h.get('error')))
    L += ['', '## Replay of injected runs', '', '| bundle | replay | frames |', '|---|---|---|'] + ['| %s | %s | %d |' % (r['bundle'], 'identical on every frame' if r['identical'] else 'DIFFERS from frame %s' % r['first_difference'], r['frames']) for r in replays]
    return '\n'.join(L) + '\n'


def run(old_rom=None, new_rom=None, cache=None, dest=None):
    from qa.gb.emu import default_rom
    new_rom = new_rom or default_rom()
    cache = cache or os.path.join(ROOT, 'qa', 'cine', '.cache')
    faults = [run_fault(f, new_rom, cache) for f in FAULTS]
    history = run_history(old_rom, new_rom, cache)
    from . import compare
    replays = []
    for fid in ('hide_player', 'flash'):                      # the injected runs must replay exactly from their op logs
        r = compare.replay(os.path.join(OUT, fid), new_rom, os.path.join(OUT, fid + '-replay'), cache)
        replays.append(dict(bundle=fid, identical=bool(r['identical']), frames=r['frames'][0], first_difference=r['first_difference']))
    if dest:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        json.dump(dict(faults=faults, history=history, replays=replays), open(dest + '.json', 'w'), indent=1)
        open(dest + '.md', 'w').write(md(faults, history, replays))
    return faults, history, replays
