"""Shared helpers for the review modules: script bodies, text referenced by a script, cinematic command accounting."""
import re
from collections import defaultdict

import model

CIN = ['scene_begin', 'scene_tint', 'scene_pulse', 'scene_flash', 'scene_silhouette', 'scene_shadow', 'scene_unshadow', 'scene_pan', 'scene_pan_back', 'scene_enter',
       'scene_title', 'scene_weather', 'scene_place', 'scene_clone', 'earthquake', 'showemote', 'applymovement', 'follow', 'pokepic', 'musicfadeout', 'playmusic', 'cry',
       'special_fade', 'warp', 'appear', 'disappear']
TECH = {  # command -> presentation technique
    'scene_tint': 'colour', 'scene_pulse': 'colour', 'scene_flash': 'flash', 'scene_silhouette': 'silhouette', 'scene_shadow': 'silhouette', 'scene_unshadow': 'silhouette',
    'scene_pan': 'camera', 'scene_pan_back': 'camera', 'scene_enter': 'staging', 'scene_title': 'title card', 'scene_weather': 'weather', 'earthquake': 'shake', 'showemote': 'emote/particles',
    'applymovement': 'character movement', 'follow': 'character movement', 'pokepic': 'Pokemon picture', 'scene_place': 'staging', 'scene_clone': 'staging',
}


def bodies(path):
    """{global label: [source lines]} for a source file."""
    out = {}
    cur = None
    for raw in model.read(path).split('\n'):
        line = model.strip_comment(raw)
        m = model.LABEL.match(line)
        if m:
            cur = m.group(1)
            out[cur] = []
            continue
        if cur:
            out[cur].append(line)
    return out


def text_labels(path):
    """{label: Block-like (words, presses, first line)} for the text blocks in a file (global and local labels)."""
    d = {}
    for g, l, lines, ln in model.parse_blocks(path):
        key = l or g
        if not key:
            continue
        d[key] = dict(words=model.words_of(lines), presses=model.presses_of(lines), first=' '.join(x for x in lines if x)[:80])
        d.setdefault(g, d[key])
    return d


def script_summary(path, label, body, texts):
    blob = '\n'.join(body)
    cin = {}
    for c in CIN:
        n = len(re.findall(r'^\s*' + c + r'\b', blob, re.M))
        if n:
            cin[c] = n
    pause = sum(int(x) for x in re.findall(r'^\s*pause\s+(\d+)', blob, re.M))
    flash = sum(int(x) for x in re.findall(r'^\s*scene_flash\s+(\d+)', blob, re.M))
    pulses = cin.get('scene_pulse', 0)
    quake = sum(int(x) for x in re.findall(r'^\s*earthquake\s+(\d+)', blob, re.M))
    moves = cin.get('applymovement', 0)
    # text referenced in the body (labels in the same file, plus inline text blocks directly in the body)
    refs = set()
    for tok in set(re.findall(r'[A-Za-z_\.][A-Za-z0-9_\.]*', blob)):
        if tok in texts and tok != label:
            refs.add(tok)
    inline = len(re.findall(r'^\s*text\s+"', blob, re.M))
    words = sum(texts[r]['words'] for r in refs)
    presses = sum(texts[r]['presses'] for r in refs)
    first = ''
    for r in sorted(refs):
        first = texts[r]['first']
        break
    # MODEL: frames of scripted effect (excluding text): pauses + 8/flash + 36/pulse (3x12) + tint 8 + quake frames + 16 per movement command
    frames = pause + flash * 8 + pulses * 36 + cin.get('scene_tint', 0) * 8 + quake + moves * 16 * 4
    return dict(cin=cin, frames=frames, words=words, presses=presses, texts=len(refs) + inline, first=first, techniques=sorted(set(TECH[c] for c in cin if c in TECH)))
