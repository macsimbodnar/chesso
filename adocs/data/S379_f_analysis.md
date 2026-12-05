# S379, frame A: the events in O, for the one rule (f) decision

Written 2026-12-04 12:36 CET by S379's implementer, for the coordinator, whose decision it is. Read-only on the frame:
`.tuning/s379/A/events.tsv` (sha256 792dfd57…), `raw_losses.tsv` (0186eb1b…), `raw_draws.tsv` (5465cb83…),
`raw_confirm.tsv` (6e370954…). It was re-classed in memory by the committed classifier's own functions
(`confirmed_frame`, `classify_rows`), and the result is identical to `events.tsv`, class by class. No engine was run,
nothing was written to the frame, and the step file was not touched. Every value comes from the oracle's records
or chesso's and the anchors' own scores as the PGN holds them; nothing here is a statement about a position. Never a
training, tuning or fitting input (DEC-016).

Audit events are excluded throughout: 308 events, 236 losses and 72 screened-in draws. v is from chesso's side.
"own" is chesso's own score as the PGN gives it for its move. "gap after" is own at m_d minus v after m_d, the
quantity S's first condition reads (200 or more). "fall" is own at m_d minus the lowest own of chesso's next two
moves, which S's second condition reads (150 or more).

## 1. The fields, O against S, V and L

Each cell gives the median, with [p25, p75] beside it.

**Losses.** O 103, S 48, V 6, L 58 (H 3 and U 18 are left out of this table).

| field | O | S | V | L |
|---|---|---|---|---|
| shape | one error 103 | one error 48 | one error 2, slide 4 | slide 58 |
| cost of m_d (1M) | 236 [189, 325] | 392 [290, 482] | 133 [118, 202] | 133 [102, 156] |
| cost of m_d (10M) | 298 [207, 403] | 458 [358, 544] | 195 (n 2) | (slides have no 10M cost) |
| v before m_d | -55 [-132, -17] | -18 [-100, 0] | -185 | -84 [-215, -33] |
| v after m_d | -321 [-407, -260] | -432 [-514, -384] | -366 | -213 [-347, -165] |
| own at m_d | -92 [-144, -45] | 0 [-81, 17] | 0 | -95 [-146, -25] |
| gap after (S: >= 200) | 216 [148, 297] | 431 [318, 506] | 403 | 161 [87, 224] |
| fall in 2 moves (S: >= 150) | 51 [12, 90] | 283 [208, 409] | 26 | 37 [20, 96] |
| own - v before at m_d | -17 [-82, 58] | 30 [-4, 74] | 247 | 23 [-29, 86] |
| held run ending at m_d (V: 4) | 0 (97 of 103 at 0, max 3) | 0 | 4 (median) | 0 |
| v at P_h | -38 [-66, -10] | -17 [-77, 0] | -53 | -51 [-76, -13] |
| own - v at P_h | -38 [-87, 10] | 17 [-8, 66] | 80 | -13 [-44, 26] |
| v at P_l | -347 [-386, -314] | -475 [-547, -420] | -354 | -341 [-390, -326] |
| drop, P_h to P_l | 310 [289, 362] | 450 [394, 547] | 326 | 306 [270, 345] |
| moves in W | 2 [1, 5] | 1 [1, 2] | 12 | 6 [4, 9] |
| depth at m_d | 14 [13, 16] | 14 [13, 16] | 15 | 14 [13, 15] |
| depth at m_d less the game's median | 0 [-1, 1] | 0 [-1, 1] | 1 | 0 [-1, 1] |
| ms at m_d | 363 [261, 492] | 246 [166, 405] | 236 | 362 [228, 470] |
| ms at m_d over the game's median, x100 | 132 [101, 178] | 97 [62, 158] | 90 | 126 [91, 173] |
| clock before m_d, ms | 6200 [5413, 7507] (min 2990) | 6578 | 5882 | 6590 |
| engine phase at m_d | 16 [8, 20] | 17 [14, 20] | 18 | 16 [10, 20] |
| move number at m_d | 35 [28, 52] | 34 [27, 48] | 42 | 32 [26, 42] |
| pieces at m_d | 20 [15, 23] (min 6) | 20 | 25 | 19 |
| anchor's own score at its reply | 189 [116, 263] | 234 [116, 396] | 184 | 172 [125, 253] |
| phase band | early mg 43, endgame 23, late mg 19, opening 18 | early mg 30, opening 7, endgame 6, late mg 5 | early mg 5, late mg 1 | early mg 25, late mg 18, opening 9, endgame 6 |
| material | QQ 63, RR 23, MM 8, R1 5, Q1 4 | QQ 38, RR 7, R1 2, Q1 1 | QQ 5, RR 1 | QQ 36, RR 16, MM 2, R1 2, Q1 2 |
| imbalanced | 66 of 103 | 25 of 48 | 4 of 6 | 25 of 58 |
| move band | 21-40: 52, 41-60: 21, 61-80: 15, 9-20: 10, over 80: 5 | 21-40: 27, 41-60: 13 | | 21-40: 37, 41-60: 14 |
| colour (chesso) | w 57, b 46 | w 20, b 28 | w 2, b 4 | w 23, b 35 |
| anchor | Weiss 18; FabChess, Leorik 2.1, Leorik 2.4 14 each; Puffin 13; Nawito, Stash 10 each; Blunder 8.5.5 7; Blunder 7.1.0 3 | | | |
| termination; confirmed | all adjudication; all confirmed | the same | the same | the same |

**Screened-in draws.** O 57, L 7, S 4, K 2 and U 2.

| field | O | S | L |
|---|---|---|---|
| shape | one error 57 | one error 4 | slide 7 |
| cost of m_d (1M) | 277 [212, 428] | 608 | 119 [102, 143] |
| v before m_d | 326 [255, 444] | 669 | 213 |
| v after m_d | 34 [16, 55] | 22 | 71 |
| own at m_d | 176 [129, 262] | 339 | 171 |
| gap after (S: >= 200) | 135 [73, 249] | 317 | 78 |
| fall in 2 moves (S: >= 150) | 5 [-3, 20] | 270 | 5 |
| own - v before at m_d | -140 [-241, -69] | -160 | -48 |
| v at P_w | 331 [257, 444] | 669 | 244 |
| depth at m_d less the game's median | 0 [-1, 1] | -1 | -2 |
| ms at m_d over the game's median, x100 | 102 [69, 183] | 83 | 98 |
| engine phase at m_d | 7 [5, 12] | 14 | 16 |
| move number at m_d | 53 [41, 63] | 50 | 51 |
| pieces at m_d | 13 [9, 17] (min 6) | 16 | 18 |
| anchor's own score at its reply | -122 [-193, -60] | -195 | -121 |
| phase band | endgame 27, late mg 19, early mg 9, opening 2 | | |
| material | RR 28, QQ 19, MM 5, R1 3, Q1 2 | | |
| end | adjudication 24, threefold 12, fifty 10, insufficient 10, stalemate 1 | | |

## 2. Why each O event is O

Every O event is a confirmed one error (B, U and H are already out of the way). It fails every later class as
shown below.

**Losses, 103 O:**

| class | what it needs | the O events, by distance to it |
|---|---|---|
| S | gap after >= 200 **and** fall >= 150 | **60** have gap >= 200 and fall < 150; **40** fail both; **3** have fall >= 150 and gap < 200 |
| S, the gap | >= 200 | under 0: 2; 0-99: 10; 100-149: 15; **150-199: 16** (within 50); 200-299: 35; >= 300: 25 |
| S, the fall | >= 150 | under 0: 9; 0-49: 42; 50-99: 32; **100-149: 17** (within 50); >= 150: 3. Of the 60 with the gap: 100-149: 13, 50-99: 24, 0-49: 19, under 0: 4 |
| S, the window | the fall within chesso's next 2 moves | of the 60 with the gap, own falls 150 first at chesso's **3rd** move after m_d in **16**, the 4th in 11, the 5th in 7, the 6th to 10th in 12, and later in 14 (from the raw records; no field of the events file holds it) |
| V | 4 consecutive held moves ending at m_d | held run at m_d: 0 in 97, 1 in 4, 2 in 1, 3 in 1. Own - v before >= 150 at m_d in 6 |
| L | a slide (not one error) | cost - 150: 0-24 in 15, 25-49 in 15, 50-99 in 30, >= 100 in 43. 2 cost - drop: 0-49 in 17, 50-99 in 17, >= 100 in 69 |
| T | clock before m_d < 1000 ms | the lowest is 2990 ms; none under 2000 |
| K | <= 5 pieces at m_d | the fewest is 6; 4 at 6 or 7 |
| M | Stockfish's mate for chesso at P_h | 0 |
| U, the margin | cost at 10M >= 100 | 0-49 above it: 3; 50-99: 18; >= 100: 82 |

**Draws, 57 O:** 38 fail both S conditions and 19 have the gap but not the fall. Their falls are all under 50
(under 0 in 19, 0-49 in 33). Of the 19 with the gap, own falls 150 at the 3rd, 4th or 6th to 10th move in 1, 2 and
1, and after the 10th in 15. No held run appears; the clock is at least 3709 ms; at least 6 pieces stand; there is
no mate at P_w; none has v at its end of +200 or more, so R does not apply.

**The one threshold that leaves a group just outside: S's two-move window.** 16 of the 103 loss O events have
both S conditions met one move later than the window allows, at chesso's 3rd move; 34 do by its 5th. The
method's text gives that window no reason beyond the class's name, "unseen then seen" ((e) 8). Rule (f) adds a
category and never moves a threshold. No field of the events file holds chesso's own score after m_d, so (f)'s
grammar cannot state "seen later" either. No other threshold has a comparable group near it: 16 within 50 of S's
gap, 17 within 50 of its fall, 15 within 25 of one error's 150, and none near T, K or M.

## 3. The candidates under rule (f), and f-none

Each count is the classifier's own `f_count` over `events.tsv`: frame A's events classed O without the addition,
audit events excluded.

**A.**

    f-category: W won draw, own score still up at the error
    f-predicate: kind == "draw" and own_md >= 100

- **Takes 47** of the O events (all of them draws). It leaves O at 103 losses and 10 draws.
- It also flags, without changing their class, 7 L, 4 S, 2 K and 2 U draws, and 2 audit events.
- Mechanically: a draw event whose decisive move was made while chesso's own score was +100 or more. v after m_d
  in these O draws has median 34, so the oracle's value had already fallen to about +34 while chesso still
  reported +100 or more.
- Threshold sensitivity: own_md >= 50 takes 53, >= 100 takes 47, >= 150 takes 35, >= 200 takes 25.
- Losses keep O at 43.6 %, so the reading's "OVER A QUARTER" for losses stands.

**B.**

    f-category: N behind at the error
    f-predicate: kind == "loss" and own_md <= -50

- **Takes 71** of the loss O events. It leaves O at 32 losses (13.6 % of 236) and 57 draws.
- It flags 39 L, 20 S, 10 U and 1 V losses.
- Mechanically: a loss event whose decisive move was made with chesso's own score at -50 or below.
- It does not follow the S split: it takes 35 of the 60 "gap, no fall" events, 33 of the 40 that fail both, and 3
  of the 3 others.
- Threshold sensitivity: <= 0 takes 96, <= -50 takes 71, <= -100 takes 44, <= -150 takes 24.

**C.**

    f-category: E decisive move late in the game
    f-predicate: md_phase <= 13

- **Takes 88**: 42 losses and 46 draws. It leaves O at 61 losses (25.8 %) and 11 draws.
- It flags 24 L, 11 S, 5 U and 1 V losses, 7 non-O draws, and 3 audit events.
- Mechanically: the engine's own phase at m_d is 13 or less. This is the late-middlegame and endgame bands of the
  WHEN table the reading already prints.
- Threshold sensitivity: <= 10 takes 76, <= 13 takes 88, <= 16 takes 103.

**f-none.**

    f-none: no predicate over the events file's fields states a mechanism shared by ten or more of frame A's O events

- **Takes 0.** O stays at 103 of 236 losses (43.6 %) and 57 of 72 draws (79.2 %). The reading keeps its sentence
  that the categories do not describe these events.
- What does describe O is this file: 60 of the 103 loss O events are S's first condition without its second, and
  S's two-move window leaves 16 one move outside. That is evidence for the close-out's triage, not a class.

**The risk of describing noise, common to A, B and C.**
- Each was built after reading frame A's O events, so frame A's count is fitted. Each threshold is a round value
  chosen next to the data.
- The method guards against this only partly:
  - the count of 10 is re-read on frame A at every read;
  - frames B and C get the class with its destination fixed at (ii) by count, with no control test;
  - the frames side by side print its share in B and C beside A's, never pooled.
- So B and C test a candidate only through that printed share. A fitted predicate shows as A's share outside
  B's and C's intervals.
- B adds a second weakness: own_md moves with v before m_d (O's median own -92 against a median v before of -55),
  so B is close to a restatement of where on the scale the loss happened.
- C restates the WHEN table under a class name.
- A names the draws' largest pattern, but says nothing about the losses.

## Recommendation: f-none

- The largest group in O, 60 of the 103 losses, has a definite mechanism: chesso's own score is 200 or more above
  the oracle's after the decisive move and has not fallen 150 two moves later. That mechanism needs a field the
  events file does not hold. Every candidate the fixed grammar can state is a level of one field chosen after
  looking: B cuts across that mechanism, C repeats a table the reading already prints, and A covers the draws only.
- An added class goes to (ii) as a phase-three strength item, by count and with no control test. A fitted label
  would therefore reach the close-out's triage looking like a finding.
- With f-none the reading says, as the method provides, that the categories do not describe these events. This
  analysis, with S's two-move window and the 16 events one move past it, goes to the close-out beside the
  reading as evidence. The method's "nothing is stretched to fit" is then kept literally.
- If you prefer one addition, A is the least stretched: it is one field with a direct reading, it takes 47 of the
  57 draw O events, and its count changes smoothly with the threshold. Its cost is that losses keep O at 43.6 %.
