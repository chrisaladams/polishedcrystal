"""Optional ROM-symbol probes for population admission and frame costs."""
from collections import Counter

from .budget import oam_budget
from .wildpop import identity, n_slots, object_for


class WildProfile:
    # Branch joins for old ROMs and individual decisions for instrumented ROMs.
    decisions = {
        'TrySpawnWildMon.cooldown': 'step.cooldown',
        'TrySpawnWildMon.roll_rejected': 'spawn.encounter_roll',
        'TrySpawnWildMon.cap_rejected': 'spawn.habitat_target',
        'TrySpawnWildMon.slot_rejected': 'spawn.no_graphical_slot',
        'TrySpawnWildMon.search_rejected': 'spawn.no_candidate',
        'FindWildMonSpot.candidate': 'candidate.examined',
        'FindWildMonSpot.edge_candidate': 'candidate.habitat_examined',
        'FindWildMonSpot.edge_empty': 'candidate.habitat_pool_empty',
        'CheckWildMonSpot.bounds_rejected': 'candidate.map_edge',
        'CheckWildMonSpot.screen_rejected': 'candidate.in_view',
        'CheckWildMonSpot.path_rejected': 'candidate.unreachable',
        'CheckWildMonSpot.terrain_rejected': 'candidate.wrong_terrain',
        'CheckWildMonSpot.preference_rejected': 'candidate.habitat_preference',
        'CheckWildMonSpot.space_rejected': 'candidate.narrow_ground',
        'CheckWildMonSpot.object_rejected': 'candidate.occupied',
        'CheckWildMonSpot.door_rejected': 'candidate.door',
        'CheckWildMonSpot.scene_rejected': 'candidate.scene',
        'CheckWildMonRoom.row_rejected': 'admission.row',
        'CheckWildMonRoom.neighbor_rejected': 'admission.adjacent_object',
        'CheckWildMonRoom.spacing_rejected': 'admission.active_spacing',
        'CheckDormantWildMonRoom.crowded': 'candidate.dormant_spacing',
        'TryActivateDormantWildMon.slots_full': 'activation.graphical_slots_full',
        'TryActivateDormantWildMon.no_local_resident': 'activation.no_ready_resident',
        'TryActivateDormantWildMon.record_in_view': 'activation.record_in_view',
        'CanActivateWildMon.no': 'activation.busy_object_budget',
        'CheckWildGraphicalRoom.no': 'activation.graphical_budget',
        'CanActivateWildMon.palette_rejected': 'activation.palette_reserve',
        'CanShareDormantWildPalette.palette_shared': 'activation.palette_shared',
        'ActivateWildMon.failed': 'activation.object_allocator',
        'CheckWildMonMotionRow.blocked': 'movement.row',
        'TrySpawnWildMon.place': 'spawn.placed',
        'TrySpawnWildMon.no_room': 'spawn.cap_or_slot_path',
        'CheckWildMonRoom.crowded': 'admission.crowded_all',
    }

    def __init__(self, g, presence, *, every_frame=False):
        self.g, self.presence = g, presence
        self.reset()
        # PyBoy allows a single handler per ROM address.
        addresses = {g.sym['TrySpawnWildMon.place']}
        if 'CanActivateWildMon.palette_rejected' not in g.sym and 'CanActivateWildMon.done' in g.sym:
            g.hook('CanActivateWildMon.done', self._old_palette_gate)
        for sym, reason in self.decisions.items():
            if sym in g.sym and g.sym[sym] not in addresses:
                g.hook(sym, lambda _, key=reason: self._event(key))
                addresses.add(g.sym[sym])
        g.hook('ComputeWildMonReach', lambda _: self._begin('reach'))
        if 'BuildWildHabitatPool.ready' in g.sym:
            g.hook('BuildWildHabitatPool.ready', self._habitat_pool_ready)
        if 'ComputeWildMonReach.finished' in g.sym:
            g.hook('ComputeWildMonReach.finished', lambda _: self._end('reach'))
        g.hook('RunMapSetupScript', lambda _: self._begin('map_setup'))
        if 'EnterMap.dontresetpoison' in g.sym:
            g.hook('EnterMap.dontresetpoison', lambda _: self._end('map_setup'))
        g.hook('WildMonEncounter', self._contact)
        g.hook('UpdatePlayerCoords', self._step)
        g.hook('StartBattle', self._battle)
        if every_frame:
            g.frame_hooks.append(self._frame)

    def reset(self):
        self.events = Counter()
        self.habitat_pool = Counter()
        self.timings = {}
        self.started = {}
        self.oam = Counter()
        self.hardware_oam = Counter()
        self.contact_frames = set()
        self.battle_residents = Counter()
        self.first_scanline_pressure = None

    def _event(self, key):
        if self.presence.enabled:
            self.events[key] += 1

    def _habitat_pool_ready(self, _):
        if self.presence.enabled:
            self.habitat_pool[self.g.reg.A] += 1

    def _old_palette_gate(self, _):
        if self.g.reg.C >= self.g.reg.E:
            self._event('activation.palette_reserve')

    def _begin(self, key):
        if self.presence.enabled:
            self.events[key + '.calls'] += 1
            self.started[key] = self.g.frame, self.g.rd('hVBlankCounter')

    def _end(self, key):
        entry = self.started.pop(key, None)
        if self.presence.enabled and entry is not None:
            frame, counter = entry
            self.timings.setdefault(key, []).append((self.g.frame - frame,
                                                     (self.g.rd('hVBlankCounter') - counter) & 255))

    def _step(self, _):
        if not self.g.rd('wScriptRunning'):
            self._event('travel.completed_steps')

    def _battle(self, _):
        g = self.g
        if not self.presence.enabled or not g.rd('wPartyCount') or g.rd('wOtherTrainerClass'):
            return
        self._event('encounter.wild_battle_started')
        slot = g.rd('wWildMonBattling') - 1
        if not 0 <= slot < n_slots(g):
            return
        obj = object_for(g, slot)
        if obj is None:
            return
        group, number = g.rd('wMapGroup'), g.rd('wMapNumber')
        dx = dy = 0
        if 'wWildActiveOrigins' in g.sym:
            group, number, dx, dy = (g.rd('wWildActiveOrigins', 4 * slot + i) for i in range(4))
        home = ((g.read(obj + 0x14, 1) - dx) & 255, (g.read(obj + 0x15, 1) - dy) & 255)
        self.battle_residents[group, number, identity(g, slot), home] += 1

    def _contact(self, _):
        if self.presence.enabled:
            self.contact_frames.add(self.g.frame)

    def _frame(self, g):
        if self.presence.enabled and g.rd('wMapStatus') == 2 and not g.rd('wBattleMode') and not g.rd('wScriptRunning'):
            budget = oam_budget(g)
            self.oam[budget] += 1
            if g.mem[0xff40] & 0x82 == 0x82:
                self.hardware_oam[oam_budget(g, hardware=True)] += 1
            if budget[1] > 10 and self.first_scanline_pressure is None:
                self.first_scanline_pressure = {
                    'x': g.rd('wXCoord'), 'y': g.rd('wYCoord'),
                    'weather': g.rd('wCurWeather'), 'dma_blocked': bool(g.rd('hOAMUpdate')),
                    'hardware_budget': oam_budget(g, hardware=True),
                    'oam_xy': [[g.rd('wShadowOAM', 4 * i), g.rd('wShadowOAM', 4 * i + 1)]
                               for i in range(40)],
                }

    @staticmethod
    def _oam_summary(samples):
        return {'samples': sum(samples.values()), 'peak_sprites': max((p[0] for p in samples), default=0),
                'peak_scanline': max((p[1] for p in samples), default=0),
                'over_scanline': sum(n for p, n in samples.items() if p[1] > 10)}

    def result(self):
        events = dict(self.events)
        events['spawn.placed'] = self.presence.counts['exploration_spawn_events']
        return {
            'decisions': events,
            'habitat_pool_sizes': dict(self.habitat_pool),
            'wild_contact_dispatches': len(self.contact_frames),
            'battle_resident_keys': len(self.battle_residents),
            'most_battle_repetitions_for_one_key': max(self.battle_residents.values(), default=0),
            'timing': {key: {'samples': len(values),
                             'mean_emulated_frames': round(sum(t[0] for t in values) / len(values), 2),
                             'peak_emulated_frames': max(t[0] for t in values),
                             'peak_vblanks': max(t[1] for t in values)}
                       for key, values in self.timings.items()},
            'oam_frames': {**self._oam_summary(self.oam), 'first_pressure': self.first_scanline_pressure},
            'dma_oam_frames': self._oam_summary(self.hardware_oam),
        }
