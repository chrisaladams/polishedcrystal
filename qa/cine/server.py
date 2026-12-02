"""A small local server for the workbench (standard library only): `python3 -m qa.cine serve [--port 8765]`.

Browse and search the scenes, launch one, watch a bundle at game speed with comments pinned to frames, put two bundles side by side, and download
a review package for Claude or Codex. It binds to 127.0.0.1 only. It adds no state of its own: bundles are in `qa/cine/out/`, comments in `notes/`,
and coverage in `docs/cine-evidence/coverage.json`. Everything shown is emulator evidence."""
import html
import io
import json
import os
import re
import subprocess
import sys
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

from qa.gb.emu import ROOT

from . import registry, review

OUT = os.path.join(ROOT, 'qa', 'cine', 'out')
NOTES = os.path.join(ROOT, 'qa', 'cine', 'notes')
COVERAGE = os.path.join(ROOT, 'docs', 'cine-evidence', 'coverage.json')
SAFE = re.compile(r'^[A-Za-z0-9_.\-]+$')
JOBS = {}
LOCK = threading.Lock()

INDEX = r"""<!doctype html><meta charset="utf-8"><title>Cinematic workbench</title>
<style>
:root{--bg:#14161a;--fg:#e8e8e8;--mut:#9aa;--acc:#7cc;--warn:#fc6;--box:#1d2026}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.4 system-ui,sans-serif}header{padding:10px 16px;border-bottom:1px solid #333}h1{font-size:16px;margin:0}
main{padding:12px 16px}input,select,button{background:var(--box);color:var(--fg);border:1px solid #444;border-radius:4px;padding:4px 8px}button{cursor:pointer}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #2a2d33;padding:4px 6px;text-align:left;vertical-align:top;font-size:13px}a{color:var(--acc)}
.s-validated,.s-reviewed{color:#7c7}.s-entered{color:var(--warn)}.s-not{color:#e77}small{color:var(--mut)}#log{white-space:pre-wrap;font:12px monospace;background:var(--box);padding:8px;max-height:200px;overflow:auto}
</style>
<header><h1>Cinematic workbench</h1><small>Emulator evidence only (PyBoy / SameBoy). Nothing here says how a scene looks on a Game Boy Color.</small></header>
<main>
<p><input id="q" placeholder="search scenes, maps, labels" size=36> <select id="st"><option value="">any status<option>reviewed<option>validated<option>entered<option>not entered<option>authored</select>
<select id="tr"><option value="">any entry tier<option>interaction<option>step-on<option>map-arrival<option>injected-script</select>
<label><input type="checkbox" id="fo"> with bundles only</label> <button onclick="cmp()">compare two ticked</button> <span id="n"></span></p>
<div id="log" hidden></div>
<table id="t"></table>
<h3>Bundles</h3><table id="b"></table>
</main>
<script>
let S=[],B=[];const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
async function load(){S=await (await fetch('/api/scenes')).json();B=await (await fetch('/api/bundles')).json();draw()}
function draw(){const q=$('#q').value.toLowerCase(),st=$('#st').value,tr=$('#tr').value,fo=$('#fo').checked;
const bm={};B.forEach(b=>{(bm[b.id]=bm[b.id]||[]).push(b.name)});
const rows=S.filter(x=>(!q||(x.id+' '+x.title+' '+(x.map||'')+' '+x.label).toLowerCase().includes(q))&&(!st||(x.status||'').startsWith(st))&&(!tr||x.tier===tr)&&(!fo||bm[x.id]));
$('#n').textContent=rows.length+' of '+S.length;
$('#t').innerHTML='<tr><th><th>scene<th>map<th>tier<th>status<th>findings<th>facts<th></tr>'+rows.map(x=>'<tr><td><td><b>'+esc(x.id.replace('src.',''))+'</b><br><small>'+esc(x.title)+'</small><td>'+esc(x.map||'-')+'<td>'+esc(x.tier||'authored')+'<td class="s-'+((x.status||'not').split(' ')[0])+'">'+esc(x.status||'not run')+(x.why?'<br><small>'+esc(x.why)+'</small>':'')+'<td><small>'+esc((x.findings||[]).join(', '))+'</small><td><small>'+esc(x.facts||'')+'</small><td>'+(bm[x.id]?bm[x.id].map(n=>'<a href="/b/'+n+'/review.html">'+n+'</a>').join('<br>'):'')+'<br><button onclick="launch(\''+x.id+'\')">launch</button>').join('');
$('#b').innerHTML='<tr><th><th>bundle<th>scene<th>ROM / commit<th>backend<th>status</tr>'+B.map(b=>'<tr><td><input type="checkbox" class="cb" value="'+b.name+'"><td><a href="/b/'+b.name+'/review.html">'+b.name+'</a> <a href="/api/package/'+b.name+'">AI package</a> <a href="/api/package/'+b.name+'?full=1">full package</a><td>'+esc(b.id)+'<td><small>'+esc(b.rom)+' '+esc(b.commit)+'</small><td>'+esc(b.backend)+'<td>'+esc(b.status||'')).join('')}
async function launch(id){const r=await (await fetch('/api/launch',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({id:id,audio:true})})).json();$('#log').hidden=false;poll(r.job)}
async function poll(j){const r=await (await fetch('/api/job/'+j)).json();$('#log').textContent=r.log;if(r.state==='running')setTimeout(()=>poll(j),1500);else load()}
function cmp(){const c=[...document.querySelectorAll('.cb:checked')].map(x=>x.value);if(c.length!==2){alert('tick exactly two bundles');return}location.href='/compare?a='+c[0]+'&b='+c[1]}
['q','st','tr','fo'].forEach(i=>$('#'+i).oninput=draw);load();
</script>"""

COMPARE = r"""<!doctype html><meta charset="utf-8"><title>Side by side</title>
<style>:root{--bg:#14161a;--fg:#e8e8e8;--mut:#9aa;--box:#1d2026}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.4 system-ui,sans-serif;padding:12px 16px}
img{width:100%%;image-rendering:pixelated;border:1px solid #333;background:#000}.row{display:flex;gap:16px}.row>div{flex:1}small{color:var(--mut)}button,select{background:var(--box);color:var(--fg);border:1px solid #444;border-radius:4px;padding:4px 8px}input[type=range]{width:100%%}</style>
<h2>%(a)s &nbsp;|&nbsp; %(b)s</h2><p><small>Aligned by scene time from each run's scene start (shift B with the offset box). A: the left bundle. B: the right.</small></p>
<div class="row"><div><img id="ia"><br><small id="ta"></small></div><div><img id="ib"><br><small id="tb"></small></div></div>
<input id="sl" type="range" min="0" value="0"><p><button id="pl">play</button> speed <select id="sp"><option>0.25<option>0.5<option selected>1<option>2</select>
<label><input type="checkbox" id="ind"> play A and B independently (each at its own length)</label>
align at <select id="al"></select> offset of B (frames) <input id="off" value="0" size=5> sound <select id="snd"><option value="">off<option value="a">A<option value="b">B</select> <small id="t"></small></p>
<audio id="au"></audio>
<script>
const A=%(da)s,B=%(db)s;let t=0,tb=0,timer=null,last=0;const $=s=>document.querySelector(s);
function near(D,f){let lo=0,hi=D.shots.length-1;while(lo<hi){const m=(lo+hi+1)>>1;if(D.shots[m][0]<=f)lo=m;else hi=m-1}return D.shots[lo]}
function beat(D,f){let b='';D.beats.forEach(x=>{if(x.start<=f)b=x.label});return b}
const shared=A.events.filter(e=>B.events.some(x=>x[0]===e[0]));
$('#al').innerHTML='<option value="">start of scene</option>'+shared.map(e=>'<option>'+e[0]+'</option>').join('');
function shift(){const k=$('#al').value;if(!k)return 0;const a=A.events.find(e=>e[0]===k)[1]-A.window,b=B.events.find(e=>e[0]===k)[1]-B.window;return a-b}
function show(){const ind=$('#ind').checked;const fa=A.window+t,fb=B.window+(ind?tb:t+shift())+(+$('#off').value||0);const a=near(A,fa),b=near(B,fb);$('#ia').src='/b/'+A.name+'/frames/'+a[1];$('#ib').src='/b/'+B.name+'/frames/'+b[1];
$('#ta').textContent='frame '+a[0]+' | '+beat(A,fa);$('#tb').textContent='frame '+b[0]+' | '+beat(B,fb);$('#t').textContent='A '+(t/59.73).toFixed(2)+' s'+(ind?' | B '+(tb/59.73).toFixed(2)+' s':'');$('#sl').value=t}
const len=Math.max(A.length,B.length);$('#sl').max=len;$('#sl').oninput=e=>{t=+e.target.value;tb=t;show();seek()};
function seek(){const s=$('#snd').value,au=$('#au');if(!s)return;const D=s==='a'?A:B;au.src='/b/'+D.name+'/audio.wav';const f=(s==='a'?t:(($('#ind').checked?tb:t+shift())))+D.window-D.audio_start;try{au.currentTime=Math.max(0,f/59.73)}catch(e){}}
$('#snd').onchange=()=>{$('#au').pause();seek();if(timer)$('#au').play().catch(()=>{})};
function tick(ts){if(!timer)return;const d=(ts-last)/1000*59.73*(+$('#sp').value);last=ts;t+=d;tb+=d;if(($('#ind').checked&&t>=A.length&&tb>=B.length)||(!$('#ind').checked&&t>=len)){$('#pl').click();return}show();timer=requestAnimationFrame(tick)}
$('#pl').onclick=()=>{const au=$('#au');if(timer){cancelAnimationFrame(timer);timer=null;$('#pl').textContent='play';au.pause()}else{$('#pl').textContent='pause';last=performance.now();timer=requestAnimationFrame(tick);seek();au.playbackRate=+$('#sp').value;if($('#snd').value)au.play().catch(()=>{})}};show();
</script>"""


def _bundle_list():
    out = []
    if not os.path.isdir(OUT):
        return out
    for name in sorted(os.listdir(OUT)):
        if name == 'coverage':
            continue
        p = os.path.join(OUT, name, 'findings.json')
        if not os.path.isfile(p):
            continue
        try:
            b = json.load(open(p))['bundle']
        except (OSError, ValueError, KeyError):
            continue
        st = b.get('staging') or {}
        out.append(dict(name=name, id=b['id'], rom=b['rom'], commit=b['git']['commit'], backend=b.get('backend', 'pyboy'), status=st.get('status', ''), created=b.get('created')))
    return out


_SCENES = {}


def _scene_list():
    """Scenes with their coverage status. The source analysis takes a few seconds, so it is kept for a minute."""
    if _SCENES.get('t', 0) > time.time() - 60:
        return _SCENES['v']
    out = _scene_list_uncached()
    _SCENES.update(t=time.time(), v=out)
    return out


def _scene_list_uncached():
    cov = {}
    if os.path.isfile(COVERAGE):
        for r in json.load(open(COVERAGE)):
            cov[r['id']] = r
    rows = []
    for e in registry.entries():
        c = cov.get(e['id'], {})
        p = c.get('priority', {})
        facts = ', '.join(x for x in [','.join(p.get('legendary', [])), ','.join(p.get('spectacle', [])), '%d scene cmds' % p.get('scene_commands', 0) if p else ''] if x)
        rows.append(dict(id=e['id'], title=e['title'], map=e.get('map'), label=e.get('label') or '', tier=e.get('tier') or c.get('tier'),
                         status=c.get('status') or ('authored' if e['launch'] == 'recipe' else None), why=(c.get('failed') or [''])[0][:140], findings=c.get('findings', []), facts=facts))
    return rows


def _add_note(scene, data):
    path = os.path.join(NOTES, scene + '.json')
    notes = json.load(open(path)) if os.path.isfile(path) else []
    kind = data.get('kind') if data.get('kind') in ('observation', 'artistic', 'suggestion', 'decision') else 'observation'
    author = data.get('author') if data.get('author') in ('owner', 'ai') else 'ai'
    frames = [int(x) for x in data.get('frames', [])][:2]
    note = dict(id='N%d' % (len(notes) + 1), author=author, kind=kind, status='open', refs=[], text=str(data.get('text', ''))[:4000],
                evidence=[dict(bundle=data.get('bundle'), frame=frames[0])] if frames and data.get('bundle') else [], frames=frames)
    notes.append(note)
    json.dump(notes, open(path, 'w'), indent=1)
    return note


def _package(name, full=False):
    """A zip for Claude or Codex built by export_av: `ai/` always (whole-scene contact sheets, timeline, traces, report, notes); `full/` too when asked (every frame, mp4 with sound)."""
    import shutil
    import tempfile
    from . import export_av
    d = os.path.join(OUT, name)
    tmp = tempfile.mkdtemp(prefix='cine-pkg-')
    try:
        if os.path.isdir(os.path.join(d, 'frames')):
            export_av.export_av(d, tmp, full=full)
        else:
            os.makedirs(os.path.join(tmp, 'ai'))
            for fn in ('report.md', 'findings.json'):
                shutil.copy(os.path.join(d, fn), os.path.join(tmp, 'ai', fn))
            open(os.path.join(tmp, 'ai', 'README.md'), 'w').write('This bundle has no frames on disk; only the report and findings are included.\n')
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
            for root, _dirs, files in os.walk(tmp):
                for fn in files:
                    full_path = os.path.join(root, fn)
                    z.write(full_path, os.path.relpath(full_path, tmp))
        return buf.getvalue()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _compare_page(a, b):
    def view(n):
        d = json.load(open(os.path.join(OUT, n, 'findings.json')))
        tr = json.load(open(os.path.join(OUT, n, 'trace.json')))
        shots = sorted((int(k), v) for k, v in d['bundle']['shots'].items())
        w = d['bundle'].get('window', 0)
        from . import compare
        return dict(name=n, window=w, shots=shots, beats=[dict(start=x['start'], label=x['label']) for x in d['beats']], length=tr['rows'][-1]['f'] - w if tr['rows'] else 0,
                    events=sorted(compare._events(d['bundle']).items(), key=lambda kv: kv[1]), audio_start=tr['rows'][0]['f'] if tr['rows'] else 0)
    return (COMPARE % dict(a=html.escape(a), b=html.escape(b), da=json.dumps(view(a)), db=json.dumps(view(b)))).encode()


class Handler(BaseHTTPRequestHandler):
    server_version = 'cine'

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype='text/html; charset=utf-8', extra=None):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        try:
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass                                              # the browser went away mid-response

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj), 'application/json')

    def do_GET(self):
        u = urlparse(self.path)
        path = unquote(u.path)
        q = parse_qs(u.query)
        try:
            if path == '/':
                return self._send(200, INDEX)
            if path == '/api/scenes':
                return self._json(_scene_list())
            if path == '/api/bundles':
                return self._json(_bundle_list())
            if path.startswith('/api/job/'):
                j = JOBS.get(path.split('/')[-1])
                return self._json(dict(state=j['state'], log=j['log']) if j else dict(state='unknown', log=''), 200 if j else 404)
            if path.startswith('/api/package/'):
                name = path.split('/')[-1]
                if not SAFE.match(name) or not os.path.isdir(os.path.join(OUT, name)):
                    return self._send(404, 'no such bundle')
                return self._send(200, _package(name, q.get('full', [''])[0] == '1'), 'application/zip', {'Content-Disposition': 'attachment; filename="%s-review.zip"' % name})
            if path == '/compare':
                a, b = q.get('a', [''])[0], q.get('b', [''])[0]
                if not (SAFE.match(a) and SAFE.match(b)) or not all(os.path.isdir(os.path.join(OUT, n)) for n in (a, b)):
                    return self._send(404, 'two existing bundles are needed')
                return self._send(200, _compare_page(a, b))
            if path.startswith('/b/'):
                parts = path[3:].split('/', 1)
                if len(parts) != 2 or not SAFE.match(parts[0]):
                    return self._send(404, 'not found')
                full = os.path.normpath(os.path.join(OUT, parts[0], parts[1]))
                if not full.startswith(os.path.join(OUT, parts[0]) + os.sep) or not os.path.isfile(full):
                    return self._send(404, 'not found')
                ctype = {'html': 'text/html; charset=utf-8', 'png': 'image/png', 'json': 'application/json', 'md': 'text/markdown; charset=utf-8', 'wav': 'audio/wav'}.get(full.rsplit('.', 1)[-1], 'application/octet-stream')
                return self._send(200, open(full, 'rb').read(), ctype)
        except Exception as e:                       # a bad bundle must not take the server down
            return self._send(500, 'error: %s' % html.escape(str(e)))
        return self._send(404, 'not found')

    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        try:
            data = json.loads(self.rfile.read(n) or b'{}')
        except ValueError:
            return self._json(dict(error='bad json'), 400)
        path = urlparse(self.path).path
        if path == '/api/comment':
            scene = str(data.get('scene', ''))
            if not SAFE.match(scene):
                return self._json(dict(error='bad scene id'), 400)
            return self._json(_add_note(scene, data))
        if path == '/api/launch':
            sid = str(data.get('id', ''))
            if not registry.find(sid):
                return self._json(dict(error='unknown scene'), 404)
            job = 'j%d' % int(time.time() * 1000)
            cmd = [sys.executable, '-m', 'qa.cine', 'launch', sid, '--shot-every', str(int(data.get('shot_every', 3)))]
            if data.get('audio'):
                cmd.append('--audio')
            if data.get('backend') in ('pyboy', 'sameboy'):
                cmd += ['--backend', data['backend']]
            JOBS[job] = dict(state='running', log='$ ' + ' '.join(cmd[2:]) + '\n')

            def work():
                p = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                for line in p.stdout:
                    with LOCK:
                        JOBS[job]['log'] += line
                p.wait()
                JOBS[job]['state'] = 'done' if p.returncode == 0 else 'failed'
            threading.Thread(target=work, daemon=True).start()
            return self._json(dict(job=job))
        return self._json(dict(error='not found'), 404)


def serve(port=8765, host='127.0.0.1'):
    srv = ThreadingHTTPServer((host, port), Handler)
    print('Cinematic workbench on http://%s:%d/  (Ctrl-C stops it)' % (host, port))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
