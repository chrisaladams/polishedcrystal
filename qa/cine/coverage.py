"""Launch coverage: run every registry scene through its (authored or generated) staging and tabulate what the checks say.

Status ladder, lowest to highest: `not launched` < `not entered` (the staging never reached the script) < `entered` (the script ran) <
`validated` (it ran to its end, its scene commands ran, the expected actors were drawn, no unexpected battle) < `reviewed` (a person or AI read
the frames and wrote a note: `notes/<scene>.json`). Only `reviewed` is ever called tested. `validated (injected script)` means nothing in the game
started the script; the capture shows the script, not that a player can reach it."""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from qa.gb.emu import ROOT

from . import registry, review, stage

OUT = os.path.join(ROOT, 'qa', 'cine', 'out')
LEGENDS = ('LUGIA', 'HO_OH', 'ENTEI', 'RAIKOU', 'SUICUNE', 'MEWTWO', 'CELEBI', 'ARTICUNO', 'ZAPDOS', 'MOLTRES', 'MEW', 'UNOWN', 'MEWTWO')


def priority(entry):
    """Why a scene matters, as separate counts (no single beauty score): legendary presence, scene-command variety, ledger references, script length."""
    src = stage.source()
    body = src.bodies.get(entry['label'], dict(lines=[]))['lines']
    text = '\n'.join(t for _, t in body)
    cmds = set(re.findall(r'^\s*(scene_\w+)', text, re.M))
    legendary = sorted({m for m in re.findall(r'\b(?:cry|SPRITE_|loadwildmon|setevent EVENT_\w*)\b[ _]*(\w*)', text) if m in LEGENDS})
    legendary = sorted({l for l in LEGENDS if re.search(r'\b%s\b' % l, text)})
    ledger = open(os.path.join(ROOT, 'docs', 'issue-ledger.md'), encoding='utf-8').read()
    return dict(legendary=legendary, scene_commands=len(cmds), spectacle=sorted(cmds & {'scene_pan', 'scene_pan_back', 'scene_silhouette', 'scene_shadow', 'scene_weather'}),
                ledger_mentions=len(re.findall(r'\b%s\b' % re.escape(entry['label']), ledger)), lines=len(body))


def _job(args):
    sid, shot_every, timeout, backend = args
    out = os.path.join(OUT, 'coverage', sid.replace('.', '_'))
    t0 = time.time()
    cmd = [sys.executable, '-m', 'qa.cine', 'launch', sid, '--shot-every', str(shot_every), '--out', out, '--backend', backend]
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        err = None if p.returncode == 0 else (p.stderr.strip().splitlines() or ['failed'])[-1][:200]
    except subprocess.TimeoutExpired:
        err = 'timed out after %ds' % timeout
    row = dict(id=sid, seconds=round(time.time() - t0, 1), error=err)
    try:
        d = json.load(open(os.path.join(out, 'findings.json')))
        b = d['bundle']
        st = b.get('staging') or {}
        row.update(status=st.get('status', 'authored (no automatic checks)' if sid in registry.recipes.RECIPES else 'not entered'), tier=st.get('tier'), checks={c['check']: c['ok'] for c in st.get('checks', [])}, failed=[c['check'] + ': ' + c['detail'] for c in st.get('checks', []) if not c['ok']],
                   attempts=b.get('attempts'), frames=b.get('frames'), findings=sorted({f['kind'] for f in d['findings'] if f.get('level') != 'context' and not f.get('explained')}), explained=sorted({f['kind'] for f in d['findings'] if f.get('explained')}), unresolved=[u[1] for u in st.get('unresolved', [])],
                   conditions=len(st.get('conditions', [])), injected=len(b.get('injected', [])), gameplay_inputs=b.get('gameplay_inputs'))
    except (OSError, ValueError, KeyError):
        row.update(status='not launched', tier=None)
    shutil.rmtree(os.path.join(out, 'frames'), ignore_errors=True)     # coverage keeps the data, not the pictures (relaunch one scene for those)
    return row


def run(only=None, jobs=4, shot_every=60, timeout=420, backend='pyboy', dest=None, ids=None):
    rows = [r for r in registry.entries() if (not only or only in r['id'])]
    if ids:
        rows = [r for r in rows if r['id'] in ids]
    results = []
    with ThreadPoolExecutor(jobs) as ex:
        for res in ex.map(_job, [(r['id'], shot_every, timeout, backend) for r in rows]):
            results.append(res)
            print('%-52s %-28s %s' % (res['id'], res['status'], res.get('error') or ''), flush=True)
    meta = {r['id']: r for r in rows}
    for res in results:
        e = meta[res['id']]
        res.update(label=e['label'], file=e['file'], priority=priority(e) if e.get('label') else {}, authored=e['launch'] == 'recipe')
        notes = review.load_notes(res['id'])
        res['reviewed'] = any(n.get('author') in ('owner', 'ai') and n.get('kind') in ('observation', 'artistic', 'suggestion', 'decision') and n.get('evidence') for n in notes)
        if res['reviewed'] and res['status'].startswith(('validated', 'authored')):
            res['status'] = 'reviewed'
    if dest:
        write(dest, results)
    return results


def write(dest, results):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    json.dump(results, open(dest + '.json', 'w'), indent=1)
    from collections import Counter
    by = Counter(r['status'] for r in results)
    tiers = Counter(r['tier'] for r in results)
    lines = ['# Cinematic launch coverage', '',
             'Generated by `python3 -m qa.cine coverage`. **Emulator evidence** (PyBoy). A scene is only *reviewed* when a person or an AI has read its frames and recorded a note; '
             '*validated* means the staging checks passed (the script ran to its end, its scene commands ran, the expected actors were drawn, no unexpected battle), '
             'not that it looks right; *entered* means the script ran but a check failed (see the reason).', '',
             '| Status | Scenes |', '|---|---|'] + ['| %s | %d |' % (k, v) for k, v in sorted(by.items(), key=lambda kv: -kv[1])]
    lines += ['', '| Entry tier | Scenes |', '|---|---|'] + ['| %s | %d |' % (k, v) for k, v in sorted(tiers.items(), key=lambda kv: -kv[1])]
    lines += ['', '## Scenes', '', '| Scene | Tier | Status | Why not validated (first failed check) | Findings (candidates) | Priority facts |', '|---|---|---|---|---|---|']
    for r in sorted(results, key=lambda r: (-len(r['priority'].get('legendary', [])), -r['priority'].get('scene_commands', 0), r['id'])):
        p = r['priority']
        facts = ', '.join(x for x in [','.join(p.get('legendary', [])), ','.join(p.get('spectacle', [])), '%d scene cmds' % p.get('scene_commands', 0), '%d ledger' % p.get('ledger_mentions', 0) if p.get('ledger_mentions') else ''] if x)
        lines.append('| `%s` | %s | %s | %s | %s | %s |' % (r['id'].replace('src.', ''), r.get('tier') or '-', r['status'], (r.get('failed') or [r.get('error') or ''])[0][:110].replace('|', '/'),
                                                          ', '.join(r.get('findings') or []) or '-', facts))
    open(dest + '.md', 'w').write('\n'.join(lines) + '\n')
