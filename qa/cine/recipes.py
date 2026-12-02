"""Authored scene recipes: stable ID, where the scene is, how the test reaches it, and the source that backs its claims.

A recipe is a *test staging*: it uses injections (labelled in the bundle) to reach a scene quickly. Staging a scene is not proof that
a player can reach it naturally; the registry's `natural` field says what has been shown."""
from qa.gb.consts import C

FLAG = dict(BOTTLE_1=168, BOTTLE_2=169, BOTTLE_3=170, BOTTLE_LYRA=171)


def done_script(g):
    return not g.rd('wScriptRunning')


def _run_script(rec, limit, every=4, until=None):
    """Play whatever script the last input started: wait for it to begin, press A through its text, stop when it ends."""
    started = [False]

    def finished(g):
        running = bool(g.rd('wScriptRunning'))
        started[0] = started[0] or running
        return (started[0] and not running) or (until is not None and until(g))
    return rec.mash(limit, until=finished, every=every)


# ------------------------------------------------------------------ Cherrygrove: the third bottle and Lyra
def bottle3(rec):
    g = rec.g
    rec.raise_counter(0, 1)
    rec.setflag(FLAG['BOTTLE_1'])
    rec.setflag(FLAG['BOTTLE_2'])
    rec.write('wRTCHours', 6)
    rec.teleport('NEW_BARK_TOWN', 6, 8, settle=60)
    rec.teleport('CHERRYGROVE_CITY', 14, 10, settle=150)
    rec.mark('Cherrygrove, two bottles read')
    rec.face('up')
    rec.begin_scene('the third bottle is read')
    rec.press('a', 4, 30)
    _run_script(rec, 2500)
    rec.mark('scene over')
    rec.tick(90)


# ------------------------------------------------------------------ Route 29: the catching tutorial, the dawn and Ho-Oh
def dawn(rec, stop_after_tutorial=False):
    g = rec.g
    rec.write('wRoute29SceneID', 1)                      # the tutorial is next
    rec.event('EVENT_LYRA_ROUTE_29', False)              # Elm's Lab clears this (maps/ElmsLab.asm), which puts Lyra on the road
    rec.teleport('ROUTE_29', 55, 9, settle=120)
    rec.mark('Route 29, tutorial armed')
    rec.begin_scene('walking into the tutorial trigger')
    rec.press('left', 16, 4)
    rec.press('left', 16, 4)
    rec.mark('walked into the tutorial trigger')

    def dawn_over(g):
        return bool(g.rd('wAdventureFlags') & 1) and not g.rd('wScriptRunning')
    rec.mash(8000, until=dawn_over)
    rec.mark('dawn scene over')
    rec.tick(120)


# ------------------------------------------------------------------ Route 29: the Rainbow Feather
def feather(rec):
    rec.setflag(0)                                       # ADVF_DAWN_SEEN: the feather lies in the grass
    rec.write('wRTCHours', 6)
    rec.teleport('ROUTE_29', 52, 10, settle=150)
    rec.repel()
    rec.mark('three steps from the feather')
    rec.begin_scene('walking to the feather')
    for _ in range(3):
        rec.press('left', 14, 6)
    rec.face('left')
    rec.press('a', 4, 30)
    rec.mash(900, until=lambda g: g.rd('wAdventureCounters') == 1 and not g.rd('wScriptRunning'))
    rec.mark('feather taken')
    rec.tick(120)


# ------------------------------------------------------------------ followers
def follower_connection(rec):
    """Walk west across Route 29's edge into Cherrygrove and back: a connected-map transition (no story state needed, so it runs on older builds too)."""
    rec.teleport('ROUTE_29', 8, 7, settle=150)
    rec.repel()
    rec.mark('Route 29, west end')
    rec.begin_scene('walking west')
    for _ in range(14):
        rec.press('left', 14, 6)
    rec.mark('crossed into the next map')
    rec.tick(30)
    for _ in range(14):
        rec.press('right', 14, 6)
    rec.mark('back again')
    rec.tick(30)


def follower_door(rec):
    """Through a door and out again: a warp transition (Cherrygrove's Pokemon Center, door at 29,3)."""
    rec.teleport('CHERRYGROVE_CITY', 29, 8, settle=150)
    rec.repel()
    rec.mark('five steps from the Pokemon Center door')
    rec.begin_scene('walking to the door')
    for _ in range(5):
        rec.press('up', 14, 6)
    rec.mark('inside')
    rec.tick(60)
    for _ in range(5):
        rec.press('down', 14, 6)
    rec.mark('back out')
    rec.tick(60)


def dawn_morning(rec):
    """The dawn at the hour the story means it (the white-grass report may depend on the time-of-day palettes)."""
    rec.write('wRTCHours', 6)
    dawn(rec)


def _generated(*a, **k):
    from . import stage
    return stage.make_recipe(*a, **k)


RECIPES = {r['id']: r for r in [
    dict(id='cherrygrove.bottle3', title='Cherrygrove: the third bottle, Lyra reads them and runs to the rock', map='CHERRYGROVE_CITY',
         run=bottle3, fixture='newgame_totodile', staged=True,
         source=[('data/events/bottles.asm', r'^BottleCheck:', 28, 'Lyra placed, shown, hidden, moved and shown at the rock')],
         natural='Cherrygrove bottles and the adventure counters are placed directly; the third bottle itself is read by input',
         watch=['SPRITE_LYRA'], ledger=['L71']),
    dict(id='route29.dawn', battle_ok=True, title='Route 29: the catching tutorial ends in the dawn, the Ho-Oh shadow and Lyra leaving', map='ROUTE_29',
         run=dawn, fixture='newgame_totodile', staged=True,
         source=[('maps/Route29.asm', r'^Route29DawnScene:', 46, 'the dawn scene: tints, pan, shadow, flash, Lyra departs')],
         natural='New Game by input; the tutorial scene id, Lyra\'s event flag and the player position are placed directly; the tutorial and dawn are played by input',
         watch=['SPRITE_LYRA', 'SPRITE_BIG_HO_OH'], ledger=['L76', 'L77', 'L79'], art_from='Route29DawnScene'),
    dict(id='route29.dawn.morning', battle_ok=True, title='Route 29: the same dawn with the clock set to 06:00', map='ROUTE_29',
         run=dawn_morning, fixture='newgame_totodile', staged=True,
         source=[('maps/Route29.asm', r'^Route29DawnScene:', 46, 'the dawn scene')],
         natural='as route29.dawn, with the hour placed directly', watch=['SPRITE_LYRA', 'SPRITE_BIG_HO_OH'], ledger=['L76', 'L77'], art_from='Route29DawnScene'),
    dict(id='route29.feather', title='Route 29: picking up the Rainbow Feather with the follower beside you', map='ROUTE_29',
         run=feather, fixture='newgame_totodile', staged=True,
         source=[('maps/Route29.asm', r'^Route29FeatherScript:', 13, 'the feather pickup script')],
         natural='the dawn flag and the position are placed directly; the pickup is by input', ledger=['L78']),
    dict(id='follower.connection', title='Follower across a connected-map transition (Route 29 and Cherrygrove)', map='ROUTE_29',
         run=follower_connection, fixture='newgame_totodile', staged=True, source=[],
         natural='the position is placed directly; all walking is by input', ledger=['L73']),
    dict(id='follower.door', title='Follower through a door warp (Cherrygrove Pokemon Center)', map='CHERRYGROVE_CITY',
         run=follower_door, fixture='newgame_totodile', staged=True, source=[],
         natural='the position is placed directly; all walking is by input', ledger=['L73']),
    dict(id='follower.interaction', battle_ok=True, title='Follower during a scripted player/NPC interaction (the catching tutorial)', map='ROUTE_29',
         run=dawn, fixture='newgame_totodile', staged=True,
         source=[('maps/Route29.asm', r'^Route29Tutorial2:', 20, 'follow / applymovement / stopfollow between Lyra and the player')],
         natural='as route29.dawn', ledger=['L74', 'L75']),
]}
RECIPES['shamouti.power_of_one'] = dict(
    _generated('ShamoutiRestoreBeacons', 'shamouti.power_of_one', via='ShamoutiShrineKeeper',
               title='Shamouti Shrine: THE POWER OF ONE: the storm, the three guardians in the lightning, Melody\'s song, Lugia rising',
               extra=[('event', 'EVENT_HEARD_SHAMOUTI_BEACONS', True), ('event', 'EVENT_TUNED_FIRE_BEACON', True), ('event', 'EVENT_TUNED_ICE_BEACON', True),
                      ('event', 'EVENT_TUNED_LIGHTNING_BEACON', True), ('event', 'EVENT_BEAT_LAWRENCE', True), ('event', 'EVENT_GOT_MYSTICTICKET_FROM_RED', True)]),
    watch=['SPRITE_BIG_LUGIA', 'SPRITE_MELODY'], ledger=['L79'], authored_note='the beacons are tuned, Lawrence beaten and the ticket held (all set directly); the Keeper is talked to by input')
RECIPES['shamouti.power_of_one']['natural'] = ('the six story flags are placed directly (tuned beacons, Lawrence beaten, the Mystic Ticket, the Keeper\'s first words heard); '
                                              'the Keeper is spoken to by button input and the scene runs from his script')


# ------------------------------------------------------------------ validation scenes (qa/cine/validate.py)
def lake_approach(rec):
    """The L28 report: walk north from Route 43 into Lake of Rage up to the old man, with the follower (the repository's own test does the same)."""
    rec.teleport('ROUTE_43', 10, 8, settle=150)
    rec.repel()
    rec.mark('Route 43, follower out')
    rec.begin_scene('walking north into Lake of Rage')
    for _ in range(48):
        rec.press('up', 16, 6)
    rec.mark('walked up to the old man')
    rec.tick(40)


VALIDATION = {r['id']: r for r in [
    dict(id='validate.lake_approach', title='Validation: walking into Lake of Rage with a follower (the L28 report)', map='LAKE_OF_RAGE', run=lake_approach,
         fixture='newgame_totodile', staged=True, source=[], natural='the position is placed directly; all walking is by input', ledger=['L73'], watch=[]),
]}


# ------------------------------------------------------------------ shared engine animations (one capture per distinct implementation)
def _engine(title, setup, routine, party=None, frames=1800, press='a', script=None, credits=False, map_='ROUTE_29', xy=(55, 9)):
    def run(rec):
        rec.teleport(map_, xy[0], xy[1], settle=150)
        rec.repel()
        rec.mark('standing on %s' % map_)
        for fn in setup:
            fn(rec)
        rec.begin_scene(title)
        if credits:
            rec.credits()
        elif routine:
            rec.callasm(routine)
        elif script:
            rec.script(script)
        started = [False]

        def done(g):
            running = bool(g.rd('wScriptRunning'))
            started[0] = started[0] or running
            return started[0] and not running
        rec.mash(frames, until=done, every=6, button=press)
        rec.mark('ended' if done(rec.g) else 'still running at the end of the capture')
        rec.tick(60)
    return run


ENGINE = {}
for _id, _title, _routine, _kw in [
    ('engine.fly_from', 'Fly: the bird takes the player up (FlyFromAnim)', 'FlyFromAnim', {}),
    ('engine.fly_full', 'Fly: the whole field-move script, take-off to landing (FlyFunction.FlyScript)', None, dict(script='FlyFunction.FlyScript', frames=2400)),
    ('engine.fly_to', 'Fly: the bird brings the player down (FlyToAnim)', 'FlyToAnim', {}),
    ('engine.hall_of_fame', 'Hall of Fame: the party is recorded (HallOfFame)', 'HallOfFame', dict(party='strong', frames=6000)),
    ('engine.card_flip', 'Game Corner: Card Flip (Special_CardFlip)', 'Special_CardFlip', dict(frames=1500)),
    ('engine.unown_puzzle', 'Ruins of Alph: the Unown puzzle (Special_UnownPuzzle)', 'Special_UnownPuzzle', dict(frames=1500)),
    ('engine.credits', 'The credits (the `credits` command)', None, dict(credits=True, frames=24000, press='b')),
]:
    ENGINE[_id] = dict(id=_id, title=_title, map=_kw.get('map_', 'ROUTE_29'), run=_engine(_title, [], _routine, **{k: v for k, v in _kw.items() if k != 'party'}),
                       fixture='newgame_totodile', party=_kw.get('party'), staged=True, battle_ok=True, source=[], ledger=[], watch=[],
                       natural='the routine is called directly as a script command (injected); what it draws is the engine\'s own animation')
RECIPES.update(ENGINE)


def _heal(rec):
    rec.teleport('CHERRYGROVE_POKECENTER_1F', 5, 4, settle=150)
    rec.face('up')
    rec.begin_scene('the nurse heals the party')
    rec.script('PokeCenterNurseScript')
    started = [False]

    def done(g):
        started[0] = started[0] or bool(g.rd('wScriptRunning'))
        return started[0] and not g.rd('wScriptRunning')
    rec.mash(3000, until=done, every=6)
    rec.tick(60)


RECIPES['engine.heal_machine'] = dict(id='engine.heal_machine', title='Pokemon Center: the healing machine (HealMachineAnim via the nurse script)', map='CHERRYGROVE_POKECENTER_1F', run=_heal,
                                      fixture='newgame_totodile', staged=True, battle_ok=True, source=[], ledger=[], watch=[], natural='position and the script injected; the nurse\'s own script and animation play')
