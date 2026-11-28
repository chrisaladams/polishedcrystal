"""Badge-by-badge progression and adventure-density chart (STATIC counts; the chart is a plain-text bar chart)."""
import re
from collections import Counter, defaultdict

import adventures as A
import model
import review_common as rc
import review_stats as rs


def bar(n, scale, ch='#'):
    return ch * int(round(n / scale)) if scale else ''


def build(mm, bb, w, HEADER, OUT):
    goals = re.findall(r'map_goal (\w+), (\w+), "([^"]*)"', model.read('data/events/quest_map_goals.asm'))
    names, kanto, shamouti = model.landmark_index()
    goal_stage = Counter()
    goal_list = defaultdict(list)
    for page, lm, text in goals:
        region = model.region_of(lm, names, kanto, shamouti)
        st = model.stage_of(lm, region)
        goal_stage[st] += 1
        goal_list[st].append(text)
    # scripted-trigger text per stage
    trig = Counter()
    trig_n = Counter()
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
                trig[mp.stage] += s['presses']
                trig_n[mp.stage] += 1
    adv_by_stage = defaultdict(lambda: Counter())
    stage_code = {t.split(' ')[0]: t for t, _ in model.STAGES}
    for (aid, name, st, role, stage, pre, mech, rew, concl, maps, src) in A.ADVENTURES:
        key = stage_code.get(stage, 'multi')
        adv_by_stage[key][st] += 1
    order = [t for t, _ in model.STAGES]
    out = [HEADER, '# Badge-by-badge progression and adventure density\n',
           'Evidence: **STATIC** (counts from the Field Book goal table, the maps and the adventure catalogue). *Goals* are the Field Book\'s own (mandatory road and listed side leads). *Catalogued adventures* are the rows of `adventure-inventory.md` placed at the stage where they start (activities spread across the whole game are "multi"). Density is a **count**, not a measure of fun: a stage with many goals can be a pleasure or a chore.\n',
           '| Stage | Maps | Field Book goals | Trainer fights | Scene triggers (text presses) | Awakening adventures that start here (built) | Awakening unbuilt |',
           '|---|---:|---:|---:|---:|---:|---:|']
    # redo adventure columns properly by stage code
    rows = []
    for title in order:
        code = title.split(' ')[0]
        built = sum(1 for r in A.ADVENTURES if r[2] in ('AWK',) and r[4] == code)
        part = sum(1 for r in A.ADVENTURES if r[2] in ('AWK-PART', 'PLAN') and r[4] == code)
        maps = [m for m in mm.values() if m.stage == title]
        rows.append((title, len(maps), goal_stage[title], sum(rs.obj_counts(m)[0] for m in maps), trig_n[title], trig[title], built, part))
    for r in rows:
        out.append('| %s | %d | %d | %d | %d (%d) | %d | %d |' % r)
    multi_b = sum(1 for r in A.ADVENTURES if r[2] == 'AWK' and r[4] == 'multi')
    multi_p = sum(1 for r in A.ADVENTURES if r[2] in ('AWK-PART', 'PLAN') and r[4] == 'multi')
    out.append('| (multi: spread across stages) | | | | | | %d | %d |' % (multi_b, multi_p))
    out.append('\n## Chart: Field Book goals per stage (one # per goal) against Awakening adventures that start there (one * per adventure, built)\n')
    out.append('```')
    for r in rows:
        out.append('%-58s %-30s %s' % (r[0][:58], bar(r[2], 1), '*' * r[6]))
    out.append('```')
    out.append('\n## Chart: unavoidable scripted text per stage (button presses, one # per 25)\n')
    out.append('```')
    for r in rows:
        out.append('%-58s %s %d' % (r[0][:58], bar(r[5], 25), r[5]))
    out.append('```')
    out.append('\n## The goals in each stage, in the Field Book\'s order\n')
    for title in order:
        if goal_list.get(title):
            out.append('**%s**: ' % title + '; '.join(goal_list[title]) + '.\n')
    w('progression-and-density.md', '\n'.join(out) + '\n')
