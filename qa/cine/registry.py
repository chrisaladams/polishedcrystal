"""The scene registry: authored recipes (launchable) merged with entry points found in the source (discovered), as separate facts.

`discovered` says the source has a scene-style script at this label; `launch` says whether a recipe exists to play it; `natural` says what is known
about reaching it without staging. A discovered scene without a recipe is listed with a failure reason, never silently dropped."""
import os
import re

from qa.gb.emu import ROOT

from . import recipes, stage

SCENE = re.compile(r'^\s*(scene_begin|scene_title|scene_pan|scene_enter|scene_shadow|scene_silhouette|scene_tint|scene_weather)\b')
LABEL = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)::?\s*(;.*)?$')
# short movement scripts picked by hand after screening 45 candidates: real set pieces (a rival, Lyra, a leader, the Professor), not ordinary NPC movement
CURATED = {'DarkCaveVioletEntranceFalknerTrigger', 'MrPokemonsHouse_OakScript', 'OlivineLighthouseJasmine', 'MountMoon1FRivalBattleScene', 'ElmGiveTicketScript',
           'RocketBaseRival', 'RadioTower5FRocketBossTrigger', 'NewBarkTown_LyraFinalTrigger', 'NewBarkTown_LyraIntroTrigger', 'Route34LyraTrigger2',
           'SproutTower3FRivalScene', 'DragonsDenB1FClairTrigger', 'AzaleaTownRivalBattleTrigger2', 'DayCare_MeetGrandma', 'LyraBattleScript',
           'OlivineCityRivalLighthouseScript'}
SOURCES = ('maps', os.path.join('data', 'events'))


def discover():
    """[{id, map, label, file, line, commands}] for every top-level script label whose body uses the scene commands."""
    out = []
    for d in SOURCES:
        base = os.path.join(ROOT, d)
        for fn in sorted(os.listdir(base)):
            if not fn.endswith('.asm'):
                continue
            path = os.path.join(d, fn)
            label, start, cmds, moves = None, 0, set(), 0
            for n, line in enumerate(open(os.path.join(ROOT, path), encoding='utf-8', errors='replace'), 1):
                m = LABEL.match(line)
                if m:
                    if label and cmds:
                        out.append(dict(label=label, file=path, line=start, commands=sorted(cmds)))
                    label, start, cmds, moves = m.group(1), n, set(), 0
                    if label in CURATED:
                        cmds.add('curated')
                    continue
                s = SCENE.match(line)
                if s:
                    cmds.add(s.group(1))
                elif re.match(r'^\s*applymovement\b', line):
                    moves += 1
                    if moves >= 4:
                        cmds.add('applymovement')            # a movement set piece with no scene command
            if label and cmds:
                out.append(dict(label=label, file=path, line=start, commands=sorted(cmds)))
    return out


def _label_exists(path, label):
    full = os.path.join(ROOT, path)
    return os.path.isfile(full) and re.search(r'^%s::?' % re.escape(label), open(full, encoding='utf-8', errors='replace').read(), re.M) is not None


def entries():
    """Everything the registry knows: recipes first (by id), then discovered scenes without a recipe."""
    found = {(e['file'], e['label']): e for e in discover()}
    rows, covered = [], set()
    for rid, r in recipes.RECIPES.items():
        src = r.get('source', [])
        files = [(p, re.sub(r'[\^$:]', '', pat)) for p, pat, *_ in src]
        for key in files:
            covered.add(key)
        rows.append(dict(id=rid, title=r['title'], map=r.get('map'), file=files[0][0] if files else None, label=files[0][1] if files else None,
                         discovered=_label_exists(*files[0]) if files else None, launch='recipe', natural=r.get('natural', ''), ledger=r.get('ledger', [])))
    for (path, label), e in sorted(found.items()):
        if (path, label) in covered:
            continue
        pl = stage.plan(label)
        rows.append(dict(id=scene_id(path, label), title=label, map=pl.get('map'), file=path, label=label, discovered=True, launch='auto',
                         commands=e['commands'], tier=pl['tier'], chain=pl['chain'], trigger=pl.get('trigger'), problems=pl['problems'],
                         natural='auto-staged, tier %s (%s)' % (pl['tier'], 'a trigger in the source reaches it' if pl['tier'] != 'injected-script' else 'nothing in the source reaches it'),
                         ledger=[]))
    return rows


def scene_id(path, label):
    return 'src.%s.%s' % (os.path.basename(path)[:-4], label)


def find(scene_id_):
    """The recipe for any id: an authored recipe, or one generated from the plan of a discovered script (`src.<file>.<Label>` or a bare label)."""
    if scene_id_ in recipes.RECIPES:
        return recipes.RECIPES[scene_id_]
    if scene_id_ in recipes.VALIDATION:
        return recipes.VALIDATION[scene_id_]
    for e in discover():
        if scene_id_ in (scene_id(e['file'], e['label']), e['label']):
            return stage.make_recipe(e['label'], scene_id(e['file'], e['label']))
    return None
