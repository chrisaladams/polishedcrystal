; Native-size ("large") overworld Pokemon (Link Edition prototype).
;
; A large actor keeps its own proportions instead of the 16x16 follower
; frame. It owns object structs 10-12 as one block: its standing frames live
; in VRAM1 tiles 24-59 and its walking frames in tiles 88-123, so every
; direction and pose is resident at once and a turn never rewrites VRAM.
; (That is why a direction change costs no streaming and cannot show a
; half-updated sprite.) Struct 10 carries LARGE_ACTOR in OBJECT_FLAGS2; the
; flag is cleared with the struct. Ordinary objects only use structs 1-9
; while it is there. Only one large actor exists at a time; the follower
; falls back to its 16x16 sprite when the block is taken, and a wild one
; stays dormant.

LargeObjectPlan::
; Called by CopyObjectStruct with bc = the map object about to get a struct.
; Sets wLargePlan (LARGE_PLAN_*) and wLargeSearchLimit.
	xor a
	ld [wLargePlan], a
	ld a, NUM_OBJECT_STRUCTS
	ld [wLargeSearchLimit], a
	ld a, [wObject10Struct + OBJECT_FLAGS2]
	bit LARGE_ACTOR_F, a
	jr z, .no_resident
	ld a, FIRST_LARGE_STRUCT
	ld [wLargeSearchLimit], a
	jr .reserved
.no_resident
	; a large follower is reserved its block before anything else can take it
	call LeadIsLarge
	jr nc, .reserved
	ld a, FIRST_LARGE_STRUCT
	ld [wLargeSearchLimit], a
.reserved
	ld hl, MAPOBJECT_SPRITE
	add hl, bc
	ld a, [hl]
	cp SPRITE_FOLLOWER_MON
	jr z, .follower
	cp SPRITE_WILD_MON
	ret nz
	ld a, TRUE
	ldh [hIsMapObject], a
	push bc
	farcall GetWildMonSpriteSpecies ; a = species, d = shininess, e = form
	pop bc
	call IsLargeSpecies
	ret nc
	; a wild one waits (it stays dormant) while the follower has the block, or has
	; it reserved: large followers come before optional wild Pokemon
	ld a, LARGE_PLAN_REFUSE
	push af
	call LeadIsLarge
	jr c, .wild_refused
	call .WildMayHaveBlock
	jr nc, .wild_refused
	pop af
	ld a, LARGE_PLAN_LARGE
	jr .set
.wild_refused
	pop af
	jr .set

.WildMayHaveBlock:
; carry if the block is free and the last frame left room for sixteen entries
	call .BlockIsFree
	ret nz ; (nc)
	farjp LargeWildOAMRoom

.follower
	ld a, [wFollowerPersonality + 1]
	and SPECIESFORM_MASK
	ld e, a
	ld a, [wFollowerSpecies]
	call IsLargeSpecies
	ret nc
	call .BlockIsFree
	ret nz ; the block is taken: the follower uses its 16x16 sprite
	ld a, LARGE_PLAN_LARGE
.set
	ld [wLargePlan], a
	ret

.BlockIsFree:
; z if object structs 10-12 are all unassociated
	ld a, [wObject10Struct + OBJECT_MAP_OBJECT_INDEX]
	ld hl, wObject11Struct + OBJECT_MAP_OBJECT_INDEX
	and [hl]
	ld hl, wObject12Struct + OBJECT_MAP_OBJECT_INDEX
	and [hl]
	inc a ; $ff -> 0
	ret

LargeWildMayActivate::
; Species a (form e) of a dormant wild record: carry if it may come out now.
	call IsLargeSpecies
	jr c, .large
	scf
	ret

.large
	call LeadIsLarge
	jr c, .no
	jmp LargeObjectPlan.WildMayHaveBlock

.no
	and a
	ret

LeadIsLarge::
; Carry if there is, or should be, a following Pokemon with native-size art.
	ld a, [wFollowerPersonality + 1]
	and SPECIESFORM_MASK
	ld e, a
	ld a, [wFollowerSpecies]
	call IsLargeSpecies
	ret nc
	push bc ; (the caller's map object)
	farcall CanHaveFollower ; carry if there should be none now
	ccf
	pop bc
	ret

IsLargeSpecies::
; Carry if species a (form e) has native-size art.
IF DEF(LARGE_FOLLOWERS)
	cp CHARIZARD
	jr nz, .no
	ld a, e
	cp PLAIN_FORM + 1 ; (no form, or the plain one)
	jr nc, .no
	scf
	ret
ENDC
.no
	and a
	ret

LargeLoadWanted::
; Carry if the sprite GetUsedSprite is loading belongs to a large actor.
	ld a, [wLargePlan]
	cp LARGE_PLAN_LARGE
	jr z, .yes
	ldh a, [hObjectStructIndexBuffer]
	cp FIRST_LARGE_STRUCT
	jr nz, .no
	ld a, [wObject10Struct + OBJECT_FLAGS2]
	bit LARGE_ACTOR_F, a
	jr z, .no
.yes
	scf
	ret

.no
	and a
	ret

LoadLargeActorGFX::
; Put the whole strip (standing frames, then walking frames) in VRAM1 where
; structs 10-12 keep their tiles. Request2bpp finishes before it returns, so
; the object is drawn with all of its tiles. Returns carry.
	call .Build
	ld hl, vTiles0 tile LARGE_STAND_TILE0
	ld de, wDecompressScratch
	ld c, LARGE_STAND_TILES
	call .ToVram
	ld hl, vTiles0 tile LARGE_WALK_TILE0
	ld de, wDecompressScratch + LARGE_STAND_TILES tiles
	ld c, LARGE_STAND_TILES
	call .ToVram
	scf
	ret

.Build:
	call RunFunctionInWRA6
	ld hl, LargeActorGFX
	ld a, BANK(LargeActorGFX)
	ld de, wDecompressScratch
	jmp FarDecompressToDE

.ToVram:
	ldh a, [rVBK]
	push af
	ld a, 1
	ldh [rVBK], a
	call Request2bppInWRA6
	pop af
	ldh [rVBK], a
	ret
