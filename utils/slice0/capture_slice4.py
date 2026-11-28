#!/usr/bin/env python3
"""Captures the Slice 4 review frames (Presence layer sightings and rumor) into docs/slice4-screens/ (run from the repository root after `make`)."""
import os
import sys

sys.path.insert(0, '.')
sys.path.insert(0, 'utils/slice0')
import capture
from capture import shot, newgame
from qa.gb import fixtures as F
from qa.gb.consts import map_ids
from qa.gb.sweep import set_facing
from qa.tests import test_slice0 as T
from qa.tests import test_slice4 as S

capture.OUT = 'docs/slice4-screens'


def sighting(name, beast, hour, weather):
    g = newgame()
    S.arrive(g, 'ROUTE_36', 12)
    S.place(g, beast, *map_ids('ROUTE_36'))
    g.tick(60)
    T.set_hour(g, hour)
    g.wr('wCurWeather', weather)
    shots = []
    for k in range(70):
        g.tick(8)
        if k % 6 == 0 and len(shots) < 8:
            shots.append(shot(g))
    capture.montage(name, shots, cols=4)


def rumor():
    g = newgame()
    F.teleport(g, *map_ids('ECRUTEAK_CITY'), 15, 22, settle=150)
    g.tick(100)
    S.place(g, 1, *map_ids('ROUTE_37'))
    set_facing(g, 'right')
    g.press('a', 4, 30)
    shots = []
    for k in range(3):
        g.tick(90)
        shots.append(shot(g))
        g.press('a', 4, 30)
    capture.montage('rumor.png', shots, cols=3)


if __name__ == '__main__':
    os.makedirs(capture.OUT, exist_ok=True)
    os.makedirs(capture.WORK, exist_ok=True)
    sighting('raikou-storm.png', S.RAIKOU, 12, S.WEATHER_THUNDERSTORM)
    sighting('entei-night.png', S.ENTEI, 22, 0)
    sighting('suicune-dawn.png', S.SUICUNE, 6, 0)
    rumor()
