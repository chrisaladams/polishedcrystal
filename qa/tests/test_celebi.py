"""R4-4, Celebi's through-line (decisions D14, D18, D21; docs/celebi-design.md section 7): Prof. Oak, when he tells the player he was Sammy, says that Celebi has
taken the player into the past too, if it has (any of the four Echoes begun); a player who has not followed Celebi hears the story as before and the extra
line is not said. Sammy's scene in Ilex Forest has the same branch: that is STATIC (the source), the scene itself is not replayed here (it is the post-Red,
post-Marauder cinematic). Played by input; the map, position and earlier flags are placed directly (INJECTED)."""
import re

from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game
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


@qa_test(suites=('general', 'regression', 'full'), covers=('story.celebi',), backends=('pyboy',), provenance='static: reads the source', timeout=120)
def celebi_sammy_branch(ctx):
    """Static: Sammy's scene checks the same helper and has its own line; the helper looks at all four Echoes."""
    forest = open('maps/IlexForest.asm', encoding='utf-8').read()
    ctx.expect(re.search(r'showtext \.SammyText\n\tfarscall CelebiFollowedFar[^\n]*\n\tiffalsefwd \.SammyDone\n\tshowtext \.SammyKnowsText\n\.SammyDone:', forest),
               "Sammy's scene lost the Celebi-followed branch")
    helper = open('data/events/recognition.asm', encoding='utf-8').read()
    for c in ('ADVC_ECHOES', 'ADVC_ECHO_FIRE', 'ADVC_ECHO_WELL', 'ADVC_ECHO_SCALE'):
        ctx.expect('advatleast %s, 1' % c in helper, 'the helper does not look at %s' % c)
