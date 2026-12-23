# Review sh-floor: 57262fa5f (Stratholme card teleport points at server floor + 0.25)

Reviewer: Opus, 2026-11-07, independent of the author. Parent 78b3b97ce was already reviewed (st-r220).
Tools: vmapfloor.exe (<wow>/cargo-target/release), `st_cards.py --check`, trt 0.2.0-54b16c5a `lint-cards` and `play --dry`.
No DB and no lab were used.

## Verdict: GO with conditions

One defect was found and fixed in this review (C5 below): the street chain took a terrace spawn as a street point.
Everything else holds as built.

## Checks

1. **Re-measure.** All 58 unique rendered points were measured with vmapfloor batch: 56 on map 329 and 2 on map 0.
   The largest |z - (floor + 0.25)| is **0.0052**, both before and after the fix.
   All 579 rows of st_floor.tsv reproduce exactly. At the landing, vmapfloor matches the server's `.gps` GroundZ/FloorZ (164.27 / 143.13).
2. **Moved stands.**
   - Trap A step-off (8 yd NE):
     - It is inside both gates (47281/47282) and outside the 5.5 yd 2D trigger.
     - No uncleared trash is within 25 yd.
   - Trap B stand (NE):
     - It is inside the gates.
     - The leg passes 1.8 yd from trap B with GM on. The trap skips GMs (instance_stratholme.cpp:866), so this is safe.
   - Unforgiven stand and walk-out (25/30 yd south):
     - Both are outside the 3D 10 yd trigger and have floor along the whole line.
     - Spectral Citizen 52224 is not on the clear list, sits 21.6 yd from the walk-out, and wanders 5 yd. This is a read item, not a defect.
   - UND_STAGE is on the tunnel floor, with continuous floor to areatrigger 2214 (sphere r10). It is 15.9 yd from the trigger's centre.
   - goq1 142.59, Ramstein square 115.23 and the box z changed only in z.
3. **Can the slab-underside rule pick a roof?**
   - Not by itself. The ±2 yd FLOOR_WIN is anchored on the intended z (the spawn z or the stand's design z), so a roof 2+ yd higher is never a candidate.
   - HEADROOM only rejects an underside that has a floor less than 2 yd above it.
   - Multi-floor columns were spot-checked on the hall, the Bastion and the gate-side columns, and all picked the walkable floor.
   - The only roof-like pick came from a raised input spawn (C5), not from the rule.
4. **Street chains.**
   - Every hop point has first_above ≥ 7.9 yd or open sky. None is inside a building or under a roof.
   - The five Bastion hall points are indoors on purpose: they are the hall floor.
   - **Defect C5 (fixed here):** Crimson Gallant 52129 (3589.11 -3116.47, floor 151.68) stands 17.6 yd over the median of the spawns within 30 yd. It is a terrace, not the street.
     - It was leg 6 of st-attunement / st-balnazzar.
     - From that leg, the straight walk west has 40-80 yd with no floor under it (only terrain at 84-88).
   - `_street()` now also requires `_rise() <= STREET_RISE` (6 yd over the median z of the spawns within 30 yd).
     - Of 459 street points, only 52129 exceeds it. The next highest is 53247 at +3.6.
     - Leg 6 now ends at 54116 (3601.90 -3110.34 134.37, on the hall floor).
     - st_floor.tsv: one row was swapped (52129 out, 54116's spot in), and the table still has 579 rows. The SHEET says the same.
5. **Clause meaning.**
   - In all 18 cards, no `expect` / `within` / `forbid` line changed. Only route `leg` / `.gps` lines and z values moved.
   - `st_cards.py --check` gives "up to date: 18 cards" (rc 0) after the regeneration, byte for byte.
6. **lint-cards** gives 18 clean and 0 errors. **play --dry** passes for all 18 ("ok: the card resolves and is self-contained").
   Static waits are at most 26% of each step's timeout.

## Conditions

- **C1.** the lab reads the walks below in the next run. On each leg, the straight line crosses a vmap void (a column with only far-below terrain).
  A void is either a facade, where the walk stalls and the FALLBACK hop fires, or an edge, where the walk falls to z ~45.
  - Past runs show both. For example, in i3-20261107-204610 the walk to 3664.29 -3157.06 ended at z 44.3.
  - In w1-20261107-204547 the walk to 3725.11 -3450.53 ended at z 40.6.
  - A fall that a later hop rescues passes, but it must not go unread.
- **C2.** The SHEET's "every walk ≤ 140 yd" is not exact. The crystal walks (191/250/278 yd), the postmaster after-clear walk (245 yd) and the baron-clock Away walk (347 yd) are past the host's 150 yd cap.
  Those walks always hop. This is pre-existing and correct; only the wording is wrong.
- **C3.** The next st-attunement / st-balnazzar run proves the new leg 6 via 54116 (54116 → 54234 → 54223 / 52146).
- **C4.** On the st-unforgiven walk-out, watch for the uncleared Spectral Citizen 52224.

## Walks 231 must read (void share of the straight line)

- UND_LAND → 3663.23 -3619.14 (gok1, 38%); st-barthilas UND_LAND → 3639.51 -3627.03 (57%)
- GATE_NEAR → 54413 3806.42 -3628.08 (62%; anastari, maleki, nerubenkan, traps)
- st-attunement / st-balnazzar:
  - 3670.38 -3261.41 → 53192 (57%)
  - 53192 → 54116 (56%)
  - 54116 → 54234 (73%)
  - 54234 → 54223 (50%)
  - 54234 → 52146 (39%)
  - 52146 → 3413.63 -3042.04 (37%)
- st-maleki: 54413 → 53279 (51%), 53593 → 4035.81 -3647.78 (43%)
- st-nerubenkan: 54413 → 3854.98 -3528.84 (42%)
- st-ramstein: crystal 3 → 53691 (76%)
- st-timmy: 52225 → 3664.29 -3157.06 (35%; fell to 44.3 in i3-20261107-204610)
- st-willey: 54115 → 54174 (70%), 54174 → 3573.57 -2937.31 (33%)
- st-crates: 53291 → 3725.11 -3450.53 (50%; fell to 40.6 in w1-20261107-204547)
- st-postmaster: 47276 box → 52600 (86%)
- st-unforgiven: 53291 → stand (59%)
- st-traps: trap B walk from 53247 (pre-existing)
