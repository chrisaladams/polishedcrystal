"""The Orange Crew's lines (decision D15; ledger C7, C8; batch 31): static checks of the source. Each leader speaks as someone (a name tag,
a distinct manner); the rules are still stated where the rules are needed; Rudy's three rounds are separated ("Grass, Fire, Water");
the mechanics (the trainers, the cups, the badges, the flags) are untouched. Not played: the text on screen is STATIC."""
import re

from qa.framework import qa_test

LEADERS = {
    'maps/WarmBeach.asm': ('Cissy', 'OrangeCrewCissyScript', ('CISSY_T', 'EVENT_BEAT_ORANGE_CREW_CISSY', 'Coral-Eye')),
    'maps/RockyBeach.asm': ('Danny', 'OrangeCrewDannyScript', ('DANNY_T', 'EVENT_BEAT_ORANGE_CREW_DANNY', 'Sea Ruby')),
    'maps/BeautifulBeach.asm': ('Rudy', 'OrangeCrewRudyScript', ('RUDY_T', 'EVENT_BEAT_ORANGE_CREW_RUDY', 'Spike Shell')),
    'maps/ValenciaHouse.asm': ('Luana', 'OrangeCrewLuanaScript', ('LUANA_T', 'EVENT_BEAT_ORANGE_CREW_LUANA', 'Jade Star')),
}


def text_of(src, label):
    ms = list(re.finditer(r'^%s:\n((?:\t.*\n|\n)*?\t(?:done|prompt))\n' % re.escape(label), src, re.M))
    m = ms[-1] if ms else None  # the Crew script is last in each file; earlier same-named local labels belong to other trainers
    return re.sub(r'\s+', ' ', ' '.join(re.findall(r'"([^"]*)"', m.group(1)))) if m else ''


@qa_test(suites=('general', 'regression', 'full'), covers=('story.orange_crew',), backends=('pyboy',), provenance='static: reads the source', timeout=120)
def crew_lines(ctx):
    seen = {}
    for path, (name, script, keep) in LEADERS.items():
        src = open(path, encoding='utf-8').read()
        ctx.expect(script in src, '%s: script %s missing' % (path, script))
        for k in keep:
            ctx.expect(k in src, '%s: mechanic or badge %r is gone' % (path, k))
        beaten = text_of(src, '.BeatenText')
        ctx.expect(beaten.startswith(name + ':'), '%s: the conclusion is not spoken by %s: %r' % (path, name, beaten[:40]))
        seen[name] = beaten
    ctx.expect(len(set(seen.values())) == 4, 'two leaders share a conclusion')
    rudy = text_of(open('maps/BeautifulBeach.asm', encoding='utf-8').read(), '.IntroText')
    ctx.expect('Grass, Fire, Water' in rudy, "Rudy's rules text lost its separators (C8): %r" % rudy)
    ctx.expect('level 50' in rudy and 'right type' in rudy, "Rudy's rules must still be stated")
    luana = text_of(open('maps/ValenciaHouse.asm', encoding='utf-8').read(), '.IntroText')
    ctx.expect('two for singles' in luana and 'level 50' in luana, "Luana's rules must still be stated")
