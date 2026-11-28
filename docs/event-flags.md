# Event flags: audit

`wEventFlags` is saved: 2,304 flags in 288 bytes (`NUM_EVENTS`). An assert in
`constants/event_flags.asm` keeps the save size fixed. Every slot is taken
except 14 left by retired flags (16 before Slice 0 used two), marked `const_skip` with the old name beside
them:

| Retired flag | Slots |
|---|---:|
| `EVENT_SWITCH_1` to `_3`, `EVENT_EMERGENCY_SWITCH` | 4 |
| `EVENT_COPYCAT_1` to `_4` | 4 |
| `EVENT_REMATCH_GYM_LEADER_4` to `_6` | 3 |
| `EVENT_ROUTE_10_CUT_TREE_3`, `_4`, `EVENT_VERMILION_CITY_CUT_TREE` | 3 |
| ~~`EVENT_YELLOW_FAIRY_BOOK`~~ | used by `EVENT_ROUTE_29_HOOH` (Slice 0) |
| ~~`EVENT_ROUTE_5_6_POKEFAN_M_BLOCKS_UNDERGROUND_PATH`~~ | used by `EVENT_ROUTE_29_FEATHER` (Slice 0) |

Before reusing one, remember that a save from before it was retired may
still have it set. A new event in that slot would start out "done" on such a
save. To reuse one safely:

- Give it a meaning where "already set" does no harm, such as "a hint was
  seen", not "a reward was given"; or
- Clear it once on such saves: in `utils/save_upgrade/upgrade_save.py`, or
  in-game the first time the new feature's map loads, guarded by a flag of
  its own.

Checked: Ben's, Sam's and Dereck's saves have none of the 16 set. Beyond these
16 there is no room: a new flag needs a retired one, a reused one or a
larger save layout.

**Slice 0 (The Awakening of Johto)** spent two of these on object visibility only (objects can only appear and disappear through an
event flag): `EVENT_ROUTE_29_HOOH` and `EVENT_ROUTE_29_FEATHER`. Both are set or cleared by Route 29's map callback on every load, so a
stale bit from an old save does no harm. Everything else the expansion remembers is in the [adventure state](adventure-state.md).
