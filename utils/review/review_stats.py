"""Regional and progression statistics (STATIC counts, MODEL reading times)."""
import csv
import os
from collections import Counter, defaultdict

import model

READ_SEC_PER_WORD = 0.30     # MODEL: a casual reader at the default text speed, about 200 words a minute
READ_SEC_PER_PRESS = 0.5     # MODEL: the button press to move on


def obj_counts(mp):
    t = n = i = 0
    for o in mp.objects:
        if o['type'] in ('OBJECTTYPE_TRAINER', 'OBJECTTYPE_GENERICTRAINER'):
            t += 1
        elif o['type'] in ('OBJECTTYPE_SCRIPT', 'OBJECTTYPE_COMMAND'):
            n += 1
        elif o['kind'] in ('itemball_event', 'tmhmball_event', 'keyitemball_event'):
            i += 1
    i += sum(1 for b in mp.bgs if 'BGEVENT_ITEM' in b['kind'])
    return t, n, i


def scene_triggers(mp):
    return sum(1 for c in mp.coords if c['scene'] and c['scene'] != 'SCENE_ALWAYS')


def build(mm, bb, w, HEADER, OUT):
    stage_blocks = defaultdict(list)
    for b in bb:
        if b.region == 'phone':
            continue
        stage_blocks[b.stage or 'Expansion scripts (stage-less)'].append(b)
    order = [t for t, _ in model.STAGES]
    rows = []
    for title in order:
        maps = [m for m in mm.values() if m.stage == title]
        base = [b for b in stage_blocks.get(title, []) if not b.adventure]
        new = [b for b in stage_blocks.get(title, []) if b.adventure]
        rows.append((title, len(maps), len(base), sum(b.words for b in base), sum(b.presses for b in base),
                     sum(obj_counts(m)[0] for m in maps), sum(obj_counts(m)[1] for m in maps), sum(obj_counts(m)[2] for m in maps),
                     sum(scene_triggers(m) for m in maps), sum(sum(m.cin.values()) for m in maps), len(new), sum(b.words for b in new)))
    ex = stage_blocks.get('Expansion scripts (stage-less)', [])
    out = [HEADER, '# Regional and progression statistics\n',
           'Evidence: **STATIC** counts from the source (`maps/*.asm`, `data/maps/maps.asm`) and **MODEL** reading times (%.2f s per word + %.1f s per button press: a casual reader; not a measurement of any player).\n' % (READ_SEC_PER_WORD, READ_SEC_PER_PRESS),
           'Stages follow the base game\'s gym order (see `utils/review/model.py`). The expansion\'s *scripts* (`data/events/*.asm`) are not on a map, so they appear in their own row; the expansion\'s new maps are counted in the stage of their landmark. "Scene triggers" are coord events that fire a scripted scene when the player steps on a square (mandatory if the scene is not flag-guarded; see `interruptions.md`).\n',
           '| Stage | Maps | Text blocks | Words | Button presses | Reading time (model) | Trainer fights | NPCs | Items | Scene triggers | Cinematic commands | Expansion blocks on its maps (words) |',
           '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    tot = [0] * 11
    for r in rows:
        title, nm, nb, nw, npress, tr, npc, it, scn, cin, nn, nnw = r
        out.append('| %s | %d | %d | %d | %d | %.0f min | %d | %d | %d | %d | %d | %d (%d) |' % (title, nm, nb, nw, npress, (nw * READ_SEC_PER_WORD + npress * READ_SEC_PER_PRESS) / 60, tr, npc, it, scn, cin, nn, nnw))
        for i, v in enumerate((nm, nb, nw, npress, tr, npc, it, scn, cin, nn, nnw)):
            tot[i] += v
    out.append('| **Total (maps)** | %d | %d | %d | %d | %.0f min | %d | %d | %d | %d | %d | %d (%d) |' % (tot[0], tot[1], tot[2], tot[3], (tot[2] * READ_SEC_PER_WORD + tot[3] * READ_SEC_PER_PRESS) / 60, tot[4], tot[5], tot[6], tot[7], tot[8], tot[9], tot[10]))
    out.append('| Expansion scripts (no map) | | %d | %d | %d | %.0f min | | | | | | |' % (len(ex), sum(b.words for b in ex), sum(b.presses for b in ex), (sum(b.words for b in ex) * READ_SEC_PER_WORD + sum(b.presses for b in ex) * READ_SEC_PER_PRESS) / 60))
    out.append('\n## By region\n')
    out.append('| Region | Maps | Base-game text blocks | Words | Trainer fights | Scene triggers |')
    out.append('|---|---:|---:|---:|---:|---:|')
    for reg in ('johto', 'kanto', 'orange-islands'):
        maps = [m for m in mm.values() if m.region == reg]
        blocks = [b for b in bb if b.region == reg and not b.adventure]
        out.append('| %s | %d | %d | %d | %d | %d |' % (reg, len(maps), len(blocks), sum(b.words for b in blocks), sum(obj_counts(m)[0] for m in maps), sum(scene_triggers(m) for m in maps)))
    out.append('\n## Text by kind (whole game, including the expansion)\n')
    out.append('| Kind | Blocks | Words | Average words per block | Average button presses |')
    out.append('|---|---:|---:|---:|---:|')
    for kind in ('npc', 'trainer', 'sign', 'scene', 'phone', 'note'):
        bl = [b for b in bb if b.kind == kind]
        if bl:
            out.append('| %s | %d | %d | %.1f | %.1f |' % (kind, len(bl), sum(b.words for b in bl), sum(b.words for b in bl) / len(bl), sum(b.presses for b in bl) / len(bl)))
    base = [b for b in bb if not b.adventure and b.region != 'phone']
    new = [b for b in bb if b.adventure]

    def avg(bl, f):
        return sum(f(b) for b in bl) / max(1, len(bl))
    out.append('\n## The expansion against the base game\n')
    out.append('| | Blocks | Words | Words per block | Presses per block |')
    out.append('|---|---:|---:|---:|---:|')
    for name, bl in (('Base game (maps)', base), ('Expansion, all', new), ('Expansion without Field Notes', [b for b in new if b.kind != 'note']), ('Expansion Field Notes only', [b for b in new if b.kind == 'note'])):
        out.append('| %s | %d | %d | %.1f | %.1f |' % (name, len(bl), sum(b.words for b in bl), avg(bl, lambda b: b.words), avg(bl, lambda b: b.presses)))
    out.append('\n## The 25 most text-heavy maps (base game)\n')
    cnt = Counter()
    nbm = Counter()
    for b in base:
        cnt[b.map] += b.words
        nbm[b.map] += 1
    out.append('| Map | Region | Words | Blocks |')
    out.append('|---|---|---:|---:|')
    for name, wd in cnt.most_common(25):
        out.append('| %s | %s | %d | %d |' % (name, mm[name].region, wd, nbm[name]))
    w('region-stats.md', '\n'.join(out) + '\n')
    os.makedirs(os.path.join(OUT, 'data'), exist_ok=True)
    with open(os.path.join(OUT, 'data', 'maps.csv'), 'w', newline='', encoding='utf-8') as f:
        cw = csv.writer(f)
        cw.writerow(['map', 'region', 'stage', 'landmark', 'objects', 'bg_events', 'scene_triggers', 'warps', 'text_blocks', 'words', 'strands', 'cinematic_commands'])
        per = defaultdict(list)
        for b in bb:
            per[b.map].append(b)
        for n, m in sorted(mm.items()):
            bl = per.get(n, [])
            cw.writerow([n, m.region, m.stage, m.landmark, len(m.objects), len(m.bgs), scene_triggers(m), len(m.warps), len(bl), sum(b.words for b in bl), '; '.join(m.strands), sum(m.cin.values())])
