"""Adventure dependency and discoverability map for the Awakening of Johto content (STATIC, from the scripts), plus the base game's Field Book chain.

Entry points are found from the maps (an event whose script is a one-line `farsjump` into the expansion's files). Conditions are read from the target script's
source. Discoverability ratings are the reviewer's JUDGEMENT (the `HINTS` table below), not generated.
"""
import re
from collections import defaultdict

import model
import review_common as rc

# adventure of each far-script target (by source file) comes from model.EXPANSION_EVENT_FILES; this table is the reviewer's judgement of discoverability.
# (how the player could learn the adventure exists; rating: signposted / hinted / hidden / obscure)
HINTS = {
    'ElmResearchTalk': ('Elm asks, by phone and in the lab', 'signposted'),
    'AlphHaleScriptFar': ('Hale stands in the Research Center, visible', 'signposted'),
    'AlphHumSpotScriptFar': ('Hale says the ruins hum at night, stand outside', 'hinted'),
    'AlphGlyphWallScriptFar': ('Hale: "if you find scratches in the walls..."', 'hinted'),
    'AlphMollyEarlyScriptFar': ('visible NPC', 'signposted'),
    'SproutSageUmeScriptFar': ('sages in the tower; the tower is on the main road', 'signposted'),
    'SproutSageRenScriptFar': ('sages in the tower', 'signposted'),
    'SproutBell1ScriptFar': ('sages explain the bells and the order', 'hinted'),
    'SproutTower3FPaintingScriptFar': ('feather in morning light: nothing says to try', 'hidden'),
    'EchoesShrineCheck': ('feather at first light at the Ilex shrine: no in-game hint beyond the Field Notes', 'hidden'),
    'EchoesPresentBellFar': ('only after the slip', 'hinted'),
    'KurtOvenFar': ('a bg event in Kurt\'s workshop', 'hinted'),
    'IlexPitFar': ('a wall tile in Ilex Forest with no visible object', 'hidden'),
    'WellEchoFar': ('a tile in the Well\'s lowest chamber: stepping triggers it', 'hinted'),
    'WellPastEntryFar': ('needs the echo, the feather and night at the water edge', 'obscure'),
    'FirePastEntryFar': ('needs a beast sighting, the feather and night at a basement wall', 'obscure'),
    'LostStoreFar': ('a shelf in the Dept. Store west wall', 'hidden'), 'LostUnderFar': ('a heap in the Underground', 'hidden'), 'LostStationFar': ('a trolley at the station', 'hidden'),
    'PresenceRumorFar': ('a visible NPC in Ecruteak; but the sightings themselves need the right hour/weather on a roam route', 'hinted'),
    'FieldBookTracks': ('a Field Book menu entry (visible)', 'signposted'),
    'EnteiEndFar': ('needs a four-map chain of tracks; the end is a wall tile in the Burned Tower', 'obscure'),
    'RaikouEndFar': ('needs a four-map chain of tracks in storms; the end is a wall tile', 'obscure'),
    'QuietWaterFar': ('needs Eusine\'s page (after a Suicune sighting) and dawn at a wall tile on the lake', 'obscure'),
    'TinTowerDawnVigilFar': ('feather in the rain, then dawn on the roof: no hint', 'obscure'),
    'MirrorFloor3Far': ('mirrors on three floors: the log and the window give the order', 'hinted'),
    'LighthouseWindowFar': ('the top window', 'hinted'), 'LookoutFar': ('a telescope tile in Cianwood', 'hidden'),
    'WhirlGapFar': ('after the lookout shadow, low tide at the B2F wall', 'obscure'), 'WhirlHallDoorFar': ('in the tide cave', 'hinted'), 'WhirlHallPoolFar': ('in the hall', 'signposted'),
    'DragonLakeFar': ('the stone at the lake with the badge', 'hidden'),
    'StationEntryFar': ('a rock face on the lake shore; only a storm opens it', 'obscure'),
    'GlyphRecordSproutFar': ('scratches that look like letters', 'hinted'),
}
ENTRY_PRIORITY = ['Far']


def build(mm, bb, w, HEADER, OUT):
    # entries: events in maps that jump into the expansion
    entries = defaultdict(list)   # far target -> [(map, kind, x, y)]
    for name, mp in mm.items():
        path = 'maps/%s.asm' % name
        try:
            bd = rc.bodies(path)
        except FileNotFoundError:
            continue
        far = {}
        for lab, body in bd.items():
            for l in body:
                m = re.match(r'\s*(?:farsjump|farscall|farjump)\s+(\w+)', l)
                if m:
                    far[lab] = m.group(1)
                    break
        for b in mp.bgs:
            if b['target'] in far:
                entries[far[b['target']]].append((name, 'bg', b['x'], b['y']))
        for c in mp.coords:
            if c['script'] in far:
                entries[far[c['script']]].append((name, 'step', c['x'], c['y']))
        for o in mp.objects:
            if o['script'] in far:
                entries[far[o['script']]].append((name, 'npc', o['x'], o['y']))
    # bodies of the expansion's scripts
    bodies = {}
    owner = {}
    for path, adv in model.EXPANSION_EVENT_FILES.items():
        for lab, body in rc.bodies(path).items():
            bodies[lab] = body
            owner[lab] = adv
    # flags/counters: who sets, who checks
    sets = defaultdict(set)
    checks = defaultdict(set)
    for lab, body in bodies.items():
        adv = owner[lab]
        for l in body:
            m = re.match(r'\s*(advflagset|advraise|advset)\s+(\w+)', l)
            if m:
                sets[m.group(2)].add(adv)
            m = re.match(r'\s*(advflagcheck|advatleast)\s+(\w+)', l)
            if m:
                checks[m.group(2)].add(adv)
    edges = defaultdict(set)
    for f, advs in checks.items():
        for a in advs:
            for b in sets.get(f, ()):
                if a != b:
                    edges[(b, a)].add(f)

    def conds(lab):
        body = bodies.get(lab, [])
        out = []
        blob = '\n'.join(body)
        for m in re.finditer(r'^\s*advflagcheck\s+(\w+)', blob, re.M):
            out.append('flag ' + m.group(1))
        for m in re.finditer(r'^\s*advatleast\s+(\w+),\s*(\d+)', blob, re.M):
            out.append('%s ≥ %s' % (m.group(1), m.group(2)))
        for m in re.finditer(r'^\s*check(?:event|flag)\s+(\w+)', blob, re.M):
            out.append(m.group(1))
        for m in re.finditer(r'^\s*checkkeyitem\s+(\w+)', blob, re.M):
            out.append('key item ' + m.group(1))
        if 'VAR_TIMEOFDAY' in blob:
            t = re.findall(r'ifnotequal\s+(MORN|DAY|NITE)', blob)
            out.append('time of day: ' + (', '.join(sorted(set(t))) if t else 'checked'))
        if 'StormCheck' in blob:
            out.append('weather: thunderstorm')
        if 'GetTide' in blob:
            out.append('tide: ' + ('low' if 'TIDE_LOW' in blob and 'ifnotequal TIDE_LOW' in blob else 'checked'))
        if 'ENGINE_RISINGBADGE' in blob:
            out.append('Rising Badge')
        seen = []
        for c in out:
            if c not in seen:
                seen.append(c)
        return seen
    out = [HEADER, '# Adventure dependency and discoverability map (the Awakening of Johto content)\n',
           'Evidence: entries and conditions are **STATIC** (read from the map events and the scripts). The **discoverability rating is the reviewer\'s judgement** (`HINTS` in `utils/review/review_dependencies.py`): *signposted* (the game points at it), *hinted* (a character or text suggests it), *hidden* (nothing points; a curious player might find it), *obscure* (needs several unprompted conditions together).\n',
           'This is the expansion only; the base game\'s ordered goals are in `interruptions-and-restrictions.md` (the Field Book chain) and `adventure-inventory.md`.\n',
           '## Entry points and their conditions\n',
           '| Adventure | Entry (map, kind, x, y) | Script | Conditions (read from the script) | Hint source | Rating |',
           '|---|---|---|---|---|---|']
    rows = []
    for tgt, ents in sorted(entries.items()):
        if tgt not in bodies:
            continue
        adv = owner[tgt]
        for e in ents:
            hint = HINTS.get(tgt, ('', ''))
            rows.append((adv, '%s %s (%s, %s)' % (e[0], e[1], e[2], e[3]), tgt, '; '.join(conds(tgt)) or '(none)', hint[0], hint[1]))
    for r in sorted(rows):
        out.append('| %s | %s | `%s` | %s | %s | %s |' % r)
    # ratings summary
    cnt = defaultdict(int)
    for r in rows:
        cnt[r[5] or 'unrated'] += 1
    out.append('\n**Ratings across %d entry points:** ' % len(rows) + ', '.join('%s %d' % (k, v) for k, v in sorted(cnt.items())) + '.\n')
    # dependency graph
    out.append('## Dependencies between adventures\n')
    out.append('An arrow A → B means B\'s scripts check a flag or counter that A\'s scripts set. Adventures are the source files\' groupings in `model.EXPANSION_EVENT_FILES`. Every adventure also depends on the Rainbow Feather ("Field Notes / Elm research" row) unless its table row says otherwise.\n')
    out.append('```mermaid\ngraph LR')
    ids = {}
    def nid(a):
        if a not in ids:
            ids[a] = 'n%d' % len(ids)
        return ids[a]
    for (a, b), fl in sorted(edges.items()):
        out.append('  %s["%s"] -->|%s| %s["%s"]' % (nid(a), a, ', '.join(sorted(fl))[:48], nid(b), b))
    out.append('```\n')
    out.append('| From | To | Through |')
    out.append('|---|---|---|')
    for (a, b), fl in sorted(edges.items()):
        out.append('| %s | %s | %s |' % (a, b, ', '.join(sorted(fl))))
    # the feather
    feather = [adv for lab, adv in owner.items() if any('ADVC_FEATHER' in l for l in bodies[lab])]
    out.append('\nAdventures whose scripts check the Rainbow Feather (`ADVC_FEATHER`): ' + ', '.join(sorted(set(feather))) + '.\n')
    # state that nothing reads
    import glob, os
    allsrc = {}
    for f in glob.glob(os.path.join(model.ROOT, 'maps', '*.asm')) + glob.glob(os.path.join(model.ROOT, 'data', 'events', '*.asm')) + glob.glob(os.path.join(model.ROOT, 'engine', '**', '*.asm'), recursive=True):
        try:
            allsrc[os.path.relpath(f, model.ROOT)] = open(f, encoding='utf-8', errors='replace').read()
        except Exception:
            pass
    setby = defaultdict(set)
    readby = defaultdict(set)
    for f, src in allsrc.items():
        for m in re.finditer(r'^\s*(?:advflagset|advraise|advset)\s+(ADV[CF]_\w+)', src, re.M):
            setby[m.group(1)].add(f)
        for m in re.finditer(r'(?:advflagcheck|advatleast|advget)\s+(ADV[CF]_\w+)', src):
            readby[m.group(1)].add(f)
    out.append('\n## State that nothing reads (dead ends)\n')
    out.append('STATIC. Every adventure flag and counter the expansion sets, and where it is read (`advflagcheck`, `advatleast`, `advget`). A flag read only in the file that sets it is a *once-only guard* (the adventure remembers it happened); a flag **read nowhere** records a thing and does nothing with it. Field Note flags (`ADVF_NOTE_*`) are read by the Field Notes reader and are excluded. This matters for the "meaningful decisions" question: a choice whose flag nothing reads has no consequence in the game beyond a note.\n')
    out.append('| State | Set in | Read in | Kind |')
    out.append('|---|---|---|---|')
    dead = []
    for fl in sorted(setby):
        if fl.startswith('ADVF_NOTE_'):
            continue
        rd = readby.get(fl, set())
        sets_files = setby[fl]
        if not rd:
            kind = 'NOTHING READS IT'
            dead.append(fl)
        elif rd <= sets_files:
            kind = 'once-only guard (read only where set)'
        else:
            kind = 'read by other content'
        out.append('| `%s` | %s | %s | %s |' % (fl, ', '.join(sorted(os.path.basename(x) for x in sets_files)), ', '.join(sorted(os.path.basename(x) for x in rd)) or '-', kind))
    out.append('\n**%d of %d adventure flags and counters are read by nothing.** %s\n' % (len(dead), len([f for f in setby if not f.startswith('ADVF_NOTE_')]), ', '.join('`%s`' % d for d in dead)))
    w('adventure-dependencies.md', '\n'.join(out) + '\n')
