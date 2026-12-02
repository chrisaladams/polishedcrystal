"""python3 -m qa.cine list|launch|replay|review|compare|note   (run from the repository root; see qa/cine/README.md)"""
import argparse
import json
import os
import sys

from qa.gb.emu import ROOT, default_rom


def archive_existing(out, overwrite=False):
    """Never silently overwrite evidence: an existing bundle at `out` is moved to `<out>.archived-<its creation time>` first (`--overwrite` replaces it)."""
    import shutil
    import time
    if not os.path.isdir(out) or not os.listdir(out):
        return out
    if overwrite:
        shutil.rmtree(out)
        return out
    try:
        stamp = json.load(open(os.path.join(out, 'findings.json')))['bundle']['created'].replace(':', '').replace('-', '')
    except (OSError, ValueError, KeyError):
        stamp = time.strftime('%Y%m%dT%H%M%S')
    dest = out.rstrip('/') + '.archived-' + stamp
    n = 1
    while os.path.exists(dest):
        n += 1
        dest = out.rstrip('/') + '.archived-%s-%d' % (stamp, n)
    os.rename(out, dest)
    print('kept the existing bundle as', dest)
    return out


def cmd_launch(a):
    from . import core, detect, registry, review
    rec = registry.find(a.id)
    if not rec:
        sys.exit('unknown scene %r; `python3 -m qa.cine list` shows the ids' % a.id)
    rom = os.path.abspath(a.rom or default_rom())
    a.start = a.start or ('state' if a.backend == 'pyboy' else 'save')
    out = os.path.abspath(a.out or os.path.join(ROOT, 'qa', 'cine', 'out', a.id.replace('.', '_') + ('' if a.backend == 'pyboy' and a.start == 'state' else '-%s-%s' % (a.backend, a.start))))
    cache = os.path.abspath(a.cache)
    if a.full:
        a.shot_every, a.audio = 1, True
    out = archive_existing(out, a.overwrite)
    core.ASSIST = bool(getattr(a, 'assist', False))
    bundle, rows = core.run_recipe(rec, rom, out, cache, shot_every=a.shot_every, backend=a.backend, model=a.model, start=a.start, audio=a.audio)
    findings = detect.run(bundle, rows)
    review.write(out, bundle, rows, findings)
    print('bundle:', out)
    print('frames: %d  findings: %d  (%s)' % (bundle['frames'], len(findings), ', '.join(sorted({f['kind'] for f in findings})) or 'none'))
    return 0


def cmd_list(a):
    from . import registry
    rows = registry.entries()
    shown = [r for r in rows if r['launch'] == 'recipe' or a.all]
    for r in shown:
        print('%-44s %-7s %s' % (r['id'], r['launch'] if r['launch'] == 'recipe' else 'auto:' + r.get('tier', '?'), r['title']))
        if a.verbose:
            print('    source: %s %s  discovered: %s  natural: %s%s' % (r['file'], r['label'], r['discovered'], r['natural'] or '-',
                                                                      '  ledger: ' + ','.join(r['ledger']) if r['ledger'] else ''))
    print('\n%d authored recipes; %d more scenes launch from a generated plan%s' % (
        sum(1 for r in rows if r['launch'] == 'recipe'), sum(1 for r in rows if r['launch'] != 'recipe'), '' if a.all else ' (--all lists them)'))
    return 0


def cmd_coverage(a):
    from . import coverage
    res = coverage.run(only=a.only, jobs=a.jobs, shot_every=a.shot_every, backend=a.backend, dest=os.path.abspath(a.dest) if a.dest else None)
    from collections import Counter
    print(dict(Counter(r['status'] for r in res)))
    return 0


def cmd_serve(a):
    from . import server
    server.serve(a.port)
    return 0


def cmd_rebuild(a):
    """Re-run the detectors and rewrite findings.json, report.md and review.html of existing bundles from their trace.json (after a detector or viewer change)."""
    from . import detect, review
    for d in a.bundle:
        d = os.path.abspath(d)
        t = json.load(open(os.path.join(d, 'trace.json')))
        findings = detect.run(t['bundle'], t['rows'])
        review.write(d, t['bundle'], t['rows'], findings)
        print('rebuilt', d, '(%d findings)' % len(findings))
    return 0


def cmd_validate(a):
    from . import validate
    faults, history, replays = validate.run(old_rom=os.path.abspath(a.old_rom) if a.old_rom else None, new_rom=os.path.abspath(a.rom) if a.rom else None,
                                   dest=os.path.abspath(a.dest) if a.dest else None)
    print(validate.md(faults, history, replays))
    return 0


def cmd_export_av(a):
    from . import export_av
    r = export_av.export_av(os.path.abspath(a.bundle), os.path.abspath(a.dest), full=a.full)
    print(json.dumps(r, indent=1))
    return 0


def cmd_replay(a):
    from . import compare
    rom = os.path.abspath(a.rom or default_rom())
    out = os.path.abspath(a.out or a.bundle.rstrip('/') + '-replay')
    r = compare.replay(os.path.abspath(a.bundle), rom, out, os.path.abspath(a.cache))
    print('replay bundle:', out)
    print('same ROM: %s; frames %d vs %d; %s' % (r['same_rom'], r['frames'][0], r['frames'][1],
          'IDENTICAL on every frame' if r['identical'] else 'DIFFERS from frame %s' % r['first_difference']))
    return 0 if (r['identical'] or not r['same_rom']) else 1


def cmd_compare(a):
    from . import compare
    print(compare.compare(os.path.abspath(a.a), os.path.abspath(a.b), os.path.abspath(a.out)))
    return 0


def cmd_note(a):
    p = os.path.join(os.path.dirname(__file__), 'notes', a.scene + '.json')
    notes = json.load(open(p)) if os.path.isfile(p) else []
    nid = 'N%d' % (len(notes) + 1)
    notes.append(dict(id=nid, author=a.author, kind=a.kind, status=a.status, refs=a.refs.split(',') if a.refs else [], text=a.text,
                      evidence=[dict(bundle=a.bundle, frame=a.frame)] if a.bundle else []))
    json.dump(notes, open(p, 'w'), indent=1)
    print('added %s to %s' % (nid, p))
    return 0


def cmd_export(a):
    from . import review
    for fid, kind, name in review.export(os.path.abspath(a.bundle), os.path.abspath(a.dest), set(a.kinds.split(',')) if a.kinds else None):
        print('%s %s -> %s' % (fid, kind, name))
    return 0


def cmd_strip(a):
    from . import review
    if a.range:
        lo, hi = (int(x) for x in a.range.split(':'))
        frames = [lo + (hi - lo) * i // max(a.count - 1, 1) for i in range(a.count)]
    else:
        frames = [int(x) for x in a.frames.split(',')]
    img = review.strip(os.path.abspath(a.bundle), frames, cols=a.cols, scale=a.scale)
    img.save(a.out)
    print(a.out, img.size)
    return 0


def main():
    ap = argparse.ArgumentParser(prog='qa.cine')
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('selftest', help='check the detectors on synthetic traces (no ROM needed)')
    p.set_defaults(fn=lambda a: __import__('qa.cine.selftest', fromlist=['main']).main())
    p = sub.add_parser('list', help='launchable scenes (and, with --all, scripts found in the source)')
    p.add_argument('--all', action='store_true')
    p.add_argument('-v', '--verbose', action='store_true')
    p.set_defaults(fn=cmd_list)
    p = sub.add_parser('replay', help="re-run a bundle's input log and compare every frame")
    p.add_argument('bundle')
    p.add_argument('--rom')
    p.add_argument('--out')
    p.add_argument('--cache', default=os.path.join(ROOT, 'qa', 'cine', '.cache'))
    p.set_defaults(fn=cmd_replay)
    p = sub.add_parser('compare', help='two bundles of one scene, beat by beat')
    p.add_argument('a')
    p.add_argument('b')
    p.add_argument('out')
    p.set_defaults(fn=cmd_compare)
    p = sub.add_parser('note', help='add an owner or AI annotation to a scene')
    p.add_argument('scene')
    p.add_argument('--author', choices=('owner', 'ai'), required=True)
    p.add_argument('--kind', choices=('observation', 'artistic', 'suggestion', 'decision'), required=True)
    p.add_argument('--status', default='open')
    p.add_argument('--text', required=True)
    p.add_argument('--refs', default='')
    p.add_argument('--bundle')
    p.add_argument('--frame', type=int)
    p.set_defaults(fn=cmd_note)
    p = sub.add_parser('launch')
    p.add_argument('id')
    p.add_argument('--rom')
    p.add_argument('--out')
    p.add_argument('--cache', default=os.path.join(ROOT, 'qa', 'cine', '.cache'))
    p.add_argument('--shot-every', type=int, default=6)
    p.add_argument('--backend', choices=('pyboy', 'sameboy'), default='pyboy')
    p.add_argument('--model', default='CGB-E', help='SameBoy hardware model: CGB-0, CGB-B, CGB-C, CGB-D, CGB-E or AGB')
    p.add_argument('--start', choices=('state', 'save'), default=None, help="'state': cached PyBoy state (default for PyBoy); 'save': New Game save + Continue (default for SameBoy)")
    p.add_argument('--audio', action='store_true', help='capture audio.wav (slower)')
    p.add_argument('--full', action='store_true', help='every frame and audio: what export-av --full and the playable recording need')
    p.add_argument('--assist', action='store_true', help='TEST-ONLY: keep foes at 1 HP and the lead at full HP during auto-battles (for foes above level 100); recorded in the bundle')
    p.add_argument('--overwrite', action='store_true', help='replace an existing bundle instead of archiving it')
    p.set_defaults(fn=cmd_launch)
    p = sub.add_parser('coverage', help='launch every scene through its staging and tabulate the checks (slow: use --only to narrow)')
    p.add_argument('--only', help='substring of the scene id')
    p.add_argument('--jobs', type=int, default=4)
    p.add_argument('--shot-every', type=int, default=60)
    p.add_argument('--backend', choices=('pyboy', 'sameboy'), default='pyboy')
    p.add_argument('--dest', help='path stem for coverage.json and coverage.md')
    p.set_defaults(fn=cmd_coverage)
    p = sub.add_parser('validate', help='check the detectors against injected faults and the historical Lake of Rage defect')
    p.add_argument('--rom')
    p.add_argument('--old-rom', help='a build from before the L28 fix (the .sym must sit beside it)')
    p.add_argument('--dest', help='path stem for validation.json and validation.md')
    p.set_defaults(fn=cmd_validate)
    p = sub.add_parser('export-av', help='audiovisual review package: whole-scene contact sheets, timeline, traces (ai/); with --full every frame and a playable mp4 with sound')
    p.add_argument('bundle')
    p.add_argument('dest')
    p.add_argument('--full', action='store_true')
    p.set_defaults(fn=cmd_export_av)
    p = sub.add_parser('serve', help='the local workbench interface on 127.0.0.1')
    p.add_argument('--port', type=int, default=8765)
    p.set_defaults(fn=cmd_serve)
    p = sub.add_parser('rebuild', help='re-run detectors and rewrite the reports and viewer of existing bundles from their traces')
    p.add_argument('bundle', nargs='+')
    p.set_defaults(fn=cmd_rebuild)
    p = sub.add_parser('export', help="copy a bundle's report, findings and a strip per kind of finding into a docs folder")
    p.add_argument('bundle')
    p.add_argument('dest')
    p.add_argument('--kinds', help='comma-separated finding kinds (default: every candidate kind)')
    p.set_defaults(fn=cmd_export)
    p = sub.add_parser('strip', help='a labelled contact sheet of key frames')
    p.add_argument('bundle')
    p.add_argument('out')
    p.add_argument('--frames')
    p.add_argument('--range', help='LO:HI')
    p.add_argument('--count', type=int, default=12)
    p.add_argument('--cols', type=int, default=6)
    p.add_argument('--scale', type=int, default=1)
    p.set_defaults(fn=cmd_strip)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == '__main__':
    main()
