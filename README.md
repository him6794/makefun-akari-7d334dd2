# Akari Blitz: Fastest Exact Solver Wins

My entry for make.fun's
[Akari Blitz: Fastest Exact Solver Wins](https://make.fun/bounty/u-kin-akari-blitz-fastest-exact-solver-wins-7d334dd2)
($21.16 pool, top 5).

[![make.fun · u-kin-akari-blitz-fastest-exact-solver-wins-7d334dd2](https://make.fun/badge/u-kin-akari-blitz-fastest-exact-solver-wins-7d334dd2.svg)](https://make.fun/bounty/u-kin-akari-blitz-fastest-exact-solver-wins-7d334dd2?utm_source=github&utm_medium=readme&utm_campaign=u-kin-akari-blitz-fastest-exact-solver-wins-7d334dd2)
[![rank](https://make.fun/badge/u-kin-akari-blitz-fastest-exact-solver-wins-7d334dd2/him6794/makefun-akari-7d334dd2/rank.svg)](https://make.fun/bounty/u-kin-akari-blitz-fastest-exact-solver-wins-7d334dd2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kin-akari-blitz-fastest-exact-solver-wins-7d334dd2)
[![reward](https://make.fun/badge/u-kin-akari-blitz-fastest-exact-solver-wins-7d334dd2/him6794/makefun-akari-7d334dd2/reward.svg)](https://make.fun/bounty/u-kin-akari-blitz-fastest-exact-solver-wins-7d334dd2?utm_source=github&utm_medium=readme&utm_campaign=u-kin-akari-blitz-fastest-exact-solver-wins-7d334dd2)

## Approach

`main.py` solves each Akari puzzle with constraint
propagation plus backtracking. Numbered black cells force
neighbours when the remaining undecided ones must all be
bulbs (or none may be), a row or column segment with a bulb
empties the rest of the segment, and an unlit cell with a
single possible lighter gets a bulb there. When propagation
stalls, it branches on an unlit cell with the fewest
possible lighters, trying a bulb first. It reads each
`/input/<id>.in` and writes `/output/<id>.out`, honouring
`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`. Verified
against all 4 public examples with the kit checker; the
24×22 practice board solves in ~150 ms. License: MIT — see
`LICENSE`.
