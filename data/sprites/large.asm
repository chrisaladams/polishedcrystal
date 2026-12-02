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
