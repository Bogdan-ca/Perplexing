// Perplex judge, on the band. A line-for-line port of packages/app/perplex_app/judge.py (clicks/keys and
// pulse) at 100 Hz, so the raw muscle data never has to leave the band. Plain C++17, no Arduino: the same
// file builds on a laptop (tools/judge_host.cpp) and is checked against the Python judge on real recordings.
//
// Input : decimated samples (mean of 10 at 1 kHz -> 100 Hz) of p1 p2 p3 ppg, piezo reset markers,
//         and input events (click/key) in band time, sent by the laptop.
// Output: per event, the same fields as the Python judge: human 0..1, bound, channel, lead_ms, z, reasons.
#pragma once
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <algorithm>
#include <vector>

namespace mj {

constexpr int FS = 100;
constexpr int KEEP = 40 * FS;           // 40 s of history
constexpr int NP = 3;                   // piezo channels p1 p2 p3
constexpr int NA = 4;                   // + ppg
constexpr int RMS_N = 5;                // 50 ms activity window
constexpr int MIN_RUN = 1;              // 10 ms
constexpr int QUIET_PRE = 5;            // 50 ms
constexpr int64_t BASELINE_US = 20000000, QUIET_AROUND_US = 800000;
constexpr int64_t RESET_MASK_A = -5000, RESET_MASK_B = 80000;

enum Reason : uint8_t { R_NO_PIEZO = 1, R_NO_MUSCLE = 2, R_SHORT_BASELINE = 4, R_INJECTED = 8, R_NO_DATA = 16 };
enum Pulse : uint8_t { P_UNWIRED = 0, P_CHECKING = 1, P_OK = 2, P_ABSENT = 3 };

struct Cfg {
  float k = 3.0f;      // threshold, MADs above the quiet median
  int w0 = 20, w1 = 300;  // lead window (ms); rule review on PZ4/PZC2: 8+3/20 bound at 40-250, 11/20 at 20-300
};

struct Event {
  uint32_t id = 0;
  uint8_t kind = 1;    // 1 click, 2 key
  bool injected = false;
  int64_t t = 0;       // band µs of the input
  bool done = false;
  float human = -1;    // -1 = could not judge
  bool bound = false;
  int8_t channel = -1;
  int16_t lead_ms = -1;
  float z = 0;
  bool has_z = false;
  uint8_t reasons = 0;
  int64_t arrived = 0; // band µs when the laptop's report arrived (for the no-data timeout)
  bool signed_ = false;
};

// 2nd-order section, direct form II transposed (scipy sosfilt)
struct Biquad {
  double b0, b1, b2, a1, a2, z1 = 0, z2 = 0;
  double step(double x) {
    double y = b0 * x + z1;
    z1 = b1 * x - a1 * y + z2;
    z2 = b2 * x - a2 * y;
    return y;
  }
  void steady(double x0) {  // sosfilt_zi(sos) * x0 for a unity-DC-gain section: output already x0
    double y = x0;
    z2 = b2 * x0 - a2 * y;
    z1 = b1 * x0 - a1 * y + z2;
  }
};

inline Biquad lowpass20() { return {0.20657208382614792, 0.41314416765229584, 0.20657208382614792,
                                    -0.3695273773512413, 0.19581571265583297}; }

inline float sigmoid(float x) { x = std::max(-30.0f, std::min(30.0f, x)); return 1.0f / (1.0f + expf(-x)); }

class Judge {
 public:
  Cfg cfg;
  uint32_t gaps = 0;

  // ---- input -------------------------------------------------------------------------------------
  void addReset(int64_t t, int ch) { resets_[nres_++ % 20] = {t, ch}; }

  void addSample(int64_t t, const uint16_t v[NA]) {
    int i = (int)(n_ % KEEP);
    t_[i] = t;
    for (int c = 0; c < NA; c++) raw_[i][c] = v[c];
    for (int c = 0; c < NP; c++) act_[i][c] = activity(c, v[c], t);
    n_++;
  }

  // the laptop reports every click and key (all of them: they are excluded from the quiet baseline)
  Event* addEvent(uint32_t id, uint8_t kind, bool injected, int64_t t, int64_t arrived = 0) {
    Event e;
    e.id = id; e.kind = kind; e.injected = injected; e.t = t; e.arrived = arrived;
    events_.push_back(e);
    if (events_.size() > 400) events_.erase(events_.begin(), events_.begin() + (events_.size() - 400));
    return &events_.back();
  }

  // judge every pending event whose data has arrived (latest sample >= t + 50 ms), or give up after 2 s
  // (counted on the band clock `now` when given: the samples may have stopped altogether)
  template <typename F> void poll(F onDone, int64_t now = INT64_MIN) {
    int64_t last = n_ ? t_[(n_ - 1) % KEEP] : INT64_MIN;
    for (auto& e : events_) {
      if (e.done) continue;
      if (n_ && last >= e.t + 50000) judge(e);
      else if ((n_ && last > e.t + 2000000) || (now != INT64_MIN && now - std::max(e.t, e.arrived) > 2000000)) {
        e.done = true; e.human = -1; e.reasons = R_NO_DATA;
      }
      if (e.done) onDone(e);
    }
  }

  Event* find(uint32_t id) {
    for (auto it = events_.rbegin(); it != events_.rend(); ++it) if (it->id == id) return &*it;
    return nullptr;
  }
  const Event* find(uint32_t id) const {
    for (auto it = events_.rbegin(); it != events_.rend(); ++it) if (it->id == id) return &*it;
    return nullptr;
  }

  int64_t latest() const { return n_ ? t_[(n_ - 1) % KEEP] : 0; }

  // which channels move at all (std over the last 3 s > 1.5): bit c = p1 p2 p3 ppg
  uint8_t wired() {
    if (n_ < FS / 2) return 0;
    int m = (int)std::min<uint64_t>(n_, 3 * FS);
    uint8_t mask = 0;
    for (int c = 0; c < NA; c++) {
      double s = 0, ss = 0;
      for (int k = 0; k < m; k++) { double x = raw_[(n_ - 1 - k) % KEEP][c]; s += x; ss += x * x; }
      double mean = s / m, var = ss / m - mean * mean;
      if (var > 1.5 * 1.5) mask |= 1 << c;
    }
    everWired_ |= mask;
    return mask;
  }

  // pulse from the ppg channel: band-pass 0.7-3.5 Hz both ways, peaks >= 330 ms apart, CV < 0.3, 40-180 bpm
  uint8_t pulse(int& bpm) {
    bpm = 0;
    uint8_t w = wired();
    if (!(w & 8) && !(everWired_ & 8)) return P_UNWIRED;
    int m = (int)std::min<uint64_t>(n_, 10 * FS);
    if (m < 4 * FS) return P_CHECKING;
    std::vector<double> y(m);
    double mean = 0;
    for (int k = 0; k < m; k++) mean += raw_[(n_ - m + k) % KEEP][3];
    mean /= m;
    for (int k = 0; k < m; k++) y[k] = raw_[(n_ - m + k) % KEEP][3] - mean;
    bandpassBoth(y);
    bpm = spectralBpm(y);
    if (bpm) pulseOkT_ = latest();
    return (pulseOkT_ && latest() - pulseOkT_ < 15000000) ? P_OK : P_ABSENT;
  }

 private:
  int64_t t_[KEEP];
  uint16_t raw_[KEEP][NA];
  float act_[KEEP][NP];
  uint64_t n_ = 0;
  std::vector<Event> events_;
  struct Reset { int64_t t; int ch; } resets_[20] = {};
  uint32_t nres_ = 0;
  uint8_t everWired_ = 0;
  int64_t pulseOkT_ = 0;

  struct Chan { Biquad lp = lowpass20(); double lastY = 0; bool reseed = true; float tail[RMS_N] = {}; int ti = 0; };
  Chan ch_[NP];

  float activity(int c, uint16_t x, int64_t t) {
    Chan& s = ch_[c];
    bool masked = false;
    for (uint32_t k = 0; k < std::min<uint32_t>(nres_, 20); k++)
      if (resets_[k].ch == c && t >= resets_[k].t + RESET_MASK_A && t < resets_[k].t + RESET_MASK_B) masked = true;
    double d = 0;
    if (masked) {
      s.reseed = true;
    } else {
      if (s.reseed) { s.lp = lowpass20(); s.lp.steady(x); s.lastY = x; s.reseed = false; }
      double y = s.lp.step(x);
      d = fabs(y - s.lastY) * FS;
      s.lastY = y;
    }
    s.tail[s.ti] = (float)(d * d);
    s.ti = (s.ti + 1) % RMS_N;
    double sum = 0;
    for (int k = 0; k < RMS_N; k++) sum += s.tail[k];
    return (float)sqrt(std::max(sum, 0.0) / RMS_N);
  }

  // first index with t >= x among the stored samples (oldest..newest), as numpy searchsorted(left)
  uint64_t lowerBound(int64_t x) const {
    uint64_t lo = n_ > KEEP ? n_ - KEEP : 0, hi = n_;
    while (lo < hi) { uint64_t mid = (lo + hi) / 2; if (t_[mid % KEEP] < x) lo = mid + 1; else hi = mid; }
    return lo;
  }

  static float median(std::vector<float> v) {
    size_t n = v.size(), h = n / 2;
    std::nth_element(v.begin(), v.begin() + h, v.end());
    float hi = v[h];
    if (n % 2) return hi;
    float lo = *std::max_element(v.begin(), v.begin() + h);
    return 0.5f * (lo + hi);
  }

  void judge(Event& e) {
    e.done = true;
    const int64_t te = e.t;
    const float k = cfg.k;
    uint8_t w = wired();
    bool any = false, bound = false, shortBase = false;
    float bestZ = 0; bool hasBest = false;
    int8_t bestCh = -1; int16_t bestLead = -1;

    // quiet baseline: [te-20 s, te-400 ms], away from every reported click/key by 0.8 s
    uint64_t q0 = lowerBound(te - BASELINE_US), q1 = lowerBound(te - 400000 + 1);
    std::vector<uint64_t> quiet;
    for (uint64_t i = q0; i < q1; i++) {
      int64_t t = t_[i % KEEP];
      bool ok = true;
      for (auto& o : events_)
        if (llabs(o.t - te) < BASELINE_US + 2000000 && llabs(t - o.t) < QUIET_AROUND_US) { ok = false; break; }
      if (ok) quiet.push_back(i);
    }
    uint64_t i0 = lowerBound(te - 500000), i1 = lowerBound(te + 50000);
    uint64_t wa = lowerBound(te - (int64_t)cfg.w1 * 1000), wb = lowerBound(te - (int64_t)cfg.w0 * 1000);

    for (int c = 0; c < NP; c++) {
      if (!(w & (1 << c))) continue;
      any = true;
      std::vector<float> base;
      if (quiet.size() < (size_t)(2 * FS)) {
        shortBase = true;
        uint64_t b1 = lowerBound(te - 400000);
        for (uint64_t i = (n_ > KEEP ? n_ - KEEP : 0); i < b1; i++) base.push_back(act_[i % KEEP][c]);
        if (base.size() < (size_t)(FS / 2)) continue;
      } else {
        for (uint64_t i : quiet) base.push_back(act_[i % KEEP][c]);
      }
      float med = median(base);
      std::vector<float> dev(base.size());
      for (size_t i = 0; i < base.size(); i++) dev[i] = fabsf(base[i] - med);
      float mad = std::max(median(dev) * 1.4826f, 1e-6f);
      float thr = med + k * mad;
      float zpk = 0;
      if (wb > wa) {
        float mx = -1e30f;
        for (uint64_t i = wa; i < wb; i++) mx = std::max(mx, act_[i % KEEP][c]);
        zpk = (mx - med) / mad;
      }
      float lead = -1;
      onset(i0, i1, c, te, thr, lead);
      bool ok = lead >= 0 && lead >= cfg.w0 && lead <= cfg.w1;
      // a bound channel always beats an unbound one; among equals the higher z wins
      bool better = !hasBest || (ok && !bound) || (ok == bound && zpk > bestZ);
      if (better) { bestZ = zpk; hasBest = true; bestCh = c; bestLead = lead >= 0 ? (int16_t)lroundf(lead) : -1; }
      bound = bound || ok;
    }
    float z = hasBest ? bestZ : 0;
    float p = sigmoid((z - k) / (0.25f * k));
    if (!bound) p = std::min(p, 0.45f);
    e.bound = bound; e.z = z; e.has_z = hasBest; e.channel = bestCh; e.lead_ms = bestLead;
    e.reasons = 0;
    if (shortBase) e.reasons |= R_SHORT_BASELINE;
    if (!any) { e.reasons |= R_NO_PIEZO; e.human = -1; }
    else { e.human = p; if (!bound) e.reasons |= R_NO_MUSCLE; }
    if (e.injected) { e.reasons |= R_INJECTED; if (e.human >= 0) e.human = 0; }
  }

  // lead (ms) of the last >= 10 ms run above thr that starts at or before te after >= 50 ms of quiet
  void onset(uint64_t i0, uint64_t i1, int c, int64_t te, float thr, float& lead) const {
    lead = -1;
    uint64_t n = i1 > i0 ? i1 - i0 : 0;
    uint64_t s = 0;
    bool in = false;
    for (uint64_t j = 0; j <= n; j++) {
      bool above = j < n && act_[(i0 + j) % KEEP][c] > thr;
      if (above && !in) { in = true; s = j; }
      if (!above && in) {
        in = false;
        uint64_t e = j;
        if (e - s < (uint64_t)MIN_RUN || s < (uint64_t)QUIET_PRE || t_[(i0 + s) % KEEP] > te) continue;
        bool quiet = true;
        for (uint64_t q = s - QUIET_PRE; q < s; q++) if (act_[(i0 + q) % KEEP][c] > thr) { quiet = false; break; }
        if (quiet) lead = (te - t_[(i0 + s) % KEEP]) / 1000.0f;
      }
    }
  }

  static void bandpassBoth(std::vector<double>& y) {  // scipy sosfiltfilt, padlen = 3 * (2*2+1) = 15, odd extension
    const double sos[2][5] = {{0.006867865728682672, 0.013735731457365345, 0.006867865728682672, -1.7860235008089684, 0.8203639438488808},
                              {1.0, -2.0, 1.0, -1.9480658464669813, 0.9504799240320247}};
    // steady-state initial conditions of the cascade for a unit step (sosfilt_zi)
    static const double zi[2][2] = {{0.793106173126956, -0.6494019917636469}, {-0.7999740388556387, 0.7999740388556387}};
    int n = (int)y.size(), pad = 15;
    if (n <= pad) return;
    std::vector<double> x(n + 2 * pad);
    for (int i = 0; i < pad; i++) x[i] = 2 * y[0] - y[pad - i];
    for (int i = 0; i < n; i++) x[pad + i] = y[i];
    for (int i = 0; i < pad; i++) x[pad + n + i] = 2 * y[n - 1] - y[n - 2 - i];
    auto run = [&](std::vector<double>& v) {
      double x0 = v[0];
      double z[2][2] = {{zi[0][0] * x0, zi[0][1] * x0}, {zi[1][0] * x0, zi[1][1] * x0}};
      for (auto& s : v) {
        double u = s;
        for (int q = 0; q < 2; q++) {
          double out = sos[q][0] * u + z[q][0];
          z[q][0] = sos[q][1] * u - sos[q][3] * out + z[q][1];
          z[q][1] = sos[q][2] * u - sos[q][4] * out;
          u = out;
        }
        s = u;
      }
    };
    run(x);
    std::reverse(x.begin(), x.end());
    run(x);
    std::reverse(x.begin(), x.end());
    for (int i = 0; i < n; i++) y[i] = x[pad + i];
  }

  // heart rate = strongest 0.67-3 Hz bin, accepted only if it and its 2nd harmonic hold >= half of the
  // 0.5-8 Hz power (Hann window, 0.025 Hz bins = numpy rfft with n = 40 * fs, evaluated only where needed)
  static int spectralBpm(const std::vector<double>& y) {
    const int n = (int)y.size(), nfft = 40 * FS;
    const int kLo = 20, kHi = 320;  // 0.5-8 Hz
    // float on purpose: the ESP32 FPU is single precision (double would take ~0.5 s here)
    std::vector<float> w(n);
    std::vector<double> P(kHi + 1, 0.0);
    for (int i = 0; i < n; i++) w[i] = (float)(y[i] * (0.5 - 0.5 * cos(2 * M_PI * i / (n - 1))));
    for (int k = kLo; k <= kHi; k++) {
      const double step = -2 * M_PI * k / nfft;
      float re = 0, im = 0;
      for (int i0 = 0; i0 < n; i0 += 100) {  // exact rotation every 100 samples, float recurrence between
        float cr = (float)cos(step * i0), ci = (float)sin(step * i0);
        const float c = (float)cos(step), s = (float)sin(step);
        for (int i = i0; i < std::min(n, i0 + 100); i++) {
          re += w[i] * cr; im += w[i] * ci;
          float t = cr * c - ci * s; ci = cr * s + ci * c; cr = t;
        }
      }
      P[k] = (double)re * re + (double)im * im;
    }
    auto f = [&](int k) { return k / 40.0; };
    int best = -1;
    for (int k = kLo; k <= kHi; k++)
      if (f(k) >= 0.67 && f(k) <= 3.0 && (best < 0 || P[k] > P[best])) best = k;
    if (best < 0) return 0;
    double f0 = f(best), peak = 0, total = 0;
    for (int k = kLo; k <= kHi; k++) {
      total += P[k];
      if (fabs(f(k) - f0) <= 0.12 + 1e-9 || fabs(f(k) - 2 * f0) <= 0.12 + 1e-9) peak += P[k];
    }
    if (total <= 0 || peak / total < 0.5) return 0;
    return (int)lround(60.0 * f0);
  }

  // scipy find_peaks(y, distance, prominence) for our use: local maxima, prominence >= minProm,
  // then the distance rule keeps the higher of two close peaks
  static std::vector<int> peaks(const std::vector<double>& y, int distance, double minProm) {
    int n = (int)y.size();
    std::vector<int> cand;
    for (int i = 1; i < n - 1; i++) {
      if (y[i] > y[i - 1]) {
        int j = i;
        while (j + 1 < n && y[j + 1] == y[i]) j++;
        if (j + 1 < n && y[j + 1] < y[i]) { cand.push_back((i + j) / 2); i = j; }
      }
    }
    // distance: keep higher peaks first
    std::vector<int> order(cand.size());
    for (size_t i = 0; i < order.size(); i++) order[i] = (int)i;
    std::sort(order.begin(), order.end(), [&](int a, int b) { return y[cand[a]] > y[cand[b]]; });
    std::vector<bool> keep(cand.size(), true);
    for (int oi : order) {
      if (!keep[oi]) continue;
      for (int k = oi - 1; k >= 0 && cand[oi] - cand[k] < distance; k--) keep[k] = false;
      for (size_t k = oi + 1; k < cand.size() && cand[k] - cand[oi] < distance; k++) keep[k] = false;
    }
    std::vector<int> out;
    for (size_t i = 0; i < cand.size(); i++) {
      if (!keep[i]) continue;
      int p = cand[i];
      double lmin = y[p], rmin = y[p];
      for (int k = p - 1; k >= 0 && y[k] <= y[p]; k--) lmin = std::min(lmin, y[k]);
      for (int k = p + 1; k < n && y[k] <= y[p]; k++) rmin = std::min(rmin, y[k]);
      if (y[p] - std::max(lmin, rmin) >= minProm) out.push_back(p);
    }
    return out;
  }
};

}  // namespace mj
