#!/usr/bin/env python3
"""Runs the repository's own field-move scripts (not stand-in values) on a crowded Route 29 and reports, per move, the hybrid
renderer's hardware-OAM metrics (emulator evidence only).

  QA_ROM=<rom> PYTHONPATH=. python3 -m qa.obj16_field_moves [move ...]

Each move is staged by injecting the script the Pokemon menu or the overworld would start (qa.cine.core._inject_script) with the
state the real entry point leaves behind (the party slot, and for Cut the map block it would replace). The script then runs
unmodified: text, Pokepic, cry, the move's own animation, movement. A move whose staging is not reached is reported as skipped
with the reason, never as passed. Wild actors (several large) are planted around the player the whole time."""
import json
import os
import random
import sys

from qa import large_prototype as P
from qa.cine.core import _inject_script
from qa.gb.consts import C
from qa.obj16_validate import Meter, start, species, zig

MOVES = {
    'cut_grass': 'Script_CutFromMenu',
    'headbutt': 'HeadbuttScript',
    'rock_smash': 'RockSmashScript',
    'flash': 'Script_UseFlash',
    'strength': 'Script_UsedStrength',
    'whirlpool': 'Script_UsedWhirlpool',
    'waterfall': 'Script_UsedWaterfall',
    'surf': 'UsedSurfScript',
}


def stage(g, name):
    g.wr('wCurPartyMon', 0)
    lead = g.rd('wPartyMon1Species') if 'wPartyMon1Species' in g.sym else g.rd('wPartySpecies')
    g.wr('wCurPartySpecies', lead)
    g.wr('wCurSpecies', lead)
    if name == 'cut_grass':
        # the block the Pokemon menu's Cut would replace: the one in front of the player, replaced by itself
        base = g.sym['wOverworldMapBlocks'][1]
        w = g.rd('wMapWidth') + 6
        px, py = g.rd('wXCoord') // 2, g.rd('wYCoord') // 2
        addr = base + (py + 3) * w + px + 3
        g.wr('wCutWhirlpoolOverworldBlockAddr', addr & 0xff)
        g.wr('wCutWhirlpoolOverworldBlockAddr', addr >> 8, 1)
        g.wr('wCutWhirlpoolReplacementBlock', g.read(addr))
        g.wr('wCutWhirlpoolAnimationType', 1)
    if name == 'rock_smash':
        g.pb.memory[g.sym['hLastTalked'][1]] = 2   # a map object stands in for the rock (the script smashes whatever was last talked to)


def run(name, label, lead='CHARIZARD'):
    g, pl = start(lead, 'ROUTE_29', every=8)
    rng = random.Random(21)
    zig(g, 300, rng)
    # walk on until the frame is a crowded 8x16 one (hybrid ROM), so the script starts across the mode transition
    start_mode, tries = '8x8', 0
    while tries < 80:
        if g.rd('hOBJ16') & 2 if 'hOBJ16' in g.sym else False:
            start_mode = '8x16'
            break
        zig(g, 20, rng)
        tries += 1
    stage(g, name)
    m = Meter(g)
    _inject_script(g, label)
    started = False
    frames = 0
    while frames < 3000:
        for b in ('a', 'b'):
            g.press(b, 2, 14)
        frames += 32
        running = bool(g.rd('wScriptRunning'))
        started = started or running
        if started and (not running or g.rd('wBattleMode')):   # a Headbutt/Rock Smash encounter ends the overworld part by design
            break
    g.tick(60)
    end_state = dict(battle=g.rd('wBattleMode'), script=g.rd('wScriptRunning'), map=(g.rd('wMapGroup'), g.rd('wMapNumber')), in_menu=g.rd('hInMenu') if 'hInMenu' in g.sym else None)
    r = m.report(name, script=label, script_ended=('battle' if g.rd('wBattleMode') else bool(started and not g.rd('wScriptRunning'))), start_mode=start_mode, end_state=end_state, planted=pl.planted)
    g.close()
    return r


if __name__ == '__main__':
    names = sys.argv[1:] or list(MOVES)
    for n in names:
        try:
            r = run(n, MOVES[n])
            print(json.dumps(r), flush=True)
        except Exception as e:  # report, never silently pass
            print(json.dumps({'scenario': n, 'skipped': repr(e)}), flush=True)
