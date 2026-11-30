"""R4-4, Celebi's through-line (decisions D14, D18, D21; docs/celebi-design.md section 7): Prof. Oak, when he tells the player he was Sammy, says that Celebi has
taken the player into the past too, if it has (any of the four Echoes begun); a player who has not followed Celebi hears the story as before and the extra
line is not said. Sammy's scene in Ilex Forest has the same branch: that is STATIC (the source), the scene itself is not replayed here (it is the post-Red,
post-Marauder cinematic). Played by input; the map, position and earlier flags are placed directly (INJECTED)."""
import re
from pathlib import Path

from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import counter, flag, mash, raise_counter, new_game
from qa.tests.test_recognition import talk_to, enter, clean

PROVENANCE = ('New Game by button input; the lab, the position and the earlier events (the Marauder beaten, the Echoes begun) placed directly (injected); '
              'Prof. Oak is talked to by input')


def oak(ctx, counter):
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    saves.set_event(g, 'EVENT_BEAT_IRON_MASK_MARAUDER')
    if counter:
        raise_counter(g, C[counter], 1)
    enter(g, 'OAKS_LAB')
    talk_to(g, 'OAKS_LAB', 'SPRITE_OAK', frames=3600)
    return g


@qa_test(suites=('general', 'regression', 'full'), covers=('story.celebi',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def celebi_oak_knows_who_followed(ctx):
    """Oak's Sammy story is told either way (the Master Ball is given, the event recorded); only a player who has followed Celebi into the past hears that he knows."""
    g = oak(ctx, None)
    ctx.expect(clean(g), 'Oak should finish cleanly (no Echoes)')
    ctx.expect(not flag(g, C['ADVF_CELEBI_OAK']), 'Oak must not say the line to a player who has not followed Celebi')
    for counter in ('ADVC_ECHOES', 'ADVC_ECHO_FIRE', 'ADVC_ECHO_WELL', 'ADVC_ECHO_SCALE'):
        g = oak(ctx, counter)
        ctx.expect(clean(g), 'Oak should finish cleanly (%s)' % counter)
        ctx.expect(flag(g, C['ADVF_CELEBI_OAK']), 'Oak should know the player followed Celebi (%s begun)' % counter)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.celebi',), backends=('pyboy',),
         provenance=PROVENANCE + '; full Ball Pocket and native Save injected, Continue by input', timeout=1800)
def celebi_oak_records_the_reveal_before_the_gift(ctx):
    g = new_game(ctx)
    saves.set_event(g, 'EVENT_BEAT_IRON_MASK_MARAUDER')
    n = C['EVENT_OAK_WAS_SAMMY']
    pending = C['ADVF_SAMMY_PRIZE_PENDING']

    def revealed(g):
        return bool(g.rd('wEventFlags', n // 8) & (1 << (n % 8)))

    def gift_count(g):
        return sum(g.rd('wBalls', 2 * i + 1) for i in range(g.rd('wNumBalls'))
                   if g.rd('wBalls', 2 * i) == C['MASTER_BALL'])

    slots = C['MAX_BALLS']
    g.wr('wNumBalls', slots)
    for i in range(slots):
        g.wr('wBalls', C['POKE_BALL'], 2 * i)
        g.wr('wBalls', C['MAX_ITEM_STACK'], 2 * i + 1)
    g.wr('wBalls', 0xff, 2 * slots)
    enter(g, 'OAKS_LAB')
    talk_to(g, 'OAKS_LAB', 'SPRITE_OAK', frames=3600)
    ctx.expect(revealed(g) and flag(g, pending) and not gift_count(g), 'a full pocket should keep the reveal and the pending gift')

    where = F.where(g)
    path = Path(ctx.out) / 'oak-prize-pending.sav'
    path.write_bytes(saves.save_game(g))
    g = ctx.game(sav=str(path))
    saves.boot_continue(g, where)
    ctx.expect(revealed(g) and flag(g, pending), 'Continue should retain both the completed reveal and the pending reward')

    g.wr('wNumBalls', slots - 1)
    g.wr('wBalls', 0xff, 2 * (slots - 1))
    talk_to(g, 'OAKS_LAB', 'SPRITE_OAK', frames=2400)
    ctx.expect(revealed(g) and not flag(g, pending) and gift_count(g) == 1, 'Oak should give the pending Master Ball once')
    talk_to(g, 'OAKS_LAB', 'SPRITE_OAK', frames=1800)
    ctx.expect(not flag(g, pending) and gift_count(g) == 1 and clean(g), 'a completed reward should stay claimed')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.celebi',), backends=('pyboy',), provenance='static: reads the source', timeout=120)
def celebi_sammy_branch(ctx):
    """Static: Sammy's scene checks the same helper and has its own line; the helper looks at all four Echoes."""
    forest = open('maps/IlexForest.asm', encoding='utf-8').read()
    ctx.expect(re.search(r'showtext \.SammyText\n\tfarscall CelebiFollowedFar[^\n]*\n\tiffalsefwd \.SammyDone\n\tshowtext \.SammyKnowsText\n\.SammyDone:', forest),
               "Sammy's scene lost the Celebi-followed branch")
    helper = open('data/events/recognition.asm', encoding='utf-8').read()
    for c in ('ADVC_ECHOES', 'ADVC_ECHO_FIRE', 'ADVC_ECHO_WELL', 'ADVC_ECHO_SCALE'):
        ctx.expect('advatleast %s, 1' % c in helper, 'the helper does not look at %s' % c)


def shrine(g):
    F.teleport(g, *map_ids('ILEX_FOREST'), 10, 25, settle=120)
    set_facing(g, 'up')
    g.press('a', 4, 30)


def hall_of_fame_recovery(g):
    bank, addr = g.sym['CelebiShrineRecoveryFar']
    g.call('LoadMemScript', bc=bank << 8, de=addr)
    g.tick(90)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.celebi',), backends=('pyboy',),
         provenance='New Game, Ilex Shrine and battle by input. GS Ball, map position, and Hall of Fame recovery script injected.',
         timeout=1800)
def celebi_shrine_retry_after_unsuccessful_battle(ctx):
    """A real shrine attempt consumes the GS Ball and marks a pending retry until the Hall of Fame."""
    g = new_game(ctx)
    state = C['ADVC_CELEBI_SHRINE']
    F.teleport(g, *map_ids('ILEX_FOREST'), 10, 25, settle=120)
    hall_of_fame_recovery(g)
    ctx.expect(counter(g, state) == C['CELEBI_SHRINE_UNTRIED'], 'the shrine opened without a GS Ball history')

    saves.set_event(g, 'EVENT_GOT_GS_BALL_FROM_POKECOM_CENTER')
    saves.set_event(g, 'EVENT_FOREST_IS_RESTLESS')
    g.wr('wCurKeyItem', C['GS_BALL'])
    g.call('ReceiveKeyItem')
    hall_of_fame_recovery(g)
    ctx.expect(counter(g, state) == C['CELEBI_SHRINE_UNTRIED'], 'the shrine opened while the key item was still pending')
    shrine(g)
    entered = mash(g, 2400, until=lambda g: g.rd('wBattleMode') != 0)
    ctx.expect(entered and g.rd('wTempWildMonSpecies') == C['CELEBI'], 'the original shrine battle did not start')
    ctx.expect(counter(g, state) == C['CELEBI_SHRINE_WAITING'], 'the attempt did not record a pending recovery')

    # Attack with the weak fixture starter. Celebi defeats it, triggering the
    # normal blackout path without relying on a scripted caught-result write.
    g.tick(300)
    ended = mash(g, 5000, until=lambda g: g.rd('wBattleMode') == 0)
    ctx.expect(ended, 'the battle did not finish')
    key_items = bytes(g.rd('wKeyItems', i) for i in range(C['NUM_KEY_ITEMS']))
    ctx.expect(C['GS_BALL'] not in key_items.split(b'\0', 1)[0], 'the GS Ball was not consumed')
    g.tick(120)
    mash(g, 900, until=clean, button='b')

    shrine(g)
    mash(g, 450, button='b')
    ctx.expect(g.rd('wBattleMode') == 0 and counter(g, state) == C['CELEBI_SHRINE_WAITING'],
               'the shrine offered a rematch before the usual recovery gate')
    hall_of_fame_recovery(g)
    ctx.expect(counter(g, state) == C['CELEBI_SHRINE_READY'], 'Hall of Fame recovery did not reopen the shrine')
    where = F.where(g)
    path = Path(ctx.out) / 'celebi-retry.sav'
    path.write_bytes(saves.save_game(g))
    g = ctx.game(sav=str(path))
    saves.boot_continue(g, where)
    ctx.expect(counter(g, state) == C['CELEBI_SHRINE_READY'], 'the recovery opportunity did not survive Continue')

    shrine(g)
    mash(g, 450, button='b')
    ctx.expect(counter(g, state) == C['CELEBI_SHRINE_READY'] and g.rd('wBattleMode') == 0,
               'declining should preserve the new encounter opportunity')
    shrine(g)
    entered = mash(g, 2400, until=lambda g: g.rd('wBattleMode') != 0)
    ctx.expect(entered and g.rd('wTempWildMonSpecies') == C['CELEBI'] and g.rd('wCurPartyLevel') == 30,
               'the same shrine should reopen the level 30 encounter')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.celebi',), backends=('pyboy',),
         provenance='New Game and shrine by input. Legacy event/capture flags and Hall of Fame recovery script injected.')
def celebi_shrine_recovery_for_existing_saves(ctx):
    """An existing consumed Ball can recover while a confirmed capture never reopens the battle."""
    g = new_game(ctx)
    state = C['ADVC_CELEBI_SHRINE']
    F.teleport(g, *map_ids('ILEX_FOREST'), 10, 25, settle=120)
    saves.set_event(g, 'EVENT_GOT_GS_BALL_FROM_POKECOM_CENTER')
    saves.set_event(g, 'EVENT_GAVE_GS_BALL_TO_KURT')
    hall_of_fame_recovery(g)
    ctx.expect(counter(g, state) == C['CELEBI_SHRINE_UNTRIED'], 'a Ball being examined by Kurt was treated as consumed')
    saves.set_event(g, 'EVENT_GAVE_GS_BALL_TO_KURT', False)
    hall_of_fame_recovery(g)
    ctx.expect(counter(g, state) == C['CELEBI_SHRINE_READY'], 'a missed legacy attempt should recover')

    g.call('EngineFlagAction', bc=C['SET_FLAG'] << 8, de=C['ENGINE_PLAYER_CAUGHT_CELEBI'])
    shrine(g)
    mash(g, 450, button='a')
    ctx.expect(g.rd('wBattleMode') == 0 and counter(g, state) == C['CELEBI_SHRINE_READY'],
               'an existing captured Celebi should suppress the offer even when no Celebi is in the party')
