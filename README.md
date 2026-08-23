# The Bears Tax

An independent recount of [Warren Sharp's May 2026 claim](https://x.com/SharpFootball/status/2052748817255014541)
that Chicago Bears opponents are the least-penalized team in football.

**Site: https://jvkenny.github.io/bears-tax**

## What this is

Sharp's thread presented four seasons of NFL penalty data as screenshots, without a public
dataset. This repo recounts every headline figure from primary play-by-play — the
[nflverse](https://github.com/nflverse/nflverse-data) `pbp` release, nflfastR's parse of the
NFL's own GSIS feed — for the 2022–2025 regular seasons (1,087 games, 32 clubs).

**His headline numbers replicate to the yard.** Net penalty yards −795, worst in the league by
211. Opponent pass interference, roughing, unnecessary roughness and holding all rank as claimed.

**One claim does not.** The thread says opponent offenses facing Chicago rank 4th-most in first
downs gained by penalty. They rank 28th.

**The obvious skeptical explanation fails.** "The Bears don't throw deep, so they don't draw
interference" — except Chicago threw the 5th most deep balls in the league while drawing the
fewest DPI flags, and league-wide deep volume explains under 2% of the variance in DPI drawn
(r = 0.13, p = 0.47). Chicago's residual of −16 is the largest in the NFL.

**It still doesn't prove bias.** See [NOTES.md](NOTES.md) for what remains untested.

## Reproduce

```bash
python3 fetch.py
uv run --with pandas --with pyarrow --with scipy python analysis.py
```

`fetch.py` pulls four parquet files (~78 MB, gitignored). `analysis.py` derives every number the
site displays into `findings.json` — nothing is typed by hand into the charts.

| File | What it is |
|---|---|
| `index.html` | the published site, self-contained apart from Chart.js |
| `fetch.py` | re-runnable data acquisition |
| `analysis.py` | derives all findings |
| `findings.json` | the numbers the site displays |
| `SOURCES.md` | numbered sources with retrieval dates |
| `NOTES.md` | verdict, discrepancies, confounder tests, open threads |

## Credit

Original claims by [Warren Sharp (@SharpFootball)](https://x.com/SharpFootball/status/2052748817255014541).
This is an independent check of his work, not a reproduction of it.

Not affiliated with, endorsed by, or sponsored by the Chicago Bears or the National Football
League. Team colors used for design only; no team marks reproduced.

## Licence

MIT for the code. Underlying play-by-play data belongs to nflverse/nflfastR under their terms.
