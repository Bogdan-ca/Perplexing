# 03 Data findings: recordings vs. the fusion hypotheses

Scope: local band recordings under `packages/app/recordings/` (gitignored). Scripts live in `packages/app/recordings/_analysis/` (also gitignored): `common.py` (parsers, laptop-to-band clock map), `quality.py`, `q1_coupling.py`, `q1b_fixed.py`, `q23.py`, `q3.py`. Codex did not run; this analysis was run directly in Python. All numbers below come from those scripts.

## Summary

- Only ONE piezo channel carries signal (p1). p2 is constant, p3 and p4 are zero in every recording. The planned 2-of-4 vote cannot be tested.
- Press detection works only in the PZ sessions (PZ4, PZC2: 20 clicks). Keys and clicks in MOVE1, MOVE2, EXAM1 (16 presses) are not detected at any threshold.
- The arm-motion gate (speed only) holds up well; a direction-aware score with a learned fixed mapping adds about 0.1 to real bound rate and cuts fakes further, but it is one session and it does not transfer to EXAM1.
- IMU is not elevated around presses (ratio about 1.0, or quieter). Leave-one-recording-out logistic with IMU does not separate presses (AUC 0.33 for IMU only).
- PPG, FSR and flex are constant zero in all 8 recordings. PPG is unusable.
- Clock alignment between laptop events and band time is uncertain by about +/-100 ms.

## Data quality (Q4)

Sample sizes: 8 recordings, all S and I lines parsed (0 unparsable lines).

| recording | S lines | seq gaps (missing) | S dt median | I lines | I dt median | gyro live |
|---|---|---|---|---|---|---|
| EXAM1 | 23,091 | 174 (175, 0.75%) | 992 us | 4,603 | 5 ms | yes |
| MOVE1 | 34,541 | 95 (126, 0.36%) | 991 us | 6,905 | 5 ms | yes |
| MOVE2 | 87,820 | 256 (256, 0.29%) | 986 us | 17,555 | 5 ms | yes |
| PZ4 | 104,486 | 0 | 1000 us | 20,898 | 5 ms | NO (zero) |
| PZ4_100 | 10,448 | 0 | 10 ms | 10,449 | 10 ms | NO (zero) |
| PZC2 | 45,275 | 0 | 1000 us | 9,055 | 5 ms | NO (zero) |
| PZC2_100 | 4,527 | 0 | 10 ms | 4,527 | 10 ms | NO (zero) |
| live_2125 | 1,074,257 | 1 (31, 0.003%) | 1000 us | 202,691 | 5.5 ms | yes |

- `PZ4_100` and `PZC2_100` are 10x decimations of PZ4 and PZC2 with identical events. They are not independent recordings and were used only as duplicates. Analysis uses PZ4 and PZC2.
- live_2125 has no events.jsonl (0 bytes), so it gives no ground truth. Used for stream quality only.
- No I-stream gaps over 50 ms in any recording.

Channels and saturation:
- p1: live in all recordings. In MOVE2 22.6% of samples pinned at 1601 and in EXAM1 17.1% pinned at 1601, which indicates ADC clipping. PZ4 max 3604, PZC2 max 2269, MOVE1 max 1841 (not pinned). Per-session ceilings differ.
- p2: constant 176 (EXAM1, MOVE2, live_2125), constant 0 (PZ4, PZC2). MOVE1 p2 varies between 176 and 320 (0.1% of samples, 18 unique values).
- p3, p4: constant 0 in all 8 recordings.
- fsr, ppg, flex: constant 0 in all 8 recordings. PPG is unusable.
- gx, gy, gz: constant 0 in PZ4, PZ4_100, PZC2, PZC2_100. Live in MOVE1, MOVE2, EXAM1, live_2125.
- Accel: live in all, but the stationary std is only 3 to 6 counts in PZ and live_2125 (about 1 mg resolution), and 100 to 1000 counts with motion.

Clock (laptop ns minus band us):
- Offset range over one recording: EXAM1 64 ms, MOVE1 144 ms, MOVE2 157 ms, PZ4 92 ms, PZC2 107 ms, live_2125 149 ms.
- Net drift over the run: MOVE1 -6 ms, MOVE2 -6 ms, live_2125 -12 ms, PZ4 -91 ms, PZC2 -107 ms (about -0.9 ms/s in PZ). Whether this is clock drift or laptop-side read latency is not separable here.
- Piezo-envelope lag search (press times shifted +/-1 s, mean envelope): best lag PZ4 +90 ms, PZC2 -90 ms, MOVE2 +50 ms (no clear peak, 1.11x noise). Alignment is uncertain by about +/-100 ms, which is the same order as the onset lags below.

Cursor: events.jsonl move x,y are cumulative positions (dx = diff(x) exactly in EXAM1). Velocity = diff(x), diff(y).

## Q1: cursor coupling beyond speed (MOVE2, EXAM1)

Data: MOVE2 88.6 s, 3,192 moves, 4,431 bins (20 ms). EXAM1 23.1 s, 244 moves. MOVE1 has no move events. Real pages (cursor motion in last 1 s): MOVE2 66, EXAM1 2. Fakes per real page: 5 shifts (10-30 s, wrap). Fake windows are not independent.

Full-recording lagged correlation, 20 ms bins, smoothed x5 (lag = gyro leads cursor when negative):

| pair | MOVE2 peak r (lag) | EXAM1 peak r (lag) |
|---|---|---|
| abs(v) vs abs(gyro) | +0.22 (-20 ms) | -0.12 (+40 ms) |
| vx vs gz | -0.41 (-40 ms) | -0.11 (+100 ms) |
| vx vs gy | +0.33 (-20 ms) | -0.17 (+200 ms) |
| vy vs gz | +0.37 (-20 ms) | -0.11 (+80 ms) |
| vy vs gx | -0.22 (-20 ms) | +0.08 (+180 ms) |
| vx vs az | +0.11 (-160 ms) | +0.39 (+200 ms) |
| vy vs az | +0.04 (-200 ms) | +0.40 (+200 ms) |

The dominant coupling in MOVE2 is gyro about the z-axis (vx to gz, vy to gz) with the gyro leading the cursor by 20-40 ms. EXAM1 does not reproduce this mapping, and its accel correlations at +200 ms are unexplained. Accel gives little or no coupling in MOVE2.

Bound rates at R_MIN = 0.35 (pooled MOVE2 + EXAM1, speed-only gate unchanged):

| variant | bound_real (n=68) | bound_fake_shift (n=300) | bound_fake_jiggle (n=300) | AUC real vs shift | AUC real vs jiggle |
|---|---|---|---|---|---|
| speed-only (current rule) | 0.68 | 0.04 | 0.04 | 0.794 | 0.794 |
| CCA, 2D velocity vs 3D gyro | 0.97 | 0.73 | 0.73 | 0.921 | 0.921 |
| CCA, velocity vs gyro+accel | 1.00 | 0.97 | 0.97 | 0.901 | 0.901 |
| best of 6 (vx/vy x gx/gy/gz) signed-abs pair per page | 0.90 | 0.37 | 0.41 | 0.913 | 0.914 |

Matched real rate (threshold set so real bound rate = speed-only 0.68): speed fake 0.020; CCA gyro thr 0.706, fake 0.000; CCA gyro+accel fake 0.003; axis-pair thr 0.554, fake 0.030 (shift), 0.013 (jiggle).

Key caveat: CCA is invariant to rotating the velocity vector, so a "jiggle" fake (same speed, random direction) is identical to a time-shifted fake under every rotation-invariant score. Speed-only and CCA cannot separate jiggle from real by construction. The best-of-6 score is not invariant, but its per-page pair selection is optimistic.

Fixed-mapping score (learned on first half of MOVE2: vx vs gz, lag -40 ms, r = -0.435; tested on second half, no leakage):

| score (second half of MOVE2) | real (n=39) | shift fakes (n=161) | jiggle fakes (n=161) | AUC real vs shift / jiggle |
|---|---|---|---|---|
| fixed pair, thr 0.3 | bound 0.90 | bound 0.02 | bound 0.01 | 0.975 / 0.975 |
| fixed pair, thr 0.2 | bound 0.92 | bound 0.14 | bound 0.09 | - |
| speed-only, thr 0.35 (same pages) | bound 0.82 | bound 0.04 | bound 0.04 | 0.875 / 0.875 |

Interpretation: a direction-aware, non-rotation-invariant score does separate jiggle better than speed-only on this data (AUC 0.975 vs 0.875). This is one session (MOVE2, 39 real pages in the held-out half), with the mapping learned from the same device placement. It does not hold on EXAM1 (2 real pages, mapping differs). Do not treat as a validated rule until a second session with moves exists.

## Q2: clicks and keys vs piezo p1

Presses: PZ4 10 clicks, PZC2 10 clicks, MOVE1 8 keys, MOVE2 2 clicks + 5 keys, EXAM1 1 click. Total 36 presses in 5 sessions. Small n; PZ sessions dominate the detection results.

Envelope: p1 minus 1 s rolling median, absolute value, 10 ms box. Noise = median envelope per recording: PZ4 40.8, PZC2 27.8, MOVE1 382.5, MOVE2 431.5, EXAM1 393.7. The MOVE/EXAM sessions have about 10x higher noise (arm motion plus clipping), so thresholds scale differently.

Single-channel rule (fire if envelope > k x noise in [-100, +300] ms of the press). Chance = same rule at random times at least 1 s from any press:

| session (n presses) | k=5 bound / chance | k=8 bound / chance | k=12 bound / chance | k=20 bound / chance |
|---|---|---|---|---|
| PZ4 (10 clicks) | 1.00 / 0.38 | 0.90 / 0.27 | 0.90 / 0.21 | 0.70 / 0.11 |
| PZC2 (10 clicks) | 0.80 / 0.30 | 0.50 / 0.11 | 0.40 / 0.04 | 0.10 / 0.00 |
| MOVE1 (8 keys) | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| MOVE2 (2 clicks + 5 keys) | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| EXAM1 (1 click) | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |

Best single threshold: k=12 for PZ4 (TPR 0.90, FPR 0.21); k=8 or 12 for PZC2 (TPR 0.50 or 0.40, FPR 0.11 or 0.04). The chance rate is high at low k because the envelope floor is near the threshold; specificity is poor at k=5.

Onset (first crossing of k x noise, lag relative to press): PZ4 k=12 median -62 ms (IQR -148 to +31, n=10); PZC2 k=8 median -222 ms (n=6 of 10 crossing). Onset is before the logged press, which conflicts with a physical tap-then-click order; combined with the +/-100 ms clock uncertainty this is not interpretable as a physical delay.

2-of-4 vote: not testable. p2 to p4 carry no signal, so a 2-of-4 rule can never fire and bound rate is 0. Multi-channel co-firing: not measurable.

MOVE/EXAM presses: no p1 response at any threshold, and the clock check finds no envelope peak near presses (MOVE2 1.11x noise). Either the piezo does not sense these presses (keyboard or click on a different surface) or the noise is too high to see them. Not resolvable with these data.

## Q3: cross-modal (IMU and piezo)

Gyro and accel elevation around presses (window [-500, +300] ms vs random times at least 1 s away; deviation norm, mean):

| session | n presses | gyro press / random | accel press / random |
|---|---|---|---|
| PZ4 | 10 | gyro dead | 10.3 / 9.8 (x1.05) |
| PZC2 | 10 | gyro dead | 9.7 / 9.5 (x1.02) |
| MOVE1 | 8 keys | 16 / 316 (x0.05) | 144 / 747 (x0.19) |
| MOVE2 | 7 | 137 / 129 (x1.06) | 131 / 146 (x0.90) |
| EXAM1 | 1 | 9.0 / 9.7 (x0.93) | 5.6 / 5.9 (x0.96) |

Not elevated. MOVE1 keys happen when the arm is still (random times include arm motion), which is a selection confound, not a finding about keys.

Leave-one-recording-out logistic regression (features: log1p piezo max envelope/noise, accel-dev max, gyro-dev max, all in [-100, +300] ms; per-recording z-score; gyro forced to 0 in PZ sessions; 36 positives, about 2,000 negatives; L2 0.01; class-balanced):

| feature set | pooled held-out AUC | per-recording AUC |
|---|---|---|
| piezo only | 0.688 | PZ4 0.90, PZC2 0.86, MOVE1 0.44, MOVE2 0.12, EXAM1 0.42 |
| IMU only (accel + gyro) | 0.326 | PZ4 0.43, PZC2 0.44, MOVE1 0.01, MOVE2 0.27, EXAM1 0.25 |
| piezo + IMU | 0.563 | PZ4 0.89, PZC2 0.85, MOVE1 0.21, MOVE2 0.11, EXAM1 0.39 |

IMU does not add separation; the pooled AUC is driven by the PZ sessions. Piezo alone does not generalize to MOVE/EXAM sessions (per-recording AUC below 0.5 for MOVE2). EXAM1 has one positive, so its AUC is not meaningful. The per-recording z-score uses that recording's own statistics (unsupervised, but not strictly held-out).

## Open questions and next steps

1. Re-record presses with the piezo on the actual press surface, and with p2 to p4 wired. Without them the 2-of-4 vote and multi-channel co-firing cannot be evaluated.
2. Fix the clock: log a shared sync marker (for example a cue on both streams) to remove the +/-100 ms uncertainty and the PZ4 drift.
3. Keep ADC headroom: p1 pins at 1601 in MOVE2 and EXAM1 (17-23% of samples).
4. More sessions with cursor motion and gyro (currently only MOVE2 has enough). Rerun the fixed-mapping test with at least two sessions before adopting a direction-aware rule.
