# Cinematic Phase 1: first-pass review

Branch `claude/sleepy-ramanujan-kc278b`. **Emulator evidence** (PyBoy for capture and replay; SameBoy CGB-E for the scenes that were changed). Nothing here is physical-hardware validation. Three kinds of statement are kept apart: **automatic validation** (the staging checks in `qa/cine`: the script ran, its scene commands ran, expected actors drawn, no unexpected battle), **rendered artistic review** (a person-or-AI reading the captured frames; here: a six-frame strip of every scene, then close frames where something looked wrong) and **physical hardware validation** (none yet; see the hardware checklist).

## Totals

| | Scenes |
|---|---|
| Discovered (registry: 105 scripts using scene commands, 7 authored, plus the Shamouti authored entry = 112 rows) | 112 |
| Launched (a capture was produced) | 112 |
| Automatic checks: validated | 51 |
| Automatic checks: validated as an injected script (nothing in the game starts it) | 7 |
| Automatic checks: entered, a check failed | 34 |
| Automatic checks: not entered (staging blocker) | 12 |
| Authored recipes without automatic checks | 8 |
| Rendered review done (every launched scene: a keyframe strip) | 112 |
| Corrected | 10 (table below) |
| Accepted without modification | those marked *accepted* below: the scene is visible, plays out, and shows no confirmed problem |
| Awaiting a real review | the 12 not entered and the 34 entered scenes whose scene commands did not run: only text or the outcome of an unmet condition was seen (blockers named below) |

The 112 entries are what the source scan finds. Scripted visuals that use no `scene_*` command (plain `applymovement` sequences, battle intros, the Cable Club, ending credits) are **not** in the registry; they are listed under "Not in the registry" and are the largest remaining gap.

## Corrections made

| Item | Change | Evidence |
|---|---|---|
| L73 follower across connected maps | `SpawnFollowerBehind`: created on the tile the player came from, shown on the next step (visible again about 6 frames after the crossing instead of about 25); doors unchanged (the follower emerges behind the player); Lake of Rage and Cerulean Cape keep followers (L31) | commit 1ee6e7936; follower.connection before/after strips; lake_of_rage on PyBoy and SameBoy CGB-0/CGB-E/AGB, connections, static tests pass |
| L85 sprites over the text box | `InitSprite` runs the text-box coverage test at draw time (a wild resident rewrites its facing every frame, so hiding by facing failed); the test also read the wrong row variable | commit 126424266; route29.feather frames 430-480 before/after; the detector flags the pre-fix ROM and not this one |
| L86 incomplete Ho-Oh fixture | `slice0_dawn_scene_feather_and_notes` clears `EVENT_LYRA_ROUTE_29` and fails if Lyra is never on screen | commit 1ee6e7936; test passes |
| L71 bottle: Lyra entrance and departure | `scene_enter` from the right, a shock emote, the player turns and smiles as she runs 6 right and 3 down to the rock; same end state and flags | commit 5d6ed1704; bottle and cove tests pass; scene 15.0 s to 19.1 s |
| L76/L79 Ho-Oh dawn pacing, light, sound | pan 15 to 8 steps, Ho-Oh placed to be centred when the camera arrives, `scene_tint TINT_GOLD`, `playmapmusic` under the pan, cry at the reveal | commit c417b43e8; hidden player 17.5 s to 11.9 s; silence over 1 s 23.5 s to 3.5 s; SameBoy 30 sprites, 8 per line |
| Shamouti lighting | no daylight interlude between the guardians and the song (the flash returned to the starting light: tint re-applied); the clearing rises through a white tint and a pause; **L88 explained**: the 192 to 170 step was the text box (white) closing, not a palette step | commit 0b0b6f121; brightness series 900-1000: 172 (daylight) to 84 (storm) |
| L87 Alph scanline | new `scene_follower_away` used in the statue illusion: 12 to 10 sprites on a line (PyBoy), 10 on SameBoy | commit 0be27caae |
| New: Sprout Tower painting crash | `SproutTower3FPaintingScriptFar` named text in another bank; jumptext read garbage and the game jumped to map 0,0. Fixed with `text_far`; a static test now checks every text reference against the symbol banks (the only offender) | this commit; qa/tests/test_static.py `script_text_is_in_the_scripts_bank` |
| Detectors | `sprite-over-textbox` needs a white box interior (dark scenes were false positives: 15 flagged scenes, 13 false); `palette-not-restored` ignores scenes that end on another map | selftest 32/32; validated against the real L85 defect on the pre-fix ROM |
| L89 release record | `docs/release-2.0/checklist.md` now says the recorded candidate predates the Lake of Rage fix; the stable build of this checkpoint is recorded below | checklist, ledger |

## Batch 1 Shared engine / follower

| Scene | Entry | Automatic result | Rendered review | Note |
|---|---|---|---|---|
| `follower.connection` | authored | authored (no automatic checks) | keyframe strip read | corrected (engine): follower walks across connections, back in view about 6 frames after the crossing (was about 25) |
| `follower.door` | authored | authored (no automatic checks) | keyframe strip read | accepted: follower emerges behind the player after one or two steps |
| `follower.interaction` | authored | authored (no automatic checks) | keyframe strip read | accepted after L75/L78 fixes (earlier checkpoint) |
| `route29.feather` | authored | authored (no automatic checks) | keyframe strip read | corrected (L78, L85): no phantom step; no sprite over the text box |

## Batch 2 Early Johto and local adventures

| Scene | Entry | Automatic result | Rendered review | Note |
|---|---|---|---|---|
| `cherrygrove.bottle3` | authored | reviewed (phase 2/3) | keyframe strip read | corrected: Lyra runs in and races off visibly (B1/B2), reaction emotes; three bottles kept |
| `route29.dawn` | authored | reviewed (phase 2/3) | keyframe strip read | corrected: 8-step pan (was 15), warm gold sunrise, Ho-Oh centred, route music under the pan (silence 23.5 s to 3.5 s) |
| `route29.dawn.morning` | authored | authored (no automatic checks) | keyframe strip read | same script as route29.dawn; 06:00 variant measured the same as the default hour |
| `awakening.ElmAwakeningFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `field_notes.FieldBookFeather` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `kurt.KurtOvenFar` | interaction | validated | keyframe strip read | accepted |
| `kurt.WellEchoFar` | step-on | validated | keyframe strip read | accepted |
| `lost_found.LostFind` | interaction | entered | partial: only text or an early branch seen | target-label: LostFind did not run (a trigger earlier in the chain did, or nothing did) |
| `mortar.MortarSignFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_pulse / script path taken: Tra |
| `park.ParkCartographerFar` | interaction | validated | keyframe strip read | accepted |
| `rescue.OutletSeeFar` | step-on | validated | keyframe strip read | accepted |
| `rescue.RescueOpened` | interaction | validated | keyframe strip read | accepted |
| `rescue.RescueTank2Far` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_pulse / script path taken: Roc |
| `rescue.RescueTank3Far` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_pulse, scene_move / script pat |
| `route.RouteLamp1Far` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_restore / script p |
| `route.RouteLamp2Far` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_restore / script p |
| `sea.LighthouseWindowFar` | interaction | validated | keyframe strip read | accepted |
| `sea.LookoutFar` | interaction | validated | keyframe strip read | accepted |
| `sea.MirrorCommon` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash, scene_pulse |
| `sprout_bells.SproutBellCommon` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_pulse, scene_flash / script pa |
| `sprout_bells.SproutTower3FPaintingScriptFar` | interaction | entered | partial: only text or an early branch seen | corrected: crash (text read from the wrong bank) fixed; scene itself not entered by the staging (needs the feather) |
| `station.StationEntryFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash / script pat |
| `station.StationSwitchCommon` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash, scene_pulse |
| `station.StationTankOpened` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `theatre.TheatrePerformance` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `theatre.TheatrePerformanceBody` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `theatre.TheatreSolvedScene` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `tower.TowerLanceFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `tower.TowerLeverFar` | interaction | validated | keyframe strip read | accepted |
| `wreck.WreckFreedCheck` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `wreck.WreckLanturnFar` | interaction | validated | keyframe strip read | accepted |
| `wreck.WreckRustedPlateFar` | interaction | validated | keyframe strip read | accepted |
| `wreck.WreckShellderFar` | interaction | validated | keyframe strip read | accepted |
| `wreck.WreckSparkOne` | interaction | entered | partial: only text or an early branch seen | target-label: WreckSparkOne did not run (a trigger earlier in the chain did, or nothing di |
| `wreck.WreckSparkTwo` | interaction | entered | partial: only text or an early branch seen | target-label: WreckSparkTwo did not run (a trigger earlier in the chain did, or nothing di |
| `wreck.WreckStaryuFar` | interaction | validated | keyframe strip read | accepted |

## Batch 3 Johto historical and legendary

| Scene | Entry | Automatic result | Rendered review | Note |
|---|---|---|---|---|
| `BurnedTowerPast.FirePastBoyScript` | interaction | validated | keyframe strip read | accepted |
| `BurnedTowerPast.FirePastCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `BurnedTowerPast.FirePastSageScript` | interaction | validated | keyframe strip read | accepted |
| `BurnedTowerPast.FirePastTrainerScript` | interaction | validated | keyframe strip read | accepted |
| `DragonsDenPast.DragonsDenPastCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `FireTowerPast.FireRescueCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `IlexClearingPast.IlexClearingCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `IlexForestPast.IlexPastCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `SlowpokeWellPast.WellPastCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `SlowpokeWellPast.WellPastShaftScript` | interaction | validated | keyframe strip read | accepted |
| `WellHillPast.WellHillCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `beast_ends.EnteiEndFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: BurnedTower1FHoleAndLadder, BurnedTower1FHoleAndLadder.Next,  |
| `beast_ends.RaikouEndFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash, scene_pulse |
| `bottles.CoveOldBottleFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `bottles.CoveOldSeeFar` | step-on | validated | keyframe strip read | accepted |
| `echoes.EchoesShrineCheck` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint / script path taken: Ilex |
| `echoes.FirePastEntryFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint / script path taken: Burn |
| `echoes.WellPastEntryFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint / script path taken: Slow |
| `echoes_fire.FireRescueCheckAllOut` | injected-script | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash, scene_place |
| `echoes_ilex.EchoIlexBellFar` | interaction | validated | keyframe strip read | accepted |
| `echoes_ilex.EchoIlexKilnFar` | interaction | validated | keyframe strip read | accepted |
| `echoes_scale.EchoScaleRinFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: none; not run: scene_begin, scene_tint, scene_pulse, scene_flash, sce |
| `echoes_well.EchoWellPushed` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_pulse, scene_flash |
| `echoes_well.EchoWellShaftFar` | interaction | validated | keyframe strip read | accepted |
| `ember_hollow.EmberCheckAllLit` | interaction | entered | partial: only text or an early branch seen | target-label: EmberCheckAllLit did not run (a trigger earlier in the chain did, or nothing |
| `ember_hollow.EmberSourceFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash, scene_pulse |
| `eusine_cove.EusineCoveFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `legacy.LegacyClairFar` | interaction | validated | keyframe strip read | accepted |
| `legacy.LegacyDemoRite` | interaction | validated | keyframe strip read | accepted |
| `legacy.LegacyTorchRight` | interaction | entered | partial: only text or an early branch seen | target-label: LegacyTorchRight did not run (a trigger earlier in the chain did, or nothing |
| `legacy.LegacyTorchSolved` | interaction | entered | partial: only text or an early branch seen | target-label: LegacyTorchSolved did not run (a trigger earlier in the chain did, or nothin |
| `legacy.LegacyTorchWrong` | interaction | entered | partial: only text or an early branch seen | target-label: LegacyTorchWrong did not run (a trigger earlier in the chain did, or nothing |
| `presence.EnteiSightingScript` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `presence.RaikouSightingScript` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `presence.SuicuneSightingScript` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `quiet_water.QuietWaterFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: none; not run: scene_begin, scene_tint, scene_pulse, scene_end / scri |
| `rite.DragonLakeFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_pulse / script pat |
| `storm_hollow.StormPad4Far` | step-on | validated | keyframe strip read | accepted |
| `storm_hollow.StormSeeFar` | step-on | validated | keyframe strip read | accepted |
| `suicune_cove.CoveSuicuneFar` | interaction | validated | keyframe strip read | accepted |
| `tide_run.TideLugiaFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `vigil.TinTowerDawnVigilFar` | step-on | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_pulse, scene_pan,  |
| `whirl.WhirlGapFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash / script pat |
| `whirl.WhirlHallDoorFar` | interaction | validated | keyframe strip read | accepted |
| `whirl.WhirlHallPoolFar` | interaction | validated | keyframe strip read | accepted |

## Batch 5 Movie campaigns (Mewtwo, Unown, Voice of the Forest) and Kanto

| Scene | Entry | Automatic result | Rendered review | Note |
|---|---|---|---|---|
| `CeruleanCaveB1F.CeruleanCaveCloneBattle` | interaction | validated | keyframe strip read | accepted |
| `IlexForest.IlexForestIronMaskScript` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: IlexForestMarauderPrizeScript, IlexForestMarauderPrizeScript. |
| `IlexForest.IlexForestSammyScene` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: IlexForestMarauderPrizeScript, IlexForestMarauderPrizeScript. |
| `OaksLab.Oak` | interaction | validated | keyframe strip read | accepted |
| `PalletTown.CameoAshScript` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `PokemonMansionB1F.PokemonMansionDiary` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_begin, scene_pulse, scene_tint, scene_place, scene_shadow, scen |
| `RuinsOfAlphInnerChamber.HaleStatueScript` | interaction | validated | keyframe strip read | corrected: follower put away for the crowded illusion (12 to 10 sprites on a line) |
| `RuinsOfAlphResearchCenter.RuinsOfAlphResearchCenterMollyScript` | interaction | validated | keyframe strip read | accepted |
| `alph.AlphGlyphWallScriptFar` | interaction | validated | keyframe strip read | accepted |
| `alph.AlphHumSpotScriptFar` | interaction | validated | keyframe strip read | accepted |
| `archive.AnnexTableFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_pulse, scene_flash |
| `archive.ArchiveAnswerFar` | interaction | validated | keyframe strip read | accepted |
| `archive.ArchiveHumStoneFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_restore / script p |
| `archive.ArchivePedestalFar` | interaction | validated | keyframe strip read | accepted |
| `archive.ArchiveRoadFar` | step-on | validated | keyframe strip read | accepted |

## Batch 6 Orange Islands, Power of One

| Scene | Entry | Automatic result | Rendered review | Note |
|---|---|---|---|---|
| `shamouti.power_of_one` | interaction | reviewed (phase 2/3) | keyframe strip read | corrected: storm stays dark after the guardian flash, no daylight interlude, clearing eases up; L88 explained (text box) |
| `BeautifulBeach.OrangeCrewRudyScript` | interaction | entered | partial: only text or an early branch seen | completed: the script was still running or never began before the capture ended |
| `FireIslandRoof.FireIslandBeacon` | interaction | validated | keyframe strip read | accepted |
| `IceIslandRoof.IceIslandBeacon` | interaction | validated | keyframe strip read | accepted |
| `LightningIslandRoof.LightningIslandBeacon` | interaction | validated | keyframe strip read | accepted |
| `RockyBeach.OrangeCrewDannyScript` | interaction | validated | keyframe strip read | accepted |
| `RockyPeak.RockyPeakSummitScript` | step-on | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `ShamoutiHouse.OrangeLeagueDrakeScript` | interaction | validated | keyframe strip read | accepted |
| `ShamoutiShrineRuins.ShamoutiShrineKeeper` | interaction | validated | keyframe strip read | accepted |
| `ShamoutiShrineRuins.ShamoutiShrineRuinsLawrenceScript` | interaction | validated | keyframe strip read | accepted |
| `ValenciaHouse.OrangeCrewLuanaScript` | interaction | entered | partial: only text or an early branch seen | completed: the script was still running or never began before the capture ended |
| `WarmBeach.OrangeCrewCissyScript` | interaction | validated | keyframe strip read | accepted |
