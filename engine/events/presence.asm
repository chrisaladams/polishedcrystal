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
