Annotations live in `<scene id>.json`: a list of notes, each `{id, author, kind, text, status, refs, evidence}`.

* `author`: `owner` (the project owner) or `ai` (an AI reviewer). Owner notes are direction; AI notes are proposals.
* `kind`: `observation` (what was seen, with where), `artistic` (feedback on the look or pacing), `suggestion` (a proposed change), `decision` (an approved change).
* `status`: `open`, `reproduced`, `source-supported`, `unconfirmed`, `approved`, `rejected`, `done`.
* `refs`: ledger ids or documents. `evidence`: `{bundle, frame}` pairs (a bundle directory name and a frame number).

`python3 -m qa.cine note SCENE --author ai --kind suggestion --text "..."` appends one. Detector output is never written here:
it stays in each bundle's findings, so a detector can't be mistaken for owner approval.
