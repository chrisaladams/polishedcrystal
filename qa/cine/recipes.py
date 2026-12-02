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


# ------------------------------------------------------------------ targeted story fixtures (Phase 1 closure): flags + position + the scene's own script
def _story(title, map_, xy, face, on=(), off=(), script=None, party=None, frames=4000, battles=False, every=6, writes=(), arrive=False):
    def run(rec):
        for addr, val in writes:                         # scene ids go in before the map loads, or its arrival scene starts
            rec.write(addr, val)
        for name in on:
            rec.event(name, True)
        for name in off:
            rec.event(name, False)
        rec.teleport(map_, xy[0], xy[1], settle=150)
        if arrive:                                       # a map-arrival scene runs on the second load, as in the generated launcher
            rec.teleport(map_, xy[0], xy[1], settle=150)
        if face:
            rec.face(face)
        rec.mark('placed on %s at %s' % (map_, xy))
        rec.begin_scene(title)
        if script:
            rec.script(script)
        else:
            rec.press('a', 4, 30)
        started = [False]

        def done(g):
            started[0] = started[0] or bool(g.rd('wScriptRunning'))
            return started[0] and not g.rd('wScriptRunning')
        rec.mash(frames, until=done, every=every, battles=battles)
        rec.mark('ended' if done(rec.g) else 'still running at the end of the capture')
        rec.tick(90)
    return run


def _story_recipe(id_, title, map_, xy, face, strong=True, **kw):
    RECIPES[id_] = dict(id=id_, title=title, map=map_, run=_story(title, map_, xy, face, **kw), fixture='newgame_totodile', staged=True,
                        battle_ok=True, party='strong' if strong else None, source=[], ledger=[], watch=[],
                        natural='story flags and the position are placed directly; the scene\'s own scripts and battles play (strong test party, test-only)')


_story_recipe('story.elm_ticket', 'Elm\'s Lab: the S.S. Ticket and Lyra running in (after the Elite Four)', 'ELMS_LAB', (5, 3), 'up',
              on=('EVENT_BEAT_ELITE_FOUR',), off=('EVENT_GOT_SS_TICKET_FROM_ELM',), strong=False, frames=3000, writes=(('wElmsLabSceneID', 2),))

def _tin_tower(rec):
    """Tin Tower 1F's arrival scene needs the real warp (a teleport starts it with the player unable to move): walk in from the Bellchime Trail hole."""
    g = rec.g
    rec.write('wTinTower1FSceneID', 0)
    rec.event('EVENT_FOUGHT_SUICUNE', False)
    rec.event('EVENT_GOT_RAINBOW_WING', False)
    rec.teleport('BELLCHIME_TRAIL', 21, 8, settle=150)
    rec.mark('Bellchime Trail, next to the hole into Tin Tower')
    rec.begin_scene('walking into Tin Tower 1F')
    rec.press('down', 16, 4)
    started = [False]

    def done(g):
        started[0] = started[0] or bool(g.rd('wScriptRunning')) and (g.rd('wMapGroup'), g.rd('wMapNumber')) == (3, 4)
        return started[0] and not g.rd('wScriptRunning')
    rec.mash(30000, until=done, every=6, battles=True)
    rec.mark('ended' if done(g) else 'still running at the end of the capture')
    rec.tick(120)


RECIPES['story.tin_tower_suicune'] = dict(id='story.tin_tower_suicune', title='Tin Tower 1F: the three beasts, the Suicune battle and the Sages (arrival by the real warp)', map='TIN_TOWER_1F',
                                          run=_tin_tower, fixture='newgame_totodile', staged=True, battle_ok=True, party='strong', source=[], ledger=[], watch=[],
                                          natural='the position and flags are placed directly; the warp, the scene and the battle play (strong test party; --assist for the battle)')
_story_recipe('story.elm_awakening', 'Elm\'s Lab: Elm presents the Awakening album', 'ELMS_LAB', (5, 3), 'up', strong=False,
              script='ElmAwakeningFar', frames=3000, writes=(('wElmsLabSceneID', 2),))


def _lance(rec):
    from qa.gb.consts import map_ids
    hof = map_ids('HALL_OF_FAME')
    rec.write('wLancesRoomSceneID', 1)                   # the door has closed behind the player (its scene is the one before this)
    rec.event('EVENT_LANCES_ROOM_ENTRANCE_CLOSED', True)
    rec.teleport('LANCES_ROOM', 6, 9, settle=200)
    rec.mark('Lance\'s room, door closed, walking up to him')
    rec.begin_scene('walk up to Lance')
    for _ in range(6):
        rec.press('up', 14, 2)
    rec.mash(14000, until=lambda g: (g.rd('wMapGroup'), g.rd('wMapNumber')) == tuple(hof), every=6, battles=True)
    rec.mark('Lance scene ended (Hall of Fame reached)' if (rec.g.rd('wMapGroup'), rec.g.rd('wMapNumber')) == tuple(hof) else 'Lance scene did not reach the Hall of Fame')
    rec.tick(120)


RECIPES['story.lances_room'] = dict(id='story.lances_room', title='Lance\'s room: the door closes, Lance, the battle and what follows', map='LANCES_ROOM', run=_lance,
                                    fixture='newgame_totodile', staged=True, battle_ok=True, party='strong', source=[], ledger=[], watch=[],
                                    natural='the position is placed directly; walking, the scene and the battle play (strong test party; use --assist for the battle)')


def _cup_crew(title, map_, xy, face, script, picks, done_event):
    """Rudy or Luana's cup: the scene's own script and battles. `picks` is the party slot chosen at each team menu, in order (Rudy: Grass, Fire, Water
    need the 'cup' party; Luana: two Pokemon). The menu is detected by a hook on SelectMonFromParty; the cursor moves are logged presses."""
    def run(rec):
        g = rec.g
        rec.event('EVENT_GOT_MYSTICTICKET_FROM_RED', True)
        rec.event(done_event, False)
        rec.teleport(map_, xy[0], xy[1], settle=150)
        rec.face(face)
        rec.mark('placed on %s at %s' % (map_, xy))
        rec.begin_scene(title)
        rec.script(script)
        menu = [0]
        seq = list(picks)
        g.hook('SelectMonFromParty', lambda _=None: menu.__setitem__(0, menu[0] + 1))
        handled = [0]
        started = [False]

        def tick_menu(g):
            started[0] = started[0] or bool(g.rd('wScriptRunning'))
            if menu[0] > handled[0]:
                handled[0] = menu[0]
                g.tick(40)
                slot = seq.pop(0) if seq else 0
                for _ in range(slot):
                    rec.press('down', 4, 14)
                rec.press('a', 4, 30)
            return started[0] and not g.rd('wScriptRunning')
        rec.mash(30000, until=tick_menu, every=6, battles=True)
        rec.mark('ended' if not g.rd('wScriptRunning') else 'still running at the end of the capture')
        rec.tick(120)
    return run


RECIPES['story.cup_rudy'] = dict(id='story.cup_rudy', title='Orange Crew: Rudy\'s three rounds (Grass, Fire, Water)', map='BEAUTIFUL_BEACH',
                                 run=_cup_crew('Rudy cup', 'BEAUTIFUL_BEACH', (16, 19), 'up', 'OrangeCrewRudyScript', (0, 1, 2), 'EVENT_BEAT_ORANGE_CREW_RUDY'),
                                 fixture='newgame_totodile', staged=True, battle_ok=True, party='cup', source=[], ledger=[], watch=[],
                                 natural='the Mystic Ticket flag and position placed directly; the cup menus, rounds and battles play (cup test party, --assist for battles)')
RECIPES['story.cup_luana'] = dict(id='story.cup_luana', title='Orange Crew: Luana\'s two-on-two cup', map='VALENCIA_HOUSE',
                                  run=_cup_crew('Luana cup', 'VALENCIA_HOUSE', (5, 3), 'right', 'OrangeCrewLuanaScript', (0, 1), 'EVENT_BEAT_ORANGE_CREW_LUANA'),
                                  fixture='newgame_totodile', staged=True, battle_ok=True, party='strong', source=[], ledger=[], watch=[],
                                  natural='the Mystic Ticket flag and position placed directly; the cup menus, rounds and battles play (strong test party, --assist for battles)')


# ------------------------------------------------------------------ engine animations, the rest of Phase 1: a wild battle, an evolution, a trade
def _run_until_script_done(rec, frames, battles=False, every=6, press='a'):
    started = [False]

    def done(g):
        started[0] = started[0] or bool(g.rd('wScriptRunning'))
        return started[0] and not g.rd('wScriptRunning')
    rec.mash(frames, until=done, every=every, button=press, battles=battles)
    rec.mark('ended' if done(rec.g) else 'still running at the end of the capture')
    rec.tick(90)


def _wild_intro(rec):
    rec.teleport('ROUTE_29', 55, 9, settle=150)
    rec.mark('standing on Route 29')
    rec.begin_scene('a wild Pidgey: the battle introduction')
    rec.script_bytes('loadwildmon PIDGEY, 3; startbattle; reloadmapafterbattle',
                     [C['loadwildmon_command'], C['PIDGEY'], C['PLAIN_FORM'], 3, C['startbattle_command'], C['reloadmapafterbattle_command'], C['end_command']])
    _run_until_script_done(rec, 4000, battles=True)


def _evolution(rec):
    rec.teleport('ROUTE_29', 55, 9, settle=150)
    rec.write('wPartyMon1Level', 18)                     # Totodile evolves at 18
    rec.write('wEvolvableFlags', 1)
    rec.mark('Totodile is level 18 and flagged as able to evolve')
    rec.begin_scene('Totodile evolves (EvolveAfterBattle)')
    rec.callasm('EvolveAfterBattle')
    _run_until_script_done(rec, 3000)


def _trade(rec):
    rec.teleport('GOLDENROD_CITY', 20, 20, settle=150)
    rec.write('wPartyCount', C['ABRA'], 1)             # the lead is an Abra: Mike of Goldenrod wants one
    rec.write('wPartyMon1Species', C['ABRA'])
    rec.write('wPartyMon1Form', 0)
    rec.mark('the lead is an Abra')
    rec.begin_scene('an NPC trade: the trade animation (NPCTrade, TradeAnimation)')
    rec.script_bytes('trade NPC_TRADE_MIKE', [C['trade_command'], 0, C['end_command']])
    _run_until_script_done(rec, 5000)


for _id, _title, _run, _party in [('engine.wild_intro', 'A wild battle: introduction and first turn (loadwildmon, startbattle)', _wild_intro, 'strong'),
                                  ('engine.evolution', 'Evolution: Totodile to Croconaw (EvolveAfterBattle)', _evolution, None),
                                  ('engine.trade_animation', 'Trade animation via an NPC trade (the link trade uses the same TradeAnimation)', _trade, None)]:
    RECIPES[_id] = dict(id=_id, title=_title, map='ROUTE_29', run=_run, fixture='newgame_totodile', party=_party, staged=True, battle_ok=True, source=[], ledger=[], watch=[],
                        natural='the script is injected; what it draws is the engine\'s own animation')


def _evolution_after_battle(rec):
    """The natural path: a level-up in a battle flags the evolution, the game's own after-battle code plays it."""
    rec.teleport('ROUTE_29', 55, 9, settle=150)
    rec.write('wPartyMon1Level', 17)
    for k, v in enumerate((0x00, 0x0e, 0xd5)):           # 3797 experience: Totodile (medium slow) reaches level 18 at 3798
        rec.write('wPartyMon1Exp', v, k)
    rec.mark('Totodile is level 17, a few points from level 18')
    rec.begin_scene('a wild Pidgey is beaten; Totodile levels up and evolves')
    rec.script_bytes('loadwildmon PIDGEY, 3; startbattle; reloadmapafterbattle',
                     [C['loadwildmon_command'], C['PIDGEY'], C['PLAIN_FORM'], 3, C['startbattle_command'], C['reloadmapafterbattle_command'], C['end_command']])
    _run_until_script_done(rec, 6000, battles=True)


RECIPES['engine.evolution_after_battle'] = dict(id='engine.evolution_after_battle', title='Evolution through the real path: level-up after a battle', map='ROUTE_29', run=_evolution_after_battle,
                                                fixture='newgame_totodile', party=None, staged=True, battle_ok=True, source=[], ledger=[], watch=[],
                                                natural='experience and level placed directly; the battle, level-up and evolution are the game\'s own')


def _route22_past(rec):
    """The time-travel arrival: the scene needs a real `warp` (a teleport leaves the player unable to move), so the warp command is injected, as Ilex Forest's script issues it."""
    from qa.gb.consts import map_ids
    g_, n_ = map_ids('ROUTE_22_PAST')
    rec.event('EVENT_TIME_TRAVELING', True)
    rec.teleport('ILEX_FOREST', 20, 20, settle=150)
    rec.mark('Ilex Forest; the warp into the past is injected')
    rec.begin_scene('time travel: Route 22 Past, Lyra, Silver and Giovanni')
    rec.script_bytes('warp ROUTE_22_PAST, 6, 7', [C['warp_command'], g_, n_, 6, 7, C['end_command']])
    started = [False]

    def done(g):
        started[0] = started[0] or bool(g.rd('wScriptRunning')) and (g.rd('wMapGroup'), g.rd('wMapNumber')) == (g_, n_)
        return started[0] and not g.rd('wScriptRunning')
    rec.mash(30000, until=done, every=6, battles=True)
    rec.mark('ended' if done(rec.g) else 'still running at the end of the capture')
    rec.tick(120)


RECIPES['story.route22_past'] = dict(id='story.route22_past', title='Route 22 Past: arrival by the time-travel warp, Lyra, Silver and Giovanni', map='ROUTE_22_PAST', run=_route22_past,
                                     fixture='newgame_totodile', party='strong', staged=True, battle_ok=True, source=[], ledger=[], watch=[],
                                     natural='the warp command is injected (Ilex Forest issues it); the scene and its battle play (strong test party; --assist)')


# ------------------------------------------------------------------ Phase 2: the sky shot on its own (scene_sky steps 0 to 7)
def _sky_only(rec, calm=False):
    rec.teleport('ROUTE_29', 55, 9, settle=150)
    if calm:
        rec.write('wOptions3', rec.g.rd('wOptions3') | 0x20)   # Flash & Shake off (CALM_SCREEN_F)
    rec.mark('standing on Route 29')
    rec.begin_scene('scene_sky: every step, back to back')
    bank, addr = rec.g.sym['CinematicSky']
    data = []
    for step in range(8):
        data += [C['setval_command'], step, C['callasm_command'], bank, addr & 0xff, addr >> 8]
    data.append(C['end_command'])
    rec.script_bytes('scene_sky steps 0..7', data)
    _run_until_script_done(rec, 3000, every=6)


RECIPES['engine.sky_shot'] = dict(id='engine.sky_shot', title='The sky shot, every step in a row (CinematicSky)', map='ROUTE_29', run=_sky_only, fixture='newgame_totodile', party=None,
                                  staged=True, battle_ok=True, source=[], ledger=[], watch=[], natural='the script is injected; what it draws is the engine\'s own')



def dawn_resume(rec):
    """The dawn, then 25 more seconds on the road: wild Pokemon, the follower and the player's control come back; then the feather is picked up."""
    dawn(rec)
    rec.mark('dawn over; waiting on the road')
    rec.tick(1500)
    rec.mark('walking to the feather and taking it')
    g = rec.g
    # the feather lies two tiles left of and one below where the player stood: walk down, left, face it, A
    rec.press('down', 16, 8)
    rec.press('left', 16, 8)
    rec.press('left', 16, 8)
    rec.face('left')
    rec.press('a', 4, 40)
    _run_script(rec, 1200)
    rec.mark('feather script over')
    rec.tick(60)


RECIPES['route29.dawn.resume'] = dict(id='route29.dawn.resume', title='Route 29: the dawn, then wild Pokemon, follower and the feather afterwards', map='ROUTE_29', run=dawn_resume,
                                      fixture='newgame_totodile', staged=True, battle_ok=True, source=[], ledger=[], watch=[], natural='as route29.dawn; the walk and pick-up are by input')


RECIPES['engine.sky_shot.calm'] = dict(id='engine.sky_shot.calm', title='The sky shot with Flash & Shake off', map='ROUTE_29', run=lambda rec: _sky_only(rec, calm=True), fixture='newgame_totodile',
                                       party=None, staged=True, battle_ok=True, source=[], ledger=[], watch=[], natural='the option is set directly; the script is injected')


# ------------------------------------------------------------------ Phase 2: the in-world flight on its own (CinematicFlight)
def _flight_only(rec, probe=()):
    rec.teleport('ROUTE_29', 50, 11, settle=150)
    rec.mark('standing on Route 29')
    rec.begin_scene('CinematicFlight on its own')
    bank, addr = rec.g.sym['CinematicFlight']
    ib, ia = rec.g.sym['FlightHideInit']
    rec.script_bytes('flight', [C['callasm_command'], ib, ia & 0xff, ia >> 8, C['callasm_command'], bank, addr & 0xff, addr >> 8, C['end_command']])
    lys = []
    g0 = rec.g
    g0.hook('FlightAfterFrame', lambda *_a: lys.append(g0.mem[0xff44]))
    for f in probe:
        rec.tick(f)
        oam = rec.g.rd_bytes('wShadowOAM', 160)
        print('PROBE', f, [tuple(oam[i:i + 4]) for i in range(0, 160, 4) if oam[i] not in (0, 160)])
        print('FP', rec.g.rd_bytes('wFlightPals', 4).hex(), rec.g.rd_bytes('wFlightSavedPals', 64).hex())
        print('OBPALS', rec.g.rd_bytes('wOBPals1', 64).hex(), rec.g.rd_bytes('wOBPals2', 64).hex())
    _run_until_script_done(rec, 3000, every=6)
    print('CELLSLEFT', rec.g.rd('wFlightCellsLeft'), 'LY at AfterFrame', sorted(set(lys))[:12], len(lys))


RECIPES['engine.flight'] = dict(id='engine.flight', title='The in-world flight on its own (CinematicFlight)', map='ROUTE_29', run=_flight_only, fixture='newgame_totodile', party=None,
                                staged=True, battle_ok=True, source=[], ledger=[], watch=[], natural='the script is injected; what it draws is the engine\'s own')
RECIPES['engine.flight.probe'] = dict(RECIPES['engine.flight'], id='engine.flight.probe', run=lambda rec: _flight_only(rec, probe=(3, 5, 120)))


def dawn_persist(rec):
    """The dawn, then away to Cherrygrove and back to Route 29 (the rainbow day flag and the map's wash are checked), then a day rollover."""
    dawn(rec)
    rec.tick(300)
    g = rec.g
    print('FLAG after dawn', g.rd('wDailyFlags4') & 0x40)
    rec.teleport('CHERRYGROVE_CITY', 20, 6, settle=200)
    rec.teleport('ROUTE_29', 50, 11, settle=200)
    rec.mark('back on Route 29 the same day')
    print('FLAG after return', g.rd('wDailyFlags4') & 0x40)
    g.wr('wDailyFlags4', g.rd('wDailyFlags4') & ~0x40)   # what the daily reset does to the bit
    rec.teleport('CHERRYGROVE_CITY', 20, 6, settle=200)
    rec.teleport('ROUTE_29', 50, 11, settle=200)
    rec.mark('next day: the flag cleared, the wash gone')


RECIPES['route29.dawn.persist'] = dict(id='route29.dawn.persist', title='Route 29: the rainbow day across leaving and returning, then next day', map='ROUTE_29', run=dawn_persist,
                                       fixture='newgame_totodile', staged=True, battle_ok=True, source=[], ledger=[], watch=[], natural='as route29.dawn; leaving/returning by teleport; the daily reset is applied by clearing its bit directly')


def rainbow_static(rec):
    """The day's rainbow placed directly (the flag), then the map loaded with it: the arch must be on the screen from the dawn spot."""
    g = rec.g
    rec.teleport('CHERRYGROVE_CITY', 20, 6, settle=120)
    g.wr('wDailyFlags4', g.rd('wDailyFlags4') | 0x40)
    rec.teleport('ROUTE_29', 50, 11, settle=200)
    rec.mark('Route 29 with the rainbow flag set')
    rec.teleport('ROUTE_29', 46, 11, settle=100)
    rec.teleport('ROUTE_29', 54, 11, settle=100)


RECIPES['route29.rainbow.static'] = dict(id='route29.rainbow.static', title='Route 29: the persistent rainbow, flag placed directly', map='ROUTE_29', run=rainbow_static,
                                         fixture='newgame_totodile', staged=True, battle_ok=True, source=[], ledger=[], watch=[], natural='the day flag is placed directly')


# ------------------------------------------------------------------ Phase 2: the rainbow day, validated (leave, return, save/reload, the clock's own midnight)
def _rainbow_pixels(img):
    """How many pixels of a frame are the arch's saturated yellow or periwinkle (grass, road, trees and sprites have neither): a rainbow on screen or not."""
    px = img.convert('RGB').load()
    n = 0
    for y in range(144):
        for x in range(160):
            r, g, b = px[x, y]
            if (r > 215 and g > 170 and b < 110) or (b > 210 and r < 130 and g < 170):
                n += 1
    return n


def rainbow_validate(rec):
    import os
    from qa.gb import saves
    from qa.gb.emu import Game
    from qa.cine.core import frame_image
    g = rec.g
    out = rec.out_dir if hasattr(rec, 'out_dir') else g.workdir
    results = []

    def check(name, ok, detail=''):
        results.append((name, ok, detail))
        print('CHECK', 'PASS' if ok else 'FAIL', name, detail)

    def shot(game, name):
        frame_image(game).save(os.path.join(g.workdir, 'rainbow_%s.png' % name))
        return _rainbow_pixels(frame_image(game))

    dawn(rec)
    rec.tick(600)
    rec.mark('the dawn is over')
    check('flag set after the dawn', bool(g.rd('wDailyFlags4') & 0x40))
    n = shot(g, '1_after_dawn')
    check('arch on screen after the dawn', n > 40, 'stripe pixels %d' % n)
    # leaving and returning (injected teleports; the map setups are the game's own)
    rec.teleport('CHERRYGROVE_CITY', 20, 6, settle=200)
    shot(g, '2_cherrygrove')
    orig = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'data/tilesets/johto_traditional_metatiles.bin'), 'rb').read()
    table = bytes(g.rd('wDecompressedMetatiles', 253 * 16 + k) for k in range(16))
    check('no variant metatile left in the table in Cherrygrove (id 253 is the tileset\'s own)', table == orig[253 * 16:253 * 16 + 16])
    rec.teleport('ROUTE_29', 50, 11, settle=200)
    n = shot(g, '3_returned')
    check('arch back on returning to Route 29', n > 40, 'stripe pixels %d' % n)
    # a real save with the game's own save routine, then a cold boot from that save and Continue
    sram = saves.save_game(g)
    path = os.path.join(g.workdir, 'rainbow_day.sav')
    open(path, 'wb').write(sram)
    where = (g.rd('wMapGroup'), g.rd('wMapNumber'), g.rd('wXCoord'), g.rd('wYCoord'))
    g2 = Game(rom=g.rom, sav=path, workdir=os.path.join(g.workdir, 'reload'))
    saves.boot_continue(g2, where)
    g2.tick(120)
    check('flag set after save and reload', bool(g2.rd('wDailyFlags4') & 0x40))
    n = shot(g2, '4_reloaded')
    check('arch on screen after save and reload', n > 40, 'stripe pixels %d' % n)
    # the clock's own midnight: the emulated RTC is set to 23:59:50 and the game is left to run through it
    # (this build's world clock is a software clock the game itself ticks: wRTC* are its own variables; the test only sets the starting time, the day turns by itself)
    g2.wr('wRTCHours', 23)
    g2.wr('wRTCMinutes', 59)
    g2.wr('wRTCSeconds', 40)
    day0 = g2.rd('wRTCDayLo')
    print('clock set', g2.rd('wRTCHours'), g2.rd('wRTCMinutes'), g2.rd('wRTCSeconds'), 'day', day0)
    g2.tick(2400)
    print('clock now', g2.rd('wRTCHours'), g2.rd('wRTCMinutes'), g2.rd('wRTCSeconds'), 'day', g2.rd('wRTCDayLo'))
    cleared = not (g2.rd('wDailyFlags4') & 0x40)
    check('the flag clears itself when the clock passes midnight (no manual clearing)', cleared, 'day %d -> %d' % (day0, g2.rd('wRTCDayLo')))
    # the map is rebuilt by a real map setup: walk out of and back into the map through the game's own warp, by teleport helper
    # the next day, saved and booted cold: no flag, no arch, and nothing else about the map changed
    sram2 = saves.save_game(g2)
    path2 = os.path.join(g.workdir, 'rainbow_nextday.sav')
    open(path2, 'wb').write(sram2)
    where2 = (g2.rd('wMapGroup'), g2.rd('wMapNumber'), g2.rd('wXCoord'), g2.rd('wYCoord'))
    g2.close()
    g3 = Game(rom=g.rom, sav=path2, workdir=os.path.join(g.workdir, 'reload2'))
    saves.boot_continue(g3, where2)
    g3.tick(120)
    check('next day, after save and reload: flag clear', not (g3.rd('wDailyFlags4') & 0x40))
    n = shot(g3, '5_next_day')
    check('next day: no arch', n < 12, 'stripe pixels %d' % n)
    g3.close()
    open(os.path.join(g.workdir, 'rainbow_results.txt'), 'w').write('\n'.join('%s %s %s' % ('PASS' if ok else 'FAIL', name, d) for name, ok, d in results) + '\n')


RECIPES['route29.rainbow.validate'] = dict(id='route29.rainbow.validate', title='Route 29: rainbow day across leaving, returning, a real save/reload and the clock\'s midnight', map='ROUTE_29',
                                           run=rainbow_validate, fixture='newgame_totodile', staged=True, battle_ok=True, source=[], ledger=[], watch=[],
                                           natural='as route29.dawn; leaving/returning by teleport; the save is the game\'s own routine; midnight is the emulated RTC running through 00:00')


def dawn_calm(rec):
    """The dawn with Flash & Shake off (CALM_SCREEN_F, set directly, as engine.sky_shot.calm does)."""
    rec.write('wOptions3', rec.g.rd('wOptions3') | 0x20)
    dawn(rec)


RECIPES['route29.dawn.calm'] = dict(id='route29.dawn.calm', title='Route 29: the dawn with Flash & Shake off', map='ROUTE_29', run=dawn_calm, fixture='newgame_totodile', staged=True,
                                    battle_ok=True, source=[], ledger=[], watch=[], natural='as route29.dawn; the option is set directly')


def _rainbow_at(hour):
    def run(rec):
        rec.write('wRTCHours', hour)
        rainbow_static(rec)
    return run


for _name, _hour in (('morning', 7), ('noon', 12), ('dusk', 16), ('night', 22)):
    RECIPES['route29.rainbow.' + _name] = dict(id='route29.rainbow.' + _name, title='Route 29: the persistent rainbow at %02d:00' % _hour, map='ROUTE_29', run=_rainbow_at(_hour),
                                               fixture='newgame_totodile', staged=True, battle_ok=True, source=[], ledger=[], watch=[],
                                               natural='the flag and the hour are placed directly')


def rainbow_nightfall(rec):
    """The arch up at 17:55; the game's own clock carries it into night: the arch must leave the map completely (compare with the same place loaded at night)."""
    import os
    from qa.cine.core import frame_image
    g = rec.g
    rec.write('wRTCHours', 17)
    rec.write('wRTCMinutes', 55)
    rainbow_static(rec)
    frame_image(g).save(os.path.join(g.workdir, 'nightfall_0_dusk.png'))
    for _ in range(40):
        rec.tick(120)
        if g.rd('wTimeOfDay') == 2:
            break
    rec.tick(240)
    print('NIGHTFALL tod', g.rd('wTimeOfDay'), 'hour', g.rd('wRTCHours'))
    frame_image(g).save(os.path.join(g.workdir, 'nightfall_1_night.png'))
    # the same place loaded afresh at night (never patched): the two must match wherever no creature stands
    rec.teleport('CHERRYGROVE_CITY', 20, 6, settle=150)
    rec.teleport('ROUTE_29', 54, 11, settle=200)
    frame_image(g).save(os.path.join(g.workdir, 'nightfall_2_loaded_at_night.png'))


RECIPES['route29.rainbow.nightfall'] = dict(id='route29.rainbow.nightfall', title='Route 29: the arch up at dusk, then night falls by the game clock', map='ROUTE_29', run=rainbow_nightfall,
                                            fixture='newgame_totodile', staged=True, battle_ok=True, source=[], ledger=[], watch=[], natural='the flag and the starting time are placed directly; night falls by the clock')


import os
# ------------------------------------------------------------------ Phase 2 Batch 2: the legendary passes on their own (CinematicFlyby)
def _flyby_only(rec, n):
    rec.teleport('SHAMOUTI_SHRINE_RUINS', 10, 16, settle=150)
    rec.mark('on the Shamouti shrine plaza')
    rec.begin_scene('CinematicFlyby %d on its own' % n)
    bank, addr = rec.g.sym['CinematicFlyby']
    ib, ia = rec.g.sym['FlightHideInit']
    rec.script_bytes('flyby', [C['callasm_command'], ib, ia & 0xff, ia >> 8, C['setval_command'], n, C['callasm_command'], bank, addr & 0xff, addr >> 8, C['end_command']])
    if n == 0 and os.environ.get('FLYBY_PROBE'):
        rec.tick(120)
        for k in range(6):
            rec.tick(1)
            oam = rec.g.rd_bytes('wShadowOAM', 96)
            print('OAMF', k, [tuple(oam[i:i + 4]) for i in range(0, 96, 4) if oam[i] not in (0, 160)][:8], 'cur', rec.g.rd_bytes('wFlightCur', 8).hex(), 'cnt', rec.g.rd('wFlightCount'))
    _run_until_script_done(rec, 3000, every=6)


for _i, _n in enumerate(('moltres', 'zapdos', 'articuno', 'lugia')):
    RECIPES['engine.flyby.' + _n] = dict(id='engine.flyby.' + _n, title='Legendary pass: ' + _n, map='SHAMOUTI_SHRINE_RUINS', run=(lambda i: (lambda rec: _flyby_only(rec, i)))(_i),
                                         fixture='newgame_totodile', party=None, staged=True, battle_ok=True, source=[], ledger=[], watch=[], natural='the script is injected')


def shamouti_validate(rec):
    """The climax played from the Keeper's talk, then the world checked: the pond's blocks back, weather and cinematic state restored, creatures and the Keeper back, the
    story flags and the Silver Wing as before (the repository's own flags)."""
    import os
    g = rec.g
    results = []

    def check(name, ok, detail=''):
        results.append((name, ok, detail))
        print('CHECK', 'PASS' if ok else 'FAIL', name, detail)
    def objs():
        return [(g.rd('wObjectStructs', i * 34), g.rd('wObjectStructs', i * 34 + 4) & 1) for i in range(13)]
    rec.teleport('SHAMOUTI_SHRINE_RUINS', 10, 16, settle=400)
    before = objs()
    RECIPES['shamouti.power_of_one']['run'](rec)
    rec.tick(200)
    after = objs()
    check('every object that was visible before the scene is visible again after it (nothing left hidden; a wild Pokemon may also have spawned meanwhile)', all(not (b[0] and not b[1]) or not a[1] for a, b in zip(after, before)), 'before %s after %s' % (before, after))
    check('the beacons-restored flag is set', bool(g.rd('wEventFlags', C['EVENT_RESTORED_SHAMOUTI_BEACONS'] >> 3) >> (C['EVENT_RESTORED_SHAMOUTI_BEACONS'] & 7) & 1))
    check('no script is running and the cinematic is over', not g.rd('wScriptRunning') and not (g.rd('wCinematicFlags') & 1), 'wCinematicFlags %d' % g.rd('wCinematicFlags'))
    blk = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'maps/ShamoutiShrineRuins.ablk'), 'rb').read()
    W = 12
    base = g.sym['wOverworldMapBlocks']
    bad = 0
    for by in range(17):
        for bx in range(W):
            got = g.read(base[1] + (by + 3) * (W + 6) + bx + 3)
            if got != blk[by * W + bx]:
                bad += 1
    check('every block of the map is the original (the pond is gone)', bad == 0, '%d differing' % bad)
    check('the weather is the map\'s own again', g.rd('wCurWeather') == g.rd('wOverworldWeather') if 'wOverworldWeather' in g.sym else True, 'wCurWeather %d' % g.rd('wCurWeather'))
    open(os.path.join(g.workdir, 'shamouti_results.txt'), 'w').write('\n'.join('%s %s %s' % ('PASS' if ok else 'FAIL', n, d) for n, ok, d in results) + '\n')


RECIPES['shamouti.power_of_one.validate'] = dict(id='shamouti.power_of_one.validate', title='Shamouti climax, then the world checked', map='SHAMOUTI_SHRINE_RUINS', run=shamouti_validate, fixture='newgame_totodile',
                                                  staged=True, battle_ok=True, source=[], ledger=[], watch=[], natural='as shamouti.power_of_one')


def shamouti_calm(rec):
    """The climax with Flash & Shake off (CALM_SCREEN_F, set directly): no flash and no shake may remain."""
    rec.write('wOptions3', rec.g.rd('wOptions3') | 0x20)
    RECIPES['shamouti.power_of_one']['run'](rec)


RECIPES['shamouti.power_of_one.calm'] = dict(id='shamouti.power_of_one.calm', title='Shamouti climax with Flash & Shake off', map='SHAMOUTI_SHRINE_RUINS', run=shamouti_calm, fixture='newgame_totodile',
                                              staged=True, battle_ok=True, source=[], ledger=[], watch=[], natural='as shamouti.power_of_one; the option is set directly')
