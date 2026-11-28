"""Inventory of the game's scripted scenes ("cinematics"): where, which techniques, how long (MODEL), and how much text they carry (STATIC)."""
import re
from collections import Counter, defaultdict

import model
import review_common as rc

# Curated narrative purpose for the scenes the review looked at closely (everything else is listed without a purpose: reviewer judgement is not generated).
PURPOSE = {
    'CeruleanCaveB1F': 'Mewtwo speaks, clones of your team (the movie)', 'PokemonMansionB1F': 'the flight log and the lab lights (the movie)',
    'CinnabarLab': 'Celebi time-travel vision (the movie)', 'IlexForest': 'the forest, Celebi, the Marauder (the movie)',
    'FireIsland': 'beacon pulses (The Power of One)', 'IceIsland': 'beacon pulses (The Power of One)', 'LightningIsland': 'beacon pulses (The Power of One)',
    'RuinsOfAlphInnerChamber': 'Unown dream illusions (the movie)', 'PalletTown': 'the Pallet finals',
}


def classify(techs, cin, frames, presses):
    if not techs:
        return 'staging by text and walking only'
    if set(techs) <= {'colour', 'flash', 'shake', 'emote/particles'}:
        return 'colour, flash and sound over a static screen'
    if 'camera' in techs or 'Pokemon picture' in techs or 'title card' in techs or 'silhouette' in techs:
        return 'staged: camera, picture, silhouette or title'
    return 'staged: characters move'


def scenes():
    rows = []
    paths = [('maps/%s.asm' % n, n) for n in sorted(model.EXPANSION_MAPS)]
    return rows


def build(mm, bb, w, HEADER, OUT):
    rows = []
    sources = []
    for name in mm:
        sources.append(('maps/%s.asm' % name, name, 'base' if name not in model.EXPANSION_MAPS else 'expansion'))
    for path, adv in model.EXPANSION_EVENT_FILES.items():
        sources.append((path, adv, 'expansion'))
    for path, name, origin in sources:
        try:
            bd = rc.bodies(path)
            tx = rc.text_labels(path)
        except FileNotFoundError:
            continue
        for label, body in bd.items():
            s = rc.script_summary(path, label, body, tx)
            n_scene = sum(v for k, v in s['cin'].items() if k.startswith('scene_') or k in ('earthquake', 'pokepic'))
            # a "cinematic" script: uses the scene library / quake / picture, or a long movement sequence with several effects
            fx = sum(v for k, v in s['cin'].items() if k in ('showemote', 'musicfadeout', 'playmusic', 'cry', 'applymovement', 'follow', 'appear', 'disappear'))
            if n_scene >= 2 or (n_scene >= 1 and fx >= 2) or fx >= 8:
                rows.append(dict(path=path, where=name, label=label, origin=origin, **s, nscene=n_scene, fx=fx))
    def cat(r):
        return classify(r['techniques'], r['cin'], r['frames'], r['presses'])
    out = [HEADER, '# Cinematic inventory\n',
           'Evidence: **STATIC** (commands in each script; the text the script shows) and **MODEL** (effect frames: pauses + 8 per flash + 36 per pulse + 8 per tint + quake frames + about 64 per movement command; it ignores text and walking time). It lists every script that uses the scene library or stacks several effects. **It cannot say whether a scene is good**; the review\'s own assessments of notable scenes are in `master-creative-review.md` (Part 7).\n',
           'Presentation categories: *staging by text and walking only* (movement and dialogue, no effect), *colour, flash and sound over a static screen* (the expansion\'s main technique), *staged: characters move*, *staged: camera, picture, silhouette or title*.\n']
    by = defaultdict(list)
    for r in rows:
        by[(r['origin'], cat(r))].append(r)
    out.append('## Counts by origin and presentation category\n')
    out.append('| Origin | Category | Scenes | Average effect frames | Average text presses |')
    out.append('|---|---|---:|---:|---:|')
    for (o, c), rs in sorted(by.items()):
        out.append('| %s | %s | %d | %.0f | %.1f |' % (o, c, len(rs), sum(r['frames'] for r in rs) / len(rs), sum(r['presses'] for r in rs) / len(rs)))
    tech = defaultdict(Counter)
    for r in rows:
        for t in r['techniques']:
            tech[r['origin']][t] += 1
    out.append('\n## Techniques used (scenes using each)\n')
    ts = sorted(set(t for c in tech.values() for t in c))
    out.append('| Technique | Base game | Expansion |')
    out.append('|---|---:|---:|')
    for t in ts:
        out.append('| %s | %d | %d |' % (t, tech['base'][t], tech['expansion'][t]))
    out.append('\n## The expansion\'s scenes\n')
    out.append('| Source | Script | Techniques | Effect frames | Text presses | Category |')
    out.append('|---|---|---|---:|---:|---|')
    for r in sorted([r for r in rows if r['origin'] == 'expansion'], key=lambda r: (r['path'], r['label'])):
        out.append('| `%s` | `%s` | %s | %d | %d | %s |' % (r['path'].replace('data/events/', '').replace('maps/', ''), r['label'], ', '.join(r['techniques']), r['frames'], r['presses'], cat(r)))
    out.append('\n## The base game\'s scenes (the 60 with the most effects)\n')
    out.append('| Map | Script | Techniques | Effect frames | Text presses | Category | Strand or note |')
    out.append('|---|---|---|---:|---:|---|---|')
    base = [r for r in rows if r['origin'] == 'base']
    for r in sorted(base, key=lambda r: -(r['nscene'] * 3 + r['fx']))[:60]:
        out.append('| %s | `%s` | %s | %d | %d | %s | %s |' % (r['where'], r['label'], ', '.join(r['techniques']), r['frames'], r['presses'], cat(r), PURPOSE.get(r['where'], ', '.join(mm[r['where']].strands) if r['where'] in mm else '')))
    out.append('\nTotal: %d scripted scenes found (%d base game, %d expansion).\n' % (len(rows), len(base), len(rows) - len(base)))
    w('cinematic-inventory.md', '\n'.join(out) + '\n')
