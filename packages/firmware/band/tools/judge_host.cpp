// Runs judge_core.h on a laptop, for checking it against the Python judge.
// stdin lines:  S t p1 p2 p3 ppg | R t ch | E id kind injected t | P (print pulse)
// stdout lines: id human bound channel lead_ms z reasons   (human -1 = not judged)
#include <cstdio>
#include <cstring>
#include "../judge_core.h"

static mj::Judge J;  // ~200 kB: static, not on the stack

int main(int argc, char** argv) {
  if (argc > 1) J.cfg.k = (float)atof(argv[1]);
  if (argc > 2) J.cfg.w0 = atoi(argv[2]);
  char line[256];
  while (fgets(line, sizeof line, stdin)) {
    if (line[0] == 'S') {
      long long t; unsigned a, b, c, d;
      if (sscanf(line + 2, "%lld %u %u %u %u", &t, &a, &b, &c, &d) == 5) {
        uint16_t v[4] = {(uint16_t)a, (uint16_t)b, (uint16_t)c, (uint16_t)d};
        J.addSample(t, v);
        J.poll([](const mj::Event& e) {
          printf("%u %.4f %d %d %d %.3f %u\n", e.id, e.human, e.bound, e.channel, e.lead_ms, e.z, e.reasons);
        });
      }
    } else if (line[0] == 'R') {
      long long t; int ch;
      if (sscanf(line + 2, "%lld %d", &t, &ch) == 2) J.addReset(t, ch);
    } else if (line[0] == 'E') {
      unsigned id, kind, inj; long long t;
      if (sscanf(line + 2, "%u %u %u %lld", &id, &kind, &inj, &t) == 4) J.addEvent(id, (uint8_t)kind, inj, t);
    } else if (line[0] == 'P') {
      int bpm; int st = J.pulse(bpm);
      printf("pulse %d %d\n", st, bpm);
    }
  }
}
