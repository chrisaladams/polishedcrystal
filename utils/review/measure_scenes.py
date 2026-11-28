#!/usr/bin/env python3
"""STAGED measurement of how long the Awakening of Johto's scripted scenes run (frames from the trigger to the end of the script).

Run from the repository root after `make`:   PATH=/opt/rgbds/bin:$PATH python3 utils/review/measure_scenes.py [OUTDIR]

Each scene is staged: a New Game is started by button input, then the map, time of day, weather and story flags are PLACED directly (injected), the
trigger is pressed, and text is advanced as fast as possible (B every 12 frames). The result is therefore the **minimum** scripted time of the scene with
the player reading nothing: a floor for how long a scene holds the player, never a play-through. 60 frames = 1 second. Writes docs/review/data/scene-durations.csv
and docs/review/staged-scene-durations.md.
"""
import csv
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'utils', 'slice0'))
from capture import newgame  # noqa: E402
from qa.gb import fixtures as F  # noqa: E402
from qa.gb.consts import map_ids  # noqa: E402
from qa.gb.sweep import set_facing  # noqa: E402
from qa.tests import test_slice0 as T  # noqa: E402
from qa.tests import test_slice4 as S4  # noqa: E402
from qa.gb.budget import BudgetWatch, LagMeter  # noqa: E402

WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/review-measure'
RESULTS = []


def fresh():
    g = newgame()
    g.workdir = WORK
    return g


def run(name, adventure, setup, trigger, done, limit=5000, note=''):
    g = fresh()
    setup(g)
    watch = BudgetWatch(g)
    lag = LagMeter(g)
    f0 = g.frame
    trigger(g)
    presses = 0
    for i in range(limit // 4):
        g.tick(4)
        if i % 3 == 0:
            g.press('b', 3, 3)
            presses += 1
        watch.sample()
        if done(g) and g.rd('wScriptRunning') == 0:
            break
    frames = g.frame - f0
    RESULTS.append(dict(scene=name, adventure=adventure, frames=frames, seconds=frames / 60.0, sprites=watch.max_sprites, line=watch.max_line, lag=lag.percent, note=note,
                        finished=bool(done(g))))
    print('%-46s %6d frames  %5.1f s  sprites %2d  lag %.1f%%' % (name, frames, frames / 60.0, watch.max_sprites, lag.percent))


def press_at(mapname, stand, d, hour=None, weather=None):
    def setup(g):
        F.teleport(g, *map_ids(mapname), *stand, settle=150)
        if hour is not None:
            T.set_hour(g, hour)
        g.tick(100)
        if weather is not None:
            g.wr('wCurWeather', weather)
    def trig(g):
        set_facing(g, d)
        g.press('a', 4, 30)
    return setup, trig


def main():
    os.makedirs(WORK, exist_ok=True)
    # --- the three beasts' sightings (no input: they start by themselves)
    for nm, beast, hour, weather in (('Raikou sighting', S4.RAIKOU, 12, 3), ('Entei sighting', S4.ENTEI, 22, 0), ('Suicune sighting', S4.SUICUNE, 6, 0)):
        def setup(g, beast=beast, hour=hour, weather=weather):
            S4.arrive(g, 'ROUTE_36', 12)
            S4.place(g, beast, *map_ids('ROUTE_36'))
            g.tick(60)
            T.set_hour(g, hour)
            g.wr('wCurWeather', weather)
        run(nm, 'Presence layer', setup, lambda g: None, lambda g, b=beast: T.flag(g, S4.SAW[b]), note='starts by itself when the conditions hold')
    # --- Echoes 1 entry
    def s_echo(g):
        T.raise_counter(g, 0, 1)
        F.teleport(g, *map_ids('ILEX_FOREST'), 10, 25, settle=150)
        T.set_hour(g, 6)
        g.tick(150)
    def t_echo(g):
        set_facing(g, 'up')
        g.press('a', 4, 30)
        for _ in range(8):
            g.tick(40)
            g.press('a', 4, 20)
    run('Echoes 1: offer to arrival in the past', 'Echoes of the Forest', s_echo, t_echo, lambda g: g.rd('wMapNumber') == map_ids('ILEX_FOREST_PAST')[1], note='A presses accept the offer')
    # --- Goldenrod find, Kurt oven
    def s_gold(g):
        for f in (54, 55, 56):
            T.setflag(g, f)
        T.raise_counter(g, 18, 3)
        F.teleport(g, *map_ids('GOLDENROD_MAGNET_TRAIN_STATION'), 7, 8, settle=150)
        g.tick(100)
    def t_gold(g):
        set_facing(g, 'right')
        g.press('a', 4, 30)
    run('Goldenrod: the Meowth is found', "Goldenrod lost and found", s_gold, t_gold, lambda g: T.flag(g, 57))
    def s_kurt(g):
        T.setflag(g, 24)
        T.setflag(g, 25)
        F.teleport(g, *map_ids('KURTS_HOUSE'), 14, 3, settle=150)
        g.tick(100)
    def t_kurt(g):
        set_facing(g, 'up')
        g.press('a', 4, 30)
        for _ in range(7):
            g.tick(40)
            g.press('a', 4, 20)
    run("Kurt's oven is lit", "Kurt's season", s_kurt, t_kurt, lambda g: T.flag(g, 26), note='A presses accept the offer')
    # --- Tin Tower vigils
    def s_vig(full):
        def f(g):
            T.setflag(g, 52)
            T.raise_counter(g, 0, 1)
            if full:
                for c, v in ((1, 1), (16, 3), (6, 2), (3, 2), (7, 3), (4, 1)):
                    T.raise_counter(g, c, v)
                T.setflag(g, 259)
            F.teleport(g, *map_ids('TIN_TOWER_ROOF'), 6, 9, settle=150)
            T.set_hour(g, 6)
            g.tick(100)
        return f
    for nm, full in (('Tin Tower dawn: nothing found', False), ('Tin Tower dawn: everything found', True)):
        run(nm, 'Tin Tower dawn', s_vig(full), lambda g: g.press('up', 16, 4), lambda g: T.flag(g, 53), limit=9000)
    # --- sealed hall (disturb) : stage in the hall and choose the first option
    def s_hall(g):
        F.teleport(g, *map_ids('WHIRL_ISLAND_SEALED_HALL'), 9, 15, settle=150)
        g.tick(100)
    def t_hall(g):
        set_facing(g, 'up')
        g.press('a', 4, 30)
        for _ in range(5):
            g.tick(40)
            g.press('a', 4, 20)
    run('Whirl Islands sealed hall: disturb', 'Beneath the Whirl Islands', s_hall, t_hall, lambda g: T.flag(g, 65), limit=6000)
    # --- the Station power scene: switches B, A, C
    def s_station(g):
        T.setflag(g, 76)
        F.teleport(g, *map_ids('ROCKET_STATION_1F'), 1, 9, settle=150)
        g.tick(100)
    def t_station(g):
        for stand in ((1, 9), (1, 2), (1, 13)):
            F.teleport(g, *map_ids('ROCKET_STATION_1F'), *stand, settle=100)
            g.tick(60)
            set_facing(g, 'left')
            g.press('a', 4, 30)
            T.mash(g, 200, button='b')
    run('Rocket Station: power restored (3 switches)', 'Rocket Research Station', s_station, t_station, lambda g: T.flag(g, 77), limit=3000, note='includes the three switch interactions')
    # --- quiet water: 10 s of waiting is inherent
    def s_quiet(g):
        T.setflag(g, 69)
        F.teleport(g, *map_ids('LAKE_OF_RAGE'), 24, 27, settle=150)
        T.set_hour(g, 6)
        g.tick(100)
    starts = []
    def t_quiet(g):
        bank, addr = g.sym['QuietWait']
        g.pb.hook_register(bank, addr, lambda c: starts.append(g.frame), None)
        set_facing(g, 'up')
        g.press('a', 4, 30)
        for _ in range(14):
            g.tick(30)
            if starts:
                break
            g.press('a', 4, 10)
        g.tick(620)
    run('Suicune: the Quiet Water (10 s wait included)', 'Presence layer', s_quiet, t_quiet, lambda g: T.flag(g, 70), limit=4000, note='ten seconds of required stillness')
    os.makedirs(os.path.join(ROOT, 'docs', 'review', 'data'), exist_ok=True)
    with open(os.path.join(ROOT, 'docs', 'review', 'data', 'scene-durations.csv'), 'w', newline='') as f:
        cw = csv.writer(f)
        cw.writerow(['scene', 'adventure', 'frames', 'seconds', 'max_sprites', 'max_per_line', 'frames_missed_pct', 'finished', 'note'])
        for r in RESULTS:
            cw.writerow([r['scene'], r['adventure'], r['frames'], '%.1f' % r['seconds'], r['sprites'], r['line'], '%.1f' % r['lag'], r['finished'], r['note']])
    out = ['<!-- generated by utils/review/measure_scenes.py -->', '# Staged scene durations (emulator)\n',
           '**Evidence kind: STAGED.** Each row is a scene run in the emulator from an injected state (map, hour, weather and story flags placed directly), the trigger pressed, text advanced as fast as possible (B every 12 frames, so the player reads nothing). The time is the **minimum scripted duration** of the scene, 60 frames = 1 s. It is not a play-through and not a measure of enjoyment: a real player reads, which the reading model (`region-stats.md`) estimates separately. Measured on the 4 MiB build by `utils/review/measure_scenes.py`.\n',
           '| Scene | Adventure | Frames | Seconds (minimum) | Max sprites on screen (of 40) | Frames missed % | Finished | Note |', '|---|---|---:|---:|---:|---:|---|---|']
    for r in RESULTS:
        out.append('| %s | %s | %d | %.1f | %d | %.1f | %s | %s |' % (r['scene'], r['adventure'], r['frames'], r['seconds'], r['sprites'], r['lag'], 'yes' if r['finished'] else 'NO (limit)', r['note']))
    with open(os.path.join(ROOT, 'docs', 'review', 'staged-scene-durations.md'), 'w') as f:
        f.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
