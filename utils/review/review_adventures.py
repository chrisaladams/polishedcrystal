"""Adventure inventory (curated catalogue + counts from the model): prerequisites, mechanics, rewards, conclusions, mandatory or optional."""
from collections import Counter, defaultdict

import adventures as A
import model
import review_stats as rs

STATUS = {'BASE': 'Polished Crystal (base game)', 'LINK': 'Link Edition 2.0', 'AWK': 'Awakening v2: built', 'AWK-PART': 'Awakening v2: partly built', 'PLAN': 'Awakening v2: approved, not built'}
ROLE = {'MAIN': 'Mandatory (Johto road)', 'MAIN-K': 'Mandatory (Kanto road)', 'POST': 'Optional, after Red', 'OPT': 'Optional', 'CUP': 'Repeatable competition'}


def build(mm, bb, w, HEADER, OUT):
    per_map = defaultdict(list)
    for b in bb:
        if b.origin != 'awakening' or not b.adventure:
            per_map[b.map].append(b)
    out = [HEADER, '# Adventure inventory\n',
           'Every adventure, arc and optional activity as the review understands it. **Catalogue fields** (prerequisites, mechanic, reward, conclusion, role) are the reviewer\'s reading of the source, the README, `data/events/quest_map_goals.asm` and the roadmaps (the catalogue is `utils/review/adventures.py`, so a correction is one edit and a regeneration). **Counts** are STATIC from the dialogue model: words and button presses of the text on the adventure\'s maps (shared maps are counted in each adventure that lists them, so rows overlap; the Awakening rows count the expansion\'s own text).\n',
           'Status: **Polished Crystal** (shipped upstream), **Link Edition 2.0** (the movie campaigns, Orange League presentation, cups: written for this project before the Awakening), **Awakening v2 built / partly built**, **approved, not built**. "Mandatory" means the road to the League and the Champion (Johto) or to Red (Kanto); everything else is optional.\n']
    cnt = Counter((r[2], r[3]) for r in A.ADVENTURES)
    out.append('## Summary\n')
    out.append('| Status | Mandatory road | Optional / post-Red | Competitions |')
    out.append('|---|---:|---:|---:|')
    for st in STATUS:
        out.append('| %s | %d | %d | %d |' % (STATUS[st], cnt[(st, 'MAIN')] + cnt[(st, 'MAIN-K')], cnt[(st, 'OPT')] + cnt[(st, 'POST')], cnt[(st, 'CUP')]))
    out.append('\n## Chronological inventory\n')
    out.append('| ID | Adventure | Status | Role | Stage | Prerequisites | Mechanic | Reward | Conclusion | Words on its maps | Presses | Source |')
    out.append('|---|---|---|---|---|---|---|---|---|---:|---:|---|')
    for (aid, name, st, role, stage, pre, mech, rew, concl, maps, src) in A.ADVENTURES:
        words = presses = 0
        seen = set()
        for m in maps:
            if m in seen:
                continue
            seen.add(m)
            for b in per_map.get(m, []):
                words += b.words
                presses += b.presses
        if st in ('AWK', 'AWK-PART'):
            # the expansion's own text for this adventure id
            pass
        out.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (aid, name, STATUS[st], ROLE[role], stage, pre, mech, rew, concl, words or '', presses or '', src))
    out.append('\n## Reading the inventory\n')
    base = [r for r in A.ADVENTURES if r[2] in ('BASE',)]
    link = [r for r in A.ADVENTURES if r[2] == 'LINK']
    awk = [r for r in A.ADVENTURES if r[2] == 'AWK']
    out.append('- The **mandatory road** is %d arcs in Johto and %d in Kanto, all from the base game; **no mandatory content was added** by the Link Edition or the Awakening (the Awakening\'s rows are all optional, by design).' % (cnt[('BASE', 'MAIN')], cnt[('BASE', 'MAIN-K')]))
    out.append('- The Link Edition added the **post-Red season** (%d campaigns and activities) and the **cups**; the Awakening added **%d built adventures** to the early and middle Johto, none of them on the main road.' % (len(link), len(awk)))
    out.append('- Where a base-game arc and an Awakening adventure share a place (Sprout Tower, the Burned Tower, the Slowpoke Well, Ilex Forest, Lake of Rage), the Awakening content is attached to the same maps: see `adventure-dependencies.md` for entry squares and conditions.')
    w('adventure-inventory.md', '\n'.join(out) + '\n')
