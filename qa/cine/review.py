"""Write a bundle's review files: findings.json, report.md and review.html (a self-contained frame-stepping view).

Four kinds of statement are kept apart everywhere:
  * source      what the script text says it does (lines looked up in the repository when the report is written);
  * detector    what the trace flagged as a review candidate (never a verdict);
  * owner       the owner's observations, artistic feedback and decisions (qa/cine/notes/);
  * AI          AI suggestions, labelled as proposals (same notes files).
"""
import bisect
import html
import json
import os
import re

from qa.gb.emu import ROOT

from . import artistic, detect, recipes, registry

NOTES = os.path.join(os.path.dirname(__file__), 'notes')

# 'context' findings (an actor appears or vanishes in place) are normal in most scenes; they are listed so a person can see every cut, but they
# never count as a reproduction on their own. 'candidate' findings are the ones worth a look.
EXPLAINED_BY = {
    'screen-flash': (r'scene_flash|scene_pulse|scene_tint|earthquake',),
    'sprite-drawn-white': (r'scene_silhouette|scene_flash|scene_pulse',),
    'player-not-visible': (r'scene_pan\w*|scene_enter',),
}
CONTEXT = {'actor-entrance', 'actor-exit'}

# ledger id -> (finding kinds that would reproduce it, what a reproduction means)
LEDGER_RULES = {
    'L71': ({'object-relocated', 'actor-relocation', 'actor-jump', 'actor-entrance', 'actor-exit'}, 'a watched actor appears, vanishes or is moved between places without a visible walk'),
    'L73': ({'follower-absent', 'follower-respawn'}, 'the follower vanishes at a map change and re-emerges from under the player'),
    'L74': ({'follower-overlaps-npc'}, 'the follower stands on an NPC'),
    'L75': ({'follower-behind'}, 'the follower is left more than two tiles behind'),
    'L76': ({'player-not-visible'}, 'the player is hidden, off screen or not drawn while the screen is lit'),
    'L77': ({'screen-flash', 'sprite-drawn-white', 'palette-not-restored'}, 'the screen flashes, or a sprite (such as the grass effect under Lyra) is drawn white'),
    'L78': ({'follower-absent', 'follower-behind', 'follower-overlaps-npc', 'follower-on-player'}, 'the follower is absent, behind, or drawn on someone'),
    'L79': (set(), 'artistic feedback: judged by the owner, not detected'),
}


def load_notes(scene_id):
    p = os.path.join(NOTES, scene_id + '.json')
    return json.load(open(p)) if os.path.isfile(p) else []


def source_evidence(recipe):
    """Look up each recipe source reference live: [{file, line, text, why, found}]."""
    out = []
    for path, pattern, nlines, why in recipe.get('source', []):
        full = os.path.join(ROOT, path)
        lines = open(full, encoding='utf-8', errors='replace').read().split('\n') if os.path.isfile(full) else []
        hit = next((i for i, l in enumerate(lines) if re.search(pattern, l)), None)
        if hit is None:
            out.append(dict(file=path, line=None, text='', why=why, found=False))
        else:
            out.append(dict(file=path, line=hit + 1, text='\n'.join(lines[hit:hit + nlines]), why=why, found=True))
    return out


def classify(recipe, findings, sources, notes):
    """One row per ledger observation this scene bears on: what this run showed, in plain words."""
    rows = []
    in_scene = {f['kind'] for f in findings}
    for lid in recipe.get('ledger', []):
        kinds, meaning = LEDGER_RULES.get(lid, (set(), ''))
        watch = set(recipe.get('watch', []))
        hits = [f for f in findings if f['kind'] in kinds and (not f.get('actor') or not watch or f['actor'] in watch)]
        artistic = any(n['kind'] == 'artistic' and lid in n.get('refs', []) for n in notes)
        if artistic:
            status = 'artistic feedback (owner); not a defect, review the frames'
        elif hits:
            status = 'reproduced as a review candidate: %s (%d finding%s; see the frames)' % (meaning, len(hits), '' if len(hits) == 1 else 's')
        else:
            status = 'not seen in this run (%s)' % meaning
        rows.append(dict(ledger=lid, status=status, findings=[f['id'] for f in hits], source_supported=bool(sources and all(s['found'] for s in sources))))
    return rows


def metrics(rows, window):
    r = [x for x in rows if x['f'] >= window] or rows
    lag = sum(1 for x in r if x['lag'])
    return dict(frames=len(r), max_sprites=max((x['spr'] for x in r), default=0), max_per_line=max((x['line'] for x in r), default=0), lag_frames=lag,
                lag_percent=round(100 * lag / max(len(r), 1), 1))


def nearest(shots, frame):
    keys = sorted(int(k) for k in shots)
    i = bisect.bisect_right(keys, frame) - 1
    return keys[max(i, 0)]


def write(out, bundle, rows, findings):
    recipe = registry.find(bundle['id'])
    notes = load_notes(bundle['id'])
    sources = source_evidence(recipe)
    beats = detect.beats([r for r in rows if r['f'] >= bundle.get('window', 0)], bundle['marks'])
    ledger = classify(recipe, findings, sources, notes)
    m = metrics(rows, bundle.get('window', 0))
    art = artistic.measure(bundle, rows, beats, (recipe or {}).get('art_from'))
    summary = dict(bundle=bundle, metrics=m, findings=findings, beats=beats, ledger=ledger, source=sources, notes=notes, artistic=art)
    text = '\n'.join(x['text'] for x in sources if x['found'])
    stage_cmds = (bundle.get('staging') or {}).get('chain') or []
    if bundle.get('staging'):
        from . import stage
        src = stage.source()
        text += '\n' + '\n'.join(t for lab in stage_cmds for _, t in src.bodies.get(lab, dict(lines=[]))['lines'])
    for f in findings:
        f['level'] = 'context' if f['kind'] in CONTEXT else 'candidate'
        for pat in EXPLAINED_BY.get(f['kind'], ()):
            mt = re.search(pat, text)
            if mt and f['level'] == 'candidate':
                f['explained'] = 'the script text contains `%s`: probably by design, verify the intent' % mt.group(0)
                break
    json.dump(summary, open(os.path.join(out, 'findings.json'), 'w'), indent=1)
    open(os.path.join(out, 'report.md'), 'w').write(report_md(bundle, m, findings, beats, ledger, sources, notes, art))
    open(os.path.join(out, 'review.html'), 'w').write(review_html(bundle, rows, findings, beats, ledger, sources, notes, m))


def report_md(b, m, findings, beats, ledger, sources, notes, art=None):
    L = ['# %s' % b['title'], '', '`%s` — bundle for ROM `%s`' % (b['id'], b['rom']), '']
    L += ['## Provenance', '',
          '| | |', '|---|---|',
          '| ROM SHA-1 | `%s` |' % b['rom_sha1'], '| symbols SHA-1 | `%s` |' % b['sym_sha1'],
          '| commit | `%s`%s |' % (b['git']['commit'], ' (working tree had uncommitted changes)' if b['git']['dirty'] else ''),
          '| emulator | %s, seed %s |' % (b['emulator_model'], b['seed']),
          '| start state | `%s` (%s) |' % (b['fixture'], b['fixture_start']),
          '| frames | %d (scene window from frame %d) |' % (b['frames'], b.get('window', 0)),
          '| inputs | %d button presses (gameplay); %d injections (listed below) |' % (b['gameplay_inputs'], len(b['injected'])),
          '| staging | %s |' % ('a test staging recipe: this is **not** proof the scene is naturally reachable' if b['staged'] else 'natural play'),
          '| attempts | %d%s |' % (b.get('attempts', 1), ' (timing offset of %d frames before the scene, to avoid a random wild encounter)' % b['timing_offset']
                                    if b.get('timing_offset') else ''),
          '| unexpected battle | %s |' % ('YES: a wild battle interrupted the scene, treat the run as spoiled' if b.get('unexpected_battle') else 'no'), '']
    L += ['Injections:', ''] + ['- frame %d: `%s`' % (o['frame'], json.dumps({k: v for k, v in o.items() if k not in ('frame', 'prov')})) for o in b['injected']] + ['']
    st = b.get('staging')
    if st:
        L += ['## Staging and checks (how this capture was reached, and whether it shows the scene)', '',
              'Status **%s**; entry tier **%s**%s. Chain: %s.' % (st['status'], st['tier'], ' (%s at %s,%s on %s)' % (st['trigger']['source'], st['trigger']['x'], st['trigger']['y'], st['trigger']['map']) if st.get('trigger') and 'x' in st['trigger'] else '', ' -> '.join(st.get('chain') or [])), '',
              '| check | result | detail |', '|---|---|---|'] + ['| %s | %s | %s |' % (c['check'], 'pass' if c['ok'] else '**FAIL**', c['detail'].replace('|', '/')) for c in st['checks']]
        L += ['', 'Conditions staged by injection: %s.' % (', '.join('%s %s' % (c[1], 'set' if c[2] else 'clear') for c in st['conditions']) or 'none'),
              'Not staged (unresolved): %s.' % ('; '.join(u[1] for u in st['unresolved']) or 'none'), '']
    L += ['## Resources (scene window)', '',
          'Sprites on screen at most %d of 40; at most %d on one scanline (limit 10); %d of %d frames missed (%.1f%%).' % (
              m['max_sprites'], m['max_per_line'], m['lag_frames'], m['frames'], m['lag_percent']), '']
    L += ['## Beats', ''] + ['- frame %d, %s: %s' % (x['start'], x['kind'], x['label']) for x in beats] + ['']
    L += ['## Ledger observations this scene bears on', '', '| Ledger | This run | Source |', '|---|---|---|']
    for r in ledger:
        L.append('| %s | %s | %s |' % (r['ledger'], r['status'], 'script text found' if r['source_supported'] else 'no source reference'))
    L += ['', '## Source evidence (what the script text requests)', '']
    for s in sources:
        L += ['**%s:%s** — %s' % (s['file'], s['line'] or '?', s['why']), '', '```', s['text'] if s['found'] else 'not found', '```', '']
    L += ['## Detector findings (review candidates; none is a verdict)', '']
    if not findings:
        L += ['None.', '']
    else:
        L += ['| id | level | kind | frames | script | detail |', '|---|---|---|---|---|---|']
        for f in sorted(findings, key=lambda f: (f.get('level') == 'context', f['frames'][0])):
            L.append('| %s | %s | %s | %d-%d | %s | %s |' % (f['id'], f.get('level', ''), f['kind'], f['frames'][0], f['frames'][1], f['script'] or '', f['detail'].replace('|', '/')))
        L.append('')
    L += ['## Annotations', '']
    for n in notes:
        L.append('- **%s** (%s, %s, %s): %s' % (n['id'], n['author'], n['kind'], n['status'], n['text']))
    if art:
        from . import artistic as _a
        L += ['', _a.md(art)]
    L += ['', 'Open `review.html` for frame stepping.', '']
    return '\n'.join(L)


PAGE = r"""<!doctype html><meta charset="utf-8"><title>%(title)s</title>
<style>
:root{--bg:#14161a;--fg:#e8e8e8;--mut:#9aa;--acc:#7cc;--warn:#fc6;--box:#1d2026}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.4 system-ui,sans-serif}
header{padding:10px 16px;border-bottom:1px solid #333}h1{font-size:16px;margin:0}small{color:var(--mut)}
main{display:flex;flex-wrap:wrap;gap:16px;padding:12px 16px}
#view{width:%(w)dpx}img{width:%(w)dpx;image-rendering:pixelated;border:1px solid #333;background:#000}
.panel{flex:1;min-width:320px;max-width:760px}
button{background:var(--box);color:var(--fg);border:1px solid #444;border-radius:4px;padding:4px 9px;cursor:pointer}
input[type=range]{width:100%%}
#bar{position:relative;height:26px;background:var(--box);border:1px solid #333;margin:6px 0}
#bar i{position:absolute;top:0;width:2px;height:26px}
#bar .b{background:#58a}#bar .f{background:var(--warn)}#bar .p{background:#fff;width:3px}
table{border-collapse:collapse;width:100%%}td,th{border-bottom:1px solid #2a2d33;padding:3px 6px;text-align:left;vertical-align:top;font-size:13px}
tr.hit{cursor:pointer}tr.hit:hover{background:var(--box)}
.tabs button.on{border-color:var(--acc);color:var(--acc)}pre{background:var(--box);padding:8px;overflow:auto;font-size:12px}
.tag{font-size:11px;padding:1px 6px;border-radius:8px;background:#333}.owner{background:#365}.ai{background:#356}
</style>
<header><h1>%(title)s</h1><small>%(sub)s</small></header>
<main>
<div id="view"><img id="im"><div id="bar"></div>
<input id="sl" type="range" min="0" value="0">
<div><button id="pv">&larr; shot</button> <button id="nx">shot &rarr;</button> <button id="m10">-10 f</button> <button id="p10">+10 f</button> <button id="pl">play</button>
speed <select id="sp"><option>0.25<option>0.5<option selected>1<option>2<option>4</select> <label><input type="checkbox" id="lp"> loop scene</label>
<audio id="au" preload="auto"></audio> <small id="info"></small></div>
<div><small id="clock"></small></div>
<h3>Actors at this frame</h3><table id="act"></table></div>
<div class="panel"><div class="tabs"><button data-t="find" class="on">Findings</button> <button data-t="ledger">Ledger</button> <button data-t="beats">Beats</button>
<button data-t="staging">Staging</button> <button data-t="notes">Notes</button> <button data-t="comment">Comment</button> <button data-t="src">Source</button> <button data-t="meta">Run</button></div><div id="tab"></div></div>
</main>
<script>
const D=%(data)s;
const shots=D.shots,A=D.actors;let idx=0,timer=null,clock=0,last=0;
function sparse(){if(shots.length<3)return 0;const g=[];for(let i=1;i<Math.min(shots.length,60);i++)g.push(shots[i][0]-shots[i-1][0]);g.sort((a,b)=>a-b);const m=g[g.length>>1];return m>1?m:0}
function seekAudio(f){const a=$('#au');if(D.audio&&a.src)try{a.currentTime=Math.max(0,(f-(D.audio_start||0))/59.73)}catch(e){}}
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
function nearest(f){let lo=0,hi=shots.length-1;while(lo<hi){const m=(lo+hi+1)>>1;if(shots[m][0]<=f)lo=m;else hi=m-1}return lo}
function show(i){const was=clock;idx=Math.max(0,Math.min(shots.length-1,i));const [f,n]=shots[idx];$('#im').src='frames/'+n;$('#sl').value=idx;
const r=A[f];$('#info').textContent=' frame '+f+(r?' | '+r.script+' | map '+r.map+' | camera '+r.scx+','+r.scy+' | lum '+r.lum+' | pal '+r.pal+' | music '+r.music+(r.cin?' | scene on':''):'');
if(!timer)clock=f;$('#clock').textContent='scene time '+((f-(D.window||0))/59.73).toFixed(2)+' s'+(sparse()?' | shots are '+sparse()+' frames apart: the picture is the nearest captured shot':'');
const a=A[f]?A[f].actors:[];$('#act').innerHTML='<tr><th>role<th>sprite<th>tile<th>face<th>state</tr>'+a.map(x=>'<tr><td>'+x.role+'<td>'+esc(x.spr.replace('SPRITE_',''))+'<td>'+x.tx+','+x.ty+'<td>'+x.face+'<td>'+x.vis).join('');
document.querySelectorAll('#bar .p').forEach(e=>e.remove());const p=document.createElement('i');p.className='p';p.style.left=(100*idx/Math.max(1,shots.length-1))+'%%';$('#bar').appendChild(p)}
function jump(f){show(nearest(f));clock=f;seekAudio(f)}
function bar(){const b=$('#bar');const span=shots.length-1||1;D.beats.forEach(x=>{const i=document.createElement('i');i.className='b';i.title=x.label;i.style.left=(100*nearest(x.start)/span)+'%%';b.appendChild(i)});
D.findings.forEach(x=>{const i=document.createElement('i');i.className='f';i.title=x.id+' '+x.kind;i.style.left=(100*nearest(x.frames[0])/span)+'%%';b.appendChild(i)})}
const T={
find:()=>D.findings.length?'<p><small>Review candidates from the trace. None is a verdict.</small></p><table><tr><th>id<th>kind<th>frames<th>detail</tr>'+D.findings.map(x=>'<tr class="hit" onclick="jump('+x.frames[0]+')"><td>'+x.id+'<td>'+x.kind+'<td>'+x.frames[0]+'-'+x.frames[1]+'<td>'+esc(x.detail)+(x.script?' <small>('+esc(x.script)+')</small>':'')).join('')+'</table>':'<p>No findings.</p>',
ledger:()=>'<table><tr><th>ledger<th>this run</tr>'+D.ledger.map(x=>'<tr><td>'+x.ledger+'<td>'+esc(x.status)+(x.findings.length?' <small>'+x.findings.join(', ')+'</small>':'')).join('')+'</table>',
beats:()=>'<table><tr><th>frame<th>kind<th>beat</tr>'+D.beats.map(x=>'<tr class="hit" onclick="jump('+x.start+')"><td>'+x.start+'<td>'+x.kind+'<td>'+esc(x.label)).join('')+'</table>',
notes:()=>{const all=D.notes.concat(local());const grp=[['Technical observations',n=>n.kind==='observation'],['Artistic direction (owner decisions and feedback)',n=>n.kind==='artistic'||n.kind==='decision'],['AI proposals (not decisions)',n=>n.kind==='suggestion']];
return grp.map(g=>{const l=all.filter(g[1]);return '<h4>'+g[0]+'</h4>'+(l.map(n=>'<p><span class="tag '+n.author+'">'+n.author+'</span> <span class="tag">'+n.status+'</span>'+(n.frames?' <a href="#" onclick="jump('+n.frames[0]+');return false">frames '+n.frames.join('-')+'</a>':'')+'<br>'+esc(n.text)+'</p>').join('')||'<p><small>none</small></p>')}).join('')},
staging:()=>{const s=D.staging;if(!s)return '<p>No staging record (an authored recipe: see Run).</p>';return '<p><b>'+esc(s.status)+'</b> via <b>'+esc(s.tier)+'</b>'+(s.trigger?' ('+esc(s.trigger.source)+' at '+s.trigger.x+','+s.trigger.y+' on '+esc(s.trigger.map)+')':'')+'<br><small>chain: '+esc((s.chain||[]).join(' → '))+'</small></p><table><tr><th>check<th><th>detail</tr>'+s.checks.map(c=>'<tr><td>'+c.check+'<td>'+(c.ok?'pass':'<b style="color:var(--warn)">FAIL</b>')+'<td>'+esc(c.detail)).join('')+'</table>'+
'<h4>Staged conditions</h4><p>'+(s.conditions.length?s.conditions.map(c=>esc(c[1])+' '+(c[2]?'set':'clear')).join('<br>'):'none')+'</p><h4>Not staged</h4><p>'+(s.unresolved.length?s.unresolved.map(c=>esc(c[1])).join('<br>'):'none')+'</p>'+(s.problems.length?'<h4>Problems</h4><p>'+s.problems.map(esc).join('<br>')+'</p>':'')},
comment:()=>'<p><small>Pinned to the current frame or a range. Saved to notes/ when served by <code>python3 -m qa.cine serve</code>; otherwise kept in this browser and exportable.</small></p>'+
'<p>from <input id="cf" size=6 value="'+Math.round(clock)+'"> to <input id="ct" size=6 value="'+Math.round(clock)+'"> <button onclick="cf.value=Math.round(clock)">now</button> <button onclick="ct.value=Math.round(clock)">now</button></p>'+
'<p><select id="ca"><option value="owner">owner<option value="ai">AI</select> <select id="ck"><option value="observation">technical observation<option value="artistic">artistic direction<option value="suggestion">proposal<option value="decision">decision (owner)</select></p>'+
'<textarea id="ctx" rows=5 style="width:100%%"></textarea><p><button onclick="saveComment()">save</button> <button onclick="exportLocal()">export this browser\'s comments</button> <small id="cmsg"></small></p>',

src:()=>D.source.map(s=>'<p><b>'+esc(s.file)+':'+(s.line||'?')+'</b> '+esc(s.why)+'<pre>'+esc(s.found?s.text:'not found')+'</pre></p>').join('')||'<p>No source reference.</p>',
meta:()=>'<table>'+D.meta.map(r=>'<tr><td>'+esc(r[0])+'<td>'+esc(r[1])).join('')+'</table>'};
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.tabs button').forEach(x=>x.classList.remove('on'));b.classList.add('on');$('#tab').innerHTML=T[b.dataset.t]()});
$('#sl').max=shots.length-1;$('#sl').oninput=e=>show(+e.target.value);$('#nx').onclick=()=>show(idx+1);$('#pv').onclick=()=>show(idx-1);
function tick(t){if(!timer)return;const dt=(t-last)/1000;last=t;clock+=dt*59.73*(+$('#sp').value);const end=shots[shots.length-1][0];
if(clock>=end){if($('#lp').checked){clock=D.window||0;seekAudio(clock)}else{$('#pl').click();return}}show(nearest(clock));clock=Math.max(clock,0);timer=requestAnimationFrame(tick)}
$('#pl').onclick=()=>{const au=$('#au');if(timer){cancelAnimationFrame(timer);timer=null;$('#pl').textContent='play';au.pause()}else{$('#pl').textContent='pause';const c=clock;last=performance.now();timer=requestAnimationFrame(tick);clock=c;
if(D.audio){au.src='audio.wav';seekAudio(clock);au.playbackRate=+$('#sp').value;au.play().catch(()=>{})}}};
$('#sp').onchange=()=>{$('#au').playbackRate=+$('#sp').value};
$('#m10').onclick=()=>{clock-=10;show(nearest(clock));seekAudio(clock)};$('#p10').onclick=()=>{clock+=10;show(nearest(clock));seekAudio(clock)};
function local(){try{return JSON.parse(localStorage.getItem('cine:'+D.id)||'[]')}catch(e){return []}}
async function saveComment(){const n=dict();try{const r=await fetch('/api/comment',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(Object.assign({scene:D.id,bundle:location.pathname.split('/')[2]||''},n))});if(r.ok){const j=await r.json();D.notes.push(j);$('#cmsg').textContent='saved as '+j.id;return}}catch(e){}
try{const l=local();l.push(Object.assign({id:'local'+(l.length+1),status:'open'},n));localStorage.setItem('cine:'+D.id,JSON.stringify(l));$('#cmsg').textContent='kept in this browser (not served)'}catch(e){$('#cmsg').textContent='could not save'}}
function dict(){return {author:$('#ca').value,kind:$('#ck').value,text:$('#ctx').value,frames:[+$('#cf').value,+$('#ct').value]}}
function exportLocal(){const b=new Blob([JSON.stringify(local(),null,1)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=D.id+'-comments.json';a.click()}
document.onkeydown=e=>{if(/INPUT|TEXTAREA|SELECT/.test((e.target||{}).tagName))return;if(e.key==='ArrowRight'){e.shiftKey?$('#p10').click():show(idx+1)}if(e.key==='ArrowLeft'){e.shiftKey?$('#m10').click():show(idx-1)}if(e.key===' '){e.preventDefault();$('#pl').click()}};
bar();$('#tab').innerHTML=T.find();show(0);
</script>"""


def review_html(b, rows, findings, beats, ledger, sources, notes, m):
    shots = sorted((int(k), v) for k, v in b['shots'].items())
    by_frame = {r['f']: r for r in rows}
    actors = {}
    for f, _ in shots:
        r = by_frame.get(f)
        if r:
            actors[f] = dict(script=r['script'] or '', map='%d:%d' % tuple(r['map']), lum=r['lum'], scx=r['scx'], scy=r['scy'], pal=r['pal'][:6], music=r['music'], cin=r['cin'], actors=[
                dict(role=a['role'], spr=a['spr'], tx=a['tx'], ty=a['ty'], face=a['face'], vis=a['vis']) for a in r['actors']])
    meta = [('ROM SHA-1', b['rom_sha1']), ('symbols SHA-1', b['sym_sha1']), ('commit', b['git']['commit'] + (' +uncommitted' if b['git']['dirty'] else '')),
            ('emulator', b['emulator_model']), ('seed', b['seed']), ('start state', '%s (%s)' % (b['fixture'], b['fixture_start'])),
            ('gameplay inputs', b['gameplay_inputs']), ('injections', len(b['injected'])),
            ('staging', 'test staging recipe, not proof of natural reachability' if b['staged'] else 'natural play'),
            ('sprites', 'at most %d of 40, %d on a line' % (m['max_sprites'], m['max_per_line'])), ('frames missed', '%d of %d (%.1f%%)' % (m['lag_frames'], m['frames'], m['lag_percent']))]
    data = dict(id=b['id'], window=b.get('window', 0), audio=bool(b.get('audio')), audio_start=rows[0]['f'] if rows else 0, staging=b.get('staging'),
                shots=shots, actors=actors, findings=findings, beats=beats, ledger=ledger, source=sources, notes=notes, meta=meta)
    return PAGE % dict(title=html.escape(b['title']), sub=html.escape('%s on %s, commit %s' % (b['id'], b['rom'], b['git']['commit'])), w=480,
                       data=json.dumps(data, separators=(',', ':')).replace('</', '<\\/'))


def strip(out, frames, cols=6, scale=1, label=True):
    """A labelled contact sheet of the bundle's key frames nearest to `frames`; returns the image."""
    from PIL import Image, ImageDraw
    b = json.load(open(os.path.join(out, 'trace.json')))['bundle']
    shots = b['shots']
    picks = [nearest(shots, f) for f in frames]
    w, h = 160 * scale, 144 * scale
    sheet = Image.new('RGB', (w * cols, (h + (12 if label else 0)) * ((len(picks) + cols - 1) // cols)), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(picks):
        im = Image.open(os.path.join(out, 'frames', shots[str(f)])).convert('RGB')
        if scale != 1:
            im = im.resize((w, h), Image.NEAREST)
        x, y = w * (i % cols), (h + (12 if label else 0)) * (i // cols)
        sheet.paste(im, (x, y + (12 if label else 0)))
        if label:
            d.text((x + 2, y), 'f%d' % f, fill=(255, 255, 255))
    return sheet


def export(bundle_dir, dest, kinds=None):
    """Copy a bundle's report and findings to `dest` (small, committable) with up to three frame strips per kind of candidate finding: the frames
    just before it, at its start, in its middle, at its end and just after. The frames themselves stay in the bundle."""
    import shutil
    os.makedirs(dest, exist_ok=True)
    for name in ('report.md', 'findings.json'):
        shutil.copy(os.path.join(bundle_dir, name), os.path.join(dest, name))
    summary = json.load(open(os.path.join(bundle_dir, 'findings.json')))
    count = {}
    written = []
    for f in sorted(summary['findings'], key=lambda f: f['frames'][0]):
        if f.get('level') == 'context' or count.get(f['kind'], 0) >= 3 or (kinds and f['kind'] not in kinds):
            continue
        count[f['kind']] = count.get(f['kind'], 0) + 1
        f0, f1 = f['frames']
        frames = [max(f0 - 14, 0), f0, (f0 + f1) // 2, f1, f1 + 14]
        img = strip(bundle_dir, frames, cols=5)
        path = os.path.join(dest, '%s-%s.png' % (f['id'], f['kind']))
        img.save(path, optimize=True)
        written.append((f['id'], f['kind'], os.path.basename(path)))
    return written
