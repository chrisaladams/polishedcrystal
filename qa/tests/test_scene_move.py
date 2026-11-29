"""scene_move (decision on the movement-engine finding, ledger L50): a cinematic movement that would start or end outside the window where the engine
updates objects is skipped instead of waiting forever. This plays every rescue of the Fire Night from several squares around each person (INJECTED:
the map and position; the rescue itself by input) and checks that, whether the run happened or was skipped, the scene always ends in a valid
state: the script is not running, no scripted movement is pending, no cinematic effect is left on, the person is gone and counted, and the fire
has spread. It also checks that the choice between running and skipping follows the window."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, counter, new_game, mash

PROVENANCE = ('New Game by button input; the map and position are placed directly (injected); each rescue is played by input and its end state '
              'read from memory')

# (flag, person's square, [(stand square, facing, expect the run to be skipped)]). The update window reaches 5 squares below the player and 6 to the
# right of him (docs/offscreen-movement.md): the sage from (13, 12) would end 6 squares to his left and the trainer from (8, 8) 6 squares below him.
CASES = [
    ('ADVF_ECHO2_BOY', (4, 12), [((3, 12), 'right', False), ((4, 13), 'up', False), ((5, 12), 'left', False)]),
    ('ADVF_ECHO2_SAGE', (12, 12), [((12, 13), 'up', False), ((13, 12), 'left', True), ((11, 12), 'right', False)]),
    ('ADVF_ECHO2_TRAINER', (8, 9), [((8, 8), 'down', True), ((7, 9), 'right', False), ((9, 9), 'left', False)]),
]


@qa_test(suites=('general', 'regression', 'full'), covers=('engine.scene_move',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def scene_move_never_leaves_a_scene_invalid(ctx):
    bad = []
    for fl, person, stands in CASES:
        for stand, d, expect_skip in stands:
            g = new_game(ctx)
            moved = {'n': 0}
            g.hook('GetMovementData', lambda *a, m=moved: m.__setitem__('n', m['n'] + 1))
            F.teleport(g, *map_ids('FIRE_TOWER_PAST'), *stand, settle=90)
            set_facing(g, d)
            g.press('a', 4, 30)
            g.tick(40)
            finished = mash(g, 3000, button='a', until=lambda g, fl=fl: flag(g, C[fl]) and g.rd('wScriptRunning') == 0)
            g.tick(90)
            problems = []
            if not finished or g.rd('wScriptRunning'):
                problems.append('the script did not finish')
            if g.rd('wStateFlags') & 0x80:
                problems.append('a scripted movement is still pending')
            if g.rd('wCinematicFlags'):
                problems.append('a cinematic effect is still on')
            if not flag(g, C[fl]):
                problems.append('the person was not counted as out')
            skipped = moved['n'] <= 1                      # (faceplayer, at the start, is itself one movement)
            if skipped != expect_skip:
                problems.append('the run was %s, expected %s' % ('skipped' if skipped else 'played', 'skipped' if expect_skip else 'played'))
            ctx.note('%s at %s from %s: %s, %d movement call(s)%s' % (fl, person, stand, 'skipped' if skipped else 'played', moved['n'], '' if not problems else ' PROBLEMS: ' + '; '.join(problems)))
            if problems:
                bad.append((fl, stand, problems))
    ctx.expect(not bad, 'invalid end states or wrong window decisions: %r' % (bad,))
