# AGENTS.md — The Bears Tax

Guide for AI coding agents. Read `README.md` (what and why) and `NOTES.md` (verdict, caveats)
before changing anything.

## Identity

- **What:** an independent recount of a public May 2026 claim that Chicago Bears opponents are
  the least-penalized team in the NFL, from nflverse play-by-play (2022–2025 regular seasons).
- **Repository:** `github.com/jvkenny/bears-tax` (public, MIT for code). Default branch `main`.
- **Site:** https://jvkenny.github.io/bears-tax — GitHub Pages from `main`, repo root.
- **Status:** finished, static. Changes are expected to be rare: corrections, a new season, or
  one of the open threads in `NOTES.md`.

## Architecture

| File | Role |
|---|---|
| `fetch.py` | Downloads `play_by_play_{2022..2025}.parquet` from the nflverse-data `pbp` release into `data/` (stdlib only, skips files already present) |
| `analysis.py` | Derives every published number into `findings.json` and prints a summary |
| `findings.json` | The numbers the site displays |
| `index.html` | The published page; self-contained apart from Chart.js 4.4.1 from jsDelivr |
| `SOURCES.md` | Numbered sources with retrieval dates |
| `NOTES.md` | Verdict, discrepancies, confounder tests, what is not established |

Chart data and figures in `index.html` are **inlined literals copied from `findings.json`**,
not loaded at runtime. If `analysis.py` output changes, update `findings.json` and then the
matching numbers/arrays in `index.html` by hand, and check prose figures too.

## Boundaries

- `data/` and `*.parquet` are gitignored (~78 MB); never commit them. `fetch.py` rebuilds them.
- Every number on the page must be derivable from `analysis.py`. Do not type figures in that the
  script does not produce.
- Keep the framing honest: the analysis replicates the claim's numbers but does **not** establish
  officiating bias. Do not strengthen conclusions beyond `NOTES.md`.
- Team colors only; do not add NFL or team logos/marks. Keep the non-affiliation notice.
- Credit the original claim's author as the README does.

## Development

```bash
python3 fetch.py
uv run --with pandas --with pyarrow --with scipy python analysis.py
python3 -m http.server 8000      # then open http://localhost:8000/
```

There is no test suite. Verification = `analysis.py` runs clean and its printed headline
(CHI net −795, next-worst NYJ −584) still matches the page.

## Deployment

Pushing to `main` publishes via GitHub Pages (no build step). Agents should open a PR; merging
is the maintainer's call.

## Handoff

- Complete and live. Open analytical threads (crew assignment, home/away, persistence) are listed
  in `NOTES.md`.
