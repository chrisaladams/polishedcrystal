; Six graphical slots backed by a separate, bounded cache of map residents.
; Dormant entries hold identity, settled position and territory, and have
; no map object, collision, palette, tiles, or OAM allocation.

DEF WILD_TILE_PX EQU 16
DEF WILD_ACTIVATION_MARGIN EQU 2 ; tiles past the viewport
DEF WILD_RETENTION_MARGIN EQU 3 ; hysteresis when turning around
DEF WILD_SPRITE_Y_OFFSET EQU 4
DEF WILD_VISIBLE_COLUMNS EQU SCREEN_WIDTH_PX / WILD_TILE_PX
DEF WILD_VISIBLE_ROWS EQU (SCREEN_HEIGHT_PX + WILD_SPRITE_Y_OFFSET + WILD_TILE_PX - 1) / WILD_TILE_PX
DEF WILD_FACING_OAM EQU 4 * OBJ_SIZE
DEF WILD_OAM_RESERVE EQU 8 * OBJ_SIZE ; room for approaching objects and effects
DEF WILD_LARGE_OAM EQU 16 * OBJ_SIZE ; a native-size Pokemon's widest facing

ClearWildResidents:
	ld a, BANK(wWildMons)
	call StackCallInWRAMBankA
	ld hl, wWildMons
	ld bc, wWildDormantCursor + 1 - wWildMons
	xor a
	rst ByteFill
	ret

FindFreeWildSlot:
; Return the first unused graphical slot in a, or carry.
	ld a, BANK(wWildMons)
	call StackCallInWRAMBankA
	ld hl, wWildMons
	ld de, WILDMON_LENGTH
	ld c, 0
.loop
	ld a, [hl]
	and a
	ld a, c
	ret z
	add hl, de
	inc c
	ld a, c
	cp NUM_WILD_MONS
	jr c, .loop
	scf
	ret

LoadWorkingWildMon:
; Preserve actor bc. Return hl pointing to the copy in WRAM0.
	call GetWildMonSlot
	push bc
	ld de, wWildWorkingMon
	call CopyWildMonIdentity
	pop bc
	ld hl, wWildWorkingMon
	ret

StoreWorkingWildMon:
	call GetWildMonSlot
	ld d, h
	ld e, l
	ld hl, wWildWorkingMon
CopyWildMonIdentity:
	ld bc, WILDMON_LENGTH
	ld a, BANK(wWildMons)
	jmp FarCopyWRAM

GetWildMonOrigin:
; a = graphical slot, hl = its origin metadata (banked).
	assert NUM_WILD_MONS < 64
	add a
	add a
	add LOW(wWildActiveOrigins)
	ld l, a
	adc HIGH(wWildActiveOrigins)
	sub l
	ld h, a
	ret

SetWildMonOrigin:
	ld a, [wWildMonSpawnSlot]
	call GetWildMonOrigin
	ld a, [wMapGroup]
	ld d, a
	ld a, [wMapNumber]
	ld e, a
	ld a, BANK(wWildMons)
	call StackCallInWRAMBankA
	ld a, d
	ld [hli], a
	ld a, e
	ld [hli], a
	xor a
	ld [hli], a
	ld [hl], a
	ret

WildMonIsOnOriginMap:
; a = graphical slot. Return z on its home map.
	call GetWildMonOrigin
	ld a, [wMapGroup]
	ld d, a
	ld a, [wMapNumber]
	ld e, a
	ld a, BANK(wWildMons)
	call StackCallInWRAMBankA
	ld a, [hli]
	and a
	ret z ; no origin assigned
	cp d
	ret nz
	ld a, [hl]
	cp e
	ret

WildMonTileMayBeVisible:
; d/e = settled map tile. Use the 16x16 footprint and the 4 px lift.
; At tile boundaries, the first nine rows plus the top of row nine draw.
; WildMonStep runs at step completion, with the camera at that boundary.
	ld a, [wXCoord]
	ld h, a
	ld a, d
	sub h
	cp WILD_VISIBLE_COLUMNS
	jr nc, .offscreen
	ld a, [wYCoord]
	ld h, a
	ld a, e
	sub h
	cp WILD_VISIBLE_ROWS
	ret
.offscreen
	and a
	ret

WildMonInTileBand:
; d/e = tile, h = margin, carry if in camera band (including partial row).
	ld a, h
	add a
	add WILD_VISIBLE_COLUMNS
	ld l, a
	ld a, [wXCoord]
	sub h
	cpl
	add d
	inc a
	cp l
	jr nc, .outside
	ld a, [wYCoord]
	sub h
	cpl
	add e
	inc a
	assert WILD_VISIBLE_COLUMNS == WILD_VISIBLE_ROWS
	cp l
	ret
.outside
	and a
	ret

WildMonPixelsVisible:
; bc = live object. Check the same pixel origin as InitSprites, including
; sprite and scroll offsets. Return carry if its footprint intersects.
	ld hl, OBJECT_SPRITE_X
	add hl, bc
	ld d, [hl]
	inc hl
	ld e, [hl]
	inc hl
	ld a, [hli]
	add d
	ld d, a
	ld a, [hl]
	add e
	ld e, a
	ld a, [wPlayerBGMapOffsetX]
	add d
	add WILD_TILE_PX - 1
	cp SCREEN_WIDTH_PX + WILD_TILE_PX - 1
	ret nc
	ld a, [wPlayerBGMapOffsetY]
	add e
	add WILD_TILE_PX - WILD_SPRITE_Y_OFFSET - 1
	cp SCREEN_HEIGHT_PX + WILD_TILE_PX - 1
	ret

ArchiveWildMonIfFar::
; Called by the object engine when it would otherwise mark a wild actor
; off-screen. Keep it through the wider unload band and through any
; partially visible walking/scrolling frames.
	ld hl, OBJECT_MAP_X
	add hl, bc
	ld d, [hl]
	inc hl
	ld e, [hl]
	ld h, WILD_RETENTION_MARGIN
	call WildMonInTileBand
	jr c, .keep
	call WildMonPixelsVisible
	jr c, .keep
	; HandleNPCStep uses hMapObjectIndexBuffer for the live struct loop.
	; Removing a map object repurposes it until we restore that cursor.
	ldh a, [hMapObjectIndexBuffer]
	push af
	call ArchiveWildMon
	pop af
	ldh [hMapObjectIndexBuffer], a
	scf
	ret
.keep
	and a
	ret

ArchiveWildMon:
; bc = live object. Save its last settled position, even when a step is
; in flight. Translate back into the map that owns this resident.
	push bc
	ld hl, OBJECT_LAST_MAP_X
	add hl, bc
	ld de, wWildWorkingMon
	push bc
	ld bc, 4 ; last x/y followed by home x/y
	rst CopyBytes
	pop bc
	ld hl, OBJECT_MAP_OBJECT_INDEX
	add hl, bc
	ld a, [hl]
	sub FIRST_WILD_OBJECT
	push af
	call GetWildMonOrigin
	push hl
	call ReserveDormantWildSlot
	ld d, h
	ld e, l
	pop hl
	pop af
	push af
	push bc
	push de
	push hl
	call GetWildMonSlot
	call CopyWildMonIdentity
	pop hl
	pop de
	pop bc
	ld a, BANK(wWildMons)
	call .SavePosition
	pop af
	call RemoveWildMon
	pop bc
	ret

.SavePosition:
	call StackCallInWRAMBankA
	push hl ; origin metadata
	push hl
	ld hl, DORMANT_WILD_X
	add hl, de
	ld d, h
	ld e, l
	pop hl
	inc hl
	inc hl
	ld a, [hli]
	ld c, a ; translation X
	ld b, [hl] ; translation Y
	ld hl, wWildWorkingMon
rept 2 ; settled X/Y, then home X/Y
	ld a, [hli]
	sub c
	ld [de], a
	inc de
	ld a, [hli]
	sub b
	ld [de], a
	inc de
endr
	pop hl
	ld a, [hli] ; group
	ld [de], a
	inc de
	ld a, [hl] ; map
	ld [de], a
	ret

RebaseWildMonConnection::
; bc = retained actor. Rebase tile coordinates without moving its pixels.
	ld hl, OBJECT_MAP_OBJECT_INDEX
	add hl, bc
	ld a, [hl]
	sub FIRST_WILD_OBJECT
	call GetWildMonOrigin
	push hl
	ld a, [wLastMapXCoord]
	ld d, a
	ld a, [wXCoord]
	sub d
	ld d, a
	ld a, [wLastMapYCoord]
	ld e, a
	ld a, [wYCoord]
	sub e
	ld e, a
	ld hl, OBJECT_MAP_X
	add hl, bc
	ld a, d
	add [hl]
	ld [hli], a
	ld a, e
	add [hl]
	ld [hli], a
	ld a, d
	add [hl]
	ld [hli], a
	ld a, e
	add [hl]
	ld [hli], a
	ld a, d
	add [hl]
	ld [hli], a
	ld a, e
	add [hl]
	ld [hl], a

	; The persistent map object still supplies the spawn-spacing coordinates.
	push bc
	push de
	ld hl, OBJECT_MAP_OBJECT_INDEX
	add hl, bc
	ld a, [hl]
	call GetMapObject
	pop de
	ld hl, MAPOBJECT_Y_COORD
	add hl, bc
	ld a, e
	add [hl]
	ld [hli], a
	ld a, d
	add [hl]
	ld [hl], a
	pop bc
	pop hl
	inc hl
	inc hl
	ld a, BANK(wWildMons)
	call StackCallInWRAMBankA
	ld a, d
	add [hl]
	ld [hli], a
	ld a, e
	add [hl]
	ld [hl], a
	ret

CheckWildMonCoordRoom:
; Keep active scene triggers and the tiles beside them open for the player.
; d/e = padded candidate tile. Preserve bc and de.
	ld a, [wCurMapCoordEventCount]
	and a
	ret z
	push bc
	ld c, a
	call CheckScenes
	ld b, a
	ld hl, wCurMapCoordEventsPointer
	ld a, [hli]
	ld h, [hl]
	ld l, a
.loop
	push hl
	ld a, [wMapScriptsBank]
	call GetFarByte
	cp b
	jr z, .position
	inc a
	jr nz, .next
.position
	inc hl
	ld a, [wMapScriptsBank]
	call GetFarByte
	add 5 ; padding plus the one-tile margin
	sub e
	cp 3
	jr nc, .next
	inc hl
	ld a, [wMapScriptsBank]
	call GetFarByte
	add 5
	sub d
	cp 3
	jr c, .blocked
.next
	pop hl
	ld a, l
	add COORD_EVENT_SIZE
	ld l, a
	adc h
	sub l
	ld h, a
	dec c
	jr nz, .loop
	pop bc
	and a
	ret
.blocked
	pop hl
	pop bc
	scf
	ret

GetDormantWildSlot:
	; a * 14 = a * 16 - a * 2. All sixteen offsets fit in one byte.
	assert NUM_DORMANT_WILD_MONS == 16 && DORMANT_WILD_LENGTH == 14
	add a
	ld l, a
	add a
	add a
	add a
	sub l
	add LOW(wWildDormant)
	ld l, a
	adc HIGH(wWildDormant)
	sub l
	ld h, a
	ret

ReserveDormantWildSlot:
; Prefer an empty record, otherwise recycle in round-robin order.
	ld a, BANK(wWildMons)
	call StackCallInWRAMBankA
	push bc
	push de
	ld a, [wWildDormantCursor]
	ld b, a
	ld c, NUM_DORMANT_WILD_MONS
.find
	ld a, b
	call GetDormantWildSlot
	ld a, [hl]
	and a
	jr z, .reserve
	inc b
	res 4, b
	assert NUM_DORMANT_WILD_MONS == 16
	dec c
	jr nz, .find
	ld a, b
	call GetDormantWildSlot
.reserve
	ld a, b
	inc a
	and NUM_DORMANT_WILD_MONS - 1
	ld [wWildDormantCursor], a
	pop de
	pop bc
	ret

DormantWildMonPosition:
; a = index, returns a = species (0 if absent or elsewhere), d/e = tile.
; hl points to the dormant X field on success. Preserves bc.
	push bc
	call GetDormantWildSlot
	ld a, [wMapGroup]
	ld b, a
	ld a, [wMapNumber]
	ld c, a
	ld a, BANK(wWildMons)
	call .Read
	pop bc
	ret
.Read:
	call StackCallInWRAMBankA
	ld a, [hl]
	and a
	ret z
	push af
	ld de, DORMANT_WILD_GROUP
	add hl, de
	ld a, [hli]
	cp b
	jr nz, .other
	ld a, [hl]
	cp c
	jr nz, .other
	ld de, DORMANT_WILD_X - DORMANT_WILD_MAP
	add hl, de
	ld a, [hli]
	ld d, a
	ld e, [hl]
	dec hl
	pop af
	ret
.other
	pop af
	xor a
	ret

CountLocalWildMons:
; Separate shore water and land targets. Count prepared records in the
; approach band too, so a blocked activation cannot cause a spawn backlog.
	ld a, [wMapGroup]
	ld b, a
	ld a, [wMapNumber]
	ld c, a
	ld a, [wXCoord]
	sub WILD_ACTIVATION_MARGIN
	ld d, a
	ld a, [wYCoord]
	sub WILD_ACTIVATION_MARGIN
	ld e, a
	ld a, BANK(wWildMons)
	call .Census
	ld a, d
	ld [wWildLandResidents], a
	ld a, e
	ld [wWildWaterResidents], a
	ret

.Census:
	call StackCallInWRAMBankA
	ld hl, wWildCensusX
	ld a, d
	ld [hli], a
	ld a, e
	ld [hli], a
	ld a, b
	ld [hli], a
	ld [hl], c

	lb de, 0, 0
	ld hl, wWildMons
	ld c, NUM_WILD_MONS
.active
	ld a, [hl]
	and a
	call nz, .CountHabitat
	ld a, WILDMON_LENGTH
	call .Advance
	dec c
	jr nz, .active

	ld hl, wWildDormant
	ld c, NUM_DORMANT_WILD_MONS
.dormant
	ld a, [hl]
	and a
	jr z, .next
	push hl
	push bc
	ld bc, DORMANT_WILD_X
	add hl, bc
	ld a, [wWildCensusX]
	ld b, a
	ld a, [hli]
	sub b
	cp WILD_VISIBLE_COLUMNS + 2 * WILD_ACTIVATION_MARGIN
	jr nc, .not_local
	ld a, [wWildCensusY]
	ld b, a
	ld a, [hli]
	sub b
	cp WILD_VISIBLE_ROWS + 2 * WILD_ACTIVATION_MARGIN
	jr nc, .not_local
	inc hl
	inc hl
	ld a, [wWildCensusGroup]
	cp [hl]
	jr nz, .not_local
	inc hl
	ld a, [wWildCensusMap]
	cp [hl]
	jr z, .local
.not_local
	pop bc
	pop hl
	jr .next
.local
	pop bc
	pop hl
	call .CountHabitat
.next
	ld a, DORMANT_WILD_LENGTH
	call .Advance
	dec c
	jr nz, .dormant
	ret

.CountHabitat:
	push hl
	push bc
	ld bc, WILDMON_HABITAT
	add hl, bc
	ld a, [hl]
	pop bc
	pop hl
	cp HABITAT_WATER
	jr z, .water
	inc d
	ret
.water
	inc e
	ret

.Advance:
	add l
	ld l, a
	adc h
	sub l
	ld h, a
	ret

CheckDormantWildMonRoom:
; The spacing check includes dormant residents of this map.
	ld c, 0
.loop
	push de
	ld a, c
	call DormantWildMonPosition
	and a
	jr z, .next
	pop hl
	ld a, d
	sub h
	call WildMonAbs
	cp WILD_APART
	jr nc, .next_xy
	ld a, e
	sub l
	call WildMonAbs
	cp WILD_APART
	jr c, .crowded
.next_xy
	push hl
.next
	pop de
	inc c
	ld a, c
	cp NUM_DORMANT_WILD_MONS
	jr c, .loop
	and a
	ret
.crowded
	ld d, h
	ld e, l
	scf
	ret

RememberNewWildMon:
; Record the spawn before allocating graphics. Failed activation can be
; retried on a later step when the resident is outside the viewport again.
	push de
	call ReserveDormantWildSlot
	push hl
	ld a, [wMapGroup]
	ld b, a
	ld a, [wMapNumber]
	ld c, a
	ld a, BANK(wWildMons)
	call .Place
	pop hl
	ld d, h
	ld e, l
	ld hl, wWildWorkingMon
	call CopyWildMonIdentity
	pop de
	; Give placement and graphics separate steps unless a move in the
	; current direction could bring this particular sprite into the view.
	call WildMonApproachingView
	ret nc
	jmp TryActivateDormantWildMon
.Place:
	call StackCallInWRAMBankA
	push bc
	ld bc, DORMANT_WILD_X
	add hl, bc
	ld a, d
	ld [hli], a
	ld a, e
	ld [hli], a
	ld a, d
	ld [hli], a
	ld a, e
	ld [hli], a
	pop bc
	ld a, b
	ld [hli], a
	ld [hl], c
	ret

WildMonApproachingView:
; Carry if this off-screen tile would show after one more step in the
; current direction. Preserve the candidate coordinates.
	push de
	ld a, [wPlayerDirection]
	cp OW_UP
	jr z, .up
	cp OW_LEFT
	jr z, .left
	cp OW_RIGHT
	jr z, .right
	dec e ; move the reference point north one relative tile
	jr .imminent
.up
	inc e
	jr .imminent
.left
	inc d
	jr .imminent
.right
	dec d
.imminent
	call WildMonTileMayBeVisible
	pop de
	ret

TryActivateDormantWildMon:
; At most one activation per completed step, and only in the approach band
; outside the complete sprite footprint. No activation on camera-only turns.
	call FindFreeWildSlot
	jr c, .slots_full
	ld [wWildMonSpawnSlot], a
	; The renderer already composed the last frame. Check the global budget
	; before scanning records, then test the proposed row against live actors.
	ldh a, [hUsedOAMIndex]
	call CheckWildGraphicalRoom
	jr nc, .no_room
	lb bc, $ff, 0 ; b = fallback record, c = record being inspected
.loop
	push bc
	ld a, c
	call DormantWildMonPosition
	and a
	jr z, .next
	ld h, WILD_ACTIVATION_MARGIN
	call WildMonInTileBand
	jr nc, .next
	call WildMonTileMayBeVisible
	jr c, .record_in_view
	call WildMonApproachingView
	jr c, .check_tile
	pop bc
	ld a, b
	inc a
	jr nz, .advance ; only a projected entrant can improve on the fallback
	push bc
.check_tile
	call CheckWildMonCoordRoom
	jr c, .next
	push de
	call CheckWildMonObjects
	pop de
	jr c, .next
	call CheckWildMonRoom
	jr c, .next
	pop bc
	push bc
	push de
	call ValidateDormantWildRoamer
	pop de
	pop bc
	jr c, .advance
	jr .found
.record_in_view
	jr .next
.next
	pop bc
.advance
	inc c
	ld a, c
	cp NUM_DORMANT_WILD_MONS
	jr c, .loop
	ld a, b
	inc a
	jr z, .no_local_resident
	ld c, b
	ld a, c
	call DormantWildMonPosition
	jr .restore_actor
.no_local_resident
	and a
	ret
.slots_full
	and a
	ret
.no_room
	and a
	ret

.found
	push bc
	push de
	call CheckDormantLargeRoom
	pop de
	pop bc
	jr nc, .advance
	push bc
	push de
	call CanActivateWildMon
	pop de
	pop bc
	jr c, .ready
	push bc
	push de
	call CanShareDormantWildPalette
	pop de
	pop bc
	jr nc, .advance
.ready
	call WildMonApproachingView
	jr c, .restore_actor
	ld b, c
	jr .advance
.restore_actor
	; Copy identity into the active bank, keeping the dormant record until
	; the engine has successfully allocated the graphical object.
	push de
	ld a, c
	call GetDormantWildSlot
	push hl
	push hl
	ld a, [wWildMonSpawnSlot]
	call GetWildMonSlot
	ld d, h
	ld e, l
	pop hl
	call CopyWildMonIdentity
	call SetWildMonOrigin
	pop hl
	pop de
	push hl
	call ActivateWildMon
	pop hl
	ret c
	; bc is rebuilt after the engine call, which uses its own scratch.
	push hl
	ld a, [wWildMonSpawnSlot]
	add FIRST_WILD_OBJECT
	call GetMapObject
	ld a, [bc]
	call GetObjectStruct
	pop hl
	ld a, BANK(wWildMons)
	call .TakeHome
	ld hl, OBJECT_INIT_X
	add hl, bc
	ld [hl], d
	inc hl
	ld [hl], e
	scf
	ret

.TakeHome:
	call StackCallInWRAMBankA
	ld [hl], 0 ; release the dormant record
	ld de, DORMANT_WILD_HOME_X
	add hl, de
	ld d, [hl]
	inc hl
	ld e, [hl]
	ret

ValidateDormantWildRoamer:
; c = dormant record already known to belong to the current map. A roaming
; legendary that moved elsewhere or was caught cannot wake from this record.
	ld a, c
	call GetDormantWildSlot
	push hl
	ld de, WILDMON_BATTLETYPE
	add hl, de
	ld a, BANK(wWildMons)
	call GetFarWRAMByte
	cp BATTLETYPE_ROAMING
	jr nz, .keep
	pop hl
	push hl
	ld a, BANK(wWildMons)
	call GetFarWRAMByte
	ld b, a
	ld hl, wRoamMon1Species
	ld de, wRoamMon1End - wRoamMon1
	ld c, 3
.loop
	ld a, [hl]
	cp b
	jr z, .check_map
	add hl, de
	dec c
	jr nz, .loop
	jr .discard
.check_map
	assert wRoamMon1MapGroup == wRoamMon1Species + 2
	inc hl
	inc hl
	ld a, [wMapGroup]
	cp [hl]
	jr nz, .discard
	inc hl
	ld a, [wMapNumber]
	cp [hl]
	jr nz, .discard
.keep
	pop hl
	and a
	ret
.discard
	pop hl
	ld a, BANK(wWildMons)
	call StackCallInWRAMBankA
	ld [hl], 0
	scf
	ret

CanShareDormantWildPalette:
; Only neutral, ordinary habitat tiles can use this fast path. Forms and
; shininess must resolve to the exact palette already owned by a live actor.
	push bc
	call GetCoordTileCollision
	pop bc
	cp COLL_FLOOR
	jr z, .neutral
	cp COLL_TALL_GRASS
	jr z, .neutral
	cp COLL_LONG_GRASS
	jr z, .neutral
	cp COLL_WATER
	jr z, .neutral
	and a
	ret
.neutral
	ld a, c
	call GetDormantWildSlot
	ld de, wWildWorkingMon
	call CopyWildMonIdentity
	ld hl, wWildWorkingMon
	ld a, [hli]
	ld [wCurIcon], a
	ld a, [hli]
	ld [wCurIconForm], a
	ld a, [hl]
	ld [wCurIconShiny], a
	farcall GetOverworldMonIconPalette
	farcall HasUsedNeutralObjPalette
	ret nc
.palette_shared
	ret

CanActivateWildMon:
; Budget palettes independently of the OAM and object structure checks.
	call CountWildMons
	cp WILD_MON_USUAL_MAX
	ld e, 7
	jr c, .got_limit
	dec e
.got_limit
	ld a, [wUsedObjectPals]
	ld c, 0
.count
	and a
	jr z, .done
	ld b, a
	dec a
	and b
	inc c
	jr .count
.done
	ld a, c
	cp e
	ret c
.palette_rejected
	xor a
	ret

AdjustForLarge:
; In: e = OAM bytes committed (as last drawn). Out: e = what to compare against the
; room, carry on overflow. Unchanged unless a large actor is out, or due (the lead
; is one and will follow). Its room is its widest facing, not the pose it shows now,
; and the wild residents count as full bodies: those admitted together at map entry
; have not been drawn yet, so the committed figure is still short.
	ld a, [wObject10Struct + OBJECT_FLAGS2]
	bit LARGE_ACTOR_F, a
	jr z, .not_out
	push bc
	push de
	farcall LargeActorOAMBytes
	pop de
	pop bc
	cpl
	add WILD_LARGE_OAM + 1 ; WILD_LARGE_OAM - current
	jr .reserve

.not_out
	push bc
	push de
	farcall LeadIsLarge
	pop de
	pop bc
	ret nc
	ld a, WILD_LARGE_OAM
.reserve
	add e
	ret c
	ld e, a
	push bc
	push de
	call CountWildMons
	pop de
	pop bc
	swap a
	add WILD_LARGE_OAM
	ret c
	cp e
	jr c, .keep
	ld e, a
.keep
	and a
	ret

CheckWildGraphicalRoom:
; a = bytes already committed to object facings, estimated on covered entry.
; Carry means room for one more four-entry body plus the reserve. Weather
; owns the prefix and gets four additional entries while active or clearing.
; A large resident counts at its widest facing, not the one it shows now.
	ld e, a
	call AdjustForLarge
	jr c, .no
	ld a, [wCurWeather]
	ld hl, wOverworldWeatherCooldown
	or [hl]
	ld a, OAM_SIZE - WILD_FACING_OAM - WILD_OAM_RESERVE
	jr z, .compare
	sub WILD_FACING_OAM
.compare
	cp e
	jr c, .no
	; Match CopyObjectStruct's availability check without requesting graphics.
	ld hl, wObjectStructs + OBJECT_LENGTH + OBJECT_MAP_OBJECT_INDEX
	ld de, OBJECT_LENGTH
	ld b, NUM_OBJECT_STRUCTS - 1
.check_struct
	ld a, [hl]
	inc a
	jr z, .available
	add hl, de
	dec b
	jr nz, .check_struct
.no
	and a
	ret
.available
	scf
	ret

LargeWildOAMRoom::
; Carry if the last frame left room for a native-size body (the widest facing is
; sixteen entries, not the four CheckWildGraphicalRoom assumes) plus the reserve.
	ldh a, [hUsedOAMIndex]
	ld e, a
	call AdjustForLarge
	jr c, .none
	ld a, [wCurWeather]
	ld hl, wOverworldWeatherCooldown
	or [hl]
	ld a, OAM_SIZE - WILD_LARGE_OAM - WILD_OAM_RESERVE
	jr z, .compare
	sub WILD_FACING_OAM
.compare
	cp e
	ccf
	ret

.none
	and a
	ret

CheckDormantLargeRoom:
; c = dormant record. Carry if it may be activated now: a native-size one needs
; the object block and the sprite room, anything else always may. Without this a
; record that cannot come out would be retried first every step and starve the rest.
	push bc
	ld a, c
	call GetDormantWildSlot
	ld a, BANK(wWildMons)
	call .Read ; a = species, e = form
	pop bc
	push bc
	farcall LargeWildMayActivate
	pop bc
	ret

.Read:
	call StackCallInWRAMBankA
	ld a, [hli]
	ld d, a
	ld a, [hl]
	and SPECIESFORM_MASK
	ld e, a
	ld a, d
	ret

ActivateWildMon:
; d/e = tile, wWildMonSpawnSlot = graphical slot with identity assigned.
; Return carry on allocation failure.
	push de
	ld a, [wWildMonSpawnSlot]
	call GetWildMonSlot
	ld de, WILDMON_HABITAT
	add hl, de
	ld a, BANK(wWildMons)
	call GetFarWRAMByte
	cp HABITAT_WATER
	ld a, SPRITEMOVEDATA_WILD_MON
	jr nz, .movement
	ld a, SPRITEMOVEDATA_WILD_MON_SWIM
.movement
	push af
	ld a, [wWildMonSpawnSlot]
	add FIRST_WILD_OBJECT
	ldh [hMapObjectIndexBuffer], a
	call GetMapObject
	ld h, b
	ld l, c
	ld [hl], UNASSOCIATED_MAPOBJECT
	inc hl
	ld [hl], SPRITE_WILD_MON
	inc hl
	pop af
	pop de
	push de
	ld [hl], e
	inc hl
	ld [hl], d
	inc hl
	ld [hli], a ; movement
	xor a
	ld [hli], a ; radius
	ld [hli], a ; palette
	dec a
	ld [hli], a ; time of day
	ld a, OBJECTTYPE_SCRIPT
	ld [hli], a
	ld a, [wWildMonSpawnSlot]
	ld [hli], a ; sight range supplies the graphical slot during loading
	xor a
	ld [hli], a
	ld [hli], a ; script (WildMonEncounter handles it)
	dec a
	ld [hli], a
	ld [hl], a ; event flag: none

.load_graphics
	farcall CopyObjectStruct
	pop de
	jr c, .failed
	ld a, [wWildMonSpawnSlot]
	add FIRST_WILD_OBJECT
	call GetMapObject
	ld a, [bc]
	call GetObjectStruct
	ld hl, OBJECT_LAST_MAP_X
	add hl, bc
	ld [hl], d
	inc hl
	ld [hl], e
.graphics_ready
	and a
	ret
.failed
	ld a, [wWildMonSpawnSlot]
	call RemoveWildMon
	scf
	ret
