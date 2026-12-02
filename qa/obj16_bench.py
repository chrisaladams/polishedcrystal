#!/usr/bin/env python3
"""8x8 against 8x16 overworld: population, OAM, scanlines, frame pacing over several walk seeds (PyBoy).

  QA_ROM=<rom> PYTHONPATH=. python3 qa/obj16_bench.py TAG [map] [seeds] > out.jsonl

Runs the large-follower walk scenarios (qa/large_prototype.py run_walk: 70 steps x three times of day) with
`seeds` different walker seeds, so the means are not one path's luck. One JSON line per run.
"""
import json
import sys

from qa import large_prototype as P
from qa.gb import wildpop

SCENARIOS = (('small follower', 'PIDGEY', ()), ('Charizard follower', 'CHARIZARD', ()),
             ('Charizard + wild Charizards', 'CHARIZARD', ('CHARIZARD',)),
             ('small + wild Charizards', 'PIDGEY', ('CHARIZARD',)),
             ('small + wild Charizard/Rapidash/Persian', 'PIDGEY', ('CHARIZARD', 'RAPIDASH', 'PERSIAN')),
             ('Charizard + wild Charizard/Rapidash/Persian', 'CHARIZARD', ('CHARIZARD', 'RAPIDASH', 'PERSIAN')))


def main(argv):
    tag = argv[1]
    const = argv[2] if len(argv) > 2 else 'ROUTE_29'
    seeds = int(argv[3]) if len(argv) > 3 else 5
    orig = wildpop.Sampler
    for seed in range(seeds):
        wildpop.Sampler = lambda g, seed=11, _s=seed: orig(g, seed=seed + _s)
        for label, lead, plant in SCENARIOS:
            real_planter = P.Planter
            P.Planter = lambda g, rng, _p=plant, _sd=seed: real_planter(g, __import__('random').Random(5 + _sd), species=_p or ('CHARIZARD',))
            try:
                r = P.run_walk(label, lead, bool(plant), const, 70)
            finally:
                P.Planter = real_planter
            r.update({'tag': tag, 'seed': seed})
            print(json.dumps(r), flush=True)


if __name__ == '__main__':
    main(sys.argv)
