// Perplex move rule, on the band: does the arm move the way the cursor moves? Plain C++17 (host-testable),
// twin of packages/app/perplex_app/move_rule.py.
//
// Measured on our data (docs/sensor_tests/MOVE2_*): one 100 ms bin of cursor motion cannot be bound to the
// wrist IMU, but 5 s can. Cursor speed and wrist rotation (gyro with its slow bias removed) correlate at
// r ~0.6 when they belong together and below ~0.4 when they do not. So every move is judged on the
// trailing 8 s that end with its page:
//   S[i] = cursor path length in 20 ms bin i (px/s), W[i] = |gyro - per-axis median of the last 20 s| (deg/s)
//   both smoothed over 100 ms; r = best Pearson correlation for lags of +-200 ms
//   bound = enough cursor motion in the window and r >= R_MIN. conf = r * 100.
#pragma once
#include <stdint.h>
#include <math.h>
#include <algorithm>
#include <vector>

namespace mm {

constexpr int FS = 50;                    // 20 ms bins
constexpr int64_t BIN_US = 1000000 / FS;
constexpr int WIN = 8 * FS;               // 8 s window
constexpr int BIAS_N = 20 * FS;           // 20 s of gyro for the bias
constexpr int LAG = 10;                   // +-200 ms
constexpr int SMOOTH = 5;                 // 100 ms
constexpr float MOVING_PX_S = 100.0f;     // a bin "moves" above this cursor speed
constexpr float MIN_MOVING = 0.10f;       // at least 10% of the window must move
constexpr float R_MIN = 0.35f;            // rule review on MOVE2: 8 s / 0.35 binds 66% real, 4-10% fakes

enum Reason : uint8_t { M_OK = 0, M_LITTLE_MOTION = 1, M_NO_IMU = 2, M_LOW_CORR = 4 };

struct Result { float r = 0; float moving = 0; bool bound = false; uint8_t reasons = 0; };

class MoveJudge {
 public:
  // gyro in 0.1 deg/s, already at 50 Hz (mean of 4 samples at 200 Hz), band µs
  void addImu(int64_t t, int16_t gx, int16_t gy, int16_t gz) {
    int i = (int)(n_ % BIAS_N);
    t_[i] = t; g_[i][0] = gx; g_[i][1] = gy; g_[i][2] = gz;
    n_++;
  }
  // cursor motion from the laptop (summed per 8 ms), band µs
  void addMove(int64_t t, int dx, int dy) {
    if (nm_ == MOVES) { std::move(mt_ + MOVES / 2, mt_ + MOVES, mt_); std::move(md_ + MOVES / 2, md_ + MOVES, md_); nm_ = MOVES / 2; }
    mt_[nm_] = t; md_[nm_] = sqrtf((float)dx * dx + (float)dy * dy); nm_++;
  }

  // the trailing 8 s ending at tEnd (band µs)
  Result judge(int64_t tEnd) {
    Result res;
    int have = (int)std::min<uint64_t>(n_, BIAS_N);
    if (have < WIN / 2) { res.reasons = M_NO_IMU; return res; }
    // bias: per-axis median of the last 20 s
    float bias[3];
    std::vector<int16_t> a(have);
    for (int c = 0; c < 3; c++) {
      for (int k = 0; k < have; k++) a[k] = g_[(n_ - have + k) % BIAS_N][c];
      std::nth_element(a.begin(), a.begin() + have / 2, a.end());
      bias[c] = a[have / 2];
    }
    const int64_t t0 = tEnd - (int64_t)WIN * BIN_US;
    float S[WIN] = {0}, W[WIN] = {0};
    int cnt[WIN] = {0};
    for (int k = 0; k < have; k++) {  // wrist rotation per bin (mean of the samples in it)
      int j = (int)((n_ - have + k) % BIAS_N);
      if (t_[j] < t0 || t_[j] >= tEnd) continue;
      int b = (int)((t_[j] - t0) / BIN_US);
      float x = (g_[j][0] - bias[0]) / 10.0f, y = (g_[j][1] - bias[1]) / 10.0f, z = (g_[j][2] - bias[2]) / 10.0f;
      W[b] += sqrtf(x * x + y * y + z * z); cnt[b]++;
    }
    int filled = 0;
    for (int b = 0; b < WIN; b++) if (cnt[b]) { W[b] /= cnt[b]; filled++; }
    if (filled < WIN / 2) { res.reasons = M_NO_IMU; return res; }
    for (int b = 1; b < WIN; b++) if (!cnt[b]) W[b] = W[b - 1];  // hold over a missing bin
    for (int k = 0; k < nm_; k++) {
      if (mt_[k] < t0 || mt_[k] >= tEnd) continue;
      S[(mt_[k] - t0) / BIN_US] += md_[k] * FS;
    }
    smooth(S); smooth(W);
    int mv = 0;
    for (int b = 0; b < WIN; b++) mv += S[b] > MOVING_PX_S;
    res.moving = (float)mv / WIN;
    float best = -1;
    for (int l = -LAG; l <= LAG; l++) best = std::max(best, corr(S, W, l));
    res.r = best;
    if (res.moving < MIN_MOVING) res.reasons |= M_LITTLE_MOTION;
    if (best < R_MIN) res.reasons |= M_LOW_CORR;
    res.bound = res.reasons == M_OK;
    return res;
  }

 private:
  static constexpr int MOVES = 2048;  // >= 9.1 s (8 s window ending 1.1 s ago) at 125 moves/s, after halving
  int64_t t_[BIAS_N] = {0};
  int16_t g_[BIAS_N][3] = {{0}};
  uint64_t n_ = 0;
  int64_t mt_[MOVES];
  float md_[MOVES];
  int nm_ = 0;

  // centered moving average, same as numpy convolve(x, ones(5)/5, "same")
  static void smooth(float* x) {
    float y[WIN];
    for (int i = 0; i < WIN; i++) {
      float s = 0;
      for (int k = -SMOOTH / 2; k <= SMOOTH / 2; k++) { int j = i + k; if (j >= 0 && j < WIN) s += x[j]; }
      y[i] = s / SMOOTH;
    }
    for (int i = 0; i < WIN; i++) x[i] = y[i];
  }
  // Pearson r of S[l:] vs W[:-l] (l > 0), S[:l] vs W[-l:] (l < 0), like the analysis script
  static float corr(const float* S, const float* W, int l) {
    int n = WIN - (l < 0 ? -l : l);
    const float* x = S + (l > 0 ? l : 0);
    const float* y = W + (l < 0 ? -l : 0);
    double mx = 0, my = 0;
    for (int i = 0; i < n; i++) { mx += x[i]; my += y[i]; }
    mx /= n; my /= n;
    double sxy = 0, sxx = 0, syy = 0;
    for (int i = 0; i < n; i++) { double a = x[i] - mx, b = y[i] - my; sxy += a * b; sxx += a * a; syy += b * b; }
    return (sxx > 0 && syy > 0) ? (float)(sxy / sqrt(sxx * syy)) : -1.0f;
  }
};

}  // namespace mm
