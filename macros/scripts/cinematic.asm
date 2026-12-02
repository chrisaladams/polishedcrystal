; Link Edition: story scene effects, for map scripts (engine/events/cinematic.asm).
; With the engine's own earthquake, showemote, cry, playsound, musicfadeout,
; applymovement and pause, a scene is written like this:
;
;	scene_begin
;	musicfadeout MUSIC_NONE, 16
;	scene_tint TINT_DARK
;	scene_silhouette
;	cry MEWTWO
;	scene_flash 2
;	scene_end            ; palettes and the map's music back as they were

MACRO scene_begin
; Keep the palettes to come back to; no weather lightning until scene_end.
	callasm CinematicBegin
ENDM

MACRO scene_end
; Fade back to the palettes the scene began with, and restart the map's music
; if the scene changed it.
	callasm CinematicEnd
ENDM

MACRO scene_end_keep_music
; As scene_end, but leave the music as the scene left it: for a scene that
; leads straight into a battle, whose music takes over.
	callasm CinematicEndKeepMusic
ENDM

MACRO scene_tint
; Blend everything on screen halfway toward TINT_* \1.
	setval \1
	callasm CinematicTint
ENDM

MACRO scene_pulse
; Tint toward TINT_* \1 and back, three times.
	setval \1
	callasm CinematicPulse
ENDM

MACRO scene_flash
; \1 white flashes (1-3; each is a few frames).
	setval \1
	callasm CinematicFlash
ENDM

MACRO scene_silhouette
; Every sprite black, for a reveal (scene_end or scene_restore undoes it).
	callasm SetBlackObjectPals
ENDM

MACRO scene_shadow
; Object \1 (PLAYER or a map object) as a black shadow, the others as they
; are; scene_unshadow or scene_end gives its colors back.
	setval \1
	callasm CinematicShadow
ENDM

MACRO scene_unshadow
; Object \1's own colors back: a reveal.
	setval \1
	callasm CinematicUnshadow
ENDM

MACRO scene_move
; Object \1 takes the movement data \2 (as applymovement). \3, \4 = the movement's NET displacement in squares (dx, dy: signed). The movement
; runs only if the object has a struct and both its square and the square it ends on lie inside the window where the engine updates
; objects; otherwise it is SKIPPED (the object stays where it is) and the script goes on, instead of waiting forever (docs/offscreen-movement.md).
; So a scene must never depend on where a skipped object ends: follow it with disappear (it leaves either way) or place it afterwards.
	setval \1
	callasm CinematicMoveCheck
	db \3, \4
	iffalsefwd .skip\@
	applymovement \1, \2
.skip\@
ENDM

MACRO reward_point
; An adventure's end, where a reward could be attached (data/events/rewards.asm). A no-op until the Rewards review.
	setval \1
	farscall RewardPointFar
ENDM

MACRO scene_enter
; Object \1 comes on from past the screen's edge toward \2 (DOWN, UP, LEFT,
; RIGHT), in line with the player, and walks up beside them (appear, too).
	assert (\1) < 32 && (\2) < 4, "scene_enter OBJECT, DIRECTION"
	setval (\2) << 5 | (\1)
	callasm CinematicEnter
ENDM

MACRO scene_title
; A title card: the screen fades to black, the line at \1 (in this bank, up
; to 18 characters) shows centered in white for about two seconds (A or B
; sooner), and the map comes back.
	callasm CinematicTitle
	dw \1
ENDM

MACRO scene_weather
; The scene's weather (OW_WEATHER_RAIN, _SNOW, _THUNDERSTORM, _SANDSTORM,
; _CHERRY_BLOSSOMS, or _NONE for a clear sky) until scene_end.
	setval \1
	callasm CinematicWeather
ENDM

MACRO scene_place
; Object \1 placed \2 tiles right and \3 down from the player (negative:
; left, up), ready for appear: a scene's cast around the player wherever
; they stand (on screen: -4 to 5 across, -4 to 4 down).
	callasm CinematicPlace
	db \1, LOW(\2), LOW(\3)
ENDM

MACRO scene_clone
; A SPRITE_MON_ICON object \1 made to look like your party's Pokemon \2 (from
; 0; the first if there aren't that many), for the next appear.
	callasm CinematicClone
	db \1, \2
ENDM

MACRO scene_restore
; The map's own palettes back at once, the scene still on.
	callasm CinematicRestoreNow
ENDM

MACRO scene_follower_away
; The follower Pokemon put away for the scene (a crowded one: its sprites are
; needed); it comes back under the player at their first step afterwards.
	callasm CinematicFollowerAway
ENDM

MACRO scene_pan
; The camera moves \2 steps (1-15) toward \1 (DOWN, UP, LEFT, RIGHT), the
; player hidden, the follower put away; the script waits until it's there.
; End with scene_pan_back, given the same \1 and \2.
	assert 1 <= (\2) && (\2) <= 15, "scene_pan takes 1-15 steps"
	setval (\1) << 4 | (\2)
	callasm CinematicPan
ENDM

MACRO scene_pan_back
; The camera back to the player (\1 and \2 as scene_pan had them), who is
; shown again, the follower under them.
	assert 1 <= (\2) && (\2) <= 15, "scene_pan_back takes 1-15 steps"
	setval ((\1) ^ 1) << 4 | (\2) | $80
	callasm CinematicPan
	callasm CinematicPanEnd
ENDM

MACRO scene_reload_map
; The map's palettes as a story event left them become the ones the scene
; goes back to (scene_restore, scene_end).
	callasm CinematicReloadMap
ENDM

MACRO scene_sky
; A cut to the dawn sky and a step of what happens there (SKY_* \1, in order: BEGIN, APPROACH, RAINBOW, FLASH, BLOOM, HOVER, DEPART, END): the map's
; screen is taken over until SKY_END, which brings it back exactly as it was. Between steps the script may play a cry, music or sounds.
	setval \1
	callasm CinematicSky
ENDM

MACRO scene_flyover
; Ho-Oh passes over the live map (the map and its people stay; sprites only): \1 = 0 from right to left above the player, 1 from left to right below. With
; scene_silhouette first, it is a black shadow crossing the world; the script waits until it is gone.
	setval \1
	callasm CinematicFlyover
ENDM

MACRO scene_mobs_return_all
; all of those that left come back at once (after the staggered ones: there may be more than the script counted)
	callasm FlightShowAll
ENDM

MACRO scene_flyby
; one legendary pass over the live map (engine/events/flyby.asm): 0 Moltres, 1 Zapdos, 2 Articuno, 3 Lugia rising from the water
	setval \1
	callasm CinematicFlyby
ENDM

MACRO scene_mobs_leave
; one wild Pokemon or follower in sight leaves it (call again for the next; engine/events/flight.asm)
	callasm FlightHideNext
ENDM

MACRO scene_mobs_return
; one of those that left comes back
	callasm FlightShowNext
ENDM

MACRO scene_flight
; Ho-Oh's flight over the live map (engine/events/flight.asm): Ho-Oh, its shadow on the ground, a sparkle trail, the Rainbow Feather falling from it and a rainbow
; behind it; the script waits until it has gone. Wild Pokemon and the follower are out of sight meanwhile.
	callasm CinematicFlight
ENDM
