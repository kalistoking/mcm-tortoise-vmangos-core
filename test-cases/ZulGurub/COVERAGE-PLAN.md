# Zul'Gurub coverage matrix - what it needs

The ZG matrix is the AQ20 tool (`test-cases/Ruins-of-AhnQiraj/coverage_matrix.py`) pointed at `SHEET.md` here. Not
written yet; this lists the changes it needs and the rows it will show without a card.

## Changes to the AQ20 tool

1. The card prefix as one parameter (`zg-`): the cards regex `aq20-[a-z0-9-]+`, the card glob `*/aq20-*/card.toml`,
   the runs regex `aq20-...__pc__w[12]__`, the `"aq20-" + c` in `used`, and `c[5:]` (five characters of `aq20-`; `zg-` is
   three: use `len(prefix)`).
2. The titles ("AQ20", "17 aq20-*") from the prefix and the card count (25 zg-*).
3. Row ids: the SHEET uses one- and two-letter prefixes (T, I, JK ... PL); the id regex `^[A-Z]{1,2}\d+$` already fits.
4. A prerequisite column (or a mark in the Card reads cell, as now): `G1` on every TK and RN row, `G2` for every w1
   cell. A G1 row shows "waits on G1", not red, until the reconciliation lands.
5. `GAPS` (the reason for an M row with no card): empty at start; every M row names a card.
6. U rows with RANDOM (HK7) are shown as U, not as a random step: `random_steps.toml` has no HK7 entry.
7. `load_random_steps` reads `random_steps.toml` here (8 steps x w1/w2: JK8, ML4, AR7, AR8, AR11, RN4, JD10, PL1).

## Prerequisites per row

- **G1 (TK1-TK26, RN1-RN10):** the lab’s lab state says "Thekal has no events or ai_name on either world; Renataki ai_name
  '' and 0 events on w2". The generator reconciliation comes before any card of these rows; SHEET section 6 Q1 re-reads
  Thekal on 14599 (the lab read 14509, the tiger entry).
- **G2 (every w1 cell):** the first ZG rows package must re-apply cleanly with the delta guard: the installed rows
  version is not provable (package md5 B9AEB29B at 86e715490).

## SHEET rows with no planned card

- M: none (169 M rows, each with a card).
- U (11): JK9, TK3 (Thekal's corpse unlootable), TK5 (C3 combat timer), TK24, AR6, JD13, JD14, HK7 (Hakkar's mind
  control), PL5 (pile one-use), I2 (done bosses removed at create), I3 (B221 old saves).
- E (25): see SHEET section 3.

## inventory

Every D row of SHEET "Parity D" with its route per part. Routes: **rows** = fix in the rows package; **C++** = fix in
the module; **core** = core request (A22); **accepted** = accepted with the reason given (a bridge, expect_fail where a
card reads it); **owner** = his decision. Anything marked "C++ candidate, raise to the reviewer" is NOT decided here.

### ZG2 (Jeklik, Venoxis, Mar'li, bat riders, witch doctors)

| D | Rows | Route | Reason / owner |
|---|---|---|---|
| D1 (JK10, VX7, VX12, T13) | HP thresholds off by one | rows | R1 in the ZG2 rows wip; trt |
| D2 | JK4 Charge target | rows | R2: nearest at 10-40 yd window in the rows wip; trt |
| D3 | JK9 1 s global cooldown | core, raise to the reviewer | rows cannot hold a cooldown between casts; core request (A22) or accepted if the reviewer decides; no card claims it |
| D4 | JK17 bomb bat's throw target | rows | the rows wip points the throw at Jeklik's target; trt |
| D5 | ML3 trash range | rows (check) | read 3091003 conditions, R3 if wider than area 3379; trt |
| D6 | ML5 level cap 99 | C++ candidate, raise to the reviewer | rows cap at 99 (spec Q5), C++ uncapped; either the rows grow the ladder or the C++ caps; no card waits 120 s, so a bridge until the reviewer chooses |
| D17 | T6, T7, T9 | rows | R5: a 10-20 yd window in the rows wip; trt |
| D21 | JK8 cave bats | rows | radius 2.5 and o 5.483 in the rows wip (R7); trt |

### ZG3 (Thekal, Arlokk, Renataki, gong, Edge of Madness, Gahz'ranka, berserkers)

| D | Rows | Route | Reason / owner |
|---|---|---|---|
| D1 (TK13, RN9, T5) | HP thresholds | rows | R1; trt |
| D7 | TK2 | closed, equal | the SHEET re-read 3091080 / 3091081 (7 s, 15 s, tiger 10 s) |
| D8 | TK5 C3 20 s timer | rows (ZG3 delta) | owner 2026-12-01: built (about 4 rows); TK5 is M, zg-thekal |
| D9 | TK10 (and MD10) farthest selector | rows (check), else accepted | a farthest-in-window selector if the core has one; else accepted, the card reads "a Charge on a unit in the window" (the window is what a run can observe); trt |
| D10 | AR1 gong | accepted | the outcome is equal (no second Arlokk); the card reads the outcome only |
| D11 | RN3, RN4 vanish timer pauses in the C++ (rn:95-108) | C++ candidate, raise to the reviewer | a real divergence: either the rows pause the timer or the C++ is changed; the reviewer decides; the card window is wide enough meanwhile |
| D12 | EM1, EM2 madness disable | core + rows | owner 2026-12-01: built; zg-core1 command 53 mode, three rows in the ZG3 delta; EM2 is M, zg-edge-of-madness (alone on the world) |
| D13 | EM3 recipe order | accepted | the learned recipe is equal after the text; the card reads the end state |
| G1 | TK, RN rows | rows | generator reconciliation before any card; trt |

### ZG4 (Mandokir, Jin'do, Hakkar, piles, instance)

| D | Rows | Route | Reason / owner |
|---|---|---|---|
| D1 (OG4) | HP threshold | rows | R1; trt |
| MD12 | OG4 Execute dead timer in the C++ | C++ (zg-core1, the reviewer approved 2026-12-02) | the C++ is provably wrong (oh:117-120); fix: decrement only inside the < 20 % branch; until then OG4 expect_fail on w2 only; ZG4 prerequisite |
| D14 | MD9 movement sample | accepted | 250 ms IS_MOVING sample vs 2 yd; the card walks well over 2 yd |
| D15 | OG1 ask every 1 s | accepted | same outcome at a 1 s resolution |
| D16 | OG5 Mandokir within 100 yd | accepted | one Mandokir per instance, so the same Mandokir |
| D19 | PL1, PL2, PL4, PL5 | rows (ZG4 delta) | owner 2026-12-01: built (about 25 rows, a player-state condition and object data); PL4, PL5 are M, zg-piles |
| D20 | HK5, HK6, HK9-HK13 | accepted | timer hold while casting vs rearm; windows wide enough for both |

### Not a raise

- D18 (I3): a core save-layout issue, the by-type save is in; the cross-mode card needs a toggle world (b221 parked).
- Defects with no consumer (MD2-MD9, MD11, MD13) stay in SHEET 8.2.
