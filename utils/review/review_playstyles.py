"""Playstyle exposure model (MODEL) and the evidence ledger: what kind of evidence exists for each claim (STATIC / MODEL / STAGED / NATURAL)."""
import glob
import json
import os
from collections import Counter, defaultdict

import model
import review_stats as rs

# The first step of each Awakening of Johto adventure and how a player could reach it (reviewer's judgement; see adventure-dependencies.md).
ADVENTURE_ENTRY = {
    'Field Notes': 'signposted', 'Elm research': 'signposted', 'Sprout Tower bells': 'hinted', 'Secrets of Alph': 'signposted',
    "Kurt's season": 'hinted', 'Goldenrod lost and found': 'hidden', 'Beneath the Whirl Islands': 'hinted',
    'Presence layer / the Three Beasts': 'hinted', 'Echoes of the Forest': 'obscure', 'Tin Tower dawn': 'obscure',
    'Dragon Legacy': 'hidden', 'Rocket Research Station': 'obscure',
}
STYLES = [('Casual: follows the Field Book, talks to who is in the way', {'signposted'}),
          ('Explorer: also follows hints and tries visible things', {'signposted', 'hinted', 'hidden'}),
          ('Completionist: finds everything, including hidden and obscure entries', {'signposted', 'hinted', 'hidden', 'obscure'})]


def build(mm, bb, w, HEADER, OUT):
    adv = defaultdict(list)
    for b in bb:
        if b.adventure:
            adv[b.adventure].append(b)
    out = [HEADER, '# Playstyle exposure model and evidence ledger\n',
           '## Evidence ledger: what kind of evidence this review has\n',
           '| Kind | Meaning | What exists |',
           '|---|---|---|',
           '| **STATIC** | read from the source | the dialogue and map model, flags and conditions, cinematic commands, counts (`utils/review/*`) |',
           '| **MODEL** | an estimate from a stated assumption | reading time (0.30 s/word + 0.5 s/press), playstyle exposure below, landmark-distance backtracking |',
           '| **STAGED** | measured in the emulator from an injected state | the regression suite (provenance strings below), scene durations (`staged-scene-durations.md`), sprite and frame-pacing measures |',
           '| **NATURAL** | a person played it | **nothing** is logged: the issue ledger\'s L9 (no natural playthrough from New Bark to the postgame) is still open |\n',
           'No number in this review is a measurement of enjoyment, difficulty or how long a real player takes.\n']
    # test provenance from the latest results
    runs = sorted(glob.glob(os.path.join(model.ROOT, 'qa', 'reports', 'runs', '2026*')))
    prov = Counter()
    n = 0
    if runs:
        for d in runs[-3:]:
            try:
                r = json.load(open(os.path.join(d, 'results.json')))
            except Exception:
                continue
            res = r['results'] if isinstance(r, dict) else r
            if len(res) < 40:
                continue
            for e in res:
                if e['name'].startswith('test_slice') and e['status'] == 'pass':
                    prov[e.get('provenance', '')] += 1
                    n += 1
            break
    out.append('## Provenance of the expansion\'s regression tests (latest full run)\n')
    out.append('%d passing slice tests. Every one states how its state was reached; none is natural play.\n' % n)
    out.append('| Tests | Provenance (as the tests state it) |')
    out.append('|---:|---|')
    for p, c in prov.most_common():
        out.append('| %d | %s |' % (c, p[:260]))
    # exposure
    out.append('\n## Playstyle exposure model for the expansion\n')
    out.append('MODEL. Which adventures a player of each style *meets*, by the entry rating of each adventure (the reviewer\'s judgement in `review_dependencies.py` / `ADVENTURE_ENTRY` here), and the text they carry (STATIC counts, MODEL reading time). A casual player is assumed to follow only what the game points at; an explorer to try what looks interactive; a completionist to find everything. None of that is observed.\n')
    out.append('| Playstyle | Adventures met | Text blocks | Words | Button presses | Reading time (model) |')
    out.append('|---|---:|---:|---:|---:|---:|')
    for title, ok in STYLES:
        met = [a for a in adv if ADVENTURE_ENTRY.get(a, 'obscure') in ok]
        bl = [b for a in met for b in adv[a]]
        out.append('| %s | %d of %d | %d | %d | %d | %.0f min |' % (title, len(met), len(adv), len(bl), sum(b.words for b in bl), sum(b.presses for b in bl), (sum(b.words for b in bl) * rs.READ_SEC_PER_WORD + sum(b.presses for b in bl) * rs.READ_SEC_PER_PRESS) / 60))
    out.append('\nBy adventure:\n')
    out.append('| Adventure | Entry rating | Blocks | Words | Presses | Reading time (model) |')
    out.append('|---|---|---:|---:|---:|---:|')
    for a, bl in sorted(adv.items()):
        out.append('| %s | %s | %d | %d | %d | %.1f min |' % (a, ADVENTURE_ENTRY.get(a, 'obscure'), len(bl), sum(b.words for b in bl), sum(b.presses for b in bl), (sum(b.words for b in bl) * rs.READ_SEC_PER_WORD + sum(b.presses for b in bl) * rs.READ_SEC_PER_PRESS) / 60))
    # base game bounds
    base = [b for b in bb if not b.adventure and b.region not in ('phone',)]
    out.append('\n## The base game\'s text, as bounds (MODEL)\n')
    out.append('Whether a player reads an ordinary NPC is their choice, so the base game gets a lower and an upper bound rather than an invented average. **Lower bound** = the text of scripted triggers (scenes that fire when the player steps on a square: unavoidable); **upper bound** = every text block in the game, all maps.\n')
    trig_presses = 0
    trig_words = 0
    import review_common as rc
    for name, mp in mm.items():
        if not mp.coords:
            continue
        try:
            bd = rc.bodies('maps/%s.asm' % name)
            tx = rc.text_labels('maps/%s.asm' % name)
        except FileNotFoundError:
            continue
        for c in mp.coords:
            if c['scene'] and c['scene'] != 'SCENE_ALWAYS':
                s = rc.script_summary('maps/%s.asm' % name, c['script'], bd.get(c['script'], []), tx)
                trig_presses += s['presses']
                trig_words += s['words']
    ub_w = sum(b.words for b in base)
    ub_p = sum(b.presses for b in base)
    out.append('| Bound | Words | Presses | Reading time (model) |')
    out.append('|---|---:|---:|---:|')
    out.append('| Lower: scripted scene triggers only | %d | %d | %.0f min |' % (trig_words, trig_presses, (trig_words * rs.READ_SEC_PER_WORD + trig_presses * rs.READ_SEC_PER_PRESS) / 60))
    out.append('| Upper: every base-game text block | %d | %d | %.0f min |' % (ub_w, ub_p, (ub_w * rs.READ_SEC_PER_WORD + ub_p * rs.READ_SEC_PER_PRESS) / 60))
    allx = [b for b in bb if b.adventure]
    out.append('| The expansion, all of it | %d | %d | %.0f min |' % (sum(b.words for b in allx), sum(b.presses for b in allx), (sum(b.words for b in allx) * rs.READ_SEC_PER_WORD + sum(b.presses for b in allx) * rs.READ_SEC_PER_PRESS) / 60))
    w('playstyles-and-evidence.md', '\n'.join(out) + '\n')
