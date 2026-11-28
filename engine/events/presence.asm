; The Presence layer, version 1 (The Awakening of Johto; docs/johto-expansion-proposal.md section 5, docs/slice4.md).
; The beasts' roaming is untouched. This only reads where each roamer is (wRoamMon1 to 3: Raikou, Entei, Suicune):
;  - a sighting plays once per beast per day when the player stands on the map the beast is on, under the beast's
;    own condition (Raikou in a thunderstorm, Entei at night, Suicune at dawn). It is an observation, never a battle:
;    afterwards the beast moves on through the existing relocation (JumpRoamMon).
;  - a rumor names the map one living beast is on right now.
; Nothing is written to the roamers except that move; a caught beast (map group N/A) never appears.

DEF NUM_BEASTS EQU 3

BeastStructs:
	dw wRoamMon1 ; Raikou
	dw wRoamMon2 ; Entei
	dw wRoamMon3 ; Suicune

GetBeastStruct:
; hl = the roamer struct of beast b (0 to 2). Clobbers a, de.
	ld a, b
	add a
	ld e, a
	ld d, 0
	ld hl, BeastStructs
	add hl, de
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ret

BeastIsHere:
; carry if beast b is alive and on the map the player is standing on. Clobbers a, hl, de.
	call GetBeastStruct
	ld a, [hl] ; species
	and a
	jr z, .no
	ld de, wRoamMon1MapGroup - wRoamMon1
	add hl, de
	ld a, [hli]
	cp GROUP_N_A
	jr z, .no
	ld e, a
	ld a, [wMapGroup]
	cp e
	jr nz, .no
	ld a, [wMapNumber]
	cp [hl]
	jr nz, .no
	scf
	ret
.no
	and a
	ret

BeastConditionMet:
; carry if beast b's own condition holds now.
	ld a, b
	and a
	jr z, .raikou
	dec a
	jr z, .entei
	ld a, [wTimeOfDay]
	and a ; MORN
	jr z, .yes
	jr .no
.entei
	ld a, [wTimeOfDay]
	cp NITE
	jr z, .yes
	jr .no
.raikou
	ld a, [wCurWeather]
	cp OW_WEATHER_THUNDERSTORM
	jr nz, .no
.yes
	scf
	ret
.no
	and a
	ret

CheckPresenceSighting::
; Every idle overworld frame (CheckTimeEvents): carry, with the scene queued, if a beast should be seen now.
	ld a, [wEnvironment]
	cp FIRST_INDOOR_ENV
	jr nc, .no
	ld b, 0
.next
	push bc
	call BeastIsHere
	pop bc
	jr nc, .skip
	push bc
	call BeastConditionMet
	pop bc
	jr nc, .skip
	; once a day: the counter holds the weekday of the last sighting, plus one
	push bc
	ld a, ADVC_SIGHT_RAIKOU
	add b
	ld c, a
	call GetAdventureCounter
	pop bc
	ld d, a
	ld a, [wCurDay]
	inc a
	cp d
	jr z, .skip
	push bc
	ld a, ADVC_SIGHT_RAIKOU
	add b
	ld c, a
	ld a, [wCurDay]
	inc a
	ld b, a
	call SetAdventureCounter
	pop bc
	ld a, b
	ldh [hScriptVar], a
	ld a, b
	and a
	ld hl, RaikouSightingScript
	jr z, .go
	dec a
	ld hl, EnteiSightingScript
	jr z, .go
	ld hl, SuicuneSightingScript
.go
	ld a, BANK(RaikouSightingScript)
	call CallScript
	scf
	ret
.skip
	inc b
	ld a, b
	cp NUM_BEASTS
	jr c, .next
.no
	xor a
	ret

PresenceMoveOn:
; The beast in hScriptVar (0 to 2) moves on to another map, by the same rule that moves roamers anywhere.
	ldh a, [hScriptVar]
	cp NUM_BEASTS
	ret nc
	ld b, a
	call GetBeastStruct
	ld a, [hl]
	and a
	ret z
	push hl
	farcall JumpRoamMon
	pop hl
	ld de, wRoamMon1MapGroup - wRoamMon1
	add hl, de
	ld a, b
	ld [hli], a
	ld [hl], c
	ret

PresenceRumor:
; hScriptVar = 1 + the beast (Raikou, Entei, Suicune) a rumor is told about, 0 if none is out. The map's name is in wStringBuffer1.
; It starts at a beast chosen by the weekday and takes the first living one from there.
	ld a, [wCurDay]
.mod
	cp NUM_BEASTS
	jr c, .have
	sub NUM_BEASTS
	jr .mod
.have
	ld b, a
	ld c, NUM_BEASTS
.try
	push bc
	call GetBeastStruct
	ld a, [hl]
	and a
	jr z, .next
	ld de, wRoamMon1MapGroup - wRoamMon1
	add hl, de
	ld a, [hli]
	cp GROUP_N_A
	jr z, .next
	ld b, a
	ld c, [hl]
	call GetWorldMapLocation
	ld e, a
	farcall GetLandmarkName
	pop bc
	ld a, b
	inc a
	ldh [hScriptVar], a
	ret
.next
	pop bc
	inc b
	ld a, b
	cp NUM_BEASTS
	jr c, .nowrap
	ld b, 0
.nowrap
	dec c
	jr nz, .try
	xor a
	ldh [hScriptVar], a
	ret

PresenceTrailNote::
; Before the roamers move (UpdateRoamMons): remember where each living beast is, as the place it is about to leave. Clobbers everything.
; (The roamers are in the default WRAM bank, the trail in bank 5: each beast is read first, then stored.)
	ld c, 0
.beast
	push bc
	ld b, c
	call GetBeastStruct
	ld a, [hl] ; species
	and a
	jr z, .none
	ld de, wRoamMon1MapGroup - wRoamMon1
	add hl, de
	ld a, [hli]
	cp GROUP_N_A
	jr z, .none
	ld d, a
	ld e, [hl]
	jr .store
.none
	ld d, -1
	ld e, -1
.store
	pop bc
	push bc
	call PresenceTrailStore
	pop bc
	inc c
	ld a, c
	cp NUM_BEASTS
	jr c, .beast
	ret

PresenceTrailGet:
; de = the map beast c was on before its last move
	ld a, BANK(wBeastTrail)
	call StackCallInWRAMBankA
	ld hl, wBeastTrail
	ld a, c
	add a
	ld c, a
	ld b, 0
	add hl, bc
	ld a, [hli]
	ld d, a
	ld e, [hl]
	ret

PresenceTrailStore:
; beast c's trail becomes the map de
	ld a, BANK(wBeastTrail)
	call StackCallInWRAMBankA
	ld hl, wBeastTrail
	ld a, c
	add a
	ld c, a
	ld b, 0
	add hl, bc
	ld a, d
	ld [hli], a
	ld [hl], e
	ret

PresenceTracks:
; hScriptVar = what the ground here shows: 0 nothing, 1 to 3 a beast is on this map now (Raikou, Entei, Suicune), 4 to 6 it left this map at its last move
	ld a, [wEnvironment]
	cp FIRST_INDOOR_ENV
	jr nc, .nothing
	ld b, 0
.here
	push bc
	call BeastIsHere
	pop bc
	jr c, .found_here
	inc b
	ld a, b
	cp NUM_BEASTS
	jr c, .here
	; none is here now: did one leave from here?
	ld b, 0
.trail
	push bc
	ld c, b
	call PresenceTrailGet
	pop bc
	ld a, [wMapGroup]
	cp d
	jr nz, .next
	ld a, [wMapNumber]
	cp e
	jr nz, .next
	ld a, b
	add 4
	ldh [hScriptVar], a
	ret
.next
	inc b
	ld a, b
	cp NUM_BEASTS
	jr c, .trail
.nothing
	xor a
	ldh [hScriptVar], a
	ret
.found_here
	ld a, b
	inc a
	ldh [hScriptVar], a
	ret

PresenceLastReadSwap:
; beast b (0 Raikou, 1 Entei), the current map de: nz and it is stored if it differs from the last map that beast's tracks were read on, z if the same
	ld a, BANK(wBeastLastRead)
	call StackCallInWRAMBankA
	push bc
	ld hl, wBeastLastRead
	ld a, b
	add a
	ld c, a
	ld b, 0
	add hl, bc
	ld a, [hli]
	cp d
	jr nz, .diff
	ld a, [hl]
	cp e
	jr z, .same
.diff
	ld [hl], e
	dec hl
	ld [hl], d
	pop bc
	or 1
	ret
.same
	pop bc
	xor a
	ret

PresenceTracksChain:
; After PresenceTracks (hScriptVar = its result, unchanged here): reading Raikou's tracks in a thunderstorm, or Entei's at any time, on a
; map different from the last one grows that beast's chain (ADVC_LEDGER_RAIKOU / ADVC_TRAIL_ENEI), the way following them across the roads does.
	ldh a, [hScriptVar]
	and a
	ret z
	push af
	cp 4
	jr c, .fresh
	sub 3
.fresh
	dec a ; 0 Raikou, 1 Entei, 2 Suicune
	cp 2
	jr nc, .done
	ld b, a
	and a
	jr nz, .go
	ld a, [wCurWeather]
	cp OW_WEATHER_THUNDERSTORM
	jr nz, .done
.go
	ld a, [wMapGroup]
	ld d, a
	ld a, [wMapNumber]
	ld e, a
	push bc
	call PresenceLastReadSwap
	pop bc
	jr z, .done
	ld a, ADVC_LEDGER_RAIKOU
	add b
	ld c, a
	call GetAdventureCounter
	inc a
	ld b, a
	call RaiseAdventureCounter
.done
	pop af
	ldh [hScriptVar], a
	ret
