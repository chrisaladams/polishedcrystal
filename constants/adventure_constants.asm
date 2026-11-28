; Adventure state: the Link Edition's extension to the event flags (see
; docs/adventure-state.md). Event flags (constants/event_flags.asm) are full,
; so new story state lives in its own versioned record:
;
;   - counters: one byte per adventure, 0 to 255, meaning "how far along". A
;     story only moves forward, so `advraise` never lowers one.
;   - flags: independent one-off bits (discoveries, field notes, visited
;     places). 1,024 of them, in the same bit-array layout as event flags.
;
; Adding a counter or a flag never moves another and never changes the save
; version. Growing the record means a new ADV_STATE_VERSION and a migration.

DEF NUM_ADV_COUNTERS EQU 64
DEF NUM_ADV_FLAGS    EQU 1024
DEF ADV_FLAG_BYTES   EQU (NUM_ADV_FLAGS + 7) / 8 ; 128

; the saved record: marker, version, then the counters and the flag bytes
DEF ADV_STATE_MARKER  EQU $c3 ; nonzero: a record is present
DEF ADV_STATE_VERSION EQU 1
DEF ADV_PAYLOAD_LENGTH EQU NUM_ADV_COUNTERS + ADV_FLAG_BYTES ; 192
DEF ADV_RECORD_LENGTH  EQU 2 + ADV_PAYLOAD_LENGTH            ; 194

; Allocation plan. Counter ranges (not yet assigned names; the Awakening of
; Johto proposal lists the adventures):
;   0-15   Johto main adventures
;   16-31  Johto optional and local adventures
;   32-47  characters, research and relationships
;   48-61  living world and 2.1 systems (ecology, events)
;   62-63  reserved for self-tests (below)
; Flag ranges:
;   0-255    Johto story discoveries
;   256-511  Field Notes and Research Wall entries
;   512-767  local adventures, hidden places, recurring events
;   768-1021 living world and 2.1 systems
;   1022-1023 reserved for self-tests (below)

; Reserved for the automated tests; never used by content.
DEF ADVC_MIGRATION_TEST EQU 62 ; raised to 1 when a save made before the record existed has Falkner beaten
DEF ADVC_TEST           EQU 63
DEF ADVF_TEST_0         EQU 1022
DEF ADVF_TEST_1         EQU 1023
