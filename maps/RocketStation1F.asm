; The Rocket Research Station, floor 1 (The Awakening of Johto, section 6.F): a hidden Rocket facility behind the Lake of Rage. Power routing:
; three switches thrown in the order the maintenance log gives open the sealed door. Scripts are in data/events/station.asm.

RocketStation1F_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events

	def_bg_events
	bg_event  3,  0, BGEVENT_READ, RocketStation1FLogScript
	bg_event  0,  2, BGEVENT_READ, RocketStation1FSwitchAScript
	bg_event  0,  9, BGEVENT_READ, RocketStation1FSwitchBScript
	bg_event  0, 13, BGEVENT_READ, RocketStation1FSwitchCScript
	bg_event  3, 17, BGEVENT_READ, RocketStation1FDoorScript
	bg_event  1, 17, BGEVENT_READ, RocketStation1FOutScript

	def_object_events

RocketStation1FLogScript:
	farsjump StationLogFar

RocketStation1FSwitchAScript:
	farsjump StationSwitchAFar

RocketStation1FSwitchBScript:
	farsjump StationSwitchBFar

RocketStation1FSwitchCScript:
	farsjump StationSwitchCFar

RocketStation1FDoorScript:
	farsjump StationDoorFar

RocketStation1FOutScript:
	farsjump StationOutFar
