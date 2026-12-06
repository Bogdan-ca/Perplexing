// Host check of move_judge.h against perplex_app/move_rule.py. stdin: "I t gx gy gz" | "M t dx dy" | "J t_end"
#include <cstdio>
#include <iostream>
#include <sstream>
#include <string>
#include "../move_judge.h"
static mm::MoveJudge J;
int main() {
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream in(line); char c; in >> c;
    long long t; int a, b, d;
    if (c == 'I') { in >> t >> a >> b >> d; J.addImu(t, a, b, d); }
    else if (c == 'M') { in >> t >> a >> b; J.addMove(t, a, b); }
    else if (c == 'J') { in >> t; auto r = J.judge(t); printf("%.4f %.4f %d %d\n", r.r, r.moving, r.bound, r.reasons); }
  }
}
