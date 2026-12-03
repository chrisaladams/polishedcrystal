; Visible wild Pokémon use the normal encounter tables and movement engine.
; Graphical objects are loaded under cover during map setup or outside the
; viewport. Off-screen residents can release their objects and be reused.

DEF WILD_MON_PREFILL       EQU 5 ; graphics are still subject to the live budget
; sides of a tile with a wall along them
	const_def
	const EDGE_RIGHT_F
	const EDGE_LEFT_F
	const EDGE_UP_F
	const EDGE_DOWN_F
DEF EDGE_RIGHT EQU 1 << EDGE_RIGHT_F
DEF EDGE_LEFT  EQU 1 << EDGE_LEFT_F
DEF EDGE_UP    EQU 1 << EDGE_UP_F
DEF EDGE_DOWN  EQU 1 << EDGE_DOWN_F

DEF WILD_MON_SPOT_TRIES    EQU 20 ; places tried for each one
DEF WILD_EDGE_TRIES        EQU 14
DEF WILD_EDGE_STRICT_TRIES EQU 10
; Two overlapping wild bodies reserve the other six scanline entries for
; the player, follower, approaching NPCs and field effects.
DEF WILD_ROW_RESIDENT_LIMIT EQU 2
; OAM entries the objects within a tile of a row may already put on its scanlines before one more is admitted
; (WILD_ROW_LIMIT = three 16x16 bodies; a body standing in tall grass counts four: its grass effect overlaps it)
DEF WILD_ROW_ENTRIES EQU WILD_ROW_LIMIT * 2
DEF WILD_MON_FLEE_DISTANCE EQU 4 ; how close you get before one runs (Repel)

DEF WILD_MON_USUAL_MAX    EQU 3 ; more than this only while the screen isn't busy
DEF WILD_HONEY_DURATION EQU 12 ; completed player steps

; TrySpawnWildMon modes
DEF SPAWN_NO_CHANCE EQU 1 ; without the encounter chance
DEF SPAWN_ANYWHERE  EQU 2 ; anywhere near you, not just past the edge of the screen
DEF SPAWN_KEEP_REACH EQU 4 ; keep the reachable-tile window for the next try (on arrival: nothing moves between them)
DEF WILD_REACH_SHORE EQU 2 ; land and water in the same reach window

SpawnWildMons::
; Map setup command: the wild Pokemon you can see when you arrive.
	ldh a, [hMapEntryMethod]
	cp MAPSETUP_CONNECTION
	jr z, .connection
	call ClearWildMons
	call CheckVisibleWildMons
	ret nc
	call UpdateWildMonRepelLevel
	ld c, 8
.loop
	push bc
	ld a, SPAWN_ANYWHERE | SPAWN_NO_CHANCE | SPAWN_KEEP_REACH
	call TrySpawnWildMon
	call CountWildMons
	ld d, a
	pop bc
	ld a, d
	and a
	jr z, .next
	ld a, [wWildMonCap]
	cp d
	jr nz, .try_target
	ld a, [wWildShoreTarget]
	and a
	jr z, .done
.try_target
	ld a, d
	cp WILD_MON_PREFILL
	jr nc, .done
.next
	dec c
	jr nz, .loop
.done
	xor a
	ld [wWildReachFresh], a
	ld a, WILD_WAIT_NO_PLACE
	ld [wWildSpawnWait], a
	ret

.connection
	; The existing actors were rebased during object reassociation. Let the
	; new map fill in gradually as the player explores it.
	xor a
	ld [wWildMonCap], a
	ld [wWildShoreValid], a
	ld [wWildShoreTarget], a
	ld [wWildReachFresh], a
	ld [wWildMonBumped], a
	ld [wWildHoneySteps], a
	ld a, WILD_WAIT_NO_PLACE
	ld [wWildSpawnWait], a
	ret

WildMonStep::
; Called at each step instead of RandomEncounter. Return carry if the wild
; Pokemon you can see take the place of random battles here.
	xor a
	ld [wWildMonBumped], a ; (a bump is handled at once; never keep a stale one)
	call CheckVisibleWildMons
	ret nc
	ld hl, wPlayerStepFlags
	bit PLAYERSTEP_STOP_F, [hl]
	jr z, .done
	ld hl, wWildHoneySteps
	ld a, [hl]
	and a
	jr z, .no_honey
	dec [hl]
.no_honey
	call UpdateWildMonRepelLevel
	call TryActivateDormantWildMon
	jr c, .done
	xor a ; with the encounter chance, outside the viewport
	call TrySpawnWildMon
.done
	scf
	ret

CheckVisibleWildMons:
; Return carry if wild Pokemon you can see take the place of random battles
; here: the map has wild Pokemon, and they aren't turned off.
	ld hl, wStatusFlags
	bit STATUSFLAGS_NO_WILD_ENCOUNTERS_F, [hl]
	jr nz, .no
	ld hl, wStatusFlags2
	bit STATUSFLAGS2_BUG_CONTEST_TIMER_F, [hl]
	jr nz, .yes
	; without the Silph Scope, the Pokemon Tower's ghosts can't be told apart
	; (as in ChooseWildEncounter)
	ld a, [wMapGroup]
	cp GROUP_SOUL_HOUSE_B1F
	jr nz, .not_ghost
	ld a, [wMapNumber]
	cp MAP_SOUL_HOUSE_B1F
	jr c, .not_ghost
	cp MAP_ROUTE_16_WEST
	jr z, .not_ghost
	ld a, [wCurKeyItem]
	push af
	ld a, SILPHSCOPE2
	ld [wCurKeyItem], a
	call CheckKeyItem
	pop bc
	ld a, b
	ld [wCurKeyItem], a
	jr nc, .no
.not_ghost
	farjp MapHasWildMons ; carry if it has some

.yes
	scf
	ret

.no
	and a
	ret

ClearWildMons:
; Take away every wild Pokemon you can see, and any object struct left over
; for one (from a saved game, say).
	ld bc, wObjectStructs + OBJECT_LENGTH
	ld a, NUM_OBJECT_STRUCTS - 1
.loop
	push af
	ld hl, OBJECT_MAP_OBJECT_INDEX
	add hl, bc
	ld a, [hl]
	sub FIRST_WILD_OBJECT
	cp NUM_WILD_MONS
	jr nc, .next
	farcall DeleteMapObject
.next
	ld hl, OBJECT_LENGTH
	add hl, bc
	ld b, h
	ld c, l
	pop af
	dec a
	jr nz, .loop

	ld hl, wWildMapObjects
	ld bc, NUM_WILD_MONS * MAPOBJECT_LENGTH
	xor a
	rst ByteFill
	ld hl, wWildMapObjects + MAPOBJECT_OBJECT_STRUCT_ID
	ld bc, MAPOBJECT_LENGTH
	ld a, NUM_WILD_MONS
.unassociate
	ld [hl], UNASSOCIATED_MAPOBJECT
	add hl, bc
	dec a
	jr nz, .unassociate

	call ClearWildResidents
	xor a
	ld [wWildMonBattling], a
	ld [wWildMonBumped], a
	ld [wWildMonForcedShiny], a
	ld [wWildMonCap], a ; (worked out at the first spawn)
	ld [wWildShoreValid], a
	ld [wWildShoreTarget], a
	ld [wWildReachFresh], a
	ld [wWildSpawnWait], a
	ld [wWildHoneySteps], a
	ret

GetWildMonSlot:
; hl = the wWildMons entry of wild Pokemon a. Preserves bc and de.
	push bc
	ld hl, wWildMons
	ld bc, WILDMON_LENGTH
	rst AddNTimes
	pop bc
	ret

CountWildMons:
; a = how many wild Pokémon currently own graphical slots.
	ld a, BANK(wWildMons)
	call StackCallInWRAMBankA

	ld hl, wWildMons
	ld de, WILDMON_LENGTH
	lb bc, 0, NUM_WILD_MONS
.loop
	ld a, [hl]
	and a
	jr z, .next
	inc b
.next
	add hl, de
	dec c
	jr nz, .loop
	ld a, b
	ret

CountVisibleObjects:
; a = how many objects are on screen (the player included).
	ld hl, wObjectStructs
	ld de, OBJECT_LENGTH
	lb bc, 0, NUM_OBJECT_STRUCTS
.loop
	push hl
	ld a, [hl] ; OBJECT_SPRITE
	and a
	jr z, .next
	assert OBJECT_FLAGS2 == OBJECT_FLAGS1 + 1
	push de
	ld de, OBJECT_FLAGS1
	add hl, de
	pop de
	bit INVISIBLE_F, [hl]
	jr nz, .next
	inc hl
	bit OFF_SCREEN_F, [hl]
	jr nz, .next
	inc b
.next
	pop hl
	add hl, de
	dec c
	jr nz, .loop
	ld a, b
	ret

UpdateWildMonRepelLevel:
; While a Repel works, the wild Pokemon below the lead's level run from you.
	ld a, [wRepelEffect]
	and a
	jr z, .done
	farcall SetBattlerLevel ; c = the lead's level
	ld a, c
.done
	ld [wWildMonRepelLevel], a
	ret

RemoveWildMon:
; Take away wild Pokemon a.
	push af
	add FIRST_WILD_OBJECT
	call ApplyDeletionToMapObject
	pop af
	push af
	add FIRST_WILD_OBJECT
	call GetMapObject
	ld hl, MAPOBJECT_SPRITE
	add hl, bc
	xor a
	ld [hli], a ; no sprite
	dec a
	ld [hl], a ; y = -1
	pop af
	call GetWildMonSlot
	ld a, BANK(wWildMons)
	call StackCallInWRAMBankA
	ld [hl], 0 ; no species
	ret

TrySpawnWildMon:
	; At most one new actor per completed step. Failed places cool down
	; without banking an encounter for a later burst.
	ld b, a
	and a
	jr nz, .attempt
	ld a, [wWildSpawnWait]
	and a
	jr z, .attempt
.cooldown
	dec a
	ld [wWildSpawnWait], a
	ret

.attempt
	ld a, b
	ld [wWildMonSpawnMode], a
	call .Try
	; what was chosen is kept with it: leave no battle set up (as
	; TryWildEncounter does when there's no battle)
	ld a, [wWildMonSpawnMode]
	and SPAWN_KEEP_REACH
	jr nz, .keep_reach
	xor a
	ld [wWildReachFresh], a
.keep_reach
	xor a ; BATTLETYPE_NORMAL
	ld [wWildSpawnKind], a
	ld [wBattleType], a
	ld [wTempWildMonSpecies], a
	ld [wWildMonForm], a
.done
	ret

.Try:
	call FindFreeWildSlot
	jr nc, .got_slot
.slot_rejected
	ld a, [wWildMonSpawnMode]
	and a
	ret nz
	call .IfFull
	ret c ; a special resident was prepared
	ld a, [wWildSpawnWait]
	and a
	ret nz ; a special's placement already used this step's budget
	jr .choose

.IfFull:
	farcall TryRoamerSpawn
	jr z, .special
	call TrySightingWhenFull
	jr nz, .not_placed
.special
	call IsSameRoamerOut
	jr z, .not_placed
	ld a, HABITAT_FLOOR
	ld [wWildMonSpawnHabitat], a
	xor a ; WILDCLASS_LAND
	ld [wWildSpawnClass], a
	ld [wWildSpawnKind], a
	ld a, WILD_WAIT_NO_PLACE
	ld [wWildSpawnWait], a
	call FindWildMonSpot
	ret nc
	call .place
	scf
	ret
.not_placed
	and a
	ret

.got_slot
	ld [wWildMonSpawnSlot], a
	ld a, [wWildMonSpawnMode]
	and SPAWN_ANYWHERE
	jr z, .choose
	call CountVisibleObjects
	add a
	add a
	call CheckWildGraphicalRoom
	ret nc
	call CanActivateWildMon
	ret nc
.choose
	call DecideWildMonKind
	ld a, [wWildMonSpawnMode]
	and SPAWN_NO_CHANCE
	call ChooseWildMon
	jp nz, .roll_rejected
	ld a, [wTempWildMonSpecies]
	and a
	jr z, .roll_rejected
	ld a, [wWildSpawnKind]
	and a
	jr nz, .check_roamer
	call GetPlayerStandingTile
	and a
	call z, ApplyTodaysSighting
.check_roamer
	call IsSameRoamerOut
	ret z
	call GetWildMonClass
	ld a, [wWildShoreTarget]
	and a
	call z, CountLocalWildMons ; shore selection already counted both habitats

	ld a, [wWildSpawnKind]
	and a
	jr nz, .shore_water
	call GetPlayerStandingTile
	cp WATER_TILE
	ld a, HABITAT_WATER
	jr z, .reached_habitat
	ld a, HABITAT_FLOOR
.reached_habitat
	ld [wWildMonSpawnHabitat], a
	call EnsureWildMonReach
	call UpdateWildMonCap
	ld b, a
	ld a, [wWildMonSpawnHabitat]
	cp HABITAT_WATER
	ld a, [wWildLandResidents]
	jr nz, .check_target
	ld a, [wWildWaterResidents]
	jr .check_target

.shore_water
	; Shore water has its own budget. Check its reach when searching for a spot.
	ld a, HABITAT_WATER
	ld [wWildMonSpawnHabitat], a
	ld a, [wWildShoreTarget]
	ld b, a
	ld a, [wWildWaterResidents]
.check_target
	cp b
	jr nc, .cap_rejected
	ld a, WILD_WAIT_AFTER_REACH
	ld [wWildSpawnWait], a
	call FindWildMonSpot
	jr c, .place
.search_rejected
	ld a, WILD_WAIT_NO_PLACE
	ld [wWildSpawnWait], a
	ret
.cap_rejected
	ld a, [wWildMonSpawnMode]
	and a
	ret nz
	ld a, WILD_WAIT_AFTER_REACH
	ld [wWildSpawnWait], a
	call FindFreeWildSlot
	ret c ; specials already had their full-screen chance
	jp .IfFull
.roll_rejected
	ret

.place
	; what it is
	push de
	ld hl, wWildWorkingMon
	ld a, [wTempWildMonSpecies]
	ld [hli], a ; species
	push hl
	call GetSpawnForm
	pop hl
	ld [hli], a ; form
	push hl
	call RollWildMonShininess
	pop hl
	ld [hli], a ; shininess
	ld a, [wCurPartyLevel]
	ld [hli], a ; level
	ld a, [wBattleType]
	ld [hli], a ; battle type
	ld a, [wWildMonSpawnHabitat]
	ld [hli], a ; habitat
	push hl
	call GetWildMonTraits
	pop hl
	ld [hli], a
	ld [hl], 0 ; alert
	pop de

	ld a, [wWildMonSpawnMode]
	and SPAWN_ANYWHERE
	jmp z, RememberNewWildMon
	push de
	call SetWildMonOrigin
	ld a, [wWildMonSpawnSlot]
	call StoreWorkingWildMon
	pop de
	jmp ActivateWildMon

IsSameRoamerOut:
	ld a, [wBattleType]
	cp BATTLETYPE_ROAMING
	jr nz, .no
	ld a, [wTempWildMonSpecies]
	jmp IsSpeciesOut

.no
	or 1
	ret

ChooseWildMon:
; Choose a wild Pokemon as a random encounter would be (if a is nonzero,
; without the encounter chance). Return z with it in wTempWildMonSpecies,
; wWildMonForm, wCurPartyLevel and wBattleType.
	ld hl, wStatusFlags2
	bit STATUSFLAGS2_BUG_CONTEST_TIMER_F, [hl]
	jr nz, .bug_contest
	farjp TryWildSpawn

.bug_contest
	and a
	jr nz, .contest_mon
	farcall TryWildEncounter_BugContest ; carry if one
	jr nc, .none
.contest_mon
	farcall ChooseBugContestMon
	xor a ; BATTLETYPE_NORMAL (the contest's battle script sets its own)
	ld [wBattleType], a
	ret ; z

.none
	or 1
	ret

GetSpawnForm:
; a = the form the chosen Pokemon has (as LoadEnemyWildmon would choose it).
	ld a, [wTempEnemyMonSpecies]
	push af
	ld a, [wTempWildMonSpecies]
	ld [wTempEnemyMonSpecies], a
	farcall GenerateWildForm
	pop af
	ld [wTempEnemyMonSpecies], a
	ld a, [wCurForm]
	ret

RollWildMonShininess:
; a = SHINY_MASK 1/4096 of the time, 3/4096 with the Shiny Charm (as
; GeneratePartyMonStats would), else 0.
	call Random
	and a
	jr nz, .not_shiny
	ld a, [wCurKeyItem]
	push af
	ld a, SHINY_CHARM
	ld [wCurKeyItem], a
	call CheckKeyItem
	pop bc
	ld a, b
	ld [wCurKeyItem], a
	ld b, SHINY_NUMERATOR
	jr nc, .got_odds
	ld b, CHARMED_SHINY_NUMERATOR
.got_odds
	call Random
	cp b
	jr nc, .not_shiny
	ld a, SHINY_MASK
	ret

.not_shiny
	xor a
	ret

FindWildMonSpot:
; Return carry and a free spot (x, y) in de for a new wild Pokemon near you.
	call EnsureWildMonReach
	ld a, [wWildMonSpawnMode]
	and SPAWN_ANYWHERE
	jr z, .edge
	lb bc, WILD_MON_SPOT_TRIES, 0
.covered_loop
	push bc
	ld a, b
	cp WILD_MON_SPOT_TRIES - WILD_STRICT_TRIES + 1
	call .SetStrict
	call .NearbySpot
	jr c, .got_spot
	ld a, b
	cp WILD_MON_SPOT_TRIES / 4 + 1
	jr c, .prefill_relaxed
	call WildMonTileMayBeVisible
	ccf
	jr .got_spot
.prefill_relaxed
	and a
.got_spot
.candidate
	call nc, CheckWildMonSpot
	pop bc
	jr nc, .found
	dec b
	jr nz, .covered_loop
	and a
	ret

.edge
	call BuildWildHabitatPool
	and a
	jr z, .edge_empty
	push af
	call RandomRange
	ld c, a
	pop af
	cp WILD_EDGE_TRIES
	jr c, .set_budget
	ld a, WILD_EDGE_TRIES
.set_budget
	ld b, a
.edge_loop
	push bc
	ld a, b
	cp WILD_EDGE_TRIES - WILD_EDGE_STRICT_TRIES + 1
	call .SetStrict
	ld a, c
	add LOW(wWildHabitatCandidates)
	ld l, a
	adc HIGH(wWildHabitatCandidates)
	sub l
	ld h, a
	ld a, BANK(wWildHabitatCandidates)
	call GetFarWRAMByte
	call .ReachOffset
	call .Offset
.edge_candidate
	call CheckWildMonSpot
	pop bc
	jr nc, .found
	inc c
	ld hl, wWildHabitatCount
	ld a, BANK(wWildHabitatCount)
	call GetFarWRAMByte
	cp c
	jr nz, .next_edge
	ld c, 0
.next_edge
	dec b
	jr nz, .edge_loop
	and a
	ret
.edge_empty
	ret

.SetStrict:
	sbc a
	inc a
	ld [wWildSpawnStrict], a
	ret

.found
	scf
	ret

.NearbySpot:
; On a covered entry, sample the reach queue directly for land and Surf.
; The shore queue mixes land and water, so sample water by position instead.
	ld a, [wWildSpawnKind]
	and a
	jr nz, .random
	ld hl, wWildMonReachWrite
	ld a, BANK(wWildMonReachWrite)
	call GetFarWRAMByte
	and a
	jr z, .random
	call RandomRange
	ld hl, wWildMonReachQueue
	assert LOW(wWildMonReachQueue) == 0
	ld l, a
	ld a, BANK(wWildMonReachQueue)
	call GetFarWRAMByte
	call .ReachOffset
	jr .near_player
.ReachOffset:
	ld e, -WILD_REACH_UP
.row
	sub WILD_REACH_WIDTH
	jr c, .column
	inc e
	jr .row
.column
	add WILD_REACH_WIDTH - WILD_REACH_LEFT
	ld d, a
	ret
.random
	call .RandomOffsets
.near_player
	ld a, d
	inc a
	cp 3
	jr nc, .Offset
	ld a, e
	inc a
	cp 3
	ret c ; too close
	jr .Offset

.Offset:
	ld a, [wPlayerMapX]
	add d
	ld d, a
	ld a, [wPlayerMapY]
	add e
	ld e, a
	and a
	ret

.RandomOffsets:
; Cover the near surroundings as well as the outer approach band.
	ld a, 14
	call RandomRange
	sub 6
	ld d, a
	ld a, 13
	call RandomRange
	sub 6
	ld e, a
	ret

BuildWildHabitatPool:
; The grid carries the collision class alongside reachability. Gather just
; ordinary tiles of the selected habitat, in interleaved spatial order.
	ld a, BANK(wWildMonReach)
	call StackCallInWRAMBankA
	ld a, [wWildMonSpawnHabitat]
	cp HABITAT_WATER
	ld c, WILD_REACH_LAND_HABITAT
	jr nz, .land
	ld c, WILD_REACH_WATER_HABITAT
.land
	ld hl, WildMonEdgeIndices
	ld de, wWildHabitatCandidates
	ld b, WILD_EDGE_COUNT
.tile
	ld a, [hli]
	push hl
	ld l, a
	ld h, HIGH(wWildMonReach)
	ld a, [hl]
	add a
	jr nc, .skip
	ld a, [hl]
	and c
	jr z, .skip
	ld a, l
	ld [de], a
	inc de
.skip
	pop hl
	dec b
	jr nz, .tile
	ld a, e
	sub LOW(wWildHabitatCandidates)
	ld [wWildHabitatCount], a
.ready
	ret

WildMonEdgeIndices:
; Interleave opposite sides and rows so successive candidates cover the rim.
; 31 is coprime to the 14 by 13 candidate rectangle.
FOR wild_i, 14 * 13
DEF wild_tile = wild_i * 31 % (14 * 13)
DEF wild_x = wild_tile % 14 - 6
DEF wild_y = wild_tile / 14 - 6
if wild_x < -4 || wild_x > 5 || wild_y < -4 || wild_y > 5
	db (wild_y + WILD_REACH_UP) * WILD_REACH_WIDTH + wild_x + WILD_REACH_LEFT
endc
PURGE wild_tile
PURGE wild_x
PURGE wild_y
ENDR
	assert @ - WildMonEdgeIndices == WILD_EDGE_COUNT

CheckWildMonSpot:
; Carry if a new wild Pokemon can't be put at (d, e). The cheap questions
; first: most of the places tried are walls or out of reach.
	call IsOutsideMap
	jr c, .bounds_rejected
	ld a, [wWildMonSpawnMode]
	and SPAWN_ANYWHERE
	call z, WildMonTileMayBeVisible
	jr c, .screen_rejected
	; Somewhere you can get to, including from land to a Surf entry.
	call IsWildMonSpotReached
	jr nc, .path_rejected
	push de
	call GetCoordTileCollision
	ld hl, wWildMonSpawnHabitat
	ld e, [hl]
	call IsWildMonTile
	ld c, a ; (the tile's collision)
	pop de
	jr nz, .terrain_rejected
	; (a land Pokemon's first tries hold out for grass: no need to look further
	; at plain ground then)
	ld a, [wWildSpawnStrict]
	and a
	jr z, .not_strict
	ld a, [wWildSpawnClass]
	assert WILDCLASS_LAND == 0
	and a
	jr nz, .not_strict
	ld a, c
	cp COLL_LONG_GRASS
	jr z, .not_strict
	cp COLL_TALL_GRASS
	jr nz, .preference_rejected
.not_strict
	; plain ground needs room around it: not a path squeezed between trees
	ld a, c
	cp COLL_FLOOR
	jr nz, .room_around
	call CountOpenNeighbors
	ld a, b
	cp WILD_OPEN_NEIGHBORS
	jr c, .space_rejected
.room_around
	call CheckWildMonObjects
	jr c, .object_rejected
	call CheckWildMonRoom
	ret c
	call CheckWildMonDoors
	jr c, .door_rejected
	call CheckWildMonCoordRoom
	jr c, .scene_rejected
	call CheckWildMonClassSpot
	jr c, .preference_rejected
	jmp CheckDormantWildMonRoom

.bounds_rejected
	ret
.screen_rejected
	ret
.path_rejected
	scf
	ret
.terrain_rejected
	scf
	ret
.preference_rejected
	scf
	ret
.space_rejected
	ret
.object_rejected
	ret
.door_rejected
	ret
.scene_rejected
	ret

CheckWildMonObjects:
	; nobody there, or coming there
	ldh a, [hMapObjectIndexBuffer]
	push af
	ld a, -1 ; not an object struct
	ldh [hMapObjectIndexBuffer], a
	push de
	farcall IsNPCAtCoord
	pop de
	pop bc
	ld a, b
	ldh [hMapObjectIndexBuffer], a
	ret c
	; no other object there yet (it may not be on screen)
	ld hl, wMapObjects + MAPOBJECT_LENGTH
	ld b, NUM_OBJECTS - 1
	call .CheckObjects
	ret c
	ld hl, wWildMapObjects
	ld b, NUM_WILD_MONS
.CheckObjects:
	push hl
	inc hl ; MAPOBJECT_SPRITE
	ld a, [hli]
	and a
	jr z, .next
	assert MAPOBJECT_Y_COORD == MAPOBJECT_SPRITE + 1
	ld a, [hli]
	cp e
	jr nz, .next
	assert MAPOBJECT_X_COORD == MAPOBJECT_Y_COORD + 1
	ld a, [hl]
	cp d
	jr nz, .next
	pop hl
.no
	scf
	ret

.next
	pop hl
	ld a, l
	add MAPOBJECT_LENGTH
	ld l, a
	adc h
	sub l
	ld h, a
	dec b
	jr nz, .CheckObjects
	and a
	ret

UpdateWildMonCap:
; wWildMonCap = how many wild Pokemon the room supports: one, and one more for
; each WILD_CAP_STEP tiles ComputeWildMonReach reached (at most NUM_WILD_MONS):
; the length of its queue is how many it reached.
	ld hl, wWildMonReachWrite
	ld a, BANK(wWildMonReachWrite)
	call GetFarWRAMByte
	ld e, a
	ld a, 1
.cap
	cp NUM_WILD_MONS
	jr nc, .done
	ld b, a
	ld a, e
	sub WILD_CAP_STEP
	jr c, .enough
	ld e, a
	ld a, b
	inc a
	jr .cap

.enough
	ld a, b
.done
	ld [wWildMonCap], a
	ret

WildMonStructIsLarge:
; Carry if the object struct at hl is a large actor, or a wild Pokemon whose species has native-size
; art: the species metadata decides, not LARGE_ACTOR_F (set only once its struct is allocated).
; Keeps hl, bc, de.
	push bc
	push de
	push hl
	farcall WildStructIsLarge
	pop hl
	pop de
	pop bc
	ret

CheckWildMonRoom:
; Carry if a new wild Pokemon at (d, e) would crowd someone: right beside
; anyone, near another wild Pokemon, or on a row of the screen with as many
; objects as the Game Boy has sprites for (10 to a line, 2 for each).
; Keeps de.
	; the row: objects on screen within a tile above or below
	ld hl, wObjectStructs
	lb bc, 0, 0 ; nearby actors and nearby wild actors
.row_loop
	ld a, [hl] ; OBJECT_SPRITE
	and a
	jr z, .row_next
	ld a, OBJECT_FLAGS1
	call .Field
	bit INVISIBLE_F, a
	jr nz, .row_next
	ld a, OBJECT_FLAGS2
	call .Field
	bit OFF_SCREEN_F, a
	jr nz, .row_next
	ld a, OBJECT_MAP_Y
	call .Field
	sub e
	call .Abs
	cp 2
	jr c, .near_row
	ld a, OBJECT_LAST_MAP_Y
	call .Field
	sub e
	call .Abs
	cp 2
	jr nc, .row_next
.near_row
	; entries this object puts on its scanlines (WILD_ROW_ENTRIES): two for a 16-pixel body, two more
	; for the grass effect drawn over the feet of one standing in tall grass
	inc b
	inc b
	call WildMonStructIsLarge
	jr nc, .row_not_large
	inc b
	inc b
	inc b ; a large actor spans up to five entries on a line
.row_not_large
	ld a, OBJECT_FLAGS2
	call .Field
	bit IN_GRASS_F, a
	jr z, .row_weighed
	inc b
	inc b
.row_weighed
	ld a, OBJECT_MAP_OBJECT_INDEX
	call .Field
	sub FIRST_WILD_OBJECT
	cp NUM_WILD_MONS
	jr nc, .row_next
	inc c
	ld a, c
	cp WILD_ROW_RESIDENT_LIMIT
	jr nc, .row_rejected
.row_next
	call .NextStruct
	jr nz, .row_loop
	ld a, b
	cp WILD_ROW_ENTRIES
	jr nc, .row_rejected
	; beside anyone (all objects, seen or not)
	ld hl, wObjectStructs
.beside_loop
	ld a, [hl]
	and a
	jr z, .beside_next
	ld a, OBJECT_MAP_X
	call .Field
	sub d
	call .Abs
	cp 2
	jr nc, .beside_next
	ld a, OBJECT_MAP_Y
	call .Field
	sub e
	call .Abs
	cp 2
	jr c, .neighbor_rejected
.beside_next
	call .NextStruct
	jr nz, .beside_loop
	; near another wild Pokemon
	ld hl, wWildMapObjects
	ld b, NUM_WILD_MONS
.wild_loop
	push hl
	inc hl ; MAPOBJECT_SPRITE
	ld a, [hli]
	and a
	jr z, .wild_next
	assert MAPOBJECT_Y_COORD == MAPOBJECT_SPRITE + 1
	ld a, [hli]
	sub e
	call .Abs
	cp WILD_APART
	jr nc, .wild_next
	assert MAPOBJECT_X_COORD == MAPOBJECT_Y_COORD + 1
	ld a, [hl]
	sub d
	call .Abs
	cp WILD_APART
	jr c, .spacing_rejected
.wild_next
	pop hl
	ld a, l
	add MAPOBJECT_LENGTH
	ld l, a
	adc h
	sub l
	ld h, a
	dec b
	jr nz, .wild_loop
	and a
	ret

.spacing_rejected
	pop hl
	scf
	ret
.row_rejected
	scf
	ret
.neighbor_rejected
	scf
	ret

.Field:
; a = the byte at offset a of the object struct at hl (keeps hl, bc, de).
	push hl
	add l
	ld l, a
	adc h
	sub l
	ld h, a
	ld a, [hl]
	pop hl
	ret

.Abs:
	bit 7, a
	ret z
	cpl
	inc a
	ret

.NextStruct:
; hl to the next object struct; nz unless that was the last one.
	ld a, OBJECT_LENGTH
	add l
	ld l, a
	adc h
	sub l
	ld h, a
	ld a, h
	cp HIGH(wObjectStructs + NUM_OBJECT_STRUCTS * OBJECT_LENGTH)
	ret nz
	ld a, l
	cp LOW(wObjectStructs + NUM_OBJECT_STRUCTS * OBJECT_LENGTH)
	ret

MACRO check_open_neighbor
; one more in b if the tile at (\1, \2) from (d, e) suits the habitat
	push bc
	push de
	ld a, d
	add \1
	ld d, a
	ld a, e
	add \2
	ld e, a
	call GetCoordTileCollision
	ld hl, wWildMonSpawnHabitat
	ld e, [hl]
	call IsWildMonTile
	pop de
	pop bc
	jr nz, .not_open\@
	inc b
.not_open\@
ENDM

CountOpenNeighbors:
; b = how many of the 8 tiles around (d, e) suit the habitat. Keeps de.
	ld b, 0
	check_open_neighbor -1, -1
	check_open_neighbor  0, -1
	check_open_neighbor  1, -1
	check_open_neighbor -1,  0
	check_open_neighbor  1,  0
	check_open_neighbor -1,  1
	check_open_neighbor  0,  1
	check_open_neighbor  1,  1
	ret

DecideWildMonKind:
; Shore surveys are advisory for up to two tiles of travel. The selected
; encounter still uses the unmodified rate and species table for its habitat.
	xor a
	ld [wWildSpawnKind], a
	call GetPlayerStandingTile
	and a
	jr z, .land
	; A previous shore survey is still reusable after returning to land, but
	; this step needs a fresh resident count for the surfing budget.
	jmp CountLocalWildMons
.land
	call SurveyWildShore
	and a
	ret z
	call CountLocalWildMons
	ld a, [wWildShoreTarget]
	ld b, a
	ld a, [wWildWaterResidents]
	cp b
	ret nc
	call Random
	cp 50 percent
	ret nc
	ld a, WILD_KIND_WATER
	ld [wWildSpawnKind], a
	ret

SurveyWildShore:
	ld a, [wWildShoreValid]
	and a
	jr z, .survey
	ld a, [wWildShoreX]
	ld hl, wPlayerMapX
	sub [hl]
	add 2
	cp 5
	jr nc, .survey
	ld a, [wWildShoreY]
	ld hl, wPlayerMapY
	sub [hl]
	add 2
	cp 5
	jr nc, .survey
	ld a, [wWildShoreTarget]
	ret
.survey
	ld a, [wPlayerMapX]
	ld [wWildShoreX], a
	ld a, [wPlayerMapY]
	ld [wWildShoreY], a
	ld a, TRUE
	ld [wWildShoreValid], a
	farcall MapHasWildWater
	ld a, 0
	jr nc, .save
	call CountWaterInWindow
	ld a, b
	cp WILD_WATER_MIN
	ld a, 0
	jr c, .save
	ld a, 2
.save
	ld [wWildShoreTarget], a
	ret

CountWaterInWindow:
; b = how many of the tiles on a grid (every other one) over the window around
; you are water. (wWildSpawnClass counts: it's set later.)
	xor a
	ld [wWildSpawnClass], a
	ld a, [wPlayerMapY]
	sub WILD_REACH_UP
	ld e, a
	ld c, (WILD_REACH_HEIGHT + 1) / 2
.row
	ld a, [wPlayerMapX]
	sub WILD_REACH_LEFT
	ld d, a
	ld b, (WILD_REACH_WIDTH + 1) / 2
.col
	push bc
	push de
	call IsOutsideMap
	jr c, .skip
	call GetCoordTileCollision
	cp COLL_WATER
	jr nz, .skip
	ld hl, wWildSpawnClass
	inc [hl]
.skip
	pop de
	pop bc
	inc d
	inc d
	dec b
	jr nz, .col
	inc e
	inc e
	dec c
	jr nz, .row
	ld a, [wWildSpawnClass]
	ld b, a
	ret

GetWildMonClass:
; wWildSpawnClass = the kind of place the chosen Pokemon lives in: the water, if
; it came from a water table (you're surfing, or WILD_KIND_WATER); the air for a
; Flying type; the shore for a Water type met on land; the rock for Rock and
; Ground types in a cave; else open land.
	ld a, [wWildSpawnKind]
	ld b, a
	call GetPlayerStandingTile
	or b
	ld a, WILDCLASS_AQUA
	jr nz, .got_class
	ld a, [wCurSpecies]
	push af
	ld a, [wCurForm]
	push af
	ld a, [wTempWildMonSpecies]
	ld [wCurSpecies], a
	ld a, [wWildMonForm]
	ld [wCurForm], a
	call GetBaseData
	pop af
	ld [wCurForm], a
	pop af
	ld [wCurSpecies], a
	ld a, [wBaseType1]
	ld b, a
	ld a, [wBaseType2]
	ld c, a
	ld a, FLYING
	cp b
	jr z, .flying
	cp c
	jr z, .flying
	ld a, WATER
	cp b
	jr z, .shore
	cp c
	jr z, .shore
	ld a, [wEnvironment]
	cp FIRST_DIGGABLE_ENV
	jr c, .land
	ld a, ROCK
	cp b
	jr z, .rocky
	cp c
	jr z, .rocky
	ld a, GROUND
	cp b
	jr z, .rocky
	cp c
	jr z, .rocky
.land
	ld a, WILDCLASS_LAND
	jr .got_class
.flying
	ld a, WILDCLASS_FLYING
	jr .got_class
.shore
	ld a, WILDCLASS_SHORE
	jr .got_class
.rocky
	ld a, WILDCLASS_ROCKY
.got_class
	ld [wWildSpawnClass], a
	ret

CheckWildMonClassSpot:
; Carry if (d, e) isn't the right place for the chosen Pokemon's kind (see
; WILDCLASS_*). Water Pokemon always want open water; the others hold out for
; their own place only while wWildSpawnStrict, then any ground they can walk
; on will do. Keeps de.
	ld a, [wWildSpawnClass]
	cp WILDCLASS_AQUA
	jr z, .open_water
	ld a, [wWildSpawnStrict]
	and a
	ret z ; (no carry)
	ld a, [wWildSpawnClass]
	assert WILDCLASS_LAND == 0
	and a
	jr z, .grass
	cp WILDCLASS_FLYING
	jr z, .air
	cp WILDCLASS_SHORE
	jr z, .by_water
	; rock: with a wall beside it, or one more tile out
	call CountWallsAround
	jr .want_some

.grass
	push de
	call GetCoordTileCollision
	pop de
	cp COLL_LONG_GRASS
	ret z ; (no carry)
	cp COLL_TALL_GRASS
	jr z, .fine
	scf
	ret

.fine
	and a
	ret

.air
	; near trees (or rocks, or a building), or in a clearing
	call CountWallsAround
	ld a, b
	and a
	jr nz, .fine
	call CountOpenNeighbors
	ld a, b
	cp WILD_OPEN_NEIGHBORS + 2
	jr nc, .fine
	scf
	ret

.by_water
	call CountWaterAround
.want_some
	ld a, b
	and a
	jr nz, .fine
	scf
	ret

.open_water
	; not a puddle: most of the tiles around it are water too
	call CountWaterAround
	ld a, b
	cp 8
	ret ; carry if fewer

MACRO scan_tile
; one more in b if the tile at (\1, \2) from (d, e) is one \3 says (z)
	push bc
	push de
	ld a, d
	add \1
	ld d, a
	ld a, e
	add \2
	ld e, a
	call GetCoordTileCollision
	call \3
	pop de
	pop bc
	jr nz, .not_there\@
	inc b
.not_there\@
ENDM

MACRO scan_around
; b = how many of the 12 tiles around (d, e) (the 8 beside it, and 2 out in
; each direction) \1 says (z)
	ld b, 0
	scan_tile -1, -1, \1
	scan_tile  0, -1, \1
	scan_tile  1, -1, \1
	scan_tile -1,  0, \1
	scan_tile  1,  0, \1
	scan_tile -1,  1, \1
	scan_tile  0,  1, \1
	scan_tile  1,  1, \1
	scan_tile  0, -2, \1
	scan_tile  0,  2, \1
	scan_tile -2,  0, \1
	scan_tile  2,  0, \1
ENDM

CheckWildMonDoors:
; Carry if (d, e) is on or beside a door, stairs, ladder or cave mouth, or on the
; edge of the map: the ways in and out stay clear. Keeps de.
	ld a, [wMapWidth]
	add a
	ld h, a
	ld a, d
	sub 4
	jp z, .blocked
	inc a
	cp h
	jp z, .blocked
	ld a, [wMapHeight]
	add a
	ld h, a
	ld a, e
	sub 4
	jp z, .blocked
	inc a
	cp h
	jp z, .blocked
	ld b, 0
	scan_tile  0,  0, WildIsDoor
	scan_tile  0, -1, WildIsDoor
	scan_tile  0,  1, WildIsDoor
	scan_tile -1,  0, WildIsDoor
	scan_tile  1,  0, WildIsDoor
	ld a, b
	and a
	ret z
.blocked
	scf
	ret

CountWallsAround:
	scan_around WildIsWall
	ret

CountWaterAround:
	scan_around WildIsWater
	ret

WildIsDoor:
; z if collision a is a warp: a hole, a door, stairs, a ladder, a cave mouth...
	cp $60
	jr c, .not_a_door
	cp $80
	jr nc, .not_a_door
	xor a
	ret

.not_a_door
	or 1
	ret

WildIsWater:
; z if collision a is water
	cp COLL_WATER
	ret

WildIsWall:
; z if collision a is neither water nor ground a land Pokemon walks on
	push af
	cp COLL_WATER
	jr z, .not_wall
	ld e, HABITAT_FLOOR
	call IsWildMonTile ; z if land
	jr z, .not_wall
	pop af
	xor a ; z
	ret

.not_wall
	pop af
	or 1 ; nz
	ret

CheckWildMonPath:
; Carry if (d, e) is walled off from you (see ComputeWildMonReach, which
; FindWildMonSpot does once for all its tries). Keeps de.
	push de
	call ComputeWildMonReach
	pop de
	call IsWildMonSpotReached
	ccf
	ret

EnsureWildMonReach:
; Reuse the current window on covered entry only if it used the same mode.
; Whether the player is standing on land or water is fixed across those tries.
	ld a, [wWildSpawnKind]
	inc a
	ld hl, wWildReachFresh
	cp [hl]
	ret z
	ld [hl], a
	; fall through

ComputeWildMonReach:
; Mark which tiles in the window around you (WILD_REACH_*) you can walk to
; and back without leaving it: over ordinary tiles of the Pokemon's kind
; (land or water), not across a wall along a tile's side (as at a cave's
; edges), and not through anyone standing in the way. Tiles with special
; movement (ice, currents, waterfalls, whirlpools, holes, warps, ledges)
; can't prove a path you can walk back, so they count as walls.
	ld a, [wPlayerMapX]
	ld [wWildReachPlayerX], a
	ld a, [wPlayerMapY]
	ld [wWildReachPlayerY], a
	ld a, [wMapWidth]
	add a
	ld [wWildReachMapWidth], a
	srl a
	add 6
	ld [wWildReachBlockRow], a
	ld a, [wMapHeight]
	add a
	ld [wWildReachMapHeight], a
	; Shore candidates can be reached by walking to water and using Surf.
	ld a, [wWildSpawnKind]
	and a
	ld a, WILD_REACH_SHORE
	jr nz, .got_kind_to_walk
	call GetPlayerStandingTile
	dec a ; cp WATER_TILE
	ld a, WATER_TILE
	jr z, .got_kind_to_walk
	assert LAND_TILE == 0
	xor a
.got_kind_to_walk
	ld [wWildReachKind], a
	ld a, BANK(wWildMonReach)
	call StackCallInWRAMBankA

.Function:
	ld a, [wWildReachKind]
	inc a
	ld hl, wWildReachTableKind
	cp [hl]
	jr z, .permissions_ready
	ld [hl], a
	call .ClassifyCollision
.permissions_ready

	; each tile: whether you could walk on it, and the walls along its sides
	ld hl, wWildMonReach
	ld a, [wWildReachPlayerY]
	sub 4 + WILD_REACH_UP
	ld e, a ; map y (from 0)
	ld c, WILD_REACH_HEIGHT
.row
	push bc
	ld a, [wWildReachMapHeight]
	ld b, a
	ld a, e
	cp b
	jr c, .in_map
	ld b, WILD_REACH_WIDTH
	xor a
.nothing
	ld [hli], a
	dec b
	jr nz, .nothing
	jmp .next_row

.in_map
	and 1
	add a
	ld [wWildReachHalf], a
	push de
	push hl
	; de = the block at the row's first column
	ld a, [wWildReachBlockRow]
	ld c, a
	ld b, 0
	ld hl, wOverworldMapBlocks + 3
	ld a, e
	srl a
	add 3 ; the border
.block_row
	add hl, bc
	dec a
	jr nz, .block_row
	ld a, [wWildReachPlayerX]
	sub 4 + WILD_REACH_LEFT
	ld c, a ; map x (from 0; may be "negative")
	sra a
	ld e, a
	add a
	sbc a
	ld d, a
	add hl, de
	ld d, h
	ld e, l
	pop hl
	ld b, WILD_REACH_WIDTH
.col
	ld a, [wWildReachMapWidth]
	cp c
	jr c, .off_map
	jr z, .off_map
	push hl
	ld a, [de] ; the block
	ld l, a
	ld h, 0
	add hl, hl
	add hl, hl
	ld a, [wWildReachHalf]
	bit 0, c
	jr z, .left_half
	inc a
.left_half
	add l
	ld l, a
	ld a, h
	add HIGH(wDecompressedCollisions)
	ld h, a
	assert LOW(wDecompressedCollisions) == 0
	ld a, BANK(wDecompressedCollisions)
	ldh [rWBK], a
	ld l, [hl] ; its collision
	ld a, BANK(wWildMonReach)
	ldh [rWBK], a
	ld h, HIGH(wWildReachPermissions)
	assert LOW(wWildReachPermissions) == 0
	ld a, [hl]
	pop hl
	ld [hli], a
	jr .next_col

.off_map
	xor a
	ld [hli], a
.next_col
	bit 0, c
	jr z, .same_block
	inc de
.same_block
	inc c
	dec b
	jr nz, .col
	pop de
.next_row
	pop bc
	inc e
	dec c
	jmp nz, .row

	; the window's own edges are walls too
	ld hl, wWildMonReach
	ld de, wWildMonReach + (WILD_REACH_HEIGHT - 1) * WILD_REACH_WIDTH
	ld b, WILD_REACH_WIDTH
.top_bottom
	set EDGE_UP_F, [hl]
	inc hl
	ld a, [de]
	or EDGE_DOWN
	ld [de], a
	inc de
	dec b
	jr nz, .top_bottom
	ld hl, wWildMonReach
	ld de, WILD_REACH_WIDTH
	ld b, WILD_REACH_HEIGHT
.sides
	set EDGE_LEFT_F, [hl]
	add hl, de
	dec hl
	set EDGE_RIGHT_F, [hl]
	inc hl
	dec b
	jr nz, .sides

	; nobody walks through people (where they stand now, and where they live)
	ld hl, wMapObjects + MAPOBJECT_LENGTH
	ld c, NUM_OBJECTS - 1
.map_object
	push hl
	ld a, c
	cp NUM_OBJECTS - FOLLOWER_OBJECT
	jr z, .next_map_object ; your follower walks with you
	push bc
	ld de, MAPOBJECT_SPRITE
	add hl, de
	ld a, BANK(wMapObjects)
	call GetFarWRAMByte
	and a
	jr z, .no_map_object
	inc hl
	assert MAPOBJECT_Y_COORD == MAPOBJECT_SPRITE + 1
	ld a, BANK(wMapObjects)
	call GetFarWRAMByte
	ld e, a
	inc hl
	assert MAPOBJECT_X_COORD == MAPOBJECT_Y_COORD + 1
	ld a, BANK(wMapObjects)
	call GetFarWRAMByte
	ld d, a
	call .Occupied
.no_map_object
	pop bc
.next_map_object
	pop hl
	ld de, MAPOBJECT_LENGTH
	add hl, de
	dec c
	jr nz, .map_object

	ld hl, wObjectStructs + OBJECT_LENGTH
	ld c, NUM_OBJECT_STRUCTS - 1
.object_struct
	push hl
	push bc
	ld de, OBJECT_SPRITE
	add hl, de
	ld a, BANK(wObjectStructs)
	call GetFarWRAMByte
	and a
	jr z, .no_struct
	pop bc
	pop hl
	push hl
	push bc
	ld de, OBJECT_MAP_OBJECT_INDEX
	add hl, de
	ld a, BANK(wObjectStructs)
	call GetFarWRAMByte
	cp FOLLOWER_OBJECT
	jr z, .no_struct
	cp FIRST_WILD_OBJECT
	jr nc, .no_struct ; (wild Pokemon move off)
	pop bc
	pop hl
	push hl
	push bc
	ld de, OBJECT_MAP_X
	add hl, de
	ld a, BANK(wObjectStructs)
	call GetFarWRAMByte
	ld d, a
	pop bc
	pop hl
	push hl
	push bc
	push de
	ld de, OBJECT_MAP_Y
	add hl, de
	ld a, BANK(wObjectStructs)
	call GetFarWRAMByte
	pop de
	ld e, a
	call .Occupied
.no_struct
	pop bc
	pop hl
	ld de, OBJECT_LENGTH
	add hl, de
	dec c
	jr nz, .object_struct

	; walk out from you
	ld a, WILD_REACH_UP * WILD_REACH_WIDTH + WILD_REACH_LEFT
	ld [wWildMonReachQueue], a
	ld h, HIGH(wWildMonReach)
	ld l, a
	set WILD_REACH_REACHED_F, [hl]
	ld a, 1
	ld [wWildMonReachWrite], a
	ld de, wWildMonReachQueue ; e: the next one to take
	assert LOW(wWildMonReachQueue) == 0
.walk
	ld a, [wWildMonReachWrite]
	cp e
	jp z, .finished ; nowhere left to look
	ld a, [de]
	inc e
	ld b, a ; its place
	ld l, a
	ld c, [hl] ; its walls
	bit EDGE_RIGHT_F, c
	jr nz, .no_right
	ld l, b
	inc l
	ld a, EDGE_LEFT
	call .Try
.no_right
	bit EDGE_LEFT_F, c
	jr nz, .no_left
	ld l, b
	dec l
	ld a, EDGE_RIGHT
	call .Try
.no_left
	bit EDGE_DOWN_F, c
	jr nz, .no_down
	ld a, b
	add WILD_REACH_WIDTH
	ld l, a
	ld a, EDGE_UP
	call .Try
.no_down
	bit EDGE_UP_F, c
	jr nz, .walk
	ld a, b
	sub WILD_REACH_WIDTH
	ld l, a
	ld a, EDGE_DOWN
	call .Try
	jr .walk

.Try:
; Reach tile l, coming in by side a, if you can.
	or (1 << WILD_REACH_REACHED_F) | (1 << WILD_REACH_WALKABLE_F)
	and [hl]
	cp 1 << WILD_REACH_WALKABLE_F
	ret nz
	set WILD_REACH_REACHED_F, [hl]
	ld a, [wWildMonReachWrite]
	push de
	ld e, a
	ld a, l
	ld [de], a
	inc e
	ld a, e
	ld [wWildMonReachWrite], a
	pop de
	ret

.finished
	ret

.ClassifyCollision:
	ld hl, CollisionPermissionTable
	ld de, wWildReachPermissions
	ld bc, 256
	ld a, BANK(CollisionPermissionTable)
	call FarCopyBytes
	ld a, WALL_TILE
	ld [wWildReachPermissions + COLL_ICE], a
	ld [wWildReachPermissions + COLL_WHIRLPOOL], a
	ld hl, wWildReachPermissions + HI_NYBBLE_CURRENT
	ld b, $10 ; waterfalls and currents
	call .Walls
	ld hl, wWildReachPermissions + COLL_HOLE
	ld b, COLL_RIGHT_WALL - COLL_HOLE ; holes, warps, counters, ledges…
	call .Walls
	ld hl, wWildReachPermissions + COLL_LEFT_WALL_GLOW + 1
	ld b, LOW($100 - (COLL_LEFT_WALL_GLOW + 1))
	call .Walls
	; (walls along one side stay walkable: EdgeWallSides blocks that side)

	ld a, [wWildReachKind]
	ld d, a
	ld c, $f
	cp WILD_REACH_SHORE
	jr nz, .class_mask
	; Ignore the low bit to accept both land and water. Walls stay blocked.
	assert LAND_TILE == 0 && WATER_TILE == 1 && WALL_TILE == 2
	ld c, $e
	ld d, LAND_TILE
.class_mask
	ld hl, wWildReachPermissions
	ld b, 0
.classify
	ld a, [hl]
	and c
	cp d
	ld a, 0
	jr nz, .store_class
	ld a, 1 << WILD_REACH_WALKABLE_F
.store_class
	ld [hli], a
	dec b
	jr nz, .classify

	ld hl, wWildReachPermissions + COLL_RIGHT_WALL
	ld de, EdgeWallSides
	ld b, EdgeWallSides.End - EdgeWallSides
.edges
	ld a, [de]
	or [hl]
	ld [hli], a
	inc de
	dec b
	jr nz, .edges
	; These bits do not participate in edge traversal. Final validation
	; still reads the actual collision and checks species and objects.
	ld hl, wWildReachPermissions + COLL_FLOOR
	set 4, [hl]
	ld hl, wWildReachPermissions + COLL_TALL_GRASS
	set 4, [hl]
	ld hl, wWildReachPermissions + COLL_LONG_GRASS
	set 4, [hl]
	ld hl, wWildReachPermissions + COLL_WATER
	set 5, [hl]
	ret

.Walls:
; b tiles' permissions from hl become WALL_TILE.
	ld a, WALL_TILE
.wall
	ld [hli], a
	dec b
	jr nz, .wall
	ret

.Occupied:
; Someone stands at (d, e): you can't walk there.
	ld a, [wWildReachPlayerX]
	sub WILD_REACH_LEFT
	ld b, a
	ld a, d
	sub b
	cp WILD_REACH_WIDTH
	ret nc
	ld b, a
	ld a, [wWildReachPlayerY]
	sub WILD_REACH_UP
	ld c, a
	ld a, e
	sub c
	cp WILD_REACH_HEIGHT
	ret nc
	ld c, a
	call .Index
	res WILD_REACH_WALKABLE_F, [hl]
	ret

.Index::
; hl = the tile at (b, c) in the window. Keeps bc and de.
	assert WILD_REACH_WIDTH == 15 && WILD_REACH_HEIGHT < 16
	ld a, c
	swap a
	sub c
	add b
	ld l, a
	ld h, HIGH(wWildMonReach)
	assert LOW(wWildMonReach) == 0
	ret

IsWildMonSpotReached:
; Carry if ComputeWildMonReach reached (d, e). Keeps de.
	ld a, [wPlayerMapX]
	sub WILD_REACH_LEFT
	ld b, a
	ld a, d
	sub b
	cp WILD_REACH_WIDTH
	ret nc
	ld b, a
	ld a, [wPlayerMapY]
	sub WILD_REACH_UP
	ld c, a
	ld a, e
	sub c
	cp WILD_REACH_HEIGHT
	ret nc
	ld c, a
	call ComputeWildMonReach.Index
	ld a, BANK(wWildMonReach)
	call GetFarWRAMByte
	add a ; WILD_REACH_REACHED_F into carry
	assert WILD_REACH_REACHED_F == 7
	ret

EdgeWallSides:
; the sides of each tile collision from COLL_RIGHT_WALL with a wall along them
	db EDGE_RIGHT              ; COLL_RIGHT_WALL
	db EDGE_LEFT               ; COLL_LEFT_WALL
	db EDGE_UP                 ; COLL_TOP_WALL
	db EDGE_DOWN               ; COLL_BOTTOM_WALL
	db EDGE_DOWN | EDGE_RIGHT  ; COLL_BOTTOM_RIGHT_WALL
	db EDGE_DOWN | EDGE_LEFT   ; COLL_BOTTOM_LEFT_WALL
	db EDGE_UP | EDGE_RIGHT    ; COLL_TOP_RIGHT_WALL
	db EDGE_UP | EDGE_LEFT     ; COLL_TOP_LEFT_WALL
	db EDGE_RIGHT              ; COLL_RIGHT_WALL_GLOW
	db EDGE_LEFT               ; COLL_LEFT_WALL_GLOW
.End:
	assert COLL_LEFT_WALL_GLOW == COLL_RIGHT_WALL + .End - EdgeWallSides - 1

IsOutsideMap:
; Carry if (d, e) isn't in the map itself (but a neighbor's, past a
; connection, or the border).
	ld a, [wMapWidth]
	add a
	ld h, a
	ld a, d
	sub 4
	ret c
	cp h
	ccf
	ret c
	ld a, [wMapHeight]
	add a
	ld h, a
	ld a, e
	sub 4
	ret c
	cp h
	ccf
	ret

IsWildMonTile:
; Return z if collision a is the kind of tile for habitat e. Clobbers d.
	ld d, a
	ld a, e
	cp HABITAT_WATER
	ld a, d
	jr z, .water
	cp COLL_TALL_GRASS
	ret z
	cp COLL_LONG_GRASS
	ret z
	ld a, e
	cp HABITAT_FLOOR
	ret nz
	ld a, d
	cp COLL_FLOOR
	ret

.water
	cp COLL_WATER
	ret

GetWildMonStep::
; Movement for a wild Pokemon (bc = its object struct): a = the direction it
; steps (with speed), or carry to stand a while. Repel takes priority.
	ld a, [wScriptRunning]
	and a
	jmp nz, WildMonWait ; everyone stays put during events
	ld hl, OBJECT_MAP_OBJECT_INDEX
	add hl, bc
	ld a, [hl]
	sub FIRST_WILD_OBJECT
	cp NUM_WILD_MONS
	jmp nc, WildMonWait
	push af
	call WildMonIsOnOriginMap
	pop de ; d = graphical slot
	jmp nz, WildMonWait
	ld a, d
	call LoadWorkingWildMon
	ld a, [hl]
	and a
	jmp z, WildMonWait
	push hl
	push bc
	call UpdateWildMonRepelLevel ; a Repel may have just been used
	pop bc
	pop hl
	ld de, WILDMON_LEVEL
	add hl, de
	ld d, a
	ld a, [hl]
	cp d
	jr nc, .not_scared

	; is the player close?
	call WildMonPlayerOffset
	ld a, d
	call WildMonAbs
	cp WILD_MON_FLEE_DISTANCE + 1
	jr nc, .not_scared
	ld h, a
	ld a, e
	call WildMonAbs
	cp WILD_MON_FLEE_DISTANCE + 1
	jr nc, .not_scared
	ld l, a
	push hl
	ld hl, OBJECT_RANGE
	add hl, bc
	ld [hl], 1 << WILD_STEP_REPEL_F
	; it may leave its kind of tiles, and the screen
	ld hl, OBJECT_FLAGS1
	add hl, bc
	set MOVE_ANYWHERE_F, [hl]
	pop hl
	call .AwayFromPlayer
	or STEP_WALK << 2 ; quicker than wandering
	ret

.AwayFromPlayer:
; away from the player, mostly the way they're further apart
	ld a, h
	cp l
	push af ; carry: further apart vertically
	call Random
	cp 40 percent
	jr nc, .keep_way
	pop af
	ccf
	push af
.keep_way
	pop af
	jr c, .vertical
	ld a, d
	and a
	jr z, .either_horizontal
	bit 7, a
	ld a, RIGHT
	ret z
	ld a, LEFT
	ret

.either_horizontal
	call Random
	and 1
	add LEFT
	assert LEFT + 1 == RIGHT
	ret

.vertical
	ld a, e
	and a
	jr z, .either_vertical
	bit 7, a
	ld a, DOWN
	ret z
	ld a, UP
	ret

.either_vertical
	call Random
	and 1
	assert DOWN + 1 == UP
	ret

.not_scared
	ld hl, OBJECT_RANGE
	add hl, bc
	ld [hl], 0
	ld hl, OBJECT_FLAGS1
	add hl, bc
	res MOVE_ANYWHERE_F, [hl]
	ld hl, wWildWorkingMon + WILDMON_TRAITS
	call ResolveWildMonBehavior
	push af
	ld a, [wWildWorkingMon + WILDMON_ALERT]
	ld e, a
	ld hl, OBJECT_MAP_OBJECT_INDEX
	add hl, bc
	ld a, [hl]
	sub FIRST_WILD_OBJECT
	call GetWildMonSlot
	push bc
	ld bc, WILDMON_ALERT
	add hl, bc
	pop bc
	ld a, BANK(wWildMons)
	call .SaveAlert
	pop af
	ret

.SaveAlert:
	call StackCallInWRAMBankA
	ld [hl], e
	ret

WildMonWander:
	call Random
	cp 25 percent
	jr c, WildMonWait
	and 3 ; any direction
	ret

WildMonWait:
	scf
	ret

WildMonPlayerOffset:
; d = its x - the player's, e = its y - the player's
	ld a, [wPlayerMapX]
	ld d, a
	ld a, [wPlayerMapY]
	ld e, a

WildMonTargetOffset:
; d/e entered as target x/y, returned as actor x/y minus target x/y.
	ld hl, OBJECT_MAP_X
WildMonOffsetFrom:
	add hl, bc
	assert OBJECT_MAP_Y == OBJECT_MAP_X + 1
	ld a, [hli]
	sub d
	ld d, a
	ld a, [hl]
	sub e
	ld e, a
	ret

WildMonAbs:
	bit 7, a
	ret z
	cpl
	inc a
	ret

CheckWildMonStepTile::
; Carry if the wild Pokemon (bc = its object struct) can't step where it's
; heading: not its kind of tile (unless it's running from you), outside the
; map, or where the follower is.
	ld hl, OBJECT_RANGE
	add hl, bc
	bit WILD_STEP_TERRITORY_F, [hl]
	jr z, .check_habitat
	call WildMonHomeOffset
	call WildMonDistance
	cp WILD_TERRITORY_RADIUS + 1
	jr c, .territory_ok
	; Repel can push it out of its territory. Let it walk back toward home.
	push af
	assert OBJECT_LAST_MAP_Y == OBJECT_LAST_MAP_X + 1
	ld a, OBJECT_LAST_MAP_X
	call WildMonHomeOffsetFrom
	call WildMonDistance
	ld d, a
	pop af
	cp d
	jr nc, .no
.territory_ok
	ld hl, OBJECT_RANGE
	add hl, bc
.check_habitat
	bit WILD_STEP_REPEL_F, [hl]
	jr nz, .any_tile
	ld hl, OBJECT_MAP_OBJECT_INDEX
	add hl, bc
	ld a, [hl]
	sub FIRST_WILD_OBJECT
	call GetWildMonSlot
	ld de, WILDMON_HABITAT
	add hl, de
	ld a, BANK(wWildMons)
	call GetFarWRAMByte
	ld e, a
	ld hl, OBJECT_TILE_COLLISION
	add hl, bc
	ld a, [hl]
	call IsWildMonTile
	jr nz, .no
.any_tile
	ld hl, OBJECT_MAP_X
	add hl, bc
	ld d, [hl]
	ld hl, OBJECT_MAP_Y
	add hl, bc
	ld e, [hl]
	call IsOutsideMap
	ret c
	call CheckWildMonCoordRoom
	ret c
	call CheckWildMonMotionRow
	ret c
	; A lunge at the player never occupies their tile, even if the follower
	; is sharing it after a transition or turn.
	ld hl, OBJECT_RANGE
	add hl, bc
	bit WILD_STEP_ATTACK_F, [hl]
	jr z, .check_follower
	ld a, [wPlayerMapX]
	cp d
	jr nz, .check_follower
	ld a, [wPlayerMapY]
	cp e
	ret z
.check_follower
	; not onto the follower (nothing else collides with it)
	push bc
	ld a, FOLLOWER_OBJECT
	call GetMapObject
	ld hl, MAPOBJECT_SPRITE
	add hl, bc
	ld a, [hl]
	cp SPRITE_FOLLOWER_MON
	jr nz, .ok
	ld hl, MAPOBJECT_OBJECT_STRUCT_ID
	add hl, bc
	ld a, [hl]
	cp NUM_OBJECT_STRUCTS
	jr nc, .ok
	call GetObjectStruct
	ld hl, OBJECT_MAP_X
	call .Compare
	jr c, .done
	ld hl, OBJECT_LAST_MAP_X
	call .Compare
	jr .done

.ok
	and a
.done
	pop bc
	ret

.no
	scf
	ret

.Compare:
; Carry if the follower's x at hl (and its y after it) is (d, e).
	assert OBJECT_MAP_Y == OBJECT_MAP_X + 1
	assert OBJECT_LAST_MAP_Y == OBJECT_LAST_MAP_X + 1
	add hl, bc
	ld a, [hli]
	cp d
	jr nz, .different
	ld a, [hl]
	cp e
	jr nz, .different
	scf
	ret

.different
	and a
	ret

CheckWildMonMotionRow:
; Step initiation already exposes the destination in OBJECT_MAP_Y. Protect
; both the destination and the in-flight rows of nearby actors. Horizontal
; movement keeps the same conservative row reservation.
	ld hl, OBJECT_LAST_MAP_Y
	add hl, bc
	ld a, [hl]
	cp e
	jr nz, .vertical
	and a
	ret
.vertical
	push bc
	push de
	ld hl, OBJECT_MAP_OBJECT_INDEX
	add hl, bc
	ld d, [hl]
	ld hl, wObjectStructs
	lb bc, 0, 0 ; nearby wild actors and all nearby actors
.loop
	ld a, [hl]
	and a
	jr z, .next
	ld a, OBJECT_MAP_OBJECT_INDEX
	call CheckWildMonRoom.Field
	cp d
	jr z, .next
	ld a, OBJECT_FLAGS1
	call CheckWildMonRoom.Field
	bit INVISIBLE_F, a
	jr nz, .next
	ld a, OBJECT_FLAGS2
	call CheckWildMonRoom.Field
	bit OFF_SCREEN_F, a
	jr nz, .next
	ld a, OBJECT_MAP_Y
	call CheckWildMonRoom.Field
	sub e
	call WildMonAbs
	cp 2
	jr c, .near
	ld a, OBJECT_LAST_MAP_Y
	call CheckWildMonRoom.Field
	sub e
	call WildMonAbs
	cp 2
	jr nc, .next
.near
	ld a, OBJECT_MAP_OBJECT_INDEX
	call CheckWildMonRoom.Field
	sub FIRST_WILD_OBJECT
	cp NUM_WILD_MONS
	jr nc, .count_actor
	inc b
	ld a, b
	cp WILD_ROW_RESIDENT_LIMIT
	jr nc, .blocked
.count_actor
	inc c
	inc c
	call WildMonStructIsLarge
	jr nc, .actor_not_large
	inc c
	inc c
	inc c
.actor_not_large
	ld a, OBJECT_FLAGS2
	call CheckWildMonRoom.Field
	bit IN_GRASS_F, a
	jr z, .actor_weighed
	inc c
	inc c
.actor_weighed
	ld a, c
	cp WILD_ROW_ENTRIES
	jr nc, .blocked
.next
	call CheckWildMonRoom.NextStruct
	jr nz, .loop
	pop de
	pop bc
	and a
	ret
.blocked
	pop de
	pop bc
	scf
	ret

WildMonEncounter::
; The player walked into wild Pokemon a (its map object), or faced it and
; pressed A. Start the battle (returning carry, as CallScript does), or if a
; Repel keeps it away, it runs off (no carry).
	ldh [hLastTalked], a
	sub FIRST_WILD_OBJECT
	ld [wWildMonSpawnSlot], a
	call LoadWorkingWildMon
	ld a, [hl]
	and a
	ret z ; nobody there now (no carry)

	; a Repel keeps it away: it runs off
	push hl
	call UpdateWildMonRepelLevel
	pop hl
	push hl
	ld de, WILDMON_LEVEL
	add hl, de
	ld a, [wWildMonRepelLevel]
	ld d, a
	ld a, [hl]
	cp d
	pop hl
	jr c, .runs_off

	ld a, [hli]
	ld [wTempWildMonSpecies], a
	ld a, [hli]
	ld [wWildMonForm], a
	ld a, [hli]
	inc a
	ld [wWildMonForcedShiny], a
	ld a, [hli]
	ld [wCurPartyLevel], a
	ld a, [hl]
	ld [wBattleType], a
	ld a, [wWildMonSpawnSlot]
	inc a
	ld [wWildMonBattling], a

	; it turns to face the player
	ldh a, [hLastTalked]
	call GetMapObject
	ld hl, MAPOBJECT_OBJECT_STRUCT_ID
	add hl, bc
	ld a, [hl]
	cp NUM_OBJECT_STRUCTS
	jr nc, .faced
	call GetObjectStruct
	ld a, [wPlayerDirection]
	xor (OW_UP ^ OW_DOWN) ; the other way
	assert (OW_LEFT ^ OW_RIGHT) == (OW_UP ^ OW_DOWN)
	call SetSpriteDirection
.faced

	; the battle, as RandomEncounter starts it
	ld hl, wStatusFlags2
	bit STATUSFLAGS2_SAFARI_GAME_F, [hl]
	jr nz, .safari_game
	bit STATUSFLAGS2_BUG_CONTEST_TIMER_F, [hl]
	jr nz, .bug_contest
	ld a, [wTempWildMonSpecies]
	cp SUICUNE
	ld a, BANK(RoamingSuicuneBattleScript)
	ld hl, RoamingSuicuneBattleScript
	jr z, .got_script
	ld a, [wTempWildMonSpecies]
	cp RAIKOU
	ld a, BANK(RoamingRaikouBattleScript)
	ld hl, RoamingRaikouBattleScript
	jr z, .got_script
	ld a, [wTempWildMonSpecies]
	cp ENTEI
	ld a, BANK(RoamingEnteiBattleScript)
	ld hl, RoamingEnteiBattleScript
	jr z, .got_script
	ld a, BANK(WildBattleScript)
	ld hl, WildBattleScript
.got_script
	jmp CallScript

.safari_game
	ld a, BANK(SafariGameBattleScript)
	ld hl, SafariGameBattleScript
	jr .got_script

.bug_contest
	ld a, BANK(BugCatchingContestBattleScript)
	ld hl, BugCatchingContestBattleScript
	jr .got_script

.runs_off
	ld de, SFX_RUN
	call PlaySFX
	ld a, [wWildMonSpawnSlot]
	call RemoveWildMon
	and a
	ret

FinishWildMonBattle::
; After a battle: the wild Pokemon you battled is gone.
	xor a
	ld [wWildMonForcedShiny], a
	ld hl, wWildMonBattling
	ld a, [hl]
	and a
	ret z
	ld [hl], 0
	dec a
	jmp RemoveWildMon

GetWildMonSpriteSpecies::
; bc describes either a map object or a live object (hIsMapObject).
; Return a = species, d = shininess, e = form.
	ldh a, [hIsMapObject]
	and a
	ld hl, MAPOBJECT_SIGHT_RANGE
	jr nz, .map_object
	ld hl, OBJECT_MAP_OBJECT_INDEX
	add hl, bc
	ld a, [hl]
	sub FIRST_WILD_OBJECT
	jr .got_slot
.map_object
	add hl, bc
	ld a, [hl]
.got_slot
	call GetWildMonSlot
	ld a, BANK(wWildMons)
	call StackCallInWRAMBankA
	ld a, [hli]
	push af
	ld a, [hli]
	and SPECIESFORM_MASK
	ld e, a
	ld d, [hl]
	pop af
	ret

LoadWildMonSpriteGFX::
; Called by GetUsedSprite for SPRITE_WILD_MON: put the Pokemon's walking
; sprite in its tiles and return carry.
	ldh a, [hUsedSpriteIndex]
	call GetWildMonSpriteSpecies
	and a
	ret z ; no carry
	ld [wCurIcon], a
	ld hl, wCurIconPersonality
	ld a, d
	ld [hli], a
	ld [hl], e
	; GetFollowerWalkingSprite also says whether the follower has one: keep it
	ld a, [wFollowerHasSprite]
	push af
	farcall GetFollowerWalkingSprite
	ld a, [wFollowerHasSprite]
	ld e, a
	pop af
	ld [wFollowerHasSprite], a
	ld a, e
	and a
	ret z ; no carry
	farjp LoadWalkingSpriteGFX

; Today's rare Pokemon (the TV news): each day one of these is out on its
; map, among the wild Pokemon you can see. A quarter of the ones that come
; there (on land) are it, at the level the one it replaces would have had,
; one at a time; like a roaming legendary, it takes the place of the one
; furthest from you if every slot is full. The day comes from the clock's day
; count (wRTCDayLo, 0-139), so nothing is saved.
DEF NUM_SIGHTINGS EQU 14
	assert WORLD_CLOCK_DAYS % NUM_SIGHTINGS == 0 ; sightings continue in order at the wrap
DEF SIGHTING_CHANCE EQU 25 percent

Sightings:
	table_width 3
	map_id ROUTE_29
	db EEVEE
	map_id ROUTE_32
	db CHANSEY
	map_id ROUTE_35
	db SCYTHER
	map_id ROUTE_36
	db PINSIR
	map_id ROUTE_38
	db SNORLAX
	map_id ROUTE_43
	db HERACROSS
	map_id ROUTE_45
	db LARVITAR
	map_id ROUTE_1
	db PIKACHU
	map_id ROUTE_10_NORTH
	db ELECTABUZZ
	map_id ROUTE_13
	db KANGASKHAN
	map_id ROUTE_15
	db TAUROS
	map_id ROUTE_24
	db SMEARGLE
	map_id ROUTE_26
	db SKARMORY
	map_id ROUTE_46
	db PHANPY
	assert_table_length NUM_SIGHTINGS

GetTodaysSighting:
; hl = today's Sightings entry.
	ld a, [wRTCDayLo]
.mod
	sub NUM_SIGHTINGS
	jr nc, .mod
	add NUM_SIGHTINGS
	ld hl, Sightings
	ld bc, 3
	rst AddNTimes
	ret

IsOnSightingMap:
; Return z, with hl at the species, if the player is on land on today's
; rare Pokemon's map.
	call GetPlayerStandingTile
	dec a ; cp WATER_TILE
	jr z, .no
	call GetTodaysSighting
	ld a, [wMapGroup]
	cp [hl]
	ret nz
	inc hl
	ld a, [wMapNumber]
	cp [hl]
	ret nz
	inc hl
	ret

.no
	or 1
	ret

IsTodaysSighting:
; Return z if species a is today's rare Pokemon and the player is on its map.
; Preserves bc, de and hl.
	push hl
	push bc
	ld b, a
	call IsOnSightingMap
	jr nz, .done
	ld a, [hl]
	cp b
.done
	pop bc
	pop hl
	ret

IsSpeciesOut:
; Return z if the species is active or already waiting nearby on this map.
	ld b, a
	call .Active
	ret z
	ld c, 0
.dormant
	ld a, c
	call DormantWildMonPosition
	cp b
	ret z
	inc c
	ld a, c
	cp NUM_DORMANT_WILD_MONS
	jr c, .dormant
	or 1
	ret

.Active:
	ld a, BANK(wWildMons)
	call StackCallInWRAMBankA
	ld hl, wWildMons
	ld de, WILDMON_LENGTH
	ld c, NUM_WILD_MONS
.loop
	ld a, [hl]
	cp b
	ret z
	add hl, de
	dec c
	jr nz, .loop
	or 1
	ret

ApplyTodaysSighting:
; The wild Pokemon just chosen may be today's rare one instead.
	ld a, [wBattleType]
	cp BATTLETYPE_ROAMING
	ret z
	call IsOnSightingMap
	ret nz
	ld a, [hl]
	call IsSpeciesOut
	ret z ; one at a time
	call Random
	cp SIGHTING_CHANCE
	ret nc
.it
	call IsOnSightingMap
	ld a, [hl]
	ld [wTempWildMonSpecies], a
	xor a ; plain form (all of them are below 256)
	ld [wWildMonForm], a
	ret

TrySightingWhenFull:
; Every slot is out: return z with today's rare Pokemon chosen if it comes now
; (when a land encounter would have, a quarter of the time).
	call GetPlayerStandingTile
	and a
	jr nz, .no
	call IsOnSightingMap
	ret nz
	ld a, [hl]
	call IsSpeciesOut
	jr z, .no
	xor a ; with the encounter chance
	farcall TryWildSpawn
	ret nz
	call Random
	cp SIGHTING_CHANCE
	jr nc, .no
	xor a ; BATTLETYPE_NORMAL
	ld [wBattleType], a
	call ApplyTodaysSighting.it
	xor a
	ret

.no
	or 1
	ret

GetTodaysSightingNames::
; For the TV news: today's rare Pokemon's name in wStringBuffer3, and where
; it's been spotted in wStringBuffer4.
	call GetTodaysSighting
	ld a, [hli]
	ld b, a
	ld a, [hli]
	ld c, a
	ld a, [hl]
	ld [wNamedObjectIndex], a
	xor a
	ld [wNamedObjectIndex + 1], a
	push bc
	call GetPokemonName
	ld hl, wStringBuffer1
	ld de, wStringBuffer3
	ld bc, MON_NAME_LENGTH
	rst CopyBytes
	pop bc
	call GetWorldMapLocation
	ld e, a
	farcall GetLandmarkName
	ld hl, wStringBuffer1
	ld de, wStringBuffer4
	ld bc, STRING_BUFFER_LENGTH
	rst CopyBytes
	ret
