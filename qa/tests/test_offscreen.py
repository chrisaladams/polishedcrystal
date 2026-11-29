"""The off-screen scripted-movement stall (ledger L50, docs/offscreen-movement.md): objects are given a struct and updated only inside a window
around the player. This measures that window on the real engine, shows what a scripted movement does inside it (finishes) and with no
struct (is skipped), and checks that the cinematic library's scene_move test (CinematicObjectOnScreen) agrees with what can move.

Evidence kind: STAGED/INJECTED. It documents engine behaviour; it is not gameplay."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.tests.test_slice0 import new_game

PROVENANCE = ('New Game by button input; the map and position are placed directly (injected); the engine routines are called '
              'directly (injected) and their effects observed on the running game')

OBJ = 8                 # the fourth stone of the Well hill's trench, at map square (6, 13)
OBJ_X, OBJ_Y = 6, 13


def probe(g, px, py, settle=90):
    """(has an object struct, is inside the update window) for OBJ with the player at (px, py)."""
    F.teleport(g, *map_ids('WELL_HILL_PAST'), px, py, settle=settle)
    has = g.call('CheckObjectVisibility', a=OBJ) != 0xff
    g.wr('hScriptVar', OBJ)
    g.call('CinematicObjectOnScreen')
    return has, g.rd('hScriptVar') == 1


def moving_finishes(g):
    """Give OBJ a two-step scripted movement (as applymovement does) and see whether the engine finishes it within 240 frames."""
    bank, addr = g.sym['EchoWellSlowpokeMovement']       # slow_step_left x2, step_end
    before = g.rd('wStateFlags') & 0x80
    g.call('GetMovementData', bc=(bank << 8) | OBJ, hl=addr)
    started = bool(g.rd('wStateFlags') & 0x80) and not before
    g.tick(240)
    return started, not (g.rd('wStateFlags') & 0x80)


@qa_test(suites=('general', 'regression', 'full'), covers=('engine.offscreen_movement',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def offscreen_scripted_movement_window(ctx):
    """Measured on the engine: objects get a struct and are updated only within a window around the player; appear (_CopyObjectStruct) makes a
    struct regardless; a scripted movement of such an object outside the window starts and never finishes (the stall); with no struct it is
    silently skipped; inside the window it finishes. CinematicObjectOnScreen agrees with what actually moves."""
    g = new_game(ctx)
    rows = []
    for py in range(2, 18):
        rows.append((py - OBJ_Y, probe(g, 8, py)))
    ctx.note('vertical window, (player y minus object y): (has struct, in update window): %s' % (rows,))
    inside = [dy for dy, (has, on) in rows if on]
    ctx.expect(0 in inside and all(has for dy, (has, on) in rows if on), 'an object level with the player has a struct and is updated')
    out = [dy for dy, (has, on) in rows if not on]
    ctx.expect(bool(out) and min(abs(dy) for dy in out) > 3, 'objects beyond a few squares are outside the update window')
    ctx.expect(all((not has) for dy, (has, on) in rows if not on), 'outside the window the engine has dropped the struct (so a movement given to it is skipped silently)')
    # inside: the movement finishes
    ctx.expect(probe(g, 8, OBJ_Y + 2) == (True, True), 'test setup: the player two squares from the stone')
    inside_run = moving_finishes(g)
    ctx.note('movement inside the window: started %s, finished %s' % inside_run)
    ctx.expect(inside_run == (True, True), 'a scripted movement inside the window should finish (%r)' % (inside_run,))
    # no struct: silently skipped
    far = (8, 2)                                         # eleven squares above the stone
    has, on = probe(g, *far)
    ctx.expect(not has and not on, 'test setup: far from the stone it has no struct (%r)' % ((has, on),))
    skipped = moving_finishes(g)
    ctx.note('movement of an object with no struct: started %s, finished %s' % skipped)
    ctx.expect(skipped[0] is False, 'with no struct a scripted movement is skipped without waiting (%r)' % (skipped,))
    # the stall's mechanism (code reading, not reproduced here): Script_appear creates a struct whatever the distance (_CopyObjectStruct has no
    # window test); the engine drops structs of objects outside the window on a later frame; a scripted movement started in between leaves
    # SCRIPTED_MOVEMENT_STATE set with nobody to clear it. A test cannot start a movement in the same frame as the appear (one injected call
    # per frame), so this is documented, not asserted: docs/offscreen-movement.md.
    g.call('_CopyObjectStruct', a=OBJ)
    has_after = g.call('CheckObjectVisibility', a=OBJ) != 0xff
    ctx.note('struct present a frame or more after _CopyObjectStruct on a far object: %s' % has_after)
    g.wr('hScriptVar', OBJ)
    g.call('CinematicObjectOnScreen')
    ctx.expect(g.rd('hScriptVar') == 0, 'scene_move\'s test must say a far object cannot be moved (it would be skipped, not waited for)')
