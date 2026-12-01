GlowCollisions:
; Indexed by collision byte, with neutral entries for ordinary terrain.
MACRO glow_collision
	ds \1 - (@ - GlowCollisions), OBJ_GLOW_NONE
	db \2
ENDM
	glow_collision COLL_CAMPFIRE_GLOW,    OBJ_GLOW_DAY
	glow_collision COLL_AQUARIUM_GLOW,    OBJ_GLOW_AQUARIUM
	glow_collision COLL_LANTERN_GLOW,     OBJ_GLOW_LANTERN
	glow_collision COLL_LAVA_GLOW,        OBJ_GLOW_LAVA
	glow_collision COLL_SHRINE_LAMP_GLOW, OBJ_GLOW_DRAGON_SHRINE
	glow_collision COLL_CAVE_MOUTH_GLOW,  OBJ_GLOW_NITE
	glow_collision COLL_LADDER_GLOW,      OBJ_GLOW_LAVA
	glow_collision COLL_RIGHT_WALL_GLOW,  OBJ_GLOW_DRAGON_SHRINE
	glow_collision COLL_LEFT_WALL_GLOW,   OBJ_GLOW_DRAGON_SHRINE
	ds $100 - (@ - GlowCollisions), OBJ_GLOW_NONE
PURGE glow_collision
