"""Character and storyline inventory (STATIC): who speaks where, how much, and the order of a character's appearances."""
import re
from collections import Counter, defaultdict

import model

# characters whose continuity across appearances the review follows (speaker names as the model attributes them)
RECURRING = ['Rival', 'Lyra', 'Elm', 'Oak', 'Mom', 'Lance', 'Red', 'Blue', 'Eusine', 'Kurt', 'Molly', 'Hale', 'Giovanni', 'Misty', 'Morty', 'Clair', 'Jasmine', 'Falkner',
             'Bugsy', 'Whitney', 'Chuck', 'Pryce', 'Sabrina', 'Bill', 'Buena', 'Copycat', 'Drake', 'Cissy', 'Danny', 'Rudy', 'Luana', 'Tracey', 'Ash', 'Sammy', 'Marauder']


def build(mm, bb, w, HEADER, OUT):
    order = {t: i for i, (t, _) in enumerate(model.STAGES)}
    spk = defaultdict(list)
    for b in bb:
        if b.kind in ('npc', 'scene'):
            spk[b.speaker].append(b)
    out = [HEADER, '# Character and storyline inventory\n',
           'STATIC: from the dialogue model (`utils/review/model.py`). Speakers are attributed from the map objects (sprite) and the label or a leading "Name:" in the text, so ordinary NPCs appear by **sprite class** ("Hiker", "Gramps"): the game gives most of them no name. Named characters are those listed in `model.NAMED`. Attribution is heuristic; a block whose speaker could not be found is "Scene / narration".\n',
           '## Named characters\n',
           '| Character | Blocks | Words | Maps | Regions | First stage | Last stage | In the expansion | Phone | Longest line (words) |',
           '|---|---:|---:|---:|---|---|---|---:|---:|---:|']
    phone = Counter(b.speaker.replace(' (phone)', '') for b in bb if b.kind == 'phone')
    rows = []
    for c in model.NAMED:
        bl = spk.get(c, [])
        ex = [b for b in bb if b.adventure and (b.speaker == c)]
        if not bl and not phone.get(c):
            continue
        stages = sorted(set(b.stage for b in bl if b.stage), key=lambda s: order.get(s, 99))
        regions = sorted(set(b.region for b in bl))
        rows.append((c, len(bl), sum(b.words for b in bl), len(set(b.map for b in bl)), ', '.join(regions), stages[0][:2] if stages else '', stages[-1][:2] if stages else '', len(ex), phone.get(c, 0), max([b.words for b in bl] or [0])))
    for r in sorted(rows, key=lambda r: -r[1]):
        out.append('| %s | %d | %d | %d | %s | %s | %s | %d | %d | %d |' % r)
    # sequences
    out.append('\n## Continuity: where each recurring character appears, in progression order\n')
    out.append('A row is a stage; the number is how many text blocks the character speaks there. Gaps and jumps in a story show here (for example a character who disappears for three stages, or an arc that exists only in one region).\n')
    stage_names = [t for t, _ in model.STAGES]
    out.append('| Character | ' + ' | '.join(t.split(' ')[0] for t in stage_names) + ' |')
    out.append('|---|' + '---:|' * len(stage_names))
    for c in RECURRING:
        bl = spk.get(c, [])
        if not bl:
            continue
        cnt = Counter(b.stage for b in bl)
        out.append('| %s | ' % c + ' | '.join(str(cnt.get(t, '')) if cnt.get(t) else '' for t in stage_names) + ' |')
    out.append('\nStage codes: ' + '; '.join('%s = %s' % (t.split(' ')[0], t) for t in stage_names))
    # each recurring character: ordered appearances (map list)
    out.append('\n## Appearance order of the main recurring characters\n')
    for c in ['Rival', 'Lyra', 'Elm', 'Eusine', 'Lance', 'Kurt', 'Molly', 'Oak', 'Red', 'Blue']:
        bl = spk.get(c, [])
        if not bl:
            continue
        seq = []
        for b in sorted(bl, key=lambda x: (order.get(x.stage, 99), x.map, x.line)):
            if not seq or seq[-1][0] != b.map:
                seq.append([b.map, 0, b.stage[:2] if b.stage else ''])
            seq[-1][1] += 1
        out.append('**%s** (%d blocks, %d places): ' % (c, len(bl), len(seq)) + ' → '.join('%s%s' % (m, ' ×%d' % n if n > 1 else '') + (' [%s]' % st if st else '') for m, n, st in seq))
        out.append('')
    # ordinary classes
    out.append('## Ordinary NPC and trainer classes (by sprite or trainer class)\n')
    out.append('| Class | Blocks | Words | Avg words |')
    out.append('|---|---:|---:|---:|')
    cls = defaultdict(list)
    for b in bb:
        if b.kind in ('npc', 'trainer') and b.speaker not in model.NAMED and not b.adventure:
            cls[b.speaker].append(b)
    for c, bl in sorted(cls.items(), key=lambda kv: -len(kv[1]))[:40]:
        out.append('| %s | %d | %d | %.1f |' % (c, len(bl), sum(b.words for b in bl), sum(b.words for b in bl) / len(bl)))
    # storylines: the strands
    out.append('\n## Storylines (strands)\n')
    out.append('A strand is a set of maps (patterns in `model.py`). Blocks and words are the strand\'s maps\' text, so a strand shares text with the region it is in.\n')
    out.append('| Strand | Maps | Blocks | Words | Characters (most lines) |')
    out.append('|---|---:|---:|---:|---|')
    per_map = defaultdict(list)
    for b in bb:
        per_map[b.map].append(b)
    for s in sorted(set(x for m in mm.values() for x in m.strands)):
        maps = [m for m in mm.values() if s in m.strands]
        bl = [b for m in maps for b in per_map.get(m.name, [])]
        top = Counter(b.speaker for b in bl if b.speaker in model.NAMED).most_common(4)
        out.append('| %s | %d | %d | %d | %s |' % (s, len(maps), len(bl), sum(b.words for b in bl), ', '.join('%s (%d)' % t for t in top)))
    w('character-inventory.md', '\n'.join(out) + '\n')
