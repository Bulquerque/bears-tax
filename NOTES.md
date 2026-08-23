# The Bears Tax — verdict

## Replicates exactly (independent recount from play-by-play)
| Sharp's claim | This analysis |
|---|---|
| 678 opponent penalty yards, 2025, #1 fewest | 678, rank 1 |
| Net penalty yards since 2022: −795, worst | −795, worst |
| Next-worst NYJ −584 | −584 |
| 1.3 first downs/game via penalty, #1 fewest | 1.32, rank 1 |
| Roughing on Bears QBs: 7, #32 most | 7, rank 1 fewest |
| Roughing by Bears: 17, #2 most | 17, rank 2 most |
| Opponent DPI #1 fewest | rank 1 (19 vs 33.7 mean) |
| Opponent unnecessary roughness #3 fewest | rank 3 |
| Opponent offensive holding #4 fewest | rank 4 |

## Small discrepancies
- 2024 opponent-penalty-yard rank: Sharp #7, this analysis #6. Tie handling.
- Opponent roughing the passer: Sharp #2 fewest, this analysis #1 fewest (7 vs mean 11.7).

## Does NOT replicate
- "Opponent offenses when playing the Bears: #4 most first downs via penalty."
  Recount: Bears opponents gained 101 first downs by penalty in 68 games (1.49/g),
  which ranks **28th most** — i.e. 5th fewest, not 4th most. League leaders are
  DET 156, DEN 147, NYJ 145, TEN 145. Direction of this claim appears inverted.

## Confounder tests
- **Rate normalization**: Bears opponents drew 4.30 flags per 100 snaps vs a 4.88
  league mean — still rank 1 fewest. The gap is not a snap-count artifact.
- **Deep passing → DPI**: the obvious explanation (Bears don't throw deep, so they
  don't draw DPI) fails twice. Chicago threw the 5th MOST deep balls (287, air
  yards ≥20). And across 32 clubs, deep volume barely predicts DPI drawn at all:
  r = 0.13, r² = 0.017, p = 0.47. Bears' residual is −16, the largest shortfall
  in the league.
- **Dropbacks → roughing**: r = 0.12, p = 0.53. Volume doesn't explain it either.

## What this does NOT establish
Bias. Chicago committed 3,444 penalty yards themselves (409 flags) — a badly
disciplined team draws its own flags and, plausibly, plays in a way that generates
fewer opponent flags. Not tested here: officiating-crew assignment, down-and-distance
mix, opponent identity, pace, or whether penalty-drawing is a repeatable team skill.
The pattern is real and extreme; the *cause* is unresolved.

## Next
- Join crew assignments (nflverse `officials`) — is this concentrated in certain crews?
- Split by home/away.
- Test persistence: does opponent-penalty-rate correlate year-over-year at all?
