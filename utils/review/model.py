"""A read-only model of the game's content, built from the source files, for the creative review.

Nothing here runs the game or changes any file. It reads maps/*.asm, data/maps/*, data/phone/text/*, data/events/*, data/text/* and
produces: maps (with their region, landmark, objects, bg events, coord events, warps, scenes), text blocks (with speaker, kind, words,
button presses), and the flags each map sets and checks. Evidence from this model is STATIC (derived from source); every other kind of
evidence (staged emulator runs, models of play time) is labelled elsewhere.
"""
import glob
import os
import re
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# ---------------------------------------------------------------- the expansion's own files and maps (everything else is the base game)
EXPANSION_EVENT_FILES = {
    'data/events/field_notes.asm': 'Field Notes', 'data/events/elm_research.asm': 'Elm research',
    'data/events/sprout_bells.asm': 'Sprout Tower bells', 'data/events/alph.asm': 'Secrets of Alph', 'data/events/alph_records.asm': 'Secrets of Alph',
    'data/events/echoes.asm': 'Echoes of the Forest', 'data/events/kurt.asm': "Kurt's season", 'data/events/presence.asm': 'Presence layer / the Three Beasts',
    'data/events/vigil.asm': 'Tin Tower dawn', 'data/events/lost_found.asm': "Goldenrod lost and found", 'data/events/sea.asm': 'Beneath the Whirl Islands',
    'data/events/whirl.asm': 'Beneath the Whirl Islands', 'data/events/rite.asm': 'Dragon Legacy', 'data/events/legacy.asm': 'Dragon Legacy', 'data/events/archive.asm': 'Secrets of Alph', 'data/events/tower.asm': 'Rocket Research Station', 'data/events/tide_run.asm': 'Beneath the Whirl Islands', 'data/events/theatre.asm': 'Ecruteak dance theatre', 'data/events/bottles.asm': 'Cherrygrove bottles', 'data/events/park.asm': 'National Park cartographer', 'data/events/wreck.asm': 'Olivine harbor wreck', 'data/events/mortar.asm': 'Mt. Mortar training', 'data/events/route.asm': 'Rocket Research Station', 'data/events/rescue.asm': 'Rocket Research Station', 'data/events/ring.asm': "Kurt's season", 'data/events/awakening.asm': 'Tin Tower dawn', 'data/events/alph_archive_texts.asm': 'Secrets of Alph', 'data/events/quiet_water.asm': 'Presence layer / the Three Beasts',
    'data/events/beast_ends.asm': 'Presence layer / the Three Beasts', 'data/events/station.asm': 'Rocket Research Station',
    'data/events/ember_hollow.asm': 'Presence layer / the Three Beasts', 'data/events/storm_hollow.asm': 'Presence layer / the Three Beasts', 'data/events/suicune_cove.asm': 'Presence layer / the Three Beasts', 'data/events/eusine_cove.asm': 'Presence layer / the Three Beasts', 'data/events/echoes_scale.asm': 'Echoes of the Forest', 'data/events/echoes_ilex.asm': 'Echoes of the Forest', 'data/events/echoes_well.asm': 'Echoes of the Forest', 'data/events/echoes_fire.asm': 'Echoes of the Forest',
}
EXPANSION_MAPS = {
    'IlexForestPast': 'Echoes of the Forest', 'SlowpokeWellPast': 'Echoes of the Forest', 'BurnedTowerPast': 'Echoes of the Forest',
    'WhirlIslandTideCave': 'Beneath the Whirl Islands', 'WhirlIslandSealedHall': 'Beneath the Whirl Islands',
    'RocketStation1F': 'Rocket Research Station', 'RocketStation2F': 'Rocket Research Station', 'EmberHollow': 'Presence layer / the Three Beasts', 'EldersHall': 'Dragon Legacy', 'RuinsOfAlphAnnex': 'Secrets of Alph', 'RuinsOfAlphArchive': 'Secrets of Alph', 'RocketStationTower': 'Rocket Research Station', 'WhirlIslandTideRun': 'Beneath the Whirl Islands', 'DanceStage': 'Ecruteak dance theatre', 'CherrygroveCove': 'Cherrygrove bottles', 'OlivineWreck': 'Olivine harbor wreck', 'TrainingFalls': 'Mt. Mortar training', 'SmugglersRoute': 'Rocket Research Station', 'LakeOfRageOutlet': 'Rocket Research Station', 'IlexKilnRing': "Kurt's season", 'StormHollow': 'Presence layer / the Three Beasts', 'SuicuneCove': 'Presence layer / the Three Beasts', 'DragonsDenPast': 'Echoes of the Forest', 'IlexClearingPast': 'Echoes of the Forest', 'WellHillPast': 'Echoes of the Forest', 'FireTowerPast': 'Echoes of the Forest',
}
# base-game maps the expansion touched with new events (their *new* texts are in the data/events files; the maps' own texts are base game)

# ---------------------------------------------------------------- story strands of the base game, by map name patterns
STRANDS = [
    ('Mewtwo Strikes Back', r'^(CeruleanCave|PokemonMansion|CinnabarLab|CinnabarVolcano)'),
    ('Spell of the Unown', r'^RuinsOfAlphResearchCenter$|^RuinsOfAlphInnerChamber$'),
    ('Celebi: Voice of the Forest', r'^(IlexForest|Route22Past|OaksLab|PalletTown)$|Past$'),
    ('The Power of One (Shamouti beacons)', r'^(Shamouti|FireIsland|IceIsland|LightningIsland|ShrineRuins|NoisyForest|ShamoutiTunnel|FarawayIsland|NavelRock)'),
    ('Orange League', r'^(WarmBeach|RockyBeach|BeautifulBeach|RockyPeak|ValenciaIsland|Valencia|ShamoutiIsland|OrangeCrew|Cissy|Danny|Rudy|Luana|Drake)'),
    ('Mt. Silver / Red', r'^(SilverCave|MtSilver)'),
    ('Pokemon League / Indigo', r'^(Indigo|PokemonLeague|WillsRoom|KogasRoom|BrunosRoom|KarensRoom|LancesRoom|HallOfFame|VictoryRoad|Route2[2-8]|Route26|Route27)'),
    ('Cups and tournaments', r'(Cup|Tournament|Championship|BattleTower|Colosseum|Dance)'),
]

# ---------------------------------------------------------------- progression stages (badge by badge), by landmark name
# Johto follows the base game's gym order (Falkner, Bugsy, Whitney, Morty, Chuck, Jasmine, Pryce, Clair, League), then Kanto, then Red, then the post-Red seasons.
STAGES = [
    ('J0 Start to Violet (0 badges)', ['NEW_BARK_TOWN', 'ROUTE_29', 'CHERRYGROVE_CITY', 'CHERRYGROVE_BAY', 'ROUTE_30', 'ROUTE_31', 'VIOLET_CITY', 'SPROUT_TOWER', 'VIOLET_OUTSKIRTS']),
    ('J1 Badge 1 (Falkner): Alph to Azalea', ['RUINS_OF_ALPH', 'ROUTE_32', 'ROUTE_32_COAST', 'UNION_CAVE', 'ROUTE_33', 'AZALEA_TOWN', 'SLOWPOKE_WELL', 'ILEX_FOREST']),
    ('J2 Badge 2 (Bugsy): Goldenrod', ['ROUTE_34', 'ROUTE_34_COAST', 'STORMY_BEACH', 'MURKY_SWAMP', 'GOLDENROD_CITY', 'RADIO_TOWER', 'GOLDENROD_HARBOR', 'MAGNET_TUNNEL', 'ROUTE_35', 'ROUTE_35_COAST', 'NATIONAL_PARK']),
    ('J3 Badge 3 (Whitney): Ecruteak', ['ROUTE_36', 'ROUTE_37', 'ECRUTEAK_CITY', 'BELLCHIME_TRAIL', 'TIN_TOWER', 'BURNED_TOWER']),
    ('J4 Badge 4 (Morty): the western sea', ['ROUTE_38', 'ROUTE_39', 'RUGGED_ROAD', 'SNOWTOP_MOUNTAIN', 'OLIVINE_CITY', 'LIGHTHOUSE', 'ROUTE_40', 'BATTLE_TOWER', 'WHIRL_ISLANDS', 'ROUTE_41', 'CIANWOOD_CITY', 'CLIFF_EDGE_GATE', 'ROUTE_47', 'CLIFF_CAVE', 'ROUTE_48', 'YELLOW_FOREST', 'QUIET_CAVE']),
    ('J5 Badges 5-6: Mahogany and the Lake', ['ROUTE_42', 'MT_MORTAR', 'MAHOGANY_TOWN', 'ROUTE_43', 'LAKE_OF_RAGE', 'ROUTE_44', 'ICE_PATH']),
    ('J6 Badges 7-8: Blackthorn and the road to the League', ['BLACKTHORN_CITY', 'DRAGONS_DEN', 'ROUTE_45', 'DARK_CAVE', 'ROUTE_46']),
    ('K Kanto (after the Johto League)', None),   # the Kanto region
    ('S Mt. Silver, Red', ['SILVER_CAVE']),
    ('O Orange Islands', None),                    # the Shamouti region
    ('X Other and special', None),
]

NAMED = ['Lyra', 'Rival', 'Silver', 'Elm', 'Oak', 'Mom', 'Kurt', 'Eusine', 'Morty', 'Falkner', 'Bugsy', 'Whitney', 'Jasmine', 'Chuck', 'Pryce', 'Clair', 'Lance',
         'Red', 'Blue', 'Leaf', 'Giovanni', 'Mewtwo', 'Molly', 'Hale', 'Ash', 'Misty', 'Drake', 'Cissy', 'Danny', 'Rudy', 'Luana', 'Tracey', 'Sammy',
         'Marauder', 'Proton', 'Ariana', 'Archer', 'Petrel', 'Bill', 'Kenya', 'Copycat', 'Will', 'Koga', 'Bruno', 'Karen', 'Blaine', 'Sabrina', 'Janine',
         'Erika', 'Surge', 'Brock', 'Celebi', 'Lugia', 'Melody', 'Mina', 'Kimono', 'Earl', 'Buena', 'Daisy', 'Mary', 'Kris', 'Ritchie', 'Casey', 'Harrison']

REGION_NAMES = {0: 'johto', 1: 'kanto', 2: 'orange-islands'}


def read(path):
    with open(os.path.join(ROOT, path), encoding='utf-8', errors='replace') as f:
        return f.read()


def landmark_index():
    names = {}
    kanto = shamouti = None
    idx = 0
    for line in read('constants/landmark_constants.asm').split('\n'):
        m = re.match(r'^\s*const (\w+)', line)
        if m:
            names[m.group(1)] = idx
            idx += 1
            continue
        m = re.match(r'^DEF (KANTO|SHAMOUTI)_LANDMARK EQU const_value', line)
        if m:
            if m.group(1) == 'KANTO':
                kanto = idx
            else:
                shamouti = idx
    return names, kanto, shamouti


def region_of(landmark_name, names, kanto, shamouti):
    i = names.get(landmark_name)
    if i is None:
        return 'johto'
    if shamouti is not None and i >= shamouti:
        return 'orange-islands'
    if kanto is not None and i >= kanto:
        return 'kanto'
    return 'johto'


def stage_of(landmark_name, region):
    if region == 'kanto':
        return STAGES[7][0]
    if region == 'orange-islands':
        return STAGES[9][0]
    for title, lms in STAGES:
        if lms and landmark_name in lms:
            return title
    return STAGES[10][0]


def strip_comment(s):
    out = []
    q = False
    for ch in s:
        if ch == '"':
            q = not q
        if ch == ';' and not q:
            break
        out.append(ch)
    return ''.join(out).rstrip()


TEXT_KW = re.compile(r'^\s*(text|line|cont|para|next|page)\s+"(.*)"\s*$')
END_KW = re.compile(r'^\s*(done|prompt|text_end|sdone|text_asm|text_waitbutton)\b')
LABEL = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)(::?)\s*$')
LOCAL = re.compile(r'^(\.[A-Za-z0-9_]+):?\s*$')


class Block:
    __slots__ = ('origin', 'file', 'line', 'glabel', 'llabel', 'lines', 'speaker', 'kind', 'map', 'region', 'stage', 'strand', 'adventure', 'words', 'presses', 'chars')

    def text(self):
        out = []
        for l in self.lines:
            out.append(l)
        return out

    def flat(self):
        return ' '.join(' '.join(l for l in self.lines if l != '').split())


def parse_blocks(path, text=None):
    """Text blocks of one source file: (glabel, llabel, [lines with '' for page breaks], line number)."""
    blocks = []
    glabel = llabel = None
    cur = None
    start = 0
    pending_blank = False
    for n, raw in enumerate((read(path) if text is None else text).split('\n'), 1):
        line = strip_comment(raw)
        m = LABEL.match(line)
        if m:
            if cur:
                blocks.append((glabel, llabel, cur, start))
                cur = None
            glabel, llabel = m.group(1), None
            continue
        m = LOCAL.match(line)
        if m:
            if cur:
                blocks.append((glabel, llabel, cur, start))
                cur = None
            llabel = m.group(1)
            continue
        t = TEXT_KW.match(line)
        if t:
            kind, body = t.groups()
            if cur is None:
                if kind != 'text':
                    continue
                cur = []
                start = n
            if kind == 'para':
                cur.append('')
            cur.append(body)
            continue
        if cur is not None:
            if re.match(r'^\s*text_(ram|decimal|today)\b', line):
                cur.append('<value>')
                continue
            if line.strip() == '':
                continue
            if END_KW.match(line) or True:
                blocks.append((glabel, llabel, cur, start))
                cur = None
    if cur:
        blocks.append((glabel, llabel, cur, start))
    return blocks


def words_of(lines):
    return len(re.findall(r"[A-Za-z0-9'#<>é]+", ' '.join(lines)))


def presses_of(lines):
    """Button presses to read a block: each paragraph needs one per scrolled line after the first two lines, plus one to close."""
    paras = [[]]
    for l in lines:
        if l == '':
            paras.append([])
        else:
            paras[-1].append(l)
    n = 0
    for p in paras:
        if p:
            n += max(1, len(p) - 1)
    return n


class Map:
    def __init__(self, name):
        self.name = name
        self.file = 'maps/%s.asm' % name
        self.landmark = None
        self.region = 'johto'
        self.stage = None
        self.objects = []     # dicts: x, y, sprite, type, script, args, flag, line
        self.bgs = []         # dicts: x, y, kind, target
        self.coords = []      # dicts: x, y, scene, script
        self.warps = []
        self.scenes = []      # scene script names
        self.blocks = []
        self.sets = set()     # flags the maps scripts set
        self.checks = set()
        self.cin = defaultdict(int)  # cinematic command counts
        self.strands = []


CIN_CMDS = ['scene_begin', 'scene_tint', 'scene_pulse', 'scene_flash', 'scene_silhouette', 'scene_shadow', 'scene_pan', 'scene_enter', 'scene_title',
            'scene_weather', 'earthquake', 'showemote', 'cry', 'playmusic', 'musicfadeout', 'applymovement', 'follow', 'pokepic', 'special_fade']


def load():
    names, kanto, shamouti = landmark_index()
    maps = {}
    for line in read('data/maps/maps.asm').split('\n'):
        m = re.match(r'^\s*map (\w+), (TILESET_\w+), (\w+), (\w+), (\w+), (\w+),', line)
        if m:
            mp = Map(m.group(1))
            mp.landmark = m.group(5)
            mp.region = region_of(mp.landmark, names, kanto, shamouti)
            mp.stage = stage_of(mp.landmark, mp.region)
            maps[mp.name] = mp
    for name, mp in maps.items():
        path = 'maps/%s.asm' % name
        if not os.path.exists(os.path.join(ROOT, path)):
            continue
        src = read(path)
        for cmd in CIN_CMDS:
            c = len(re.findall(r'^\s*' + cmd + r'\b', src, re.M))
            if c:
                mp.cin[cmd] = c
        sets = re.findall(r'^\s*(?:setevent|setflag|advflagset|advraise)\s+(\w+)', src, re.M)
        chk = re.findall(r'(?:checkevent|checkflag|advflagcheck|advatleast|iftrue_\w+|iffalse_\w+)\s+(\w+)', src)
        mp.sets = set(sets)
        mp.checks = set(chk)
        section = None
        for n, raw in enumerate(src.split('\n'), 1):
            line = strip_comment(raw).strip()
            if line.startswith('def_object_events'):
                section = 'obj'
            elif line.startswith('def_bg_events'):
                section = 'bg'
            elif line.startswith('def_coord_events'):
                section = 'coord'
            elif line.startswith('def_warp_events'):
                section = 'warp'
            elif line.startswith('def_scene_scripts'):
                section = 'scene'
            elif line.startswith('def_callbacks'):
                section = 'cb'
            elif re.match(r'^(object_const_def|[A-Za-z_]\w*:)', line):
                section = None
            if section == 'obj':
                m = re.match(r'^(object_event|pokemon_event|itemball_event|tmhmball_event|cuttree_event|smashrock_event|strengthboulder_event|fruittree_event|keyitemball_event)\s+(.*)$', line)
                if m:
                    f = [x.strip() for x in m.group(2).split(',')]
                    o = dict(kind=m.group(1), x=f[0], y=f[1], line=n, sprite='', type='', script='', args=[], flag='', hours=None)
                    if m.group(1) == 'object_event' and len(f) >= 9:
                        o['sprite'] = f[2]
                        o['hours'] = f[6]
                        o['type'] = f[8]
                        rest = f[9:]
                        if o['type'] == 'OBJECTTYPE_SCRIPT':
                            o['script'] = rest[1] if len(rest) > 1 else ''
                        elif o['type'] == 'OBJECTTYPE_COMMAND':
                            o['script'] = rest[0] if rest else ''
                            o['args'] = rest[1:-1]
                        elif o['type'] in ('OBJECTTYPE_GENERICTRAINER', 'OBJECTTYPE_TRAINER'):
                            o['script'] = rest[1] if len(rest) > 1 else ''
                        else:
                            o['script'] = ' '.join(rest)
                        o['flag'] = rest[-1] if rest else ''
                    elif m.group(1) == 'pokemon_event':
                        o['sprite'] = 'POKEMON ' + f[2]
                        o['type'] = 'pokemon'
                    else:
                        o['type'] = m.group(1)
                        o['sprite'] = {'itemball_event': 'ITEM', 'tmhmball_event': 'TM/HM', 'cuttree_event': 'CUT TREE', 'smashrock_event': 'ROCK', 'strengthboulder_event': 'BOULDER', 'fruittree_event': 'FRUIT TREE', 'keyitemball_event': 'KEY ITEM'}.get(m.group(1), m.group(1))
                    mp.objects.append(o)
            elif section == 'bg':
                m = re.match(r'^bg_event\s+(.*)$', line)
                if m:
                    f = [x.strip() for x in m.group(1).split(',')]
                    mp.bgs.append(dict(x=f[0], y=f[1], kind=f[2], target=f[3] if len(f) > 3 else '', line=n))
            elif section == 'coord':
                m = re.match(r'^coord_event\s+(.*)$', line)
                if m:
                    f = [x.strip() for x in m.group(1).split(',')]
                    mp.coords.append(dict(x=f[0], y=f[1], scene=f[2] if len(f) > 2 else '', script=f[3] if len(f) > 3 else '', line=n))
            elif section == 'warp':
                m = re.match(r'^warp_event\s+(.*)$', line)
                if m:
                    f = [x.strip() for x in m.group(1).split(',')]
                    mp.warps.append(dict(x=f[0], y=f[1], dest=f[2] if len(f) > 2 else ''))
            elif section == 'scene':
                m = re.match(r'^scene_script\s+(\w+)', line)
                if m:
                    mp.scenes.append(m.group(1))
        for pat_name, pat in STRANDS:
            if re.search(pat, name):
                mp.strands.append(pat_name)
    return maps


def blocks_for(maps):
    """All text blocks of the game with their attribution."""
    out = []
    # --- maps
    for name, mp in maps.items():
        path = 'maps/%s.asm' % name
        if not os.path.exists(os.path.join(ROOT, path)):
            continue
        bl = parse_blocks(path)
        src = read(path)
        # script label -> speaker (sprite) ; text label -> speaker
        by_script = {}
        trainer_class = {}
        for o in mp.objects:
            sp = o['sprite'].replace('SPRITE_', '').replace('_', ' ').title() if o['sprite'] else ''
            if o['script']:
                by_script[o['script']] = (sp, 'trainer' if o['type'] in ('OBJECTTYPE_GENERICTRAINER', 'OBJECTTYPE_TRAINER') else 'npc')
            for a in o['args']:
                by_script[a] = (sp, 'npc')
        bg_targets = {b['target']: b['kind'] for b in mp.bgs if b['target']}
        # generic trainer class: generictrainer CLASS, ...
        for m in re.finditer(r'^(\w+):\s*\n\s*(?:generic)?trainer\s+(\w+),\s*(\w+)', src, re.M):
            trainer_class[m.group(1)] = '%s %s' % (m.group(2).replace('_', ' ').title(), m.group(3).title())
        # mentions: for every global label body, which block labels does it mention
        labels_in_blocks = set()
        for g, l, lines, ln in bl:
            labels_in_blocks.add(g)
            if l:
                labels_in_blocks.add(l)
        # split the file into bodies by global label
        bodies = {}
        cur = None
        for raw in src.split('\n'):
            m = LABEL.match(strip_comment(raw))
            if m:
                cur = m.group(1)
                bodies[cur] = []
                continue
            if cur:
                bodies[cur].append(raw)
        mention = defaultdict(set)   # text label -> script labels that mention it
        for sl, body in bodies.items():
            blob = '\n'.join(body)
            for tl in set(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', blob)):
                if tl in labels_in_blocks and tl != sl:
                    mention[tl].add(sl)
        for g, l, lines, ln in bl:
            b = Block()
            b.file, b.line, b.glabel, b.llabel, b.lines = path, ln, g, l, lines
            b.map, b.region, b.stage = name, mp.region, mp.stage
            b.strand = ', '.join(mp.strands) if mp.strands else ''
            b.adventure = EXPANSION_MAPS.get(name, '')
            spk, kind = '', 'script'
            cands = [g] + sorted(mention.get(g, [])) + ([l] if l else [])
            for c in cands:
                if c in by_script:
                    spk, kind = by_script[c]
                    break
                for sc in mention.get(c, []):
                    if sc in by_script:
                        spk, kind = by_script[sc]
                        break
                if spk:
                    break
            if not spk:
                for c in cands:
                    if c in bg_targets:
                        spk, kind = 'Sign / inspected thing', 'sign'
                        break
            if not spk and g in trainer_class:
                spk, kind = trainer_class[g].replace('_', ' ').title(), 'trainer'
            if not spk and (g or '').lower().endswith('signtext') or (g or '').endswith('SignText'):
                spk, kind = 'Sign / inspected thing', 'sign'
            if kind == 'trainer' and spk and spk.upper() == spk:
                pass
            if not spk:
                tx = ' '.join(lines)
                m = re.match(r'^\s*([A-Z][A-Za-z\.\' ]{2,16}): ', tx)
                if m:
                    spk, kind = m.group(1), 'npc'
                else:
                    for who in NAMED:
                        if who.lower() in ((g or '') + (l or '')).lower():
                            spk, kind = who, 'npc'
                            break
            b.speaker = spk or 'Scene / narration'
            b.kind = kind if spk else 'scene'
            b.words = words_of(lines)
            b.presses = presses_of(lines)
            b.chars = sum(len(x) for x in lines)
            out.append(b)
    # --- the expansion's data/events files
    for path, adv in EXPANSION_EVENT_FILES.items():
        for g, l, lines, ln in parse_blocks(path):
            b = Block()
            b.file, b.line, b.glabel, b.llabel, b.lines = path, ln, g, l, lines
            b.map, b.region, b.stage = '(expansion script)', 'johto', ''
            b.strand = ''
            b.adventure = adv
            b.speaker = 'Field Note (the player\'s writing)' if path.endswith('field_notes.asm') else 'Scene / narration'
            b.kind = 'note' if path.endswith('field_notes.asm') else 'scene'
            txt = ' '.join(lines)
            m = re.match(r'^\s*([A-Z][A-Za-z\. ]{2,18}): ', txt)
            if m and not path.endswith('field_notes.asm'):
                b.speaker, b.kind = m.group(1), 'npc'
            b.words = words_of(lines)
            b.presses = presses_of(lines)
            b.chars = sum(len(x) for x in lines)
            out.append(b)
    # --- phone calls
    for path in sorted(glob.glob(os.path.join(ROOT, 'data/phone/text/*.asm'))):
        rel = os.path.relpath(path, ROOT)
        who = os.path.basename(path).split('_')[0].replace('.asm', '').title()
        for g, l, lines, ln in parse_blocks(rel):
            b = Block()
            b.file, b.line, b.glabel, b.llabel, b.lines = rel, ln, g, l, lines
            b.map, b.region, b.stage, b.strand, b.adventure = '(phone)', 'phone', '', '', ''
            b.speaker, b.kind = who + ' (phone)', 'phone'
            b.words = words_of(lines)
            b.presses = presses_of(lines)
            b.chars = sum(len(x) for x in lines)
            out.append(b)
    return tag_origins(out)


def norm(lines):
    return ' '.join(' '.join(x for x in lines if x != '').lower().split())


_ORIGIN_CACHE = {}


def git_flats(rev):
    """Normalized text of every text block in the game's sources at a git revision (for telling base-game text from later additions)."""
    import subprocess
    if rev in _ORIGIN_CACHE:
        return _ORIGIN_CACHE[rev]
    names = subprocess.run(['git', 'ls-tree', '-r', '--name-only', rev], cwd=ROOT, capture_output=True, text=True).stdout.split('\n')
    flats = set()
    for n in names:
        if re.match(r'^(maps/[^/]+\.asm|data/phone/text/[^/]+\.asm|data/events/[^/]+\.asm)$', n):
            t = subprocess.run(['git', 'show', '%s:%s' % (rev, n)], cwd=ROOT, capture_output=True, text=True, errors='replace').stdout
            for g, l, lines, ln in parse_blocks(n, t):
                flats.add(norm(lines))
    _ORIGIN_CACHE[rev] = flats
    return flats


BASE_REV = '2085c5f'      # the first commit of this repository's history: Polished Crystal upstream (Rangi), before the Link Edition
PRE_AWAKENING_REV = 'ffb01cb'   # the last commit before the Awakening of Johto's first slice


def tag_origins(blocks):
    base = git_flats(BASE_REV)
    pre = git_flats(PRE_AWAKENING_REV)
    for b in blocks:
        f = norm(b.lines)
        b.origin = 'base' if f in base else ('link' if f in pre else 'awakening')
    return blocks


if __name__ == '__main__':
    mm = load()
    bb = blocks_for(mm)
    print(len(mm), 'maps', len(bb), 'text blocks')
