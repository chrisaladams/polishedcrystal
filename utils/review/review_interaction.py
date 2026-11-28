"""Interaction profile of each adventure (STATIC): what the player *does* besides reading: choices, battles, rewards, movement, Pokemon on screen.

Counts commands in the adventure's scripts (the Awakening's data/events files and new maps) or in the maps of a base-game arc. It shows the *mix* of verbs; it cannot say whether the verbs are fun.
"""
import re
from collections import defaultdict

import adventures as A
import model

VERBS = [
    ('Text boxes (presses)', None),
    ('Choices (yes/no, menus)', r'^\s*(yesorno|verticalmenu|loadmenu|multiplecoords)'),
    ('Battles started', r'^\s*(startbattle|loadtrainer|loadwildmon)\b|\bgeneric?trainer\b|^\s*trainer\s'),
    ('Items or Pokemon given', r'^\s*(verbosegiveitem|giveitem|verbosegivetmhm|givepoke|verbosegivekeyitem|givekeyitem|verbosegiveitem)'),
    ('Character movement', r'^\s*(applymovement|follow|scene_enter)\b'),
    ('Pokemon seen or heard', r'^\s*(cry|pokepic|scene_clone|appear)\b'),
    ('Effects (tint, flash, shake, pan)', r'^\s*(scene_tint|scene_pulse|scene_flash|earthquake|scene_pan|scene_silhouette|scene_shadow)\b'),
    ('Puzzle or timing routines', r'^\s*callasm\s+(Mirror|Breath|Quiet|StationSwitch|SproutBell|Count|Presence|GetTide|Rite)'),
]


def count_text(files, blocks_by_file):
    pr = 0
    for f in files:
        for b in blocks_by_file.get(f, []):
            pr += b.presses
    return pr


def build(mm, bb, w, HEADER, OUT):
    by_file = defaultdict(list)
    for b in bb:
        if b.origin == 'awakening' or b.adventure:
            by_file[b.file].append(b)
        else:
            by_file[b.file].append(b)
    # Awakening: group by adventure id of the catalogue (files)
    groups = {}
    for path, adv in model.EXPANSION_EVENT_FILES.items():
        groups.setdefault(adv, []).append(path)
    for m, adv in model.EXPANSION_MAPS.items():
        groups.setdefault(adv, []).append('maps/%s.asm' % m)
    out = [HEADER, '# Interaction profile: what the player does besides reading\n',
           'Evidence: **STATIC** command counts in each adventure\'s scripts. It shows the *mix of verbs* (how many text boxes against choices, battles, rewards, movement, Pokemon on screen, effects, and puzzle or timing routines). It **cannot** say whether any of those verbs is fun, and counts overlap where scripts share files.\n',
           '## The Awakening of Johto v2, by adventure (its own scripts)\n',
           '| Adventure | ' + ' | '.join(v[0] for v in VERBS) + ' |',
           '|---|' + '---:|' * len(VERBS)]
    tot = [0] * len(VERBS)
    for adv, files in sorted(groups.items()):
        row = []
        src = ''
        for f in files:
            src += model.read(f) + '\n'
        for i, (label, rx) in enumerate(VERBS):
            if rx is None:
                n = sum(b.presses for f in files for b in by_file.get(f, []) if b.origin == 'awakening' or b.adventure)
            else:
                n = len(re.findall(rx, src, re.M))
            row.append(n)
            tot[i] += n
        out.append('| %s | ' % adv + ' | '.join(str(x) for x in row) + ' |')
    out.append('| **Total** | ' + ' | '.join(str(x) for x in tot) + ' |')
    out.append('\n## Base-game and Link Edition arcs, for comparison (the adventure catalogue\'s maps)\n')
    out.append('Counts are over the whole map files of the arc (so they include shared maps and ordinary trainers). Text boxes are the presses of the base and Link Edition text on those maps.\n')
    out.append('| Arc | ' + ' | '.join(v[0] for v in VERBS) + ' |')
    out.append('|---|' + '---:|' * len(VERBS))
    for (aid, name, st, role, stage, pre, mech, rew, concl, maps, src_) in A.ADVENTURES:
        if st not in ('BASE', 'LINK') or not maps:
            continue
        src = ''
        files = []
        for m in maps:
            f = 'maps/%s.asm' % m
            try:
                src += model.read(f) + '\n'
                files.append(f)
            except FileNotFoundError:
                pass
        row = []
        for label, rx in VERBS:
            if rx is None:
                row.append(sum(b.presses for f in files for b in by_file.get(f, []) if b.origin != 'awakening'))
            else:
                row.append(len(re.findall(rx, src, re.M)))
        out.append('| %s %s | ' % (aid, name[:60]) + ' | '.join(str(x) for x in row) + ' |')
    out.append('\n**Reading the two tables.** Compare the *Battles started* and *Items or Pokemon given* columns: the base game\'s arcs are built around them (a gym, a rival, a Rocket floor); every built Awakening adventure has none or almost none, and the expansion\'s verbs are text, inspecting a square, a yes/no, a tint or a flash, and (in four adventures) one puzzle or timing routine. That is a description, not a verdict.')
    w('interaction-profile.md', '\n'.join(out) + '\n')
