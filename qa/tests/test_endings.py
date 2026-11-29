"""R4-2b, in-world recognition (decisions D6, D18; docs/r4-integration-plan.md): Eusine in Celadon after both hollows, the Azalea Gramps after the Well's digging, Lyra
in her room after the bottles are said once (or, for the lines with a flag, once). Lance after the League, Silver at the Plateau and Hale after his rescue are STATIC
(their scenes follow a battle or a cinematic: the branches are checked in the source). Played by input; the map, position and earlier flags are placed directly
(INJECTED)."""
import re

from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game
from qa.tests.test_recognition import talk_to, enter, clean

PROVENANCE = ('New Game by button input; the map, position and earlier flags placed directly (injected); the person is talked to by input')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.recognition',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def endings_eusine_and_the_hollows(ctx):
    """Eusine, home in Celadon, says it once when both hollows are done; with only one of them he says nothing new."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    saves.set_event(g, 'EVENT_FOUGHT_SUICUNE')                         # (Eusine is home in Celadon, researching, from Suicune's battle until he leaves)
    setflag(g, C['ADVF_EMBER_DONE'])
    enter(g, 'EUSINES_HOUSE')
    talk_to(g, 'EUSINES_HOUSE', 'SPRITE_EUSINE', frames=3000)
    ctx.expect(clean(g) and not flag(g, C['ADVF_RECOG_EUSINE']), 'with only the Ember Hollow Eusine should say nothing new')
    setflag(g, C['ADVF_STORM_DONE'])
    talk_to(g, 'EUSINES_HOUSE', 'SPRITE_EUSINE', frames=3000)
    ctx.expect(clean(g) and flag(g, C['ADVF_RECOG_EUSINE']), 'with both hollows Eusine should say it once and end cleanly (clean %s, flag %s, running %s)' % (clean(g), flag(g, C['ADVF_RECOG_EUSINE']), g.rd('wScriptRunning')))


@qa_test(suites=('general', 'regression', 'full'), covers=('story.recognition',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def endings_lyra_and_the_well(ctx):
    """Lyra's room after the bottles, and the Azalea Gramps after the Well's digging, each speak and end cleanly."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    setflag(g, C['ADVF_BOTTLES_DONE'])
    enter(g, 'LYRAS_HOUSE_2F')
    talk_to(g, 'LYRAS_HOUSE_2F', 'SPRITE_LYRA')
    ctx.expect(clean(g), 'Lyra should speak of the bottle and end cleanly')
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    saves.set_event(g, 'EVENT_CLEARED_SLOWPOKE_WELL')
    raise_counter(g, C['ADVC_ECHO_WELL'], 3)
    enter(g, 'AZALEA_TOWN')
    talk_to(g, 'AZALEA_TOWN', 'SPRITE_GRAMPS')
    ctx.expect(clean(g), 'the Gramps should speak of the Well\'s lip and end cleanly')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.recognition',), backends=('pyboy',), provenance='static: reads the source', timeout=120)
def endings_branches_in_the_source(ctx):
    """Static: Lance, Silver and Hale have their branches, each said once (the flag is checked and set), and the texts exist and differ."""
    def src(p):
        return open(p, encoding='utf-8').read()
    lance, plateau, chamber = src('maps/LancesRoom.asm'), src('maps/IndigoPlateauPokecenter1F.asm'), src('maps/RuinsOfAlphInnerChamber.asm')
    ctx.expect(re.search(r'advflagcheck ADVF_RECOG_LANCE[^\n]*\n\tiftruefwd \.NoLegacy\n\tadvflagcheck ADVF_LEGACY_DONE\n\tiffalsefwd \.NoLegacy\n\tadvflagset ADVF_RECOG_LANCE\n\tshowtext LanceLegacyText', lance),
               'Lance lost his Legacy branch')
    ctx.expect('LanceLegacyText:' in lance, 'Lance\'s text is missing')
    for n in ('ADVF_SILVER_STATION', 'ADVF_SILVER_LEGACY', 'PlateauSilverFestivalText:', 'PlateauSilverStationText:', 'advflagset ADVF_RECOG_SILVER'):
        ctx.expect(n in plateau, 'Silver at the Plateau: %r missing' % n)
    for n in ('ADVF_ALPH_INTERP', 'ADVF_HALE_MET', '.HaleKnowsReadingText:', '.HaleKnowsMet:'):
        ctx.expect(n in chamber, 'Hale\'s rescue: %r missing' % n)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.recognition',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def endings_clair_on_the_road(ctx):
    """R4-6: Clair, who went on travelling, is at Olivine Port once her letter has been read (never before, never if she stayed); she sends the player to the
    Saffron Dojo, where her rematch really is (STATIC)."""
    for flags, here in ((['ADVF_CLAIR_WENT'], False), (['ADVF_CLAIR_STAYED', 'ADVF_LETTER_CLAIR'], False), (['ADVF_CLAIR_WENT', 'ADVF_LETTER_CLAIR'], True)):
        g = new_game(ctx)
        raise_counter(g, 0, 1)
        for n in flags:
            setflag(g, C[n])
        enter(g, 'OLIVINE_PORT')
        talk_to(g, 'OLIVINE_PORT', 'SPRITE_CLAIR')
        ctx.expect(clean(g) and flag(g, C['ADVF_CLAIR_ROAD']) == here, 'Clair at the Port with %s: expected %s, flag %s' % (flags, here, flag(g, C['ADVF_CLAIR_ROAD'])))
    dojo = open('maps/FightingDojo.asm', encoding='utf-8').read()
    ctx.expect('rematch 2, CLAIR, 2' in dojo, "Clair's Dojo rematch is gone: the line at the Port would send the player nowhere")
