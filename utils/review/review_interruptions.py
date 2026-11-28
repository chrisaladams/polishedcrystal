"""Mandatory interruptions, backtracking, time- and badge-dependent restrictions (STATIC, with a landmark-distance MODEL for travel)."""
import re
from collections import Counter, defaultdict

import model
import review_common as rc


def landmark_coords():
    names, kanto, shamouti = model.landmark_index()
    inv = {v: k for k, v in names.items()}
    coords = []
    for line in model.read('data/maps/landmarks.asm').split('\n'):
        m = re.match(r'^\s*landmark\s+(-?\d+),\s*(-?\d+),', line)
        if m:
            coords.append((int(m.group(1)), int(m.group(2))))
    return {inv[i]: c for i, c in enumerate(coords) if i in inv}


def build(mm, bb, w, HEADER, OUT):
    out = [HEADER, '# Mandatory interruptions, restrictions and backtracking\n',
           'Evidence: **STATIC** from the map scripts (what the source says will happen when a trigger fires) except the travel distances, which are a **MODEL** (distance between landmark positions on the world map, not walking distance). Nothing here measures how a player experiences these moments; it finds them so a person can judge them.\n']
    # ---- scene-triggered coord events
    rows = []
    for name, mp in mm.items():
        path = 'maps/%s.asm' % name
        try:
            bd = rc.bodies(path)
            tx = rc.text_labels(path)
        except FileNotFoundError:
            continue
        for c in mp.coords:
            lab = c['script']
            body = bd.get(lab, [])
            blob = '\n'.join(body)
            s = rc.script_summary(path, lab, body, tx)
            forced_move = bool(re.search(r'applymovement\s+PLAYER|follow\s|stopfollow', blob))
            battle = bool(re.search(r'\bstartbattle\b|\bloadtrainer\b|\bwinlosstext\b|\btrainer\b', blob))
            warp = bool(re.search(r'^\s*warp', blob, re.M))
            guarded = c['scene'] not in ('SCENE_ALWAYS', '') or bool(re.search(r'check(event|flag)|advflagcheck|iftrue|iffalse', blob))
            rows.append(dict(map=name, stage=mp.stage, region=mp.region, x=c['x'], y=c['y'], scene=c['scene'], script=lab, presses=s['presses'], words=s['words'], frames=s['frames'],
                             move=forced_move, battle=battle, warp=warp, guarded=guarded, cin=sum(s['cin'].values())))
    out.append('## Scripted triggers (coord events) by stage\n')
    out.append('A *scene trigger* fires when the player steps on a square. "Forced movement" means the script moves the player or a follower; "Battle" means it can start one; "Text presses" is the button presses of the text the script shows (MODEL for reading, STATIC for the count).\n')
    out.append('| Stage | Triggers | With a text of 6+ presses | Forced movement | Battle | Warp | Cinematic commands |')
    out.append('|---|---:|---:|---:|---:|---:|---:|')
    by = defaultdict(list)
    for r in rows:
        by[r['stage']].append(r)
    for title, _ in model.STAGES:
        rs = by.get(title, [])
        if rs:
            out.append('| %s | %d | %d | %d | %d | %d | %d |' % (title, len(rs), sum(1 for r in rs if r['presses'] >= 6), sum(r['move'] for r in rs), sum(r['battle'] for r in rs), sum(r['warp'] for r in rs), sum(r['cin'] for r in rs)))
    out.append('\n### The 40 longest scripted triggers (text presses first)\n')
    out.append('| Map | Stage | Script | Text presses | Words | Effect frames (model) | Forced movement | Battle |')
    out.append('|---|---|---|---:|---:|---:|---|---|')
    for r in sorted(rows, key=lambda r: -(r['presses'] * 2 + r['frames'] / 30))[:40]:
        out.append('| %s | %s | `%s` | %d | %d | %d | %s | %s |' % (r['map'], r['stage'][:2], r['script'], r['presses'], r['words'], r['frames'], 'yes' if r['move'] else '', 'yes' if r['battle'] else ''))
    # ---- time-of-day / weekday / weather gates
    out.append('\n## Time, weekday and weather gates\n')
    files = {}
    for name in mm:
        path = 'maps/%s.asm' % name
        try:
            src = model.read(path)
        except FileNotFoundError:
            continue
        f = dict(tod=len(re.findall(r'VAR_TIMEOFDAY|checktime', src)), wd=len(re.findall(r'VAR_WEEKDAY', src)), weather=len(re.findall(r'OW_WEATHER|checkweather|StormCheck', src)),
                 masked=len(re.findall(r'\(1 << (MORN|DAY|EVE|NITE)\)', src)), daily=len(re.findall(r'ENGINE_[A-Z_]*(?:TODAY|DAILY)', src)))
        if any(f.values()):
            files[name] = f
    for path in sorted(model.EXPANSION_EVENT_FILES):
        src = model.read(path)
        f = dict(tod=len(re.findall(r'VAR_TIMEOFDAY|checktime', src)), wd=len(re.findall(r'VAR_WEEKDAY|wCurDay', src)), weather=len(re.findall(r'OW_WEATHER|checkweather|StormCheck', src)), masked=0, daily=0)
        if any(f.values()):
            files[path] = f
    out.append('| Source | Time-of-day checks | Weekday checks | Weather checks | Time-masked NPCs | Daily flags |')
    out.append('|---|---:|---:|---:|---:|---:|')
    tot = Counter()
    for n, f in sorted(files.items(), key=lambda kv: -(sum(kv[1].values()))):
        out.append('| %s | %d | %d | %d | %d | %d |' % (n, f['tod'], f['wd'], f['weather'], f['masked'], f['daily']))
        tot.update(f)
    out.append('| **Total** | %d | %d | %d | %d | %d |' % (tot['tod'], tot['wd'], tot['weather'], tot['masked'], tot['daily']))
    out.append('\n**Reading the table.** Base-game gates are mostly *cosmetic or scheduling* (NPCs that appear by hour, weekday trades and contests). The expansion\'s gates are *entry conditions to adventures* (night at the Well, morning at the Ilex shrine, a thunderstorm for the Station, dawn at the lake): the first kind never withholds a story; the second can.\n')
    # ---- badge gates
    out.append('## Badge and key-item gates in the scripts\n')
    gates = []
    for name, mp in mm.items():
        path = 'maps/%s.asm' % name
        try:
            src = model.read(path)
        except FileNotFoundError:
            continue
        b = re.findall(r'checkflag (ENGINE_[A-Z]+BADGE)', src)
        if b:
            gates.append((name, mp.stage[:2], sorted(set(b)), len(b)))
    out.append('| Map | Stage | Badges checked | Checks |')
    out.append('|---|---|---|---:|')
    for g in sorted(gates, key=lambda g: g[1]):
        out.append('| %s | %s | %s | %d |' % (g[0], g[1], ', '.join(x.replace('ENGINE_', '') for x in g[2]), g[3]))
    # ---- backtracking model from the Field Book's goals
    lm = landmark_coords()
    goals = re.findall(r'map_goal (\w+), (\w+), "([^"]*)"', model.read('data/events/quest_map_goals.asm'))
    out.append('\n## Backtracking (MODEL): the Field Book\'s own goal order\n')
    out.append('`data/events/quest_map_goals.asm` lists the game\'s goals in the order the Field Book suggests them. The distance between consecutive goals\' landmarks on the world map (pixels of the Pokégear map; Johto spans about 130 px across) is a *proxy* for how far the player is sent; long hops back to a place already visited are the backtracking a player feels. The main road is sequential by design; the question is which hops are long *and* return.\n')
    out.append('| # | Goal | Where | Distance from previous | Revisit? |')
    out.append('|---:|---|---|---:|---|')
    seen = set()
    prev = None
    totd = 0
    longs = []
    for i, (page, place, text) in enumerate(goals, 1):
        d = ''
        rev = ''
        if place in lm and prev in lm:
            dist = abs(lm[place][0] - lm[prev][0]) + abs(lm[place][1] - lm[prev][1])
            d = str(dist)
            totd += dist
            if dist >= 120:
                longs.append((i, text, place, dist))
        if place in seen:
            rev = 'revisit'
        seen.add(place)
        out.append('| %d | %s | %s | %s | %s |' % (i, text, place, d, rev))
        prev = place
    out.append('\nTotal distance across the %d goals: **%d px** (Manhattan, on the landmark map). Hops of 120 px or more (%d): %s.\n' % (len(goals), totd, len(longs), '; '.join('#%d %s (%s, %d)' % l for l in longs) or 'none'))
    w('interruptions-and-restrictions.md', '\n'.join(out) + '\n')
