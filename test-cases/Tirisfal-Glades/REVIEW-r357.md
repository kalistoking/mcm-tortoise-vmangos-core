# Tirisfal Glades cards: the walk to the door (r357-r360)

Runs: ti-ulag w1 / w2-20261109-220233 (rows / C++), ti-door i3-20261109-221128 (rows) and i2-20261109-221132 (C++); the lab’s note
the port notes.

## What failed

Every run, both modes, the same spot. ti-ulag step Door (card line 143), ti-door step Closed (line 109):

```
w1 trt.log 21:03:21.647  WARN test: walk 22.7 yd -> walked 8.8 yd, blocked at X 2381.0 Y 352.7
w1 trt.log 21:03:23.681  INFO test: click on 0xf11002b1d200af10 -> OutOfRange
w1 trt.log 21:03:23.692  INFO test: aborted -- out of range: `.go object 44816` first (step Door, line 143) (exit code 3)
i3 trt.log 21:14:25.234  WARN test: walk 22.7 yd -> walked 8.8 yd, blocked at X 2381.0 Y 352.7   (step Closed, line 109)
```

w2 and i2 print the same `blocked at X 2381.0 Y 352.7`. The door, Ulag and everything after never played.

## Cause

Not the door and not a wrong target: a tall model stands on the straight line from the trigger (One's spot after `.go object
44766`, track.log `2376.1 360.0 37.81`) to the door spot 2387.6 340.5. i3 track.log shows a level walk (z 38.21, 38.31, 38.20, 38.16
up to 2379.0 355.7), so no step or slope stopped it. The world's static collision (`vmapfloor batch`, the server's extract) has a
V-shaped hull there, 6-9 yd tall, apex near 2381.2 351.0, its two arms running south to about 2373.6 352.5 and 2376.6 357.0:

```
2380.67 352.25  floor 38.18  column 43.972,38.182,38.094  first_above up+4.972
2381.18 351.39  floor 38.09  column 46.118,44.422,38.094  first_above up+5.422
```

(up-facing tops with nothing under them but the ground: a solid, not a roof). The walk stopped 0.7 yd short of the apex, the same
spot on all four worlds. The door is a dynamic gameobject and does not stand in the way: the line is clear from the apex to the door
spot (the mausoleum's steps rise from 38.1 to 39.9 there). The same line, walked back, was in both cards too: ti-ulag After and
ti-door Closed walked the door spot -> the old trigger spot 2377.6 357.4, which crosses the apex as well, and that old spot lay 0.4 yd
off the hull's east arm. Those walks end in a GM-hand `use`, which the runner sends from any distance: a blocked walk there would have
let the server refuse the use out of range and MT2's forbids pass on nothing.

## The change (`ti_cards.py`, both cards regenerated)

- Every walk between the trigger and the door goes in two legs by WAY = 2383.0 354.5 (2.2 yd north-west of the apex), as a player
  walks round it. Each leg keeps 1.66 yd or more from every column of the hull (trigger -> WAY 1.66, WAY -> door spot 2.15, WAY ->
  trigger spot 2.33). The door spot stays 2387.6 340.5.
- The trigger spot moves to 2378.5 359.0: 2.6 yd north of the trigger, 2.3 yd off the hull, 23.6 yd from the door (inside the hooks'
  30 yd).
- The walks that end in a `use` of the trigger (ti-ulag After, ti-door's MT2) get a premise on the last leg: `reached X` in trt.log
  between the marks `wb` / `wbe`. A blocked walk is then nelze, never a green MT2. The door walks need none: the click itself stops
  the run when One is out of range.
- ti-ulag After starts its way back with a leg to the door spot (0 yd when the fight left One there), so the way back retraces the way in.
- ti-door: the trigger use of Closed moves to a new step Trigger right after it (its walk premise must not turn MD2 into nelze). The
  MT2 clauses are unchanged; Closed keeps MD2's three clauses, and `seen 6390` n+8 still ends inside Closed.
- Est 150 -> 160 s (ti-ulag), 110 -> 120 s (ti-door). Nothing else changed: the clicks stay player clicks, the trigger-then-door
  order and every clause are as before.
- ti-ulag 7 steps, 47 clauses; ti-door 7 steps, 25 clauses. `--check` up to date, `lint-cards` 0 errors, `play --dry` ok.

## MT1 in ti-door after ti-ulag

Not a card defect and not robust-able inside the SHEET. The trigger hook ends the use itself (MT4), so an opened trigger never
closes by itself. Only a door use with 1819 incomplete (MD3) or a world restart closes it. A ti-ulag that stops between Trigger and
Door (as in r358) leaves it open, and ti-door's MT1 premise fails until then. A ti-ulag that passes its Door step leaves it closed. A
GM state set would hide the subject, and the SHEET allows only a wait inside the goober's 10 s, which does not apply here.

## For 231

- Order per world: **ti-door first, then ti-ulag** (ti-door leaves the trigger closed and no living Ulag). If a ti-ulag stopped after
  its Trigger step, restart that world before ti-door. A run that stopped after a summon needs 300 s (Ulag's despawn) or the next
  card's Ulag premise is nelze.
- Expect in trt.log: `walk 8.8 yd -> walked 8.8 yd, reached X 2383.0 Y 354.5`, then `walk 14.7 yd -> ... reached X 2387.6 Y 340.5`,
  then `click on 0xf11002b1d200af10 -> Acted(...)`. A `blocked at` near 2383 354 or on the steps is a new geometry point, not the
  module.
- C++ worlds (w2 / i2) are expected green. Rows worlds (w1 / i3) stay red in Door / Door alone until the rows package is applied
  (SHEET 1.8, D1), and the Ulag-dependent steps are nelze.
- Not between 02:00 and 03:00 (Event 152 console errors).
