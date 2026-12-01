"""python3 -m qa.cine list|launch|replay|review|compare|note   (run from the repository root; see qa/cine/README.md)"""
import argparse
import json
import os
import sys

from qa.gb.emu import ROOT, default_rom


def cmd_launch(a):
    from . import core, detect, recipes, review
    rec = recipes.RECIPES.get(a.id)
    if not rec:
        sys.exit('unknown scene %r; `python3 -m qa.cine list` shows the ids' % a.id)
    rom = os.path.abspath(a.rom or default_rom())
    a.start = a.start or ('state' if a.backend == 'pyboy' else 'save')
    out = os.path.abspath(a.out or os.path.join(ROOT, 'qa', 'cine', 'out', a.id.replace('.', '_') + ('' if a.backend == 'pyboy' and a.start == 'state' else '-%s-%s' % (a.backend, a.start))))
    cache = os.path.abspath(a.cache)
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
        print('%-26s %-9s %s' % (r['id'], 'recipe' if r['launch'] == 'recipe' else 'no recipe', r['title']))
        if a.verbose:
            print('    source: %s %s  discovered: %s  natural: %s%s' % (r['file'], r['label'], r['discovered'], r['natural'] or '-',
                                                                      '  ledger: ' + ','.join(r['ledger']) if r['ledger'] else ''))
    print('\n%d launchable scenes; %d more found in the source without a recipe%s' % (
        sum(1 for r in rows if r['launch'] == 'recipe'), sum(1 for r in rows if r['launch'] != 'recipe'), '' if a.all else ' (--all lists them)'))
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
    p.set_defaults(fn=cmd_launch)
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
