"""Canonical capture history, migration and the real trade save routine."""
from pathlib import Path

from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C, map_ids
from qa.tests.test_adventure_state import sram_at
from qa.tests.test_slice0 import flag, new_game, setflag

PROVENANCE = ('New Game and Continue by input. Ownership fixtures, location, '
              'save routine and acquisition queries injected.')


def claimed(g, name):
    g.wr('hScriptVar', C['ENGINE_PLAYER_CAUGHT_' + name])
    g.call('ScriptCheckLegendaryAcquisition')
    return g.rd('hScriptVar') == 1


def continue_game(ctx, data, where, label):
    filename = Path(ctx.out) / (label + '.sav')
    filename.write_bytes(data)
    g = ctx.game(sav=str(filename))
    saves.boot_continue(g, where)
    return g


@qa_test(suites=('general', 'regression', 'full'), covers=('save.migration', 'roaming'),
         backends=('pyboy',), provenance=PROVENANCE)
def legendary_migration_uses_exact_ownership_and_capture_flags(ctx):
    g = new_game(ctx)
    F.give_mon(g, C['ARTICUNO'], 65, C['GALARIAN_FORM'])
    F.give_mon(g, C['MEWTWO'], 80, C['MEWTWO_ARMORED_FORM'])
    g.wr('wDayCareMan', 1 << C['DAYCAREMAN_HAS_MON_F'])
    g.wr('wBreedMon1Species', C['LUGIA'])
    g.wr('wBreedMon1Form', C['PLAIN_FORM'])
    for species in ('SENTRET', 'PIDGEY', 'HOOTHOOT'):
        F.give_mon(g, C[species], 5)
    F.give_mon(g, C['ZAPDOS'], 65, C['PLAIN_FORM'])  # recruited into the PC
    g.call('EngineFlagAction', bc=C['SET_FLAG'] << 8, de=C['ENGINE_PLAYER_CAUGHT_RAIKOU'])
    g.wr('wRoamMon1Species', C['RAIKOU'])
    g.wr('wRoamMon1MapGroup', map_ids('ROUTE_42')[0])
    g.wr('wRoamMon1MapNumber', map_ids('ROUTE_42')[1])
    g.wr('wRoamMon2Species', C['ENTEI'])
    where = F.where(g)
    image = saves.save_game(g)

    g = continue_game(ctx, image, where, 'legacy_owners')
    for identity in ('GALARIAN_ARTICUNO', 'MEWTWO', 'LUGIA', 'ZAPDOS', 'RAIKOU'):
        ctx.expect(claimed(g, identity), identity + ' was not recognized')
    for identity in ('ARTICUNO', 'GALARIAN_ZAPDOS', 'GALARIAN_MOLTRES', 'ENTEI'):
        ctx.expect(not claimed(g, identity), identity + ' was inferred from unrelated evidence')
    ctx.expect(g.rd('wPartyCount') == 6 and g.rd('wPartyMon2Species') == C['ARTICUNO'],
               'migration must preserve owned Pokémon')
    ctx.expect(g.rd('wRoamMon1Species') == 0 and g.rd('wRoamMon2Species') == C['ENTEI'],
               'only the acquired beast should be retired')
    ctx.expect(flag(g, C['ADVF_LEGENDARY_MIGRATED']), 'the migration marker was not recorded')

    # A capture obtained through migration must not set a local capture flag.
    ctx.expect(not (g.rd('wPlayerCaught2') & (1 << C['PLAYER_CAUGHT_MEWTWO_F'])),
               'migration rewrote a direct-capture flag')


@qa_test(suites=('general', 'regression', 'full'), covers=('save.roundtrip', 'save.migration'),
         backends=('pyboy',), provenance=PROVENANCE + ' Interrupted writes modeled by combining the two save copies.')
def legendary_trade_history_survives_trade_out_and_backup(ctx):
    g = new_game(ctx)
    where = F.where(g)
    pretrade = saves.save_game(g)
    F.give_mon(g, C['MOLTRES'], 65, C['GALARIAN_FORM'])
    setflag(g, C['ADVF_NOTE_PARK'])
    g.call('SaveAfterLinkTrade')
    received = saves.dump_sram(g)
    ctx.expect(claimed(g, 'GALARIAN_MOLTRES') and not claimed(g, 'MOLTRES'),
               'the completed trade should claim the exact form')

    g = continue_game(ctx, received, where, 'trade_received')
    ctx.expect(g.rd('wPartyMon2Species') == C['MOLTRES'] and claimed(g, 'GALARIAN_MOLTRES'),
               'the received Pokémon and claim did not load together')
    ctx.expect(not flag(g, C['ADVF_NOTE_PARK']), 'trade unexpectedly saved an unrelated discovery')
    g.wr('wPartyCount', 1)
    g.call('SaveAfterLinkTrade')
    sent = bytearray(saves.dump_sram(g))
    _, off_main_checksum = sram_at(sent, g, 'sChecksum')
    sent[off_main_checksum] ^= 1
    g = continue_game(ctx, sent, where, 'trade_sent_backup')
    ctx.expect(g.rd('wPartyCount') == 1 and claimed(g, 'GALARIAN_MOLTRES'),
               'the backup lost the claim after the Pokémon left the party')

    # A reset after the main party/claim writes but before its checksum should
    # still load the previous backup, including the previous acquisition state.
    _, off_backup = sram_at(received, g, 'sBackupGameData')
    interrupted = bytearray(pretrade)
    interrupted[0x2000:] = received[0x2000:]
    interrupted[off_main_checksum:off_main_checksum + 2] = pretrade[off_main_checksum:off_main_checksum + 2]
    assert interrupted[:off_backup] == pretrade[:off_backup]
    g = continue_game(ctx, interrupted, where, 'trade_interrupted')
    ctx.expect(g.rd('wPartyCount') == 1 and not claimed(g, 'GALARIAN_MOLTRES'),
               'interrupted trade mixed a claim with the previous party')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.celebi', 'roaming'),
         backends=('pyboy',), provenance=PROVENANCE + ' Hall of Fame recovery routine injected.')
def legendary_recovery_respects_regional_claims(ctx):
    g = new_game(ctx)
    F.give_mon(g, C['ARTICUNO'], 65, C['GALARIAN_FORM'])
    F.give_mon(g, C['ZAPDOS'], 65, C['PLAIN_FORM'])
    g.call('RecordPartyLegendaryHistory')
    cases = {
        'EVENT_SEAFOAM_ISLANDS_ARTICUNO': False,
        'EVENT_CHERRYGROVE_BAY_FOUGHT_GALARIAN_ARTICUNO': True,
        'EVENT_ROUTE_10_ZAPDOS': True,
        'EVENT_CHERRYGROVE_BAY_FOUGHT_GALARIAN_ZAPDOS': False,
    }
    for event in cases:
        saves.set_event(g, event)
    for item in ('POTENT_LURE', 'MALIGN_LURE', 'HARSH_LURE'):
        g.wr('wCurKeyItem', C[item])
        g.call('ReceiveKeyItem')
    g.call('RespawnOneOffs')
    for event, expected in cases.items():
        n = C[event]
        ctx.expect(bool(g.rd('wEventFlags', n >> 3) & (1 << (n & 7))) == expected,
                   event + ' did not follow the regional acquisition record')
    bag = bytes(g.rd('wKeyItems', i) for i in range(C['NUM_KEY_ITEMS'])).split(b'\0', 1)[0]
    ctx.expect(all(C[item] in bag for item in ('POTENT_LURE', 'MALIGN_LURE', 'HARSH_LURE')),
               'existing reusable lures must remain in the Key Item pocket')
