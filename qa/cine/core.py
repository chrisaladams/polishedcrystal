"""Recorder (every action a scene run takes, as a replayable op log), per-frame tracer and bundle writer.

An op is a dict with 'op' and arguments; ops are applied at frames, and the emulator is deterministic, so replaying the log on the same ROM
and starting state gives the same run. Each op carries provenance: 'gameplay' (button input) or 'injected' (memory write, routine call,
warp), so a staged recipe is never mistaken for proof that a scene is naturally reachable."""
import hashlib
import json
import os
import re
import subprocess
import time

from qa.gb import fixtures as F
from qa.gb import saves
from qa.gb.budget import oam_budget
from qa.gb.consts import C
from qa.gb.emu import ROOT, Game, sha1

SAMPLE_BYTES = 56   # BG palettes 0-6: slot 7 is the text box, which changes whenever text opens


# ---------------------------------------------------------------- backends
def frame_image(g):
    """The rendered frame as a PIL image, from either emulator wrapper."""
    if hasattr(g, 'pb'):
        return g.pb.screen.image
    from PIL import Image
    return Image.fromarray(g.frame_rgb())


def make_game(backend, rom, workdir, model='CGB-E', sav=None, audio=False, seconds=240):
    """One emulator behind the common Game API: 'pyboy' (the default, fast) or 'sameboy' (the accuracy reference, with a hardware model)."""
    if backend == 'pyboy':
        return Game(rom=rom, sav=sav, workdir=workdir, audio=audio)
    if backend == 'sameboy':
        from qa.gb.sameboy import SBGame
        g = SBGame(rom=rom, sav=sav, workdir=workdir, model=model)
        if audio:
            g.enable_av(audio_seconds=seconds, guard=False)
        return g
    raise SystemExit('unknown backend %r (pyboy or sameboy)' % backend)


def build_totodile(g):
    """a level 10 Totodile given directly"""
    F.give_mon(g, C['TOTODILE'], 10)
    g.tick(60)


STRONG_MOVES = ('PSYCHIC_M', 'THUNDERBOLT', 'ICE_BEAM', 'FLAMETHROWER')


STRONG_PARTIES = {'strong': ('MEWTWO', 'DRAGONITE', 'SNORLAX', 'BLISSEY', 'TYRANITAR', 'GENGAR'),
                  'cup': ('VENUSAUR', 'CHARIZARD', 'BLASTOISE', 'MEWTWO', 'DRAGONITE', 'SNORLAX')}   # 'cup': one of each Rudy's types, in order


def build_strong(g, kind='strong'):
    """INJECTED test party for reviewing battle-dependent scenes: six level-100 Pokemon with 999 HP and strong moves, so a scripted battle (and a cup's
    three-on-three, whose rules rescale levels) is won and the scene after it is reached. A fixture for the reviewer, not a change to the game: no trainer,
    level or rule is altered."""
    moves = [C[m] for m in STRONG_MOVES if C.get(m) is not None]
    stride = g.sym['wPartyMon2'][1] - g.sym['wPartyMon1'][1]
    for n, sp in enumerate(STRONG_PARTIES[kind]):
        F.give_mon(g, C[sp], 100)
        for i, mv in enumerate(moves):
            g.wr('wPartyMon1Moves', mv, n * stride + i)
            g.wr('wPartyMon1PP', 30, n * stride + i)
        for name in ('wPartyMon1HP', 'wPartyMon1MaxHP'):
            g.wr(name, 0x03, n * stride)
            g.wr(name, 0xe7, n * stride + 1)
    g.tick(60)


def start_game(backend, rom, out_dir, cache, model, start, audio, party=None):
    """(game, how it started). start='state': a cached emulator state (PyBoy only, fastest); 'save': the New Game save is built once by
    button input and the game is booted from it by pressing Continue, on any backend, so two backends begin from the same save."""
    if start == 'state':
        if backend != 'pyboy':
            raise SystemExit("start 'state' is a PyBoy state file; use --start save with %s" % backend)
        g = make_game(backend, rom, out_dir, audio=audio)
        # a state built without sound emulation carries that setting with it: a run that records audio needs a state built with it
        name = 'newgame_' + (party or 'totodile')
        builder = {'strong': new_game_strong, 'cup': new_game_cup}.get(party, new_game_totodile)
        return g, fixture_state(g, rom, name + ('_audio' if audio else ''), builder, cache)
    path = saves.fixture('cine_newgame_' + (party or 'totodile'), (build_strong if party == 'strong' else (lambda g: build_strong(g, 'cup')) if party == 'cup' else build_totodile), rom=rom)
    meta = saves.fixture_meta(path)
    g = make_game(backend, rom, out_dir, model=model, sav=path, audio=audio)
    saves.boot_continue(g, meta['where'])
    g.frame = 0
    return g, 'save (Continue)'


# ---------------------------------------------------------------- symbols and names
class Syms:
    """Nearest-label lookup in the build's .sym, per bank."""

    def __init__(self, g):
        self.by_bank = {}
        for name, (bank, addr) in g.sym.items():
            if addr < 0x4000:
                bank = 0
            if addr >= 0x8000:
                continue
            self.by_bank.setdefault(bank, []).append((addr, name))
        for v in self.by_bank.values():
            v.sort()

    def near(self, bank, addr):
        """The label at or before (bank, addr): 'Label' or None."""
        import bisect
        lst = self.by_bank.get(0 if addr < 0x4000 else bank)
        if not lst:
            return None
        i = bisect.bisect_right(lst, (addr, '￿')) - 1
        return lst[i][1] if i >= 0 else None


_SPRITE_NAMES = {}


def sprite_names():
    """{sprite id: SPRITE_NAME} from constants/sprite_constants.asm, evaluated by rgbasm."""
    if _SPRITE_NAMES:
        return _SPRITE_NAMES
    names = re.findall(r'^\s*const\s+(SPRITE_\w+)', open(os.path.join(ROOT, 'constants/sprite_constants.asm')).read(), re.M)
    C.preload(names)
    for n in names:
        if n in C:
            _SPRITE_NAMES.setdefault(C[n], n)
    return _SPRITE_NAMES


def git_info():
    def run(*a):
        return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return dict(commit=run('rev-parse', '--short', 'HEAD'), dirty=bool(run('status', '--porcelain', '--untracked-files=no')))


# ---------------------------------------------------------------- recorder
ASSIST = False   # test-only: `launch --assist` keeps the foe at 1 HP and the party's lead at full HP while the auto-battle plays; the battle still ends normally


class Recorder:
    """What a recipe drives. Every method logs an op, so the run can be replayed from the log alone."""

    def __init__(self, g):
        self.g = g
        self.ops = []
        self.marks = []     # (frame, label): story beats named by the recipe
        self.window = None  # the frame the scene proper begins (what the detectors look at)
        self.pad = 0        # frames waited before the scene begins: a timing offset, used to avoid a random wild encounter on retry

    def _log(self, provenance, **kw):
        self.ops.append(dict(frame=self.g.frame, prov=provenance, **kw))

    # gameplay input
    def tick(self, n):
        self.g.tick(n)

    def press(self, button, hold=4, wait=6):
        self._log('gameplay', op='press', button=button, hold=hold, wait=wait)
        self.g.press(button, hold, wait)

    def hold(self, button, frames):
        self._log('gameplay', op='hold', button=button, frames=frames)
        self.g.hold(button, frames)

    def mash(self, frames, until=None, every=4, button='a', battles=False):
        """Press a button through whatever is on screen until `until(g)` holds or `frames` pass. The presses are logged one by one.
        With battles=True a battle is played to its end by the existing auto-battle policy (strongest move, refuse switches), every press logged."""
        for i in range(frames // every):
            self.g.tick(every)
            if battles and self.g.in_battle():
                self.play_battle()
                if until is not None and until(self.g):
                    return True
                continue
            if i % 3 == 0:
                self.press(button, 3, 3)
            if until is not None and until(self.g):
                return True
        return False

    def play_battle(self):
        from qa.gb.autobattle import play
        from qa.gb.nav import Navigator
        rec = self

        class _Nav(Navigator):
            def press(self, button, hold=4, wait=6):
                rec.assist_battle()
                rec.press(button, hold, wait)

            def hold(self, button, frames):
                rec.assist_battle()
                rec.hold(button, frames)
        from qa.gb.nav import Softlock
        try:
            play(_Nav(self.g), 40000 if ASSIST else 12000)
        except Softlock:
            self.marks.append((self.g.frame, 'the auto-battle did not finish the battle'))

    def assist_battle(self):
        """TEST-ONLY (--assist): a foe above level 100 cannot be beaten by the test party; leave the foe one hit from fainting and the lead unhurt.
        Each change is a logged injection, so the run replays; faint, victory text, rewards, flags and the scripts after the battle are the game's own."""
        g = self.g
        if not ASSIST or not g.in_battle():
            return
        if not getattr(self, '_assist_marked', False):
            self._assist_marked = True
            self.marks.append((g.frame, 'TEST-ONLY battle assist on: foe kept at 1 HP, lead at full HP'))
        hp = g.rd('wEnemyMonHP') << 8 | g.rd('wEnemyMonHP', 1)
        if hp > 1:
            self.write('wEnemyMonHP', 0, 0)
            self.write('wEnemyMonHP', 1, 1)
        mx = (g.rd('wBattleMonMaxHP'), g.rd('wBattleMonMaxHP', 1))
        cur = (g.rd('wBattleMonHP'), g.rd('wBattleMonHP', 1))
        if (cur[0] << 8 | cur[1]) and cur != mx:
            self.write('wBattleMonHP', mx[0], 0)
            self.write('wBattleMonHP', mx[1], 1)

    def face(self, direction):
        from qa.gb.sweep import set_facing
        self._log('injected', op='face', direction=direction)
        set_facing(self.g, direction)

    # injections
    def write(self, name, value, k=0):
        self._log('injected', op='write', name=name, value=value, k=k)
        self.g.wr(name, value, k)

    def teleport(self, map_name, x, y, settle=120):
        self._log('injected', op='teleport', map=map_name, x=x, y=y, settle=settle)
        from qa.gb.consts import map_ids
        F.teleport(self.g, *map_ids(map_name), x, y, settle=settle)

    def call(self, label, **regs):
        self._log('injected', op='call', label=label, regs=regs)
        self.g.call(label, **regs)

    def event(self, name, on):
        """Set or clear a story event flag by constant name (INJECTED)."""
        self._log('injected', op='event', name=name, on=bool(on))
        _set_event(self.g, name, on)

    def repel(self, steps=250):
        """INJECTED: a Repel in effect, so a visible wild Pokemon that is bumped runs off instead of starting a battle that would spoil a walking scene."""
        self.write('wRepelEffect', steps)

    def setflag(self, n):
        self.call('AdventureFlagAction', bc=1 << 8, de=n)

    def raise_counter(self, i, v):
        self.call('RaiseAdventureCounter', bc=v << 8 | i)

    def set_hour(self, hour):
        self._log('injected', op='hour', hour=hour)
        self.g.wr('wRTCHours', hour)
        self.g.wr('wRTCMinutes', 5)
        self.g.tick(40)

    def script(self, label):
        """INJECTED: point the script engine at `label` (no trigger started it). The tier of a bundle that uses this says so."""
        self._log('injected', op='script', label=label)
        _inject_script(self.g, label)

    def give(self, item):
        """INJECTED: one of `item` received as the game receives an item."""
        self._log('injected', op='give', item=item)
        _give_item(self.g, item)

    def callasm(self, label, bytes_after=()):
        """INJECTED: run a ROM routine (an engine animation or special) as a one-command script, so the scene is traced and plays at game speed."""
        self._log('injected', op='callasm', label=label)
        _callasm(self.g, label)

    def script_bytes(self, name, data):
        """INJECTED: an arbitrary one-shot script (`name` says what it is in the log)."""
        self._log('injected', op='script_bytes', name=name, data=list(data))
        _script_bytes(self.g, list(data))

    def credits(self):
        """INJECTED: the `credits` script command."""
        self._log('injected', op='credits')
        _script_bytes(self.g, [C['credits_command'], C['end_command']])

    def mark(self, label):
        self.marks.append((self.g.frame, label))

    def begin_scene(self, label='scene begins'):
        """Setup (injections, warps, fades) is over: the detectors look at the run from here."""
        if self.pad:
            self.g.tick(self.pad)
        self.window = self.g.frame
        self.mark(label)


def _script_bytes(g, data):
    """Queue a script written into WRAM, run by the map-reentry mechanism on the next frame (as the repository's own cinematic tests do)."""
    buf = g.sym['wStringBuffer5'][1]
    for k, v in enumerate(data):
        g.write(buf + k, v, 1)
    g.wr('wMapReentryScriptBank', 0)
    g.wr('wMapReentryScriptAddress', buf & 0xff)
    g.wr('wMapReentryScriptAddress', buf >> 8, 1)
    g.wr('wMapReentryScriptQueueFlag', 1)


def _callasm(g, label):
    bank, addr = g.sym[label]
    _script_bytes(g, [C['callasm_command'], bank, addr & 0xff, addr >> 8, C['end_command']])


def _give_item(g, item):
    g.wr('wCurItem', C[item])
    g.wr('wItemQuantityChangeBuffer', 1)
    g.call('ReceiveItem', hl=g.sym['wNumItems'][1])


def _inject_script(g, label):
    bank, addr = g.sym[label]
    g.call('CallScript', a=bank, hl=addr)
    g.wr('wScriptMode', C['SCRIPT_READ'])


def _set_event(g, name, on):
    n = C[name]
    byte = g.rd('wEventFlags', n >> 3)
    g.wr('wEventFlags', (byte | 1 << (n & 7)) if on else (byte & ~(1 << (n & 7))) & 0xff, n >> 3)


def apply_op(g, op):
    """Replay one logged op on a Game (the inverse of Recorder's methods)."""
    from qa.gb.consts import map_ids
    from qa.gb.sweep import set_facing
    k = op['op']
    if k == 'press':
        g.press(op['button'], op['hold'], op['wait'])
    elif k == 'hold':
        g.hold(op['button'], op['frames'])
    elif k == 'face':
        set_facing(g, op['direction'])
    elif k == 'write':
        g.wr(op['name'], op['value'], op['k'])
    elif k == 'teleport':
        F.teleport(g, *map_ids(op['map']), op['x'], op['y'], settle=op['settle'])
    elif k == 'call':
        g.call(op['label'], **op['regs'])
    elif k == 'event':
        _set_event(g, op['name'], op['on'])
    elif k == 'script':
        _inject_script(g, op['label'])
    elif k == 'callasm':
        _callasm(g, op['label'])
    elif k == 'script_bytes':
        _script_bytes(g, op['data'])
    elif k == 'credits':
        _script_bytes(g, [C['credits_command'], C['end_command']])
    elif k == 'give':
        _give_item(g, op['item'])
    elif k == 'hour':
        g.wr('wRTCHours', op['hour'])
        g.wr('wRTCMinutes', 5)
        g.tick(40)
    else:
        raise ValueError('unknown op %r' % k)


# ---------------------------------------------------------------- fixtures
def fixture_state(g, rom, name, build, cache):
    """A named starting state (a PyBoy state file), built once per ROM hash by button input, then reloaded."""
    d = os.path.join(cache, sha1(rom)[:12])
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, name + '.state')
    if os.path.isfile(path):
        g.load_state_file(path)
        g.frame = 0
        return 'cached'
    build(g)
    g.dump_state(path)
    g.frame = 0
    return 'built'


def new_game_strong(g, kind='strong'):
    """GAMEPLAY: New Game by input to the bedroom; INJECTED: the strong test party."""
    F.new_game_to_bedroom(g)
    build_strong(g, kind)


def new_game_cup(g):
    new_game_strong(g, 'cup')


def new_game_totodile(g):
    """GAMEPLAY: New Game by button input to the bedroom; INJECTED: a level 10 Totodile given directly."""
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    g.tick(60)


# ---------------------------------------------------------------- tracer
class Tracer:
    """Samples the game every frame: actors (tile, screen position, facing, visibility and whether OAM draws them), the running script's label,
    the camera, the background palettes, the rendered frame's brightness, OAM budget and frame pacing."""

    def __init__(self, g, out_dir, shot_every=6, audio=False):
        self.g, self.out, self.shot_every = g, out_dir, shot_every
        self.audio, self.chunks, self.aud = audio, [], 0
        if audio and not hasattr(g, 'pb'):
            g.audio_pcm(reset=True)    # (SameBoy has been capturing since it was created: start at the scene)
            from qa.gb.sameboy import exec_guard_lib
            self.aud0 = exec_guard_lib().av_audio_count()
        os.makedirs(os.path.join(out_dir, 'frames'), exist_ok=True)
        self.syms = Syms(g)
        self.scene_calls = []
        self.script_labels = []              # (frame, label) each time the script engine moves into another labelled script (PyBoy)
        if hasattr(g, 'pb'):
            def _cmd_hook(_=None):
                sb, sp = g.sym['hScriptBank'][1], g.sym['hScriptPos'][1]
                lab = self.syms.near(g.read(sb), g.read(sp) | g.read(sp + 1) << 8)
                if lab and (not self.script_labels or self.script_labels[-1][1] != lab) and len(self.script_labels) < 6000:
                    self.script_labels.append((g.frame, lab))
            g.hook('RunScriptCommand', _cmd_hook)
            # and note when the engine routine behind each scene command runs
            from .stage import scene_routines
            for name in sorted(set(scene_routines().values())):
                if name in g.sym:
                    g.hook(name, lambda _=None, n=name: self.scene_calls.append((g.frame, n)))
        self.sprites = sprite_names()
        self.rows = []
        self.shots = {}
        self.last_vbl = g.rd('hVBlankCounter')
        self.mo_base = g.sym['wMapObjects'][1]
        self.prev_mo = None
        self.struct_base = g.sym['wPlayerStruct'][1]
        # A hybrid (OBJ16) ROM changes the OBJ size per frame with the OAM push, so the shadow OAM measured against the live
        # LCDC size mixes two frames (a 12-per-line "violation" and a missing player on the frame the size flips).
        # What the PPU draws is the hardware OAM; the default ROM keeps the shadow, as before.
        self.hybrid = 'hOBJ16' in g.sym
        self.oam_base = 0xfe00 if self.hybrid else g.sym['wShadowOAM'][1]
        self.lay = {k: C[k] for k in ('OBJECT_LENGTH', 'NUM_OBJECT_STRUCTS', 'OBJECT_SPRITE', 'OBJECT_MAP_OBJECT_INDEX', 'OBJECT_MAP_X', 'OBJECT_MAP_Y',
                                      'OBJECT_FACING', 'OBJECT_FLAGS1', 'OBJECT_FLAGS2', 'INVISIBLE_F', 'OFF_SCREEN_F', 'OBJECT_SPRITE_X',
                                      'OBJECT_SPRITE_Y', 'OBJECT_SPRITE_X_OFFSET', 'OBJECT_SPRITE_Y_OFFSET', 'OBJECT_PALETTE', 'FOLLOWER_OBJECT', 'MAPOBJECT_LENGTH', 'MAPOBJECT_SPRITE', 'MAPOBJECT_Y_COORD',
                                      'MAPOBJECT_X_COORD', 'MAPOBJECT_OBJECT_STRUCT_ID', 'NUM_OBJECTS')}
        g.frame_hooks.append(self.sample)

    def finish_audio(self):
        """Write audio.wav (48 kHz, 16-bit, stereo) and give each row the sound level of its frame (`rms`, 0-100). Returns the file's details, or None."""
        if not self.audio or not self.rows:
            return None
        import wave
        import numpy as np
        pcm = np.concatenate(self.chunks) if self.chunks else np.zeros((0, 2), np.int16)
        if not hasattr(self.g, 'pb'):
            pcm = self.g.audio_pcm()
        if len(pcm) == 0:
            return None
        path = os.path.join(self.out, 'audio.wav')
        with wave.open(path, 'wb') as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(48000)
            w.writeframes(pcm.astype('<i2').tobytes())
        prev = 0
        for r in self.rows:
            a = min(r.get('aud', prev), len(pcm))
            seg = pcm[prev:a]
            r['rms'] = int(min(100, 100 * float(np.sqrt(np.mean(seg.astype(np.float64) ** 2))) / 12000)) if len(seg) else 0
            prev = a
        return dict(file='audio.wav', rate=48000, seconds=round(len(pcm) / 48000, 2), samples=int(len(pcm)))

    def close(self):
        if self.sample in self.g.frame_hooks:
            self.g.frame_hooks.remove(self.sample)

    def _oam(self):
        g = self.g
        out = []
        for i in range(40):
            y, x = g.read(self.oam_base + 4 * i), g.read(self.oam_base + 4 * i + 1)
            if 0 < y < 160 and 0 < x < 168:
                out.append((x - 8, y - 16))
        return out

    def actors(self, oam):
        g, L = self.g, self.lay
        out = []
        for i in range(L['NUM_OBJECT_STRUCTS']):
            a = self.struct_base + i * L['OBJECT_LENGTH']
            sprite = g.read(a + L['OBJECT_SPRITE'], 1)
            if not sprite:
                continue
            moi = g.read(a + L['OBJECT_MAP_OBJECT_INDEX'], 1)
            f1, f2 = g.read(a + L['OBJECT_FLAGS1'], 1), g.read(a + L['OBJECT_FLAGS2'], 1)
            px = (g.read(a + L['OBJECT_SPRITE_X'], 1) + g.read(a + L['OBJECT_SPRITE_X_OFFSET'], 1) + g.rd('wPlayerBGMapOffsetX')) & 0xff
            py = (g.read(a + L['OBJECT_SPRITE_Y'], 1) + g.read(a + L['OBJECT_SPRITE_Y_OFFSET'], 1) + g.rd('wPlayerBGMapOffsetY')) & 0xff
            invisible = bool(f1 >> L['INVISIBLE_F'] & 1)
            off = bool(f2 >> L['OFF_SCREEN_F'] & 1)
            on_screen = -16 < px < 160 and -16 < py < 144
            drawn = any(abs(ox - px) < 8 and abs(oy - py) < 8 for ox, oy in oam)
            if invisible:
                vis = 'hidden'
            elif off or not on_screen:
                vis = 'off-screen'
            elif not drawn:
                vis = 'not drawn'
            else:
                vis = 'visible'
            # moi 255 (UNASSOCIATED_OBJECT) and 254 (TEMP_OBJECT) are engine effects: emote bubbles, the grass rustle, dust
            pal = g.read(a + L['OBJECT_PALETTE'], 1) & 7
            role = 'player' if i == 0 else 'follower' if moi == L['FOLLOWER_OBJECT'] else 'effect' if moi >= 254 else 'npc'
            out.append(dict(pal=pal, white=self.pal_white(pal), s=i, moi=moi, spr=self.sprites.get(sprite, str(sprite)), role=role, tx=g.read(a + L['OBJECT_MAP_X'], 1) - 4,
                            ty=g.read(a + L['OBJECT_MAP_Y'], 1) - 4, px=px, py=py, face=g.read(a + L['OBJECT_FACING'], 1), vis=vis))
        return out

    def map_objects(self):
        """{index: [sprite name, tile x, tile y, struct id]} for the map's objects, on screen or not (a moved object shows here even when its
        struct doesn't exist). Returned as the previous list when unchanged, to keep traces small."""
        g, L = self.g, self.lay
        mo = {}
        for i in range(1, L['NUM_OBJECTS']):
            a = self.mo_base + i * L['MAPOBJECT_LENGTH']
            sprite = g.read(a + L['MAPOBJECT_SPRITE'], 1)
            if sprite:
                mo[i] = [self.sprites.get(sprite, str(sprite)), g.read(a + L['MAPOBJECT_X_COORD'], 1) - 4, g.read(a + L['MAPOBJECT_Y_COORD'], 1) - 4,
                         g.read(a + L['MAPOBJECT_OBJECT_STRUCT_ID'], 1)]
        if mo == self.prev_mo:
            return None
        self.prev_mo = mo
        return mo

    def pal_white(self, idx):
        """Mean brightness (0-31) of an object palette's three visible colors in the palette now on screen (wOBPals2): 31 is white."""
        g = self.g
        base = idx * 8
        total = 0
        for c in (1, 2, 3):
            lo, hi = g.rd('wOBPals2', base + 2 * c), g.rd('wOBPals2', base + 2 * c + 1)
            v = lo | hi << 8
            total += ((v & 31) + (v >> 5 & 31) + (v >> 10 & 31)) / 3
        return round(total / 3, 1)

    def script_label(self):
        g = self.g
        if not g.rd('wScriptRunning'):
            return None
        pos = g.rd('hScriptPos') | g.rd('hScriptPos', 1) << 8
        return self.syms.near(g.rd('hScriptBank'), pos)

    def sample(self, g):
        img = frame_image(g)
        lum = list(img.convert('L').resize((8, 8)).getdata())
        mean = sum(lum) / 64
        oam = self._oam()
        vbl = g.rd('hVBlankCounter')
        lag = ((vbl - self.last_vbl) & 0xff) > 1
        self.last_vbl = vbl
        pal = hashlib.md5(bytes(g.rd('wBGPals2', i) for i in range(SAMPLE_BYTES))).hexdigest()[:8]
        opal = hashlib.md5(bytes(g.rd('wOBPals2', i) for i in range(64))).hexdigest()[:8]
        n_oam, per_line = len(oam), 0
        try:
            n_oam, per_line = oam_budget(g, hardware=self.hybrid)
        except Exception:
            pass
        # sprites drawn over an open text box: the box is found in the picture (its black frame line across the screen at y 96-101), because
        # the overworld draws it on the background layer as well as the window
        px = img.convert('L')
        box = (any(sum(1 for x in range(8, 152, 4) if px.getpixel((x, y)) < 60) >= 0.8 * 36 for y in range(96, 102))
               and sum(1 for x in range(12, 148, 4) if px.getpixel((x, 103)) > 200) >= 0.7 * 34)   # and a white interior just under it: a dark scene's dark row is not a box
        over = sum(1 for _, oy in oam if box and oy + 8 > 96 and oy < 144)
        wy = 96 if box else 255
        row = dict(wy=wy, over=over, opal=opal, f=g.frame, map=(g.rd('wMapGroup'), g.rd('wMapNumber')), xy=(g.rd('wXCoord'), g.rd('wYCoord')), script=self.script_label(),
                   running=bool(g.rd('wScriptRunning')), scx=g.read(0xff43), scy=g.read(0xff42), bgx=g.rd('wPlayerBGMapOffsetX'),
                   bgy=g.rd('wPlayerBGMapOffsetY'), pal=pal, lum=round(mean, 1), spr=n_oam, line=per_line, lag=lag,
                   battle=bool(g.rd('wBattleMode')), music=g.rd('wMusicID'), cin=g.rd('wCinematicFlags'), weather=g.rd('wCurWeather'), actors=self.actors(oam), mo=self.map_objects())
        if self.audio:
            if hasattr(g, 'pb'):
                pcm = g.frame_pcm()
                self.chunks.append(pcm.copy())
                self.aud += len(pcm)
            else:
                from qa.gb.sameboy import exec_guard_lib
                self.aud = exec_guard_lib().av_audio_count() - self.aud0
            row['aud'] = self.aud
        self.rows.append(row)
        prev = self.rows[-2] if len(self.rows) > 1 else None
        key = (prev is None or row['f'] % self.shot_every == 0 or row['script'] != prev['script']
               or abs(row['lum'] - prev['lum']) > 12 or row['pal'] != prev['pal'])
        if key:
            name = 'f%06d.png' % row['f']
            img.convert('RGB').save(os.path.join(self.out, 'frames', name))
            self.shots[row['f']] = name


# ---------------------------------------------------------------- run
def run_recipe(recipe, rom, out_dir, cache, shot_every=6, ops=None, attempts=6, backend='pyboy', model='CGB-E', start='state', audio=False):
    """Run one recipe (or replay `ops`) and write the bundle's raw data: trace.json, ops.json and frames/. Returns (bundle, rows).

    Walking scenes can be spoiled by a visible wild Pokemon walking into the player. A recipe that expects no battle is retried with a timing
    offset (`pad` frames before the scene begins, recorded in the bundle) until a run has none, so the bundle always shows the scene itself."""
    os.makedirs(out_dir, exist_ok=True)
    tries = 1 if ops is not None else recipe.get('attempts', attempts)
    for attempt in range(tries):
        pad = 0 if attempt == 0 else 7 + 13 * attempt
        t0 = time.time()
        g, started = start_game(backend, rom, out_dir, cache, model, start, audio, recipe.get('party'))
        for f in os.listdir(os.path.join(out_dir, 'frames')) if os.path.isdir(os.path.join(out_dir, 'frames')) else []:
            os.unlink(os.path.join(out_dir, 'frames', f))
        tr = Tracer(g, out_dir, shot_every, audio=audio)
        rec = Recorder(g)
        rec.pad = pad
        if ops is None:
            recipe['run'](rec)
        else:
            for op in ops:
                while g.frame < op['frame']:
                    g.tick(1)
                apply_op(g, op)
                rec.ops.append(op)
            end = max([op['frame'] for op in ops] + [0])
            while g.frame < recipe.get('replay_frames', end + 30):
                g.tick(1)
        tr.close()
        audio_info = tr.finish_audio()
        window = rec.window if rec.window is not None else 0
        battled = any(r['battle'] for r in tr.rows if r['f'] >= window)
        if ops is None and battled and not recipe.get('battle_ok') and attempt + 1 < tries:
            g.close()
            continue
        if ops is None and recipe.get('accept') and not recipe['accept'](tr.rows, window) and attempt + 1 < tries:
            g.close()
            continue
        break
    bundle = dict(id=recipe['id'], title=recipe['title'], rom=os.path.basename(rom), rom_sha1=sha1(rom), sym_sha1=sha1(rom[:-4] + '.sym'),
                  git=git_info(), backend=backend, emulator_model=('PyBoy (not cycle-exact; CGB)' if backend == 'pyboy' else 'SameBoy %s (accuracy reference; still an emulator)' % model),
                  seed=getattr(g, 'seed', 1), fixture=recipe['fixture'], fixture_start=started, audio=audio_info, frames=g.frame, wall_seconds=round(time.time() - t0, 1), marks=rec.marks, window=window,
                  attempts=attempt + 1, timing_offset=pad, unexpected_battle=bool(battled and not recipe.get('battle_ok')),
                  injected=[o for o in rec.ops if o['prov'] == 'injected'], gameplay_inputs=sum(1 for o in rec.ops if o['prov'] == 'gameplay'),
                  staged=recipe.get('staged', True), map=recipe.get('map'), source=recipe.get('source', []),
                  shot_every=shot_every, shots=tr.shots, created=time.strftime('%Y-%m-%dT%H:%M:%S'))
    if hasattr(g, 'pb'):
        bundle['scene_calls'] = tr.scene_calls
        bundle['script_labels'] = tr.script_labels
    if recipe.get('plan'):
        from . import stage
        bundle['staging'] = stage.validate(recipe['plan'], bundle, tr.rows)
    json.dump(rec.ops, open(os.path.join(out_dir, 'ops.json'), 'w'))
    json.dump(dict(bundle=bundle, rows=tr.rows), open(os.path.join(out_dir, 'trace.json'), 'w'), separators=(',', ':'))
    g.close()
    return bundle, tr.rows
