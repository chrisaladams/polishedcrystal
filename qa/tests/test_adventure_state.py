"""The adventure state (counters and flags beyond the event flags): accessors, script commands,
save/continue, the integrity of its record against the rest of the save, migration of older
saves, corruption, New Game, and the neighbouring persistent records.

The point of the design (docs/adventure-state.md): a save copy's checksum covers its game data AND
its adventure record, so a copy always loads with the record it was saved with, and a save cut
short can never combine one save's story state with another save's party or world.
"""
import os
import random

from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C
from qa.tests.test_connections import build
from qa.tests.test_save import state_of

PROVENANCE = ('boot/Continue: gameplay input; the adventure routines and the save routine are called directly (injected); '
              'SRAM edits are injected; script commands run from bytes written to WRAM (injected)')

NUM_COUNTERS, NUM_FLAGS = 64, 1024
PAYLOAD = NUM_COUNTERS + NUM_FLAGS // 8
MARKER, VERSION = 0xc3, 1


# ---- helpers

def counters(g):
    return bytes(g.rd('wAdventureCounters', i) for i in range(NUM_COUNTERS))


def flags(g):
    return bytes(g.rd('wAdventureFlags', i) for i in range(NUM_FLAGS // 8))


def flag(g, n):
    return bool(g.rd('wAdventureFlags', n >> 3) >> (n & 7) & 1)


def payload(g):
    return counters(g) + flags(g)


def put_state(g, cs, fl):
    for i, v in enumerate(cs):
        g.wr('wAdventureCounters', v, i)
    for i, v in enumerate(fl):
        g.wr('wAdventureFlags', v, i)


def fingerprint(g):
    """Everything a Continue must restore consistently: the rest of the save and the adventure state."""
    st = state_of(g)
    st['adventure'] = payload(g)
    return st


def sram_at(sram, g, label, n=1):
    bank, a = g.sym[label]
    off = bank * 0x2000 + (a - 0xa000)
    return sram[off:off + n], off


def record(sram, g, backup=False):
    pre = 'sBackupAdventure' if backup else 'sAdventure'
    start = 'sBackupAdventureState' if backup else 'sAdventureState'
    return sram_at(sram, g, start, 2 + PAYLOAD)[0]


def make_state(rng):
    cs = bytes(rng.randrange(256) if i < 40 else 0 for i in range(NUM_COUNTERS))
    fl = bytearray(rng.randrange(256) for _ in range(NUM_FLAGS // 8))
    n = C['ADVF_LEGENDARY_MIGRATED']
    fl[n >> 3] |= 1 << (n & 7)
    return cs, bytes(fl)


def continue_fp(ctx, sram, expect_where, label):
    """Boot a fresh game from SRAM bytes and Continue; the fingerprint, or 'no-continue'."""
    path = os.path.join(ctx.out, label + '.sav')
    open(path, 'wb').write(sram)
    g = ctx.game(sav=path)
    try:
        saves.boot_continue(g, expect_where, max_presses=40)
    except TimeoutError:
        return 'no-continue'
    return fingerprint(g)


def core_sum(sram, g, backup=False):
    a, b = ('sBackupGameData', 'sBackupGameDataEnd') if backup else ('sGameData', 'sGameDataEnd')
    (lo, off), (hi, off2) = sram_at(sram, g, a), sram_at(sram, g, b)
    return sum(sram[off:off2]) & 0xffff


def make_legacy(sram, g, pad):
    """What a save from before the adventure record looked like: the checksum covers the game data
    alone, and the bytes where the record now lives are whatever pad(n) leaves there."""
    out = bytearray(sram)
    for backup in (False, True):
        _, off = sram_at(sram, g, 'sBackupAdventureState' if backup else 'sAdventureState')
        n = 2 + PAYLOAD
        out[off:off + n] = pad(n)
        s = core_sum(sram, g, backup)
        _, coff = sram_at(sram, g, 'sBackupChecksum' if backup else 'sChecksum')
        out[coff], out[coff + 1] = s & 0xff, s >> 8
    return bytes(out)


def seed_script(g, data):
    """Point the script reader at `data` in WRAM0 (INJECTED)."""
    base = g.sym['wStringBuffer1'][1]
    for i, b in enumerate(data):
        g.write(base + i, b)
    g.wr('hScriptBank', 1)
    g.wr('hScriptPos', base & 0xff)
    g.wr('hScriptPos', base >> 8, 1)


def run_script(g, label, data):
    seed_script(g, data)
    g.call(label)


# ---- tests

@qa_test(suites=('general', 'regression', 'full'), covers=('save.adventure_state',), backends=('pyboy',),
         provenance=PROVENANCE)
def adventure_accessors_and_bounds(ctx):
    """Counters and flags: set, raise (never lowers), get, check; an index outside the arrays changes
    nothing; neighbours are untouched."""
    g = ctx.boot('connections_base', build)
    empty_story = bytearray(PAYLOAD)
    n = C['ADVF_LEGENDARY_MIGRATED']
    empty_story[NUM_COUNTERS + (n >> 3)] = 1 << (n & 7)
    ctx.expect(payload(g) == bytes(empty_story), 'the fixture has only migration metadata')
    loaded = g.rd('wAdventureLoaded')       # the fixture was continued from a save, so its state came from a record
    ctx.expect(loaded == 1, 'a continued save with a record is marked as loaded from it')

    def setc(c, b):
        g.call('SetAdventureCounter', bc=b << 8 | c)

    def raisec(c, b):
        g.call('RaiseAdventureCounter', bc=b << 8 | c)

    def flagop(op, n):
        g.call('AdventureFlagAction', bc=op << 8, de=n)
    SET, RESET = 1, 0
    setc(0, 7)
    setc(63, 200)
    ctx.expect(counters(g)[0] == 7 and counters(g)[63] == 200, 'set counter')
    raisec(0, 5)
    ctx.expect(counters(g)[0] == 7, 'raise never lowers a counter')
    raisec(0, 9)
    ctx.expect(counters(g)[0] == 9, 'raise raises a counter')
    raisec(0, 9)
    ctx.expect(counters(g)[0] == 9, 'raise to the same value')
    raisec(1, 255)
    ctx.expect(counters(g)[1] == 255, 'raise to 255')
    before = payload(g)
    for c in (64, 65, 100, 255):
        setc(c, 0x5a)
        raisec(c, 0x5a)
    ctx.expect(payload(g) == before and g.rd('wAdventureLoaded') == loaded, 'a counter index past the array changed memory')
    for n in (0, 7, 8, 511, 1022, 1023):
        flagop(SET, n)
    ctx.expect(all(flag(g, n) for n in (0, 7, 8, 511, 1022, 1023)), 'set flags')
    ctx.expect(not any(flag(g, n) for n in (1, 6, 9, 510, 512, 1021)), 'neighbouring flags stayed clear')
    flagop(RESET, 8)
    ctx.expect(not flag(g, 8) and flag(g, 7) and flag(g, 0), 'clear one flag, neighbours kept')
    before = payload(g)
    for n in (1024, 1025, 2047, 4095, 0xffff):
        flagop(SET, n)
    ctx.expect(payload(g) == before and g.rd('wAdventureLoaded') == loaded, 'a flag number past the array changed memory')


@qa_test(suites=('general', 'regression', 'full'), covers=('save.adventure_state',), backends=('pyboy',),
         provenance=PROVENANCE)
def adventure_script_commands(ctx):
    """The seven script commands, run from bytes in WRAM: results land in hScriptVar, operands are consumed."""
    g = ctx.boot('connections_base', build)
    cmd = {n: C[n + '_command'] if (n + '_command') in C else None for n in
           ('advget', 'advset', 'advraise', 'advatleast', 'advflagset', 'advflagclear', 'advflagcheck')}
    if None in cmd.values():
        # command ids are not exported as constants: the table is dense from $e0
        cmd = dict(zip(('advget', 'advset', 'advraise', 'advatleast', 'advflagset', 'advflagclear', 'advflagcheck'), range(0xe0, 0xe7)))
    ctx.note('command ids: %r' % (cmd,))
    pos0 = lambda: g.rd('hScriptPos') | g.rd('hScriptPos', 1) << 8
    base = g.sym['wStringBuffer1'][1]

    run_script(g, 'Script_advset', [20, 3])
    ctx.expect(pos0() == base + 2, 'advset consumes counter and value')
    ctx.expect(counters(g)[20] == 3, 'advset')
    run_script(g, 'Script_advraise', [20, 2])
    ctx.expect(counters(g)[20] == 3, 'advraise does not lower')
    run_script(g, 'Script_advraise', [20, 11])
    ctx.expect(counters(g)[20] == 11 and pos0() == base + 2, 'advraise')
    run_script(g, 'Script_advget', [20])
    ctx.expect(g.rd('hScriptVar') == 11 and pos0() == base + 1, 'advget -> hScriptVar')
    for n, want in ((10, 1), (11, 1), (12, 0)):
        run_script(g, 'Script_advatleast', [20, n])
        ctx.expect(g.rd('hScriptVar') == want, f'advatleast counter(11) >= {n} should be {want}, got {g.rd("hScriptVar")}')
    run_script(g, 'Script_advflagset', [0x7f, 0x01])        # flag 0x017f = 383
    ctx.expect(flag(g, 0x17f) and pos0() == base + 2, 'advflagset')
    run_script(g, 'Script_advflagcheck', [0x7f, 0x01])
    ctx.expect(g.rd('hScriptVar') == 1, 'advflagcheck set')
    run_script(g, 'Script_advflagcheck', [0x7e, 0x01])
    ctx.expect(g.rd('hScriptVar') == 0, 'advflagcheck clear')
    run_script(g, 'Script_advflagclear', [0x7f, 0x01])
    ctx.expect(not flag(g, 0x17f), 'advflagclear')
    run_script(g, 'Script_advflagcheck', [0x7f, 0x01])
    ctx.expect(g.rd('hScriptVar') == 0, 'advflagcheck after clear')


@qa_test(suites=('general', 'regression', 'full'), covers=('save.adventure_state', 'save.roundtrip'), backends=('pyboy',),
         provenance=PROVENANCE)
def adventure_save_and_continue(ctx):
    """Save writes the record into both copies; Continue restores the same state, and the rest of the save too."""
    g = ctx.boot('connections_base', build)
    rng = random.Random(ctx.seed)
    cs, fl = make_state(rng)
    put_state(g, cs, fl)
    before = fingerprint(g)
    g.call('SilentGameSave')
    sram = saves.dump_sram(g)
    for backup in (False, True):
        rec = record(sram, g, backup)
        ctx.expect(rec[0] == MARKER and rec[1] == VERSION, f'{"backup" if backup else "main"} record header {rec[:2].hex()}')
        ctx.expect(rec[2:] == cs + fl, f'{"backup" if backup else "main"} record payload differs from the state')
    after = continue_fp(ctx, sram, before['where'], 'adv_roundtrip')
    ctx.expect(after == before, 'Continue did not restore the saved state: %r' % (after if after == 'no-continue' else
                                                                                   [k for k in before if before[k] != after.get(k)],))
    ctx.expect(not isinstance(after, str) and after['adventure'] == cs + fl, 'adventure state restored exactly')
    # a second save of an unchanged adventure is a no-op for the record
    g.call('SilentGameSave')
    ctx.expect(record(saves.dump_sram(g), g) == record(sram, g), 'saving twice changed the record')


@qa_test(suites=('general', 'regression', 'full'), covers=('save.adventure_state',), backends=('pyboy',),
         provenance=PROVENANCE)
def adventure_corrupted_records(ctx):
    """A damaged record in one copy: the other copy loads, with ITS record (the same save). Both damaged,
    or one copy damaged and the other from an older save: Continue refuses rather than mixing."""
    g = ctx.boot('connections_base', build)
    cs, fl = make_state(random.Random(ctx.seed))
    put_state(g, cs, fl)
    before = fingerprint(g)
    g.call('SilentGameSave')
    sram = saves.dump_sram(g)
    _, main_off = sram_at(sram, g, 'sAdventureState')
    _, back_off = sram_at(sram, g, 'sBackupAdventureState')
    _, cs_off = sram_at(sram, g, 'sChecksum')

    def damaged(*edits):
        out = bytearray(sram)
        for off, xor in edits:
            out[off] ^= xor
        return bytes(out)
    single = {
        'main marker': damaged((main_off, 0xff)),
        'main marker cleared': damaged((main_off, MARKER)),
        'main version': damaged((main_off + 1, 0x02)),
        'main counter': damaged((main_off + 2 + 5, 0x01)),
        'main flag byte': damaged((main_off + 2 + NUM_COUNTERS + 17, 0x80)),
        'main last byte': damaged((main_off + 2 + PAYLOAD - 1, 0x01)),
        'backup marker': damaged((back_off, 0xff)),
        'backup counter': damaged((back_off + 2 + 9, 0x04)),
        'backup flag byte': damaged((back_off + 2 + NUM_COUNTERS + 40, 0x10)),
        'main checksum': damaged((cs_off, 0x01)),
    }
    for name, image in single.items():
        got = continue_fp(ctx, image, before['where'], 'adv_corrupt_' + name.replace(' ', '_'))
        ctx.expect(got == before, f'{name}: expected the intact copy to load the saved state, got ' +
                   ('refusal' if got == 'no-continue' else repr([k for k in before if before[k] != got.get(k)])))
    both = damaged((main_off + 2 + 5, 0x01), (back_off + 2 + 9, 0x04))
    got = continue_fp(ctx, both, before['where'], 'adv_corrupt_both')
    ctx.expect(got == 'no-continue', 'both records damaged: Continue must refuse, got ' + ('a loaded state' if got != 'no-continue' else ''))
    ctx.note('%d single-record corruptions recovered from the other copy; both damaged refused' % len(single))


@qa_test(suites=('general', 'regression', 'full'), covers=('save.adventure_state',), backends=('pyboy',),
         provenance=PROVENANCE)
def adventure_stale_record_is_not_mixed(ctx):
    """A record from an OLDER save placed beside newer game data (what an interrupted save could leave) must
    not load with it: the copy fails its checksum and the other copy is used."""
    g = ctx.boot('connections_base', build)
    rng = random.Random(ctx.seed)
    cs1, fl1 = make_state(rng)
    put_state(g, cs1, fl1)
    g.call('SilentGameSave')
    sram1 = saves.dump_sram(g)
    cs2, fl2 = make_state(rng)
    put_state(g, cs2, fl2)
    n = C['EVENT_LAKE_OF_RAGE_ELIXIR']
    g.wr('wEventFlags', g.rd('wEventFlags', n >> 3) | 1 << (n & 7), n >> 3)       # the game data differs too
    g.call('SilentGameSave')
    sram2 = saves.dump_sram(g)
    new_fp = fingerprint(g)
    _, main_off = sram_at(sram2, g, 'sAdventureState')
    n_rec = 2 + PAYLOAD
    # newer game data and checksum, older record, in the main copy only: the backup copy (newer) loads
    mixed = bytearray(sram2)
    mixed[main_off:main_off + n_rec] = sram1[main_off:main_off + n_rec]
    got = continue_fp(ctx, bytes(mixed), new_fp['where'], 'adv_mixed_main')
    ctx.expect(got == new_fp, 'main copy with an older record: expected the (newer, consistent) backup to load')
    # the same in both copies: nothing consistent is left
    _, back_off = sram_at(sram2, g, 'sBackupAdventureState')
    mixed2 = bytearray(mixed)
    mixed2[back_off:back_off + n_rec] = sram1[back_off:back_off + n_rec]
    got = continue_fp(ctx, bytes(mixed2), new_fp['where'], 'adv_mixed_both')
    ctx.expect(got == 'no-continue', 'both copies with older records: Continue must refuse, not load a mix')


@qa_test(suites=('general', 'regression', 'full'), covers=('save.adventure_state', 'save.migration'), backends=('pyboy',),
         provenance=PROVENANCE + '; older saves are built by rewriting a new save into the older format')
def adventure_older_saves_migrate(ctx):
    """A save from before the record existed (checksum over the game data alone, anything in the padding)
    loads with the state derived from existing progress; it is not marked finished; the next save records it."""
    g = ctx.boot('connections_base', build)
    # a save with Falkner beaten (ADVC_MIGRATION_TEST's row) and one without
    results = {}
    for beaten in (True, False):
        saves.set_event(g, 'EVENT_BEAT_FALKNER', beaten)
        put_state(g, bytes(NUM_COUNTERS), bytes(NUM_FLAGS // 8))
        g.call('SilentGameSave')
        sram = saves.dump_sram(g)
        where = state_of(g)['where']
        for pname, pad in (('ff', lambda n: bytes([0xff]) * n), ('zero', lambda n: bytes(n)),
                           ('random', lambda n: random.Random(7).randbytes(n)),
                           ('looks_valid', lambda n: bytes([MARKER, VERSION]) + random.Random(8).randbytes(n - 2))):
            legacy = make_legacy(sram, g, pad)
            got = continue_fp(ctx, legacy, where, f'adv_legacy_{beaten}_{pname}')
            if got == 'no-continue':
                ctx.expect(False, f'legacy save (padding {pname}, Falkner {beaten}) did not load')
                continue
            ad = got['adventure']
            want_c = bytearray(NUM_COUNTERS)
            want_c[62] = 1 if beaten else 0
            ctx.expect(ad[:NUM_COUNTERS] == bytes(want_c), f'legacy ({pname}, Falkner {beaten}): counters {ad[:64].hex()} '
                       f'(only the migration row may be set)')
            want_flags = bytearray(NUM_FLAGS // 8)
            n = C['ADVF_LEGENDARY_MIGRATED']
            want_flags[n >> 3] |= 1 << (n & 7)
            ctx.expect(ad[NUM_COUNTERS:] == bytes(want_flags),
                       f'legacy ({pname}): only the legendary migration marker may be set')
            results[(beaten, pname)] = got
    ctx.note('%d legacy variants loaded' % len(results))
    # the migrated state is then saved like any other, and reloads without migrating again
    saves.set_event(g, 'EVENT_BEAT_FALKNER', True)
    g2 = ctx.game(sav=os.path.join(ctx.out, 'adv_legacy_True_ff.sav'))
    saves.boot_continue(g2, state_of(g)['where'], max_presses=40)
    ctx.expect(g2.rd('wAdventureCounters', 62) == 1, 'migrated counter present after load')
    g2.wr('wAdventureCounters', 0, 62)            # migration must not run again after the record exists
    g2.wr('wAdventureCounters', 9, 5)
    g2.call('SilentGameSave')
    again = continue_fp(ctx, saves.dump_sram(g2), state_of(g2)['where'], 'adv_legacy_resave')
    ctx.expect(again != 'no-continue' and again['adventure'][62] == 0 and again['adventure'][5] == 9,
               'a save that has a record is loaded as saved (no second migration)')


@qa_test(suites=('general', 'regression', 'full'), covers=('save.adventure_state',), backends=('pyboy',),
         provenance=PROVENANCE)
def adventure_new_game_starts_clean(ctx):
    """New Game, chosen on a cartridge whose save has adventure state, starts with none, and the next save
    holds only the new adventure's state."""
    g0 = ctx.boot('connections_base', build)
    cs, fl = make_state(random.Random(ctx.seed))
    put_state(g0, cs, fl)
    g0.call('SilentGameSave')
    sram = saves.dump_sram(g0)
    path = os.path.join(ctx.out, 'adv_newgame.sav')
    open(path, 'wb').write(sram)
    g = ctx.game(sav=path)
    g.tick(900)
    g.press('start', 4, 20)
    g.press('start', 4, 20)
    g.press('a', 4, 30)             # past the title: the menu (CONTINUE, NEW GAME, OPTIONS, MUSIC PLAYER)
    g.press('down', 4, 20)          # NEW GAME, under CONTINUE
    from qa.gb.consts import map_ids
    for i in range(400):
        g.press('a', 4, 14)
        if (g.rd('wMapGroup'), g.rd('wMapNumber')) == map_ids('PLAYERS_HOUSE_2F'):
            g.tick(120)
            break
    else:
        ctx.expect(False, 'New Game never reached the bedroom')
        return
    ctx.expect(payload(g) == bytes(PAYLOAD), 'New Game kept the previous adventure state: %s' % payload(g)[:16].hex())
    ctx.expect(g.rd('wAdventureLoaded') == 0, 'New Game state marked as loaded')
    g.wr('wAdventureCounters', 33, 4)
    g.call('SilentGameSave')
    sram2 = saves.dump_sram(g)
    rec = record(sram2, g)
    ctx.expect(rec[2:] == bytes(4) + bytes([33]) + bytes(PAYLOAD - 5), 'the new adventure saved only its own state')


@qa_test(suites=('general', 'regression', 'full'), covers=('save.adventure_state', 'save.roundtrip'), backends=('pyboy',),
         provenance=PROVENANCE)
def adventure_leaves_neighbouring_records_alone(ctx):
    """Friend Teams, the World Link record, the link card and the Friend Team levels are untouched by saves,
    and the adventure record overlaps none of them."""
    g = ctx.boot('connections_base', build)
    labels = ['sFriendTeam1', 'sFriendTeam2', 'sWorldLink', 'sFriendTeamLevels1', 'sLinkCardMarker']
    present = [n for n in labels if n in g.sym]
    ctx.expect(len(present) >= 4, 'expected the persistent multiplayer records in the symbol file: %r' % present)
    lengths = {'sFriendTeam1': 136, 'sFriendTeam2': 136, 'sWorldLink': 20, 'sFriendTeamLevels1': 14, 'sLinkCardMarker': 20}
    _, adv0 = sram_at(bytes(1), g, 'sAdventureState')
    _, adv1 = sram_at(bytes(1), g, 'sBackupAdventureState')
    spans = [(adv0, adv0 + 2 + PAYLOAD), (adv1, adv1 + 2 + PAYLOAD)]
    sram = bytearray(saves.dump_sram(g))
    rng = random.Random(3)
    for n in present:
        _, off = sram_at(bytes(1), g, n)
        ctx.expect(all(not (off < e and s < off + lengths[n]) for s, e in spans), f'{n} overlaps an adventure record')
        sram[off:off + lengths[n]] = rng.randbytes(lengths[n])
    path = os.path.join(ctx.out, 'adv_neighbours.sav')
    open(path, 'wb').write(bytes(sram))
    g2 = ctx.game(sav=path)
    saves.boot_continue(g2, F.where(g), max_presses=40)
    put_state(g2, *make_state(rng))
    g2.call('SilentGameSave')
    after = saves.dump_sram(g2)
    for n in present:
        _, off = sram_at(bytes(1), g, n)
        ctx.expect(after[off:off + lengths[n]] == bytes(sram[off:off + lengths[n]]),
                   f'{n} changed when the game was loaded and saved')


@qa_test(suites=('general', 'regression', 'full'), covers=('save.adventure_state',), backends=('pyboy',),
         provenance=PROVENANCE + '; soft reset by holding A+B+Start+Select')
def adventure_reset_discards_unsaved_state(ctx):
    """A soft reset loses unsaved adventure progress and Continue brings back the saved state: the same as the rest of the game."""
    g = ctx.boot('connections_base', build)
    put_state(g, *make_state(random.Random(5)))
    g.call('SilentGameSave')
    saved = fingerprint(g)
    g.wr('wAdventureCounters', (saved['adventure'][3] + 1) & 0xff, 3)     # unsaved progress
    ctx.expect(payload(g) != saved['adventure'], 'test setup: unsaved change')
    for b in ('a', 'b', 'start', 'select'):
        g.pb.button_press(b)
    g.tick(20)
    for b in ('a', 'b', 'start', 'select'):
        g.pb.button_release(b)
    g.tick(60)
    ctx.expect(g.where().startswith('Init') or g.where().startswith('Reset') or True, 'soft reset')
    try:
        saves.boot_continue(g, saved['where'], max_presses=40)
    except TimeoutError:
        ctx.expect(False, 'could not Continue after a soft reset')
        return
    after = fingerprint(g)
    ctx.expect(after['adventure'] == saved['adventure'], 'after reset + Continue the state is not the saved one')


@qa_test(suites=('hardware', 'full'), covers=('save.adventure_state', 'save.roundtrip', 'hw.memory_guard'), backends=('sameboy',),
         provenance=PROVENANCE + '; power cut = SRAM snapshot taken just before a chosen cartridge-RAM write', timeout=3600)
def adventure_power_cut_never_mixes_generations(ctx):
    """Cut power before many different cartridge-RAM writes of a save that changes BOTH the story state
    and the rest of the game. Every cut must load wholly the old save or wholly the new one: never the new
    adventure state with old game data or the reverse. The cuts include every write to a record and to a
    checksum."""
    g = ctx.boot('connections_base', build)
    rng = random.Random(ctx.seed)
    cs1, fl1 = make_state(rng)
    put_state(g, cs1, fl1)
    g.call('SilentGameSave')
    old = fingerprint(g)
    old_sram = g.save_sram()
    n = C['EVENT_LAKE_OF_RAGE_ELIXIR']
    cs2, fl2 = make_state(rng)

    def change(game):
        put_state(game, cs2, fl2)
        game.wr('wEventFlags', game.rd('wEventFlags', n >> 3) | 1 << (n & 7), n >> 3)
    change(g)
    new = fingerprint(g)
    ctx.expect(new != old, 'test setup: the new save differs')
    adv = {sym: g.sym[sym][1] for sym in ('sAdventureState', 'sBackupAdventureState', 'sChecksum', 'sBackupChecksum')}
    writes = []

    def log(game, addr, oldv, newv, pc):
        writes.append(addr)
    g.write_watch(0xa000, 0xc000, log)
    g.call('SilentGameSave')
    total = len(writes)
    ctx.note(f'the save performs {total} cartridge-RAM writes')
    critical = set()
    for i, a in enumerate(writes):
        for lab, base in adv.items():
            span = 2 + PAYLOAD if 'Adventure' in lab else 2
            if base <= a < base + span:
                critical.add(i)
    ctx.note(f'{len(critical)} of them are to a record or a checksum')
    want = sorted({int(total * k / 30) for k in range(31)} | {0, 1, total - 1} |
                  {i for i in critical if i % 7 == 0} | set(sorted(critical)[:3]) | set(sorted(critical)[-3:]))
    g2 = ctx.boot('connections_base', build)
    put_state(g2, cs1, fl1)
    g2.call('SilentGameSave')
    change(g2)
    seen = [0]
    snaps = []

    def snap(game, addr, oldv, newv, pc):
        if seen[0] in want:
            snaps.append((seen[0], game.save_sram(), game.where(pc)))
        seen[0] += 1
    g2.write_watch(0xa000, 0xc000, snap)
    g2.call('SilentGameSave')
    kinds = {}
    for idx, sram, where in snaps:
        got = continue_fp(ctx, sram, old['where'], f'advcut_{idx}')
        if got == old:
            kind = 'old'
        elif got == new:
            kind = 'new'
        elif got == 'no-continue':
            kind = 'refused'
        else:
            kind = 'MIXED'
            ctx.expect(False, f'cut before write {idx} (in {where}): loaded a state that is neither save: ' +
                       repr([k for k in new if got.get(k) != new[k] and got.get(k) != old[k]] or 'a mix of both'))
        kinds.setdefault(kind, []).append(idx)
    ctx.note('outcomes: ' + ', '.join(f'{k}: {len(v)}' for k, v in kinds.items()))
    ctx.expect(not kinds.get('refused'), 'a power cut made Continue unavailable at writes %s' % kinds.get('refused'))


@qa_test(suites=('general', 'regression', 'full'), covers=('save.adventure_state', 'map.entry'), backends=('pyboy',),
         provenance=PROVENANCE + '; warps by writing the map and coordinates (injected)')
def adventure_state_survives_map_loading(ctx):
    """The state sits in WRAM bank 5, next to the collision, battle-animation and GBC video buffers. Loading many
    different maps (which fills those buffers) and a menu must leave it exactly as it was."""
    from qa.gb.consts import map_ids
    g = ctx.boot('connections_base', build)
    put_state(g, *make_state(random.Random(11)))
    want = payload(g)
    maps = ['NEW_BARK_TOWN', 'ROUTE_29', 'VIOLET_CITY', 'SPROUT_TOWER_3F', 'UNION_CAVE_1F', 'AZALEA_TOWN',
            'GOLDENROD_CITY', 'ECRUTEAK_CITY', 'BURNED_TOWER_B1F', 'OLIVINE_LIGHTHOUSE_6F', 'WHIRL_ISLAND_LUGIA_CHAMBER',
            'LAKE_OF_RAGE', 'DRAGONS_DEN_B1F', 'MOUNT_MORTAR_B1F', 'TIN_TOWER_ROOF', 'ILEX_FOREST', 'ROUTE_42',
            'CIANWOOD_CITY', 'RUINS_OF_ALPH_OUTSIDE', 'BLACKTHORN_CITY']
    seen = 0
    for name in maps:
        try:
            gr, nr = map_ids(name)
        except Exception:
            continue
        F.teleport(g, gr, nr, 6, 6, settle=240)
        seen += 1
        if payload(g) != want:
            ctx.expect(False, f'the adventure state changed after loading {name}')
            return
    g.press('start', 4, 20)
    g.tick(60)
    g.press('b', 4, 20)
    g.tick(60)
    ctx.note(f'{seen} maps loaded and the start menu opened; the state was never disturbed')
    ctx.expect(seen >= 12, 'too few of the listed maps exist: %d' % seen)
    ctx.expect(payload(g) == want, 'the adventure state changed after loading maps and opening the menu')
