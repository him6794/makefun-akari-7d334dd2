# Strategy

Constraint propagation plus backtracking, with no guessing
until propagation stalls:

- **Numbered cells** — if a numbered black cell still needs
  as many bulbs as it has undecided neighbours, all of them
  become bulbs; if it already has its number, the rest become
  empty.
- **Segments** — a maximal white run in a row or column can
  hold at most one bulb, so a bulb empties the rest of its
  segment.
- **Lighting** — an unlit cell whose only remaining
  possible lighters (itself plus peers in its row and column
  segments) number exactly one gets a bulb there.

When propagation stalls, branch on an unlit cell with the
fewest possible lighters and try a bulb before empty. State
is a dict of decided cells, copied per branch. This keeps
search small on 15–25 cell boards while staying exact.
