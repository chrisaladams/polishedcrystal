"""Dialogue voice analysis (STATIC text metrics). It measures what the text looks like, never whether it is good: the numbers are prompts for a reader's judgement."""
import math
import random
import re
from collections import Counter, defaultdict

import model

ABSTRACT = ['quiet', 'silent', 'silence', 'still', 'memory', 'memories', 'remember', 'forgot', 'forgotten', 'echo', 'ancient', 'long ago', 'old', 'gone', 'vanished',
            'shadow', 'shape', 'vast', 'listen', 'wait', 'nobody', 'no one', 'never', 'dark', 'cold', 'ash', 'lost', 'alone', 'dream', 'whisper', 'faint', 'pale',
            'something', 'somewhere', 'once', 'again', 'slow', 'far', 'small']
HUMOR = ['ha', 'haha', 'hahaha', 'hehe', 'heh', 'hee', 'ho ho', 'wow', 'gosh', 'whoa', 'yay', 'oops', 'yikes', 'ooh', 'ah', 'yeah', 'cool', 'awesome', 'wahoo', 'hmph', 'tch', 'giggle', 'tee-hee', 'phew']
STOP = set('the a an and of to in is it that this you i my me your for on with as at be are was were have has had do does not no but or if so what who how when where there here they them he she his her we our us by from up out all can will just now then than too very'.split())


def words(s):
    return re.findall(r"[a-z][a-z'\-]*", s.lower())


def sentences(s):
    parts = re.split(r'(?<=[.!?…])\s+|…', s)
    return [p for p in (x.strip() for x in parts) if len(words(p)) > 0]


def metrics(bl):
    txt = ' '.join(b.flat() for b in bl)
    ws = words(txt)
    n = max(1, len(ws))
    sents = sentences(txt)
    ns = max(1, len(sents))
    low = ' ' + ' '.join(ws) + ' '
    c = Counter(ws)

    def rate(tokens, per=1000):
        k = 0
        for t in tokens:
            if ' ' in t:
                k += low.count(' ' + t + ' ')
            else:
                k += c.get(t, 0)
        return k * per / n
    frag = sum(1 for s in sents if len(words(s)) <= 4) / ns
    first = sum(c.get(x, 0) for x in ("i", "i'm", "i'll", "i've", "i'd", "my", "me")) * 100 / n
    second = sum(c.get(x, 0) for x in ("you", "your", "you're", "you'll", "you've")) * 100 / n
    return dict(blocks=len(bl), words=len(ws), wpb=len(ws) / max(1, len(bl)), sentlen=len(ws) / ns, frag=frag * 100,
                excl=txt.count('!') * 100 / n, ques=txt.count('?') * 100 / n, ell=(txt.count('…') + txt.count('...')) * 100 / n,
                first=first, second=second, humor=rate(HUMOR), abstract=rate(ABSTRACT),
                byname=sum(1 for b in bl if re.match(r'^\s*[A-Z][A-Za-z\.\' ]{2,16}: ', b.flat())) * 100 / max(1, len(bl)))


def cosine(a, b):
    num = sum(a[k] * b.get(k, 0) for k in a)
    da = math.sqrt(sum(v * v for v in a.values()))
    db = math.sqrt(sum(v * v for v in b.values()))
    return num / (da * db) if da and db else 0.0


def bag(bl):
    c = Counter(w_ for b in bl for w_ in words(b.flat()) if w_ not in STOP and len(w_) > 2)
    return c


def build(mm, bb, w, HEADER, OUT):
    base = [b for b in bb if b.origin == 'base']
    corp = {
        'Base Johto NPCs': [b for b in base if b.region == 'johto' and b.kind == 'npc'],
        'Base Kanto NPCs': [b for b in base if b.region == 'kanto' and b.kind == 'npc'],
        'Base Orange Islands NPCs': [b for b in base if b.region == 'orange-islands' and b.kind == 'npc'],
        'Base trainers (before/after battle)': [b for b in base if b.kind == 'trainer'],
        'Base signs': [b for b in base if b.kind == 'sign'],
        'Base phone calls': [b for b in base if b.kind == 'phone'],
        'Movie strands, Link Edition 2.0 text only': [b for b in bb if b.origin == 'link' and any(s in b.strand for s in ('Mewtwo', 'Spell', 'Celebi', 'Power of One', 'Orange League'))],
        'Base scene text (narration, no speaker)': [b for b in base if b.kind == 'scene'],
        'Expansion: spoken (a character speaks)': [b for b in bb if b.adventure and b.kind == 'npc'],
        'Expansion: narration (scenes, signs, no speaker)': [b for b in bb if b.adventure and b.kind in ('scene', 'sign')],
        'Expansion: Field Notes': [b for b in bb if b.adventure and b.kind == 'note'],
        'Expansion: all': [b for b in bb if b.adventure],
        '**Layer: Polished Crystal base (all kinds)**': [b for b in bb if b.origin == 'base'],
        '**Layer: Link Edition 2.0 additions (movies, cups, Orange League, Field Book...)**': [b for b in bb if b.origin == 'link'],
        '**Layer: Awakening of Johto v2**': [b for b in bb if b.origin == 'awakening'],
    }
    out = [HEADER, '# Dialogue voice analysis\n',
           'Evidence: **STATIC** text metrics over the model\'s text blocks (`utils/review/model.py`). These numbers describe the writing; they **do not say what is good**. They are here to turn impressions ("the new text sounds like one narrator", "it is melancholy") into things that can be checked and argued with.\n',
           'Definitions: *words per block*; *sentence length* in words; *fragments* = share of sentences of four words or fewer; `!`, `?` and `…` per 100 words; *I-words* and *you-words* per 100; *humor markers* per 1,000 words (ha, wow, gosh, whoa, yay, oops, ...); *abstract/melancholy lexicon* per 1,000 words (quiet, still, memory, echo, gone, shadow, something, never, ...; the list is in `review_voice.py`); *by-name* = share of blocks that begin "Name:".\n',
           '| Corpus | Blocks | Words/block | Sentence length | Fragments % | ! | ? | … | I-words | you-words | Humor /1k | Abstract /1k | By-name % |',
           '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    mets = {}
    for name, bl in corp.items():
        if not bl:
            continue
        m = metrics(bl)
        mets[name] = m
        out.append('| %s | %d | %.1f | %.1f | %.0f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.0f |' % (name, m['blocks'], m['wpb'], m['sentlen'], m['frag'], m['excl'], m['ques'], m['ell'], m['first'], m['second'], m['humor'], m['abstract'], m['byname']))
    # lexicon contrast: expansion vs base
    exp = corp['Expansion: all']
    allbase = [b for b in base if b.region != 'phone']
    cb = Counter(x for b in allbase for x in words(b.flat()))
    ce = Counter(x for b in exp for x in words(b.flat()))
    nb, ne = sum(cb.values()), sum(ce.values())
    out.append('\n## Words the expansion uses far more than the base game\n')
    out.append('Rate per 1,000 words in the expansion against the base game, for words used at least 8 times in the expansion (ratio ≥ 4, or absent from the base). A long list of near-synonyms for stillness, age and distance is the quantitative form of the worry about a "melancholy narrator".\n')
    rows = []
    for k, v in ce.items():
        if v < 8 or k in STOP:
            continue
        re_ = v * 1000 / ne
        rb = cb.get(k, 0) * 1000 / nb
        ratio = re_ / rb if rb else float('inf')
        if ratio >= 4:
            rows.append((k, v, re_, rb, ratio))
    rows.sort(key=lambda r: -r[2])
    out.append('| Word | Uses in expansion | /1k expansion | /1k base game | Ratio |')
    out.append('|---|---:|---:|---:|---:|')
    for k, v, re_, rb, ratio in rows[:40]:
        out.append('| %s | %d | %.1f | %.2f | %s |' % (k, v, re_, rb, '∞' if ratio == float('inf') else '%.0f×' % ratio))
    # repeated phrases
    def ngrams(bl, n):
        cnt = Counter()
        for b in bl:
            ws = words(b.flat())
            for i in range(len(ws) - n + 1):
                cnt[' '.join(ws[i:i + n])] += 1
        return cnt
    out.append('\n## Phrases repeated inside the expansion\n')
    out.append('Four-word phrases that occur at least 3 times in the expansion\'s text (templates and shared wording are expected in the Field Notes; the question is how often the *characters* repeat each other).\n')
    g4 = ngrams(exp, 4)
    g4b = ngrams(allbase, 4)
    out.append('| Phrase | Expansion | Base game |')
    out.append('|---|---:|---:|')
    for ph, n in g4.most_common(60):
        if n < 3:
            break
        if all(x in STOP for x in ph.split()):
            continue
        out.append('| %s | %d | %d |' % (ph, n, g4b.get(ph, 0)))
    out.append('\nTop four-word phrases in the base game, for scale (it also repeats itself):\n')
    out.append('| Phrase | Base game |')
    out.append('|---|---:|')
    k = 0
    for ph, n in g4b.most_common(80):
        if all(x in STOP for x in ph.split()):
            continue
        out.append('| %s | %d |' % (ph, n))
        k += 1
        if k >= 12:
            break
    # distinct voices: expansion speakers vs random base speakers
    out.append('\n## Do the expansion\'s characters sound different from each other?\n')
    out.append('Cosine similarity of the content-word bags (stop words removed) between speakers. Higher = more alike. Base game reference: random pairs of base NPC classes with a similar amount of text. This is crude (small samples); read it as a prompt, not a verdict.\n')
    sp = defaultdict(list)
    for b in exp:
        if b.kind == 'npc':
            sp[b.speaker].append(b)
    names = [s for s, bl in sp.items() if sum(x.words for x in bl) >= 40]
    sims = []
    out.append('| Speaker | Blocks | Words | Most similar to | Similarity |')
    out.append('|---|---:|---:|---|---:|')
    bags = {s: bag(sp[s]) for s in names}
    for s in sorted(names, key=lambda s: -sum(x.words for x in sp[s])):
        best = max(((cosine(bags[s], bags[t]), t) for t in names if t != s), default=(0, ''))
        sims.append(best[0])
        out.append('| %s | %d | %d | %s | %.2f |' % (s, len(sp[s]), sum(x.words for x in sp[s]), best[1], best[0]))
    pair = []
    for i, s in enumerate(names):
        for t in names[i + 1:]:
            pair.append(cosine(bags[s], bags[t]))
    cls = defaultdict(list)
    for b in corp['Base Johto NPCs'] + corp['Base Kanto NPCs']:
        cls[b.speaker].append(b)
    big = [c for c, bl in cls.items() if sum(x.words for x in bl) >= 120 and c != 'Scene / narration']
    random.seed(1)
    ref = []
    for _ in range(200):
        a, b2 = random.sample(big, 2)
        ref.append(cosine(bag(random.sample(cls[a], min(5, len(cls[a])))), bag(random.sample(cls[b2], min(5, len(cls[b2]))))))
    out.append('\nMean pairwise similarity: expansion speakers **%.3f** (%d speakers); base-game reference (random class pairs, 5 blocks each) **%.3f**. ' % (sum(pair) / max(1, len(pair)), len(names), sum(ref) / max(1, len(ref))))
    out.append('Samples are small and the expansion\'s speakers share a vocabulary of place and subject (the same forest, bells, tower); a high value means the speakers could be swapped, but also that they talk about the same things.\n')
    # narration share
    en = [b for b in exp if b.kind != 'note']
    narr = [b for b in en if b.kind in ('scene', 'sign')]
    out.append('## Narration against speech in the expansion\n')
    out.append('Blocks (not counting Field Notes) with no character speaking: **%d of %d (%.0f%%)**, %d of %d words. In the base game, scene/narration and signs are %.0f%% of non-trainer blocks. Narration that *describes what the screen is already showing* (tints, quakes, a figure rising) is the kind a cinematic should replace with its picture; the review lists examples in `master-creative-review.md` Part 5.\n' % (
        len(narr), len(en), 100 * len(narr) / max(1, len(en)), sum(b.words for b in narr), sum(b.words for b in en),
        100 * len([b for b in base if b.kind in ('scene', 'sign')]) / max(1, len([b for b in base if b.kind != 'trainer']))))
    w('voice-analysis.md', '\n'.join(out) + '\n')
