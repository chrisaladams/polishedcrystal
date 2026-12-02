; Link Edition: story scene effects (engine/events/cinematic.asm,
; macros/scripts/cinematic.asm)

; scene_tint colors (CinematicTintColors): each tint blends every color on
; screen halfway to its own, so two in a row go three quarters of the way
	const_def
	const TINT_DARK   ; toward black: night falling, a cave's depths
	const TINT_GREEN  ; Celebi, the forest's power
	const TINT_RED    ; danger, fire
	const TINT_BLUE   ; water, cold, the sea's guardians
	const TINT_PURPLE ; psychic power, Mewtwo, the Unown
	const TINT_GOLD   ; sunrise, Ho-Oh, a trophy
	const TINT_WHITE  ; mist, a dream, a memory
DEF NUM_TINTS EQU const_value

; wCinematicFlags
	const_def
	const CINEMATIC_ACTIVE_F ; between scene_begin and scene_end (no lightning)
; bits 1-3: the scene's weather (scene_weather), OW_WEATHER_* + 1; 0 for the map's own
DEF CINEMATIC_WEATHER_SHIFT EQU 1
DEF CINEMATIC_WEATHER_MASK EQU %111 << CINEMATIC_WEATHER_SHIFT
assert NUM_OW_WEATHERS + 1 <= %111 + 1

; scene_sky steps (engine/events/sky_shot.asm, docs/cinematic-phase2-ho-oh.md)
	const_def
	const SKY_BEGIN    ; to a dawn sky: the screen is taken over (tiles, palettes), faded in
	const SKY_APPROACH ; a speck climbs out of the horizon glow and grows (the light warms)
	const SKY_RAINBOW  ; the sky's bands run through the spectrum while the flyer crosses
	const SKY_FLASH    ; a white flash, and the great silhouette fills the sky
	const SKY_BLOOM    ; the silhouette takes its colors
	const SKY_HOVER    ; wings beating, the plumage shimmering
	const SKY_DEPART   ; the silhouette shrinks away over the top of the sky
	const SKY_END      ; fade out, and the map comes back as it was
DEF NUM_SKY_STEPS EQU const_value
