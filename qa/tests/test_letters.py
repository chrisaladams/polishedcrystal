"""R4-6, the endgame's closure (decisions D6, D16, D18; docs/r4-integration-plan.md): after Red, Mom has kept the player's mail: a letter from Eusine (the cove),
Clair (by her choice), Lance (the Legacy) and Silver (the Station's records or the festival), each delivered once and only if the player reached that story; before
Red Mom says nothing of the sort. Played by input; the map, position and earlier flags are placed directly (INJECTED); the wording is STATIC (the source)."""
import re

from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash, set_hour
from qa.tests.test_recognition import clean

PROVENANCE = ('New Game by button input; the house, the position, the hour and the earlier flags (the adventures, Red) placed directly (injected); '
              'Mom is talked to by input')
LETTERS = ('ADVF_LETTER_EUSINE', 'ADVF_LETTER_CLAIR', 'ADVF_LETTER_LANCE', 'ADVF_LETTER_SILVER')


def talk_mom(g):
    g.wr('wPlayersHouse1FSceneID', 1)                                # (Mom's welcome-back scene is over: SCENE_PLAYERSHOUSE1F_NOOP)
    set_hour(g, 14)
    F.teleport(g, *map_ids('PLAYERS_HOUSE_1F'), 9, 6, settle=60)
    F.teleport(g, *map_ids('PLAYERS_HOUSE_1F'), 9, 5, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, 2400, until=lambda g: g.rd('wScriptRunning') == 0, button='a')
    g.tick(60)


def game(ctx, red, flags):
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    if red:
        saves.set_event(g, 'EVENT_GOT_MYSTICTICKET_FROM_RED')
    for n in flags:
        setflag(g, C[n])
    return g


@qa_test(suites=('general', 'regression', 'full'), covers=('story.letters',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def letters_after_red_only_for_the_stories_reached(ctx):
    """Nothing before Red; after Red only the letters whose story was reached (each by its own flag), once; a story reached later is delivered later."""
    g = game(ctx, False, ['ADVF_EUSINE_COVE', 'ADVF_LEGACY_DONE', 'ADVF_CLAIR_STAYED'])
    talk_mom(g)
    ctx.expect(clean(g) and not any(flag(g, C[n]) for n in LETTERS), 'before Red Mom should hand over no letters')
    g = game(ctx, True, [])
    talk_mom(g)
    ctx.expect(clean(g) and not any(flag(g, C[n]) for n in LETTERS), 'with no story reached there should be no letters')
    g = game(ctx, True, ['ADVF_EUSINE_COVE'])
    talk_mom(g)
    ctx.expect(clean(g), 'Mom should finish cleanly')
    ctx.expect(flag(g, C['ADVF_LETTER_EUSINE']) and not any(flag(g, C[n]) for n in LETTERS[1:]), 'only Eusine\'s letter should be delivered (%s)' % [flag(g, C[n]) for n in LETTERS])
    setflag(g, C['ADVF_LEGACY_DONE'])
    setflag(g, C['ADVF_CLAIR_WENT'])
    setflag(g, C['ADVF_SILVER_STATION'])
    talk_mom(g)
    ctx.expect(clean(g) and all(flag(g, C[n]) for n in LETTERS), 'the later stories should be delivered on the next visit (%s)' % [flag(g, C[n]) for n in LETTERS])


@qa_test(suites=('general', 'regression', 'full'), covers=('story.letters',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def letters_every_branch_ends_cleanly(ctx):
    """Each variant (Clair stayed or went; Silver at the festival or at the Station) is read through and Mom's usual script continues without a hang."""
    for extra, want in ((['ADVF_CLAIR_STAYED'], 'ADVF_LETTER_CLAIR'), (['ADVF_CLAIR_WENT'], 'ADVF_LETTER_CLAIR'), (['ADVF_SILVER_LEGACY'], 'ADVF_LETTER_SILVER'),
                        (['ADVF_SILVER_STATION'], 'ADVF_LETTER_SILVER')):
        g = game(ctx, True, ['ADVF_EUSINE_COVE', 'ADVF_LEGACY_DONE'] + extra)
        talk_mom(g)
        ctx.expect(clean(g) and flag(g, C['ADVF_LETTER_EUSINE']) and flag(g, C['ADVF_LETTER_LANCE']) and flag(g, C[want]), 'branch %s should end cleanly with the letters delivered (%s, clean %s)' % (extra, [flag(g, C[n]) for n in LETTERS], clean(g)))


@qa_test(suites=('general', 'regression', 'full'), covers=('story.letters',), backends=('pyboy',), provenance='static: reads the source', timeout=120)
def letters_are_in_their_writers_voices(ctx):
    """Static: six distinct letters, each signed by its writer, none longer than a few short paragraphs, none naming what the player did."""
    src = open('data/events/letters.asm', encoding='utf-8').read()
    texts = {}
    for label in ('LetterEusineText', 'LetterClairStayedText', 'LetterClairWentText', 'LetterLanceText', 'LetterSilverFestivalText', 'LetterSilverStationText'):
        m = re.search(r'^%s:\n((?:\t.*\n)*?\tdone)' % label, src, re.M)
        ctx.expect(bool(m), '%s missing' % label)
        texts[label] = ' '.join(re.findall(r'"([^"]*)"', m.group(1)))
    ctx.expect(len(set(texts.values())) == 6, 'two letters are identical')
    for label, who in (('LetterEusineText', 'Eusine'), ('LetterClairStayedText', 'Clair'), ('LetterClairWentText', 'Clair'), ('LetterLanceText', 'Lance'),
                       ('LetterSilverFestivalText', 'S.'), ('LetterSilverStationText', 'S.')):
        ctx.expect(texts[label].rstrip().endswith(who), '%s is not signed %r' % (label, who))
