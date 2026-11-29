"""Lifecycle checks with a real scrolling camera and the Start menu."""
from qa.framework import qa_test
from qa.gb import fixtures as F, wildpop
from qa.gb.consts import map_ids
from qa.tests import test_slice0 as T
from qa.tests.test_map_smoke import build
from utils.wild.measure import start_tile


@qa_test(suites=('general', 'regression', 'full'), covers=('wild.presence', 'sprites.oam_budget'),
         backends=('pyboy',), provenance='map entry injected; walking and menu use button input', timeout=3000)
def seamless_wild_presence(ctx):
    g = ctx.boot('smoke_base', build)
    ids = map_ids('NATIONAL_PARK')
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    approach = g.snap()
    F.teleport(g, *ids, 0, 0, settle=120)
    start = start_tile(g)
    g.unsnap(approach)
    T.set_hour(g, 13)

    presence = wildpop.PresenceProbe(g)
    F.teleport(g, *ids, *start, settle=120)
    g.save_point()
    presence.enabled = True
    g.tick(45)
    g.press('start', hold=4, wait=35)
    g.press('b', hold=4, wait=35)
    g.tick(45)
    presence.enabled = False
    ctx.expect(not presence.counts, 'idle time or menu use changed the wild population')

    g.restore_point()
    sampler = wildpop.Sampler(g, seed=7)
    sampler.presence = presence
    sampler.restart = (*ids, *start)
    for _ in range(4):
        if len(sampler.samples) >= 140:
            break
        sampler.interruptions = 0
        sampler.walk(140 - len(sampler.samples))
    g.frame_hooks.remove(sampler._zero_bump)
    events, samples = presence.summary(), sampler.summary()
    ctx.note(f'{events} / {samples}')
    ctx.expect(samples.get('samples', 0) >= 80, 'the walk did not complete enough moving steps')
    ctx.expect(events['offscreen_activation_events'] > 0, 'no graphical object was activated on the walk')
    for event in ('visible_spawn_events', 'visible_activation_events', 'visible_despawn_events'):
        ctx.expect(events[event] == 0, f'{event} = {events[event]}')
    ctx.expect(events['archived_residents_reactivated'] == events['archived_residents_restored_exactly'],
               'a returning resident changed identity or tile during activation')
    if samples:
        ctx.expect(samples['sprites_max'] <= 40 and samples['line_max'] <= 10,
                   'the walk exceeded the sprite budget')
