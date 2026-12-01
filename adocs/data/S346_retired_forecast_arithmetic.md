# DEC-375's arithmetic: what S267's reading made of the retired forecast table

The arithmetic behind DEC-375, written by S346's implementer on 2026-12-01 after the fast check and tracked
with that decision. Every figure names the file or ledger row it comes from. "Ledger row" means a row `python3
tools/ledger.py` prints at `41d5c3b` (67 rows), with the sha of the commit that carries its DEC-220 block. No
figure here is a reading or a forecast: it is arithmetic on recorded numbers. DEC-019 still holds: none of these
ratios is a planning tool.

## 1. The retired table against the gate

The table, as it stood in "What the gap needs: arithmetic, not a forecast" (`git show 41d5c3b:adocs/plan.md`,
written at `629d0b3` on 2026-10-08):

| row | self-play | list |
|---|---|---|
| banked since `1680439`: S113, S131, S115, S116 | +38 | +32 |
| the evaluation block's sourced figures, +91.7 verified to +113.1 raw (`adocs/data/S183_elo_inputs.md`) | +48 to +61 | +40 to +51 |
| new scope with a figure: S099 +11.35, S265 +4.9 to +7.22, pins +6.15, S023 0 to +4.6, endgame cases about +10 | +17 to +21 | +14 to +17 |
| after the gate: refits +21.10 (S065), +26.68 (S076), a lane +21.02 (S085), speed | about +50 | about +41 |
| total | +153 to +170 | +127 to +141 |

- **Rows before the gate: +103 to +120 self-play** (38 + 48 + 17 = 103; 38 + 61 + 21 = 120). The plan's list
  landing: 2766 + 127 to 141 = **2893 to 2907**, "near 2900, about 100 short".
- **The drift point at the gate: Elo +334.88 +/- 18.89** against `1680439`, 8+0.08, 2000 games
  (`adocs/data/S267_drift.log`, its `Results of cand-81db9a3 vs ref-1680439` block; the third row of
  `adocs/data/S267_drift.tsv`). A fixed match: no stopping bias (S267's step file, "The threshold").
- **Landed before the gate with no figure in the table:**
  - S083's refit, **+116.07 +/- 23.26** (ledger row S083, `01222f3`); part B.
  - S261's lane, the search block's fitted vector, **+59.78 +/- 16.52** (ledger row S261, `d9aecc7`); part A.
  - Also unpriced, smaller: S119's cluster table, +5.24 +/- 4.06 (ledger row S119, `368a313`).
- **The evaluation, priced at +48 to +61, measured +150.53** over the six families that landed: S135 +5.88
  (`c51561b`), S121 +19.26 (`e4ec786`), S123 +49.19 (`7621172`), S125 +22.89 (`8f9f4d0`), S101 +33.87
  (`bc550ea`), S122 +19.44 (`1ffc96e`), ledger rows. S135 had no sourced figure in the table's +91.7 / +113.1.
- **The banked row** re-reads from the ledger: S113 +7.70 (`6edeff5`), S131 +17.84 (`d664a8a`), S115 +4.24
  (`d544872`), S116 +8.36 (`764fb35`), sum +38.14.
- **The new-scope row, item by item:**
  - S099 +11.35: H0 at 8+0.08, Elo -3.47 +/- 5.03 (ledger row S099, `74bb9ad`), reverted; relanded on S283's H1 at
    32+0.32, `{0, 10}`, +8.51 +/- 6.70 (ledger row S283, `ee5295b`; relanding `816d70c`, S286).
  - S023 0 to +4.6: H0, -3.80 +/- 5.18 (ledger row S023 v1, `7f46c0c`), reverted.
  - Endgame cases about +10: S124's family H0, -13.23 +/- 8.24 (`7f3acee`); mop-up alone H0, -0.27 +/- 2.95
    (`390a043`); F1's cells alone H0, -2.69 +/- 4.48 (`012e2f1`). Nothing landed.
  - **Pins +6.15: ran inside S121 and shipped with its H1.** S121's step file, "Amended 2026-10-08, DEC-259": "Scope
    gained 2026-10-08 (DEC-258): mobility respecting pins -- CPW *Mobility*; Stash's changelog, v30, +6.15". Its
    screen table: "P3, the pin rule ... kept". Its `done:` stamp: "the per-count table ships over the count with
    enemy pawn attacks excluded and the pin rule". So S121's +19.26 measures mobility and the pin rule together.
  - S265 +4.9 to +7.22: not run; reserve (DEC-258 (8), DEC-273).
  - **Correction to S346's first pass:** it wrote that "the new-scope row's items that ran read H0 at the harness
    (S099, S023 v1, S124's family)". That is wrong for the pins, which shipped with S121's H1.

## 2. Published to self-play, on the evaluation

The retired table applied the search's ratio (0.54, 0.52 counting zeros) to the evaluation block's sourced figures.
The evaluation's own ratio, from `adocs/data/S183_elo_inputs.md` block 3 against the ledger rows above:

| family | published (S183, block 3; pins from S121's file) | measured, ledger row |
|---|---|---|
| S121 mobility area and curves | +19.95 (Stash v27) | +19.26 (`e4ec786`), pin rule included |
| S121's pin rule | +6.15 (Stash v30) | inside S121's +19.26 |
| S123 passed pawns | +22.27 (Stash v32) | +49.19 (`7621172`) |
| S125 connected and phalanx pawns | +25.38 (Stash v31) | +22.89 (`8f9f4d0`) |
| S122 king safety | +13.93 = 4.24 + 9.69 (Stash v31) | +19.44 (`1ffc96e`) |
| S101 threats | +10.13 (Stash v26) | +33.87 (`bc550ea`) |
| S124 endgame scaling | +11.3, unverified | 0: H0, nothing landed |
| S118 pawn hash | +10.11, unverified | 0: no SPRT; the timing was its verdict (DEC-332) |

Measured, the five verified families: 19.26 + 49.19 + 22.89 + 19.44 + 33.87 = **+144.65**.

| form | denominator | ratio |
|---|---|---|
| without the pins, five verified (S346's first pass) | 19.95 + 22.27 + 25.38 + 13.93 + 10.13 = 91.66 | 144.65 / 91.66 = **1.578** |
| without the pins, with S124 and S118 at their zero | 91.66 + 11.3 + 10.11 = 113.07 | 144.65 / 113.07 = **1.279** |
| **with the pins, five verified** | 91.66 + 6.15 = 97.81 | 144.65 / 97.81 = **1.479** |
| **with the pins, with S124 and S118 at their zero** | 113.07 + 6.15 = 119.22 | 144.65 / 119.22 = **1.213** |

**The like-for-like forms are the two with the pins (1.48, and 1.21 with the unverified two at zero).** The
numerator's S121 term is one verdict that shipped mobility and the pin rule together, so the denominator must carry
both published figures; without the pins' +6.15 the ratio credits the pin rule's effect to the mobility figure alone.
The fast check's figures, 144.65 / 97.81 = 1.48 and 144.65 / 119.22 = 1.21, are confirmed.

Still approximate even with the pins, and not separable from the record:
- S121's +19.95 is Stash v27's mobility zone. S121 shipped the enemy-pawn exclusion only; its two own-pawn
  exclusions were screened out (S121's `done:` stamp, DEC-326). So the published side may hold parts that did not
  ship.
- S101's +10.13 is Stash's *initiative* term, "wider than S101's goal" (S183's own note).
- Every measured figure is the stopping run's point estimate, biased upward by early stopping (DEC-063). S123's
  verdict stopped at 1166 games and S101's at 1636 (ledger rows).
- The published figures are another engine's per-release figures at its own strength and controls.

## 3. Self-play to list

**The retired 0.83:** S240 measured +207 on the list over S088, on the same five anchors, where the kept point
estimates summed to about +250 (`adocs/data/rating_2026-09-27_S240_ccrl_blitz.md`, "Reading it"). 207 / 250 = 0.828.

**List gain since `1680439`, like for like.** S240 rated `1680439` on five anchors and S267 rated `81db9a3` on six.
The sets differ: S240 has Stash v21.0, S267 has Weiss 1.1 and Stash v30.0. Four anchors are in both.

| anchor | S240 solve (`rating_2026-09-27_S240_ccrl_blitz.md`) | S267 solve (`S267_gauntlet_reading.txt`) |
|---|---|---|
| Blunder 7.1.0 | 2762.0 | 3062.5 |
| Leorik 2.1 | 2702.6 | 3016.1 |
| Blunder 8.5.5 | 2794.2 | 3051.6 |
| Leorik 2.4 | 2796.7 | 3071.0 |
| mean | 11055.5 / 4 = **2763.875** | 12201.2 / 4 = **3050.300** |

Difference: **+286.425**.

**Self-play gain since `1680439`, two ways:**
- **Summed point estimates of the thirteen H1s that landed a gain at the harness: +369.76.** S113 7.70, S131 17.84,
  S115 4.24, S116 8.36, S119 5.24, S261 59.78, S083 116.07, S135 5.88, S121 19.26, S123 49.19, S125 22.89, S101 33.87,
  S122 19.44; ledger rows, shas as above.
  - Left out: S283's +8.51 (32+0.32, `{0, 10}`); the three `{-5, 0}` non-regression H1s, S292 +0.35, S293 +2.85 and
    S296 +0.96, which claim no gain; S272's +75.91, a bare-FEN client and not harness play.
- **The drift point, +334.88**: a fixed match, no stopping bias.

| form | arithmetic | ratio |
|---|---|---|
| S240's form, list over summed point estimates | 286.425 / 369.76 | **0.775** |
| list over the drift point | 286.425 / 334.88 | **0.855** |
| beside them, the drift point over the summed estimates | 334.88 / 369.76 | 0.906 |
| **not like for like, shown so it is not mistaken for one:** six-anchor R less S240's five-anchor mean | (3043.08 - 2765.7) / 334.88 = 277.38 / 334.88 | 0.828 |

Qualifiers:
- The two runs' `ordo` fits are over different pools. S267's fitted white advantage and draw rate moved when Stash
  v21.0's games were removed, though no solve moved by more than 0.1 (`S267_gauntlet_reading.txt`, header).
- The lists were read on 2026-09-27 and on 2026-11-28 (computed date). They differ by at most 1 on these four:
  Leorik 2.1 2568 against 2567, Leorik 2.4 2830 against 2829, the two Blunders equal.
- The list readings are at 10+0.2 and the self-play at 8+0.08.
- S267's scores against these four are 79.9 to 97.9 %, where each solve's interval is wide (ordo95 27.8 to 71.4);
  S240's were 45.3 to 89.4 % (ordo95 23.3 to 35.5).
- The summed estimates are early-stopped and biased upward (DEC-063). The drift point is not.

## 4. Why the 0.54 cannot be recomputed

- DEC-258's context quotes it: "the kept search verdicts measured +188 self-play against +345 published (0.54; 0.52
  counting S114's and S188's zeros)". That figure came from an adversarial review "reported to the owner in
  conversation".
- The list of which verdicts and which published figures made +188 and +345 is in no tracked file. `git grep` for
  `+345`, `345 published` and `0.54` finds nothing relevant at HEAD (`41d5c3b`) or at `a43ef3e` (the comparison's
  commit).
- An attempt from S183's block-1 figures and the ledger does not reproduce 345 under any selection I could justify:
  - S024 at +44.68: 356.77 published against 189.02 measured.
  - S024 at +33.95: 346.04 against 189.02.

  So the selection is unrecorded, and the ratio is not recomputable.
- It was measured on search verdicts, and the retired table applied it to the evaluation, whose own ratio is in
  section 2.
