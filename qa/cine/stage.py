"""Generalized scene staging: from a script label in the source to a launchable, *verified* capture.

Staging is a plan built from the repository text, and a check made on the rendered run afterwards:

* `Source` parses every map and event file: script labels and bodies, and the triggers that start scripts (objects, bg events, coord events, scene
  scripts, callbacks), joined by the labels a body mentions (jump, call, defer).
* `plan(label)` finds the shortest chain from a trigger to the label, the story conditions along it (`checkevent` followed by a branch: the polarity
  that reaches the next script in the chain), the objects the scripts move or show, and a way in. Anything it cannot work out (a `readvar`, an item
  check) is listed as *unresolved*, never guessed.
* Entry tiers, in order of fidelity: `interaction` (stand beside the object or sign and press A), `step-on` (walk onto a coord event with its scene
  armed), `map-arrival` (the scene runs when the map loads, with its scene armed), `injected-script` (the script pointer is set directly: nothing in
  the game started it). The tier is part of the bundle; an injected script is never evidence of a reachable scene.
* `validate(plan, bundle, rows)` checks the run: was the target label reached, did the script finish, were the expected actors drawn, was there
  an unexpected battle. Executing a script is **entered**; only a run whose checks pass is **validated**; a person or AI reading the frames is
  what makes it **reviewed** (a note in `notes/`). The registry never reports a scene as tested for having run."""
import os
import re

from qa.gb import mapdata
from qa.gb.consts import C
from qa.gb.emu import ROOT

LABEL = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)::?\s*(;.*)?$')
LOCAL = re.compile(r'^(\.[A-Za-z0-9_]+):?\s*(;.*)?$')
TOKEN = re.compile(r'\b[A-Za-z_][A-Za-z0-9_]*\b')
SOURCES = ('maps', os.path.join('data', 'events'))
END_CMDS = ('end', 'endtext', 'endall', 'iffalse_endtext', 'waitendtext', 'jumptext', 'jumpopenedtext', 'jumptextfaceplayer', 'reloadend', 'endcallback')
JUMPS = ('sjump', 'sjumpfwd', 'jump', 'farsjump', 'farjump')
CALLS = ('scall', 'farscall', 'sdefer', 'callasm', 'memcall')


def _cmd(line):
    s = line.split(';')[0].strip()
    if not s:
        return None, []
    parts = s.split(None, 1)
    return parts[0], [a.strip() for a in parts[1].split(',')] if len(parts) > 1 else []


class Source:
    """The repository's scripts and the triggers that start them."""

    def __init__(self):
        self.bodies = {}      # label -> dict(file, line, lines=[(n, text)], locals={'.x': index into lines})
        self.triggers = {}    # label -> [dict(kind, map, x, y, ...)]
        self.maps = {}        # map file label -> dict(const, objects=[...], consts=[...])
        by_label = {v['label']: k for k, v in mapdata.attributes().items()}
        for d in SOURCES:
            for fn in sorted(os.listdir(os.path.join(ROOT, d))):
                if fn.endswith('.asm'):
                    self._read(os.path.join(d, fn), by_label)
        self.labels = set(self.bodies)
        self.refs = {}
        for lab, b in self.bodies.items():
            r = set()
            for _, text in b['lines']:
                cmd, _args = _cmd(text)
                if cmd is None:
                    continue
                for t in TOKEN.findall(text.split(';')[0]):
                    if t in self.labels and t != lab:
                        r.add(t)
            self.refs[lab] = r

    def _read(self, path, by_label):
        text = open(os.path.join(ROOT, path), encoding='utf-8', errors='replace').read().split('\n')
        is_map = path.startswith('maps')
        base = os.path.basename(path)[:-4]
        cur = None
        section = None
        info = dict(const=by_label.get(base), objects=[], consts=[], scenes=[], file=path)
        if is_map:
            self.maps[base] = info
        const_mode = False
        for n, line in enumerate(text, 1):
            m = LABEL.match(line)
            if m:
                cur = dict(file=path, line=n, lines=[], locals={}, label=m.group(1))
                self.bodies[m.group(1)] = cur
                const_mode = False
                continue
            if cur is not None:
                lm = LOCAL.match(line.strip()) if line and not line[0].isspace() else None
                if lm:
                    cur['locals'][lm.group(1)] = len(cur['lines'])
                cur['lines'].append((n, line))
            if not is_map:
                continue
            s = line.strip()
            if s.startswith('def_object_events'):
                section = 'obj'
            elif s.startswith('def_bg_events'):
                section = 'bg'
            elif s.startswith('def_coord_events'):
                section = 'coord'
            elif s.startswith(('def_scene_scripts', 'def_callbacks', 'def_warp_events')):
                section = s.split()[0]
            elif s.startswith('object_const_def'):
                const_mode = True
                continue
            elif const_mode and s.startswith('const '):
                info['consts'].append(s.split()[1].split(';')[0])
                continue
            elif const_mode and s.startswith('const_skip'):
                try:
                    skip = int(s.split()[1].rstrip(';').split(';')[0])
                except (IndexError, ValueError):
                    skip = 1
                info['consts'].extend([None] * skip)
                continue
            elif const_mode and s and not s.startswith(';'):
                const_mode = False
            cmd, args = _cmd(line)
            if cmd == 'scene_const' and args:
                info['scenes'].append(args[0])
            elif cmd == 'scene_script' and args:
                info['scenes'].append(args[1] if len(args) > 1 else None)
            if cmd is None or not cmd.endswith(('_event', 'scene_script', 'callback')) and cmd != 'scene_script':
                continue
            if cmd.endswith('_event') and len(args) >= 2 and not (re.match(r'-?\d+$', args[0]) and re.match(r'-?\d+$', args[1])):
                continue                                        # a macro definition, not an event
            if cmd == 'object_event' and len(args) >= 12:
                x, y, sprite = int(args[0]), int(args[1]), args[2]
                otype = args[8]
                lab = args[10] if otype in ('OBJECTTYPE_SCRIPT',) else (args[10] if otype == 'OBJECTTYPE_TRAINER' else None)
                hide = args[11] if len(args) > 11 else '-1'
                info['objects'].append(dict(x=x, y=y, sprite=sprite, label=lab, hide=hide, type=otype, move=args[3]))
                if lab:
                    self.triggers.setdefault(lab, []).append(dict(kind='interaction', source='object', map=base, x=x, y=y, sprite=sprite, hide=hide, index=len(info['objects'])))
            elif section == 'obj' and cmd.endswith('_event'):
                info['objects'].append(dict(x=int(args[0]) if args and re.match(r'-?\d+$', args[0]) else 0, y=int(args[1]) if len(args) > 1 and re.match(r'-?\d+$', args[1]) else 0,
                                            sprite=None, label=None, hide='-1', type=cmd, move=None))
            elif cmd == 'bg_event' and len(args) >= 4 and args[2] in ('BGEVENT_READ', 'BGEVENT_UP', 'BGEVENT_DOWN', 'BGEVENT_LEFT', 'BGEVENT_RIGHT'):
                need = {'BGEVENT_UP': 'up', 'BGEVENT_DOWN': 'down', 'BGEVENT_LEFT': 'left', 'BGEVENT_RIGHT': 'right'}.get(args[2])
                self.triggers.setdefault(args[3], []).append(dict(kind='interaction', source='bg', map=base, x=int(args[0]), y=int(args[1]), need=need))
            elif cmd == 'coord_event' and len(args) >= 4:
                self.triggers.setdefault(args[3], []).append(dict(kind='step-on', source='coord', map=base, x=int(args[0]), y=int(args[1]), scene=args[2]))
            elif cmd == 'scene_script' and len(args) >= 2:
                self.triggers.setdefault(args[0], []).append(dict(kind='map-arrival', source='scene', map=base, scene=args[1]))
            elif cmd == 'callback' and len(args) >= 2:
                self.triggers.setdefault(args[1], []).append(dict(kind='map-arrival', source='callback', map=base, callback=args[0]))

    # ---- chains
    def chain(self, label, via=None):
        """The shortest chain of labels from a trigger to `label`: ([trigger labels..., label], trigger) or (None, None)."""
        order = {'interaction': 0, 'step-on': 1, 'map-arrival': 2}
        best = None
        for start, trig in self.triggers.items():
            if start not in self.bodies or (via and start != via):
                continue
            seen, queue = {start: None}, [start]
            while queue:
                cur = queue.pop(0)
                if cur == label:
                    path = []
                    while cur is not None:
                        path.append(cur)
                        cur = seen[cur]
                    path.reverse()
                    t = sorted(trig, key=lambda t: order[t['kind']])[0]
                    key = (len(path), order[t['kind']])
                    if best is None or key < best[0]:
                        best = (key, path, t)
                    break
                for nxt in sorted(self.refs.get(cur, ())):
                    if nxt not in seen:
                        seen[nxt] = cur
                        queue.append(nxt)
        return (best[1], best[2]) if best else (None, None)

    def sibling_trigger(self, label):
        """A trigger of another script in the same file (the nearest evidence of which map the file's scenes belong to), or None."""
        f = self.bodies[label]['file']
        hits = [(lab, t[0]) for lab, t in self.triggers.items() if lab in self.bodies and self.bodies[lab]['file'] == f]
        if hits:
            return hits[0][1]
        for lab, b in self.bodies.items():
            if b['file'] == f:
                path, trig = self.chain(lab)
                if trig:
                    return trig
        return None

    def engine_refs(self, label):
        """engine/ files that name the label (a scene started from assembly): ['file:line']."""
        out = []
        for root, _d, files in os.walk(os.path.join(ROOT, 'engine')):
            for fn in files:
                if fn.endswith('.asm'):
                    for n, line in enumerate(open(os.path.join(root, fn), encoding='utf-8', errors='replace'), 1):
                        if re.search(r'\b%s\b' % re.escape(label), line.split(';')[0]):
                            out.append('%s:%d' % (os.path.relpath(os.path.join(root, fn), ROOT), n))
        return out[:3]

    # ---- conditions on the way to a reference
    def conditions(self, label, nxt=None, goal=None):
        """Conditions to flow from the top of `label`'s body to a mention of `nxt`: [(kind, name, wanted)], first path found.
        kind 'event' is resolvable (set/clear the flag); anything else is returned as ('unresolved', text, None)."""
        b = self.bodies[label]
        lines = b['lines']
        pat = goal or (r'\b%s\b' % re.escape(nxt))
        target = [i for i, (_, t) in enumerate(lines) if re.search(pat, t.split(';')[0])]
        if not target:
            return None
        goal = set(target)
        found = []

        def jump_target(arg):
            return b['locals'].get(arg) if arg.startswith('.') else None

        def walk(start, cons0, last0):
            """Breadth-first over line indexes: the first path (fewest branches) that reaches the goal, with the conditions it needed."""
            queue, visited = [(start, cons0, last0)], set()
            while queue and not found:
                i, cons, last = queue.pop(0)
                while i < len(lines):
                    if i in goal:
                        found.append(list(cons))
                        return
                    if i in visited:
                        break
                    visited.add(i)
                    cmd, args = _cmd(lines[i][1])
                    i += 1
                    if cmd is None:
                        continue
                    if cmd == 'checkevent':
                        last = ('event', args[0])
                    elif cmd == 'advflagcheck':
                        last = ('advflag', args[0])
                    elif cmd in ('checkitem', 'checkkeyitem') and args:
                        last = ('item', args[0])
                    elif cmd == 'readvar' and args and args[0] == 'VAR_TIMEOFDAY':
                        last = ('time', None)
                    elif cmd in ('checkflag', 'readvar', 'readmem', 'checkmoney', 'checkpoke', 'checkcode'):
                        last = ('unresolved', '%s %s' % (cmd, ', '.join(args)))
                    elif cmd.startswith(('iftrue', 'iffalse', 'ifequal', 'ifnotequal', 'ifless', 'ifgreater')):
                        if cmd.endswith(('_jumptext', '_endtext', '_jumpopenedtext', '_jumptextfaceplayer')):
                            # iffalse_jumptext ends the script when the condition is false: to carry on it must be true (and the reverse)
                            if last and last[0] in ('event', 'advflag', 'item'):
                                cons = cons + [(last[0], last[1], cmd.startswith('iffalse'))]
                            continue
                        tgt = jump_target(args[-1]) if args else None
                        taken = cmd.startswith('iftrue')
                        base = last if last else ('unresolved', cmd)
                        if base[0] in ('event', 'advflag', 'item') and cmd.startswith(('iftrue', 'iffalse')):
                            if tgt is not None:
                                queue.append((tgt, cons + [(base[0], base[1], taken)], last))
                            queue.append((i, cons + [(base[0], base[1], not taken)], last))
                        elif base[0] == 'time' and cmd.startswith(('ifequal', 'ifnotequal')) and len(args) == 2 and args[0] in ('MORN', 'DAY', 'NITE'):
                            eq = cmd.startswith('ifequal')              # the jump is taken when equal (ifequal) or unequal (ifnotequal)
                            if tgt is not None:
                                queue.append((tgt, cons + [('time', args[0], eq)], last))
                            queue.append((i, cons + [('time', args[0], not eq)], last))
                        else:
                            note = ('unresolved', base[1] if base[0] == 'unresolved' else cmd, None)
                            if tgt is not None:
                                queue.append((tgt, cons + [note], last))
                            queue.append((i, cons, last))
                        break
                    elif cmd in JUMPS:
                        tgt = jump_target(args[-1]) if args else None
                        if tgt is None:
                            break
                        i = tgt
                    elif cmd in END_CMDS:
                        break
        walk(0, [], None)
        return found[0] if found else None

    def objects_used(self, labels, map_label):
        """Object constants the scripts move, show or hide, resolved to (constant, sprite) through the map's object_const_def."""
        info = self.maps.get(map_label)
        names = {}
        if info:
            events = [o for o in info['objects']]
            for n, cname in enumerate(info['consts']):
                if cname and n < len(events):
                    names[cname] = events[n]
        used, appears = {}, set()
        self.object_hide = {}
        for lab in labels:
            for _, text in self.bodies[lab]['lines']:
                cmd, args = _cmd(text)
                if cmd in ('applymovement', 'turnobject', 'appear', 'disappear', 'showemote', 'moveobject', 'follow', 'faceobject', 'pause') and args:
                    a = args[0]
                    if a in names:
                        used[a] = names[a].get('sprite')
                        self.object_hide[a] = names[a].get('hide')
                        if cmd == 'appear':
                            appears.add(a)
                    elif a == 'PLAYER':
                        used['PLAYER'] = None
        for a in appears:
            self.object_hide.pop(a, None)                    # the script itself shows it
        return used


_SRC = []


def source():
    if not _SRC:
        _SRC.append(Source())
    return _SRC[0]


# ---------------------------------------------------------------- the plan
def scene_value(map_label, name):
    """A map's scene id: the position of its `scene_const` in the map header (the constants are made by the macro, so the evaluator doesn't know them)."""
    scenes = source().maps.get(map_label, {}).get('scenes', [])
    return scenes.index(name) if name in scenes else C[name]


def scene_var(map_label):
    return 'w%sSceneID' % map_label


def plan(label, via=None, extra=()):
    """What it takes to start `label` and what to check afterwards. Pure source analysis; nothing is run."""
    src = source()
    if label not in src.bodies:
        return dict(label=label, tier='none', problems=['no script label %s in the source' % label])
    path, trig = src.chain(label, via)
    p = dict(label=label, file=src.bodies[label]['file'], line=src.bodies[label]['line'], chain=path or [label], trigger=trig, conditions=[], unresolved=[],
             problems=[], expected_objects={}, map=None)
    if not path:
        p['tier'] = 'injected-script'
        owners = [m for m, i in src.maps.items() if any(re.search(r'\b%s\b' % label, l) for _, l in src.bodies.get(label, dict(lines=[]))['lines'])]
        base = os.path.basename(src.bodies[label]['file'])[:-4]
        p['map_label'] = base if base in src.maps else (owners[0] if owners else None)
        sib = src.sibling_trigger(label)
        if sib and not p['map_label']:
            p['map_label'], p['trigger_hint'] = sib['map'], sib
            p['problems'].append('map taken from a sibling script in %s (%s at %s,%s)' % (os.path.basename(src.bodies[label]['file']), sib['source'], sib.get('x', '-'), sib.get('y', '-')))
        refs = src.engine_refs(label)
        p['problems'].append('no trigger in a map reaches this script; ' + ('the engine code starts it: ' + ', '.join(refs) if refs else 'nothing in the source starts it') + '. The script pointer is set directly')
    else:
        p['tier'] = trig['kind']
        p['map_label'] = trig['map']
        for a, b in zip(path, path[1:]):
            cs = src.conditions(a, b)
            if cs is None:
                p['unresolved'].append(('route', 'no static route from the top of %s to %s' % (a, b), None))
            for c in cs or []:
                (p['conditions'] if c[0] in ('event', 'advflag', 'time', 'item') else p['unresolved']).append(c)
        goal = r'^\s*scene_\w+' if any(re.match(r'\s*scene_\w+', t) for _, t in src.bodies[label]['lines']) else r'^\s*applymovement\b'
        p['scene_goal'] = goal
        cs = src.conditions(label, goal=goal)                       # what it takes to get from the top of the target script to its first scene command
        if cs is None:
            p['unresolved'].append(('route', 'no static route from the top of %s to its first scene command (menus, answers or return values decide it)' % label, None))
        for c in cs or []:
            (p['conditions'] if c[0] in ('event', 'advflag', 'time', 'item') else p['unresolved']).append(c)
        if trig.get('hide') not in (None, '-1', '0'):
            p['conditions'].append(('event', trig['hide'], False))   # the object is hidden while its flag is set
            # the map's own callback sets and clears that flag when the map loads (and runs again at the staging teleport), so what it checks has to hold too
            for lab, ts in src.triggers.items():
                if any(t['source'] == 'callback' and t['map'] == trig['map'] for t in ts) and lab in src.bodies:
                    cs = src.conditions(lab, goal=r'^\s*clearevent\s+%s\b' % re.escape(trig['hide']))
                    for c in cs or []:
                        if c[0] in ('event', 'advflag', 'time', 'item'):
                            p['conditions'].append(c)
            # a callback that shows the object with `appear` (by number or by constant) rather than by clearing the flag
            names = (src.maps.get(trig['map']) or {}).get('consts', [])
            idx = trig.get('index')
            if idx:
                ids = [str(idx)] + ([names[idx - 1]] if idx - 1 < len(names) and names[idx - 1] else [])
                for lab, ts in src.triggers.items():
                    if any(t['source'] == 'callback' and t['map'] == trig['map'] for t in ts) and lab in src.bodies:
                        cs = src.conditions(lab, goal=r'^\s*appear\s+(%s)\b' % '|'.join(re.escape(i) for i in ids))
                        for c in cs or []:
                            if c[0] in ('event', 'advflag', 'time', 'item'):
                                p['conditions'].append(c)
    p['map'] = (src.maps.get(p['map_label']) or {}).get('const')
    if p['map'] is None:
        p['problems'].append('the map of this script is unknown')
        if p['tier'] != 'injected-script':
            p['tier'] = 'injected-script'
    p['scene_commands'] = list(dict.fromkeys(m.group(1) for _, t in src.bodies[label]['lines'] for m in [re.match(r'\s*(scene_\w+)', t)] if m))
    p['expects_battle'] = any(re.match(r'\s+(startbattle|loadtrainer|loadwildmon|winlosstext)\b', t) for lab in p['chain'] for _, t in src.bodies[lab]['lines'])
    p['expected_objects'] = src.objects_used(p['chain'], p['map_label']) if p['map_label'] else {}
    p['conditions'] = list(dict.fromkeys(tuple(c) for c in p['conditions']))
    p['conditions'].extend(c for c in extra if tuple(c) not in p['conditions'])                                    # authored prerequisites the walker cannot read (a value returned by a called script)
    for const in p['expected_objects']:
        hide = src.object_hide.get(const)
        if hide not in (None, '-1', '0') and const != 'PLAYER':
            p['conditions'].append(('event', hide, False))      # used but never shown by the script: it must already be there
    # conflicts
    seen = {}
    for kind, name, want in p['conditions']:
        if (kind, name) in seen and seen[(kind, name)] != want:
            p['problems'].append('the chain needs %s both set and clear' % name)
        seen[(kind, name)] = want
        if kind != 'time' and C.get(name) is None:
            p['problems'].append('unknown %s constant %s' % (kind, name))
    if p['unresolved']:
        p['problems'].append('unresolved conditions (not staged): ' + '; '.join(sorted({u[1] for u in p['unresolved']})))
    return p


# ---------------------------------------------------------------- the generic recipe
def hour_for(period, must_equal):
    """An hour that is (or is not) in the named period of day (constants/misc_constants.asm: MORN 06-09, DAY 09-18, NITE 18-06)."""
    pick = dict(MORN=7, DAY=12, NITE=22)
    if must_equal:
        return pick[period]
    return 12 if period != 'DAY' else 22


def scene_routines():
    """{scene macro: the engine routine it calls}, read from macros/scripts/cinematic.asm."""
    out, cur = {}, None
    for line in open(os.path.join(ROOT, 'macros', 'scripts', 'cinematic.asm'), encoding='utf-8'):
        m = re.match(r'MACRO (scene_\w+)', line)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r'\s+callasm (\w+)', line)
        if m and cur and cur not in out:
            out[cur] = m.group(1)
    return out


def _stand_tile(g, trig):
    """(x, y, facing) a player can stand on to start an interaction, from the loaded map's collision."""
    from qa.gb.sweep import Target, stand_tiles
    t = Target('bg' if trig['source'] == 'bg' else 'npc', trig['x'], trig['y'], need=trig.get('need'))
    options = stand_tiles(g, t, set())
    return options[0] if options else None


def _walk_tile(g, trig):
    """(stand tile, direction) to walk onto a coord event tile."""
    from qa.gb import collision
    DIRS = dict(up=(0, -1), down=(0, 1), left=(-1, 0), right=(1, 0))
    for d, (dx, dy) in DIRS.items():
        s = (trig['x'] - dx, trig['y'] - dy)
        if collision.walkable(g, *s):
            return s, d
    return None


# where a map-arrival scene has to start so its movement is not blocked (the default is the tile near the map's corner)
ARRIVAL_XY = {'TinTower1FSuicuneBattleScript': (7, 14), 'Route22PastSilverGiovanniScene': (6, 7)}


def make_recipe(label, entry_id=None, via=None, extra=(), title=None):
    """A recipe dict for `core.run_recipe` built from the plan. The run adapts to the loaded map (stand tiles come from its collision)."""
    pl = plan(label, via, extra)
    rid = entry_id or 'src.%s' % label

    def run(rec):
        g = rec.g
        mp = pl.get('map')
        trig = pl.get('trigger') or pl.get('trigger_hint') or {}
        if not mp:
            rec.mark('no map known: nothing launched')
            rec.begin_scene('nothing launched')
            rec.tick(30)
            return
        # 1. arm the scene variable first, so a map-arrival scene runs when the map loads
        if trig.get('scene') and scene_var(pl['map_label']) in g.sym:
            rec.write(scene_var(pl['map_label']), scene_value(pl['map_label'], trig['scene']))
        # 2. reach the map; first at the trigger to read the loaded collision, then at the standing tile
        tx, ty = trig.get('x', 6), trig.get('y', 6)
        rec.teleport(mp, tx, ty, settle=150)
        rec.repel()
        hour = None
        for kind, name, want in pl['conditions']:
            if kind == 'event' and C.get(name) is not None:
                rec.event(name, want)
            elif kind == 'advflag' and C.get(name) is not None:
                rec.call('AdventureFlagAction', bc=(1 if want else 0) << 8, de=C[name])
            elif kind == 'item' and want and C.get(name) is not None:
                rec.give(name)
            elif kind == 'time':
                hour = hour_for(name, want)
        if hour is not None:
            rec.set_hour(hour)
        if pl['tier'] == 'interaction':
            stand = _stand_tile(g, trig)
            if stand:
                (sx, sy), face, _mode = stand
                rec.teleport(mp, sx, sy, settle=60)
                rec.face(face)
                rec.mark('beside the %s' % trig['source'])
                rec.begin_scene('interaction with %s' % label)
                rec.press('a', 4, 30)
            else:
                pl['problems'].append('no tile found to stand on beside the trigger')
                rec.begin_scene('no stand tile')
        elif pl['tier'] == 'step-on':
            w = _walk_tile(g, trig)
            if w:
                (sx, sy), d = w
                rec.teleport(mp, sx, sy, settle=60)
                rec.mark('beside the trigger tile')
                rec.begin_scene('stepping onto the trigger tile for %s' % label)
                rec.press(d, 16, 4)
            else:
                pl['problems'].append('no tile found to walk onto the trigger from')
                rec.begin_scene('no walk tile')
        elif pl['tier'] == 'map-arrival':
            rec.mark('arrived with the scene armed')
            ax, ay = ARRIVAL_XY.get(label, (max(tx, 5), max(ty, 5)))
            rec.teleport(mp, ax, ay, settle=150)
            rec.begin_scene('the map loads and %s runs' % label)
        else:
            rec.mark('script injected: nothing in the game started it')
            rec.begin_scene('script %s injected' % label)
            rec.script(label)
        # 3. play it through
        done = [False]

        def over(g):
            running = bool(g.rd('wScriptRunning'))
            done[0] = done[0] or running
            return done[0] and not running
        rec.mash(4000, until=over, every=4, battles=bool(pl.get('expects_battle')))
        rec.mark('script ended' if done[0] and not g.rd('wScriptRunning') else 'script did not finish within the budget')
        rec.tick(90)

    def accept(rows, window):
        s = {(r.get('script') or '').split('.')[0] for r in rows if r['f'] >= window}
        return bool(s & set(pl.get('chain', [label])))

    return dict(id=rid, title=title or label, accept=accept, attempts=2, party='strong' if pl.get('expects_battle') else None, map=pl.get('map'), run=run, fixture='newgame_totodile', staged=True, plan=pl, battle_ok=True,
                source=[(pl.get('file', ''), r'^%s:' % label, pl.get('line', 0), 'the scene script')] if pl.get('file') else [],
                natural='see staging.tier: %s' % pl['tier'], watch=[], ledger=[])


# ---------------------------------------------------------------- the check on the run
def validate(pl, bundle, rows):
    """The staging report written into the bundle. Each check is separate; a failed one is listed, and nothing here is a quality verdict."""
    window = bundle.get('window') or 0
    body = [r for r in rows if r['f'] >= window]
    src = source()
    owned = set(pl.get('chain', []))
    locals_of = {l: set() for l in owned}
    labels_seen = []
    for r in body:
        s = r.get('script') or ''
        if s and s not in labels_seen:
            labels_seen.append(s)
    hooked = [lab for f, lab in bundle.get('script_labels', []) if f >= window]
    if bundle.get('script_labels') is not None:                      # PyBoy: every labelled script the engine moved into (not a per-frame sample)
        labels_seen = list(dict.fromkeys(hooked))
    entered = any(s.split('.')[0] in owned or s in owned for s in labels_seen)
    target_reached = any(s.split('.')[0] == pl['label'] for s in labels_seen)
    final = body[-1] if body else None
    completed = bool(final) and not final.get('running', False) and entered
    sprites = {}
    for r in body:
        for a in r.get('actors', []):
            if a.get('vis') == 'visible':
                sprites[a.get('spr')] = sprites.get(a.get('spr'), 0) + 1
    missing = []
    for const, sprite in pl.get('expected_objects', {}).items():
        if sprite and not any(sprite in str(k) or str(k) in sprite for k in sprites if k):
            missing.append('%s (%s)' % (const, sprite))
    bit = 1 << (C.get('CINEMATIC_ACTIVE_F') or 0)
    cmds = pl.get('scene_commands', [])
    calls = bundle.get('scene_calls')
    if calls is not None:                                            # PyBoy: the engine routines each scene command calls were hooked
        macro = scene_routines()
        ran = {n for f, n in calls if f >= window}
        hit = [c for c in cmds if macro.get(c) in ran]
        miss = [c for c in cmds if c not in hit]
        scenes_ok = bool(cmds) and bool(hit) and macro.get(cmds[0]) in ran
        scenes_detail = 'ran: %s%s' % (', '.join(hit) or 'none', '; not run: ' + ', '.join(miss) if miss else '')
        if miss and hooked:
            scenes_detail += ' | script path taken: ' + ' > '.join(list(dict.fromkeys(hooked))[-8:])
    else:                                                            # SameBoy: only the scene-active flag is visible
        scenes_ok = any(r.get('cin', 0) & bit for r in body) or 'scene_begin' not in cmds
        scenes_detail = 'scene-active flag %s (per-command hooks need PyBoy)' % ('seen' if scenes_ok else 'never seen')
    if not cmds:                                                     # a movement scene: no scene command to hook; did anything other than the player move?
        tiles = {}
        moved = False
        for r in body:
            for a in r.get('actors', []):
                if a['role'] != 'player':
                    k = (a.get('moi'), a.get('spr'))
                    if k in tiles and tiles[k] != (a['tx'], a['ty']) and a['vis'] == 'visible':
                        moved = True
                    tiles[k] = (a['tx'], a['ty'])
        scenes_ok, scenes_detail = moved, ('an actor moved' if moved else 'no scene commands, and no actor moved')
    needs_scene = True
    scene_began = scenes_ok
    battled = any(r.get('battle') for r in body) and not pl.get('expects_battle')
    checks = [
        dict(check='entered', ok=entered, detail='script labels seen: %s' % (', '.join(labels_seen[:8]) or 'none')),
        dict(check='target-label', ok=target_reached, detail='%s %s' % (pl['label'], 'ran' if target_reached else 'did not run (a trigger earlier in the chain did, or nothing did)')),
        dict(check='scene-commands', ok=scenes_ok, detail=scenes_detail),
        dict(check='completed', ok=completed, detail='the script %s before the capture ended' % ('ended' if completed else 'was still running or never began')),
        dict(check='expected-actors', ok=not missing, detail=('all drawn at some frame' if not missing else 'not seen: ' + ', '.join(missing)) if pl.get('expected_objects') else 'the scripts name no objects'),
        dict(check='no-battle', ok=not battled, detail=('a battle began that the script does not start' if battled else ('the script starts a battle' if pl.get('expects_battle') else 'none'))),
        dict(check='prerequisites', ok=not pl.get('unresolved') and not [p for p in pl['problems'] if p.startswith(('the chain', 'unknown event'))],
             detail='; '.join(pl['problems']) or 'all conditions found in the chain were staged'),
    ]
    status = 'not entered'
    if entered:
        status = 'entered'
        if target_reached and completed and not missing and not battled and (scene_began or not needs_scene):
            status = 'validated' if pl['tier'] != 'injected-script' else 'validated (injected script)'
    return dict(tier=pl['tier'], trigger=pl.get('trigger'), chain=pl.get('chain'), conditions=[list(c) for c in pl.get('conditions', [])],
                unresolved=[list(u) for u in pl.get('unresolved', [])], expected_objects=pl.get('expected_objects', {}), status=status, checks=checks,
                problems=pl.get('problems', []))
