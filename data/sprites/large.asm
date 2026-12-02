; Native-size ("large") overworld Pokemon: facing tables are in this bank so
; InitSprite can read them; the art itself is private (see
; utils/followers/anima/make_large.py) and is only present in overlay builds.
IF DEF(LARGE_FOLLOWERS)
	INCLUDE "data/sprites/large_private.asm"
ELSE
for n, 16
FacingLarge{d:n}::
	db 0
endr
ENDC

LargeActorOAMBytes::
; OAM bytes the large actor in object struct 10 uses for its current facing.
	ld a, [wObject10Struct + OBJECT_FACING]
	cp FACING_STEP_RIGHT_3 + 1
	jr nc, .none
	add FACING_LARGE_0
	ld l, a
	ld h, 0
	add hl, hl
	ld bc, Facings
	add hl, bc
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ld a, [hl]
	add a
	add a
	assert OBJ_SIZE == 4
	ret

.none
	xor a
	ret
