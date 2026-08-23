# Sources

1. **nflverse-data `pbp` release** — nflfastR-parsed NFL GSIS play-by-play, one row per play,
   with `penalty`, `penalty_team`, `penalty_yards`, `penalty_type`, `first_down_penalty`,
   `air_yards`, `qb_dropback`, `sack`.
   https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_{2022..2025}.parquet
   Retrieved 2026-08-23. Snapshots in `data/` (20.3–20.6 MB each), never edited.
   Used for: every number in `findings.json` and in all three plates.

2. **Warren Sharp (@SharpFootball), X thread, 7–8 May 2026** — the claim under test.
   https://x.com/SharpFootball/status/2052748817255014541
   Read in full 2026-08-23 (all 13 posts, both truncated lists expanded).
   Used for: the claims replicated, not as a data source.

## Scope
Regular season only, 2022–2025, 1,087 games, 32 clubs. Accepted penalties only.

## Known limitation
nflfastR records a single penalty per play, so offsetting / double-flag plays are
undercounted. This applies identically to all 32 clubs and cannot generate a
club-specific bias in the direction observed.
