// SPDX-License-Identifier: GPL-3.0-or-later
// Checks alarm.h on any computer:  g++ -std=c++17 -o t test_alarm.cpp && ./t
#include "alarm.h"
#include <cstdio>

static int bad = 0;
static void expect(const char *what, bool ok) {
  std::printf("%s  %s\n", ok ? "pass" : "FAIL", what);
  bad += !ok;
}

int main() {
  const uint32_t D = 300, S = 300;
  Channel c;
  uint32_t t = 0;
  auto run = [&](float v, int seconds) {
    bool a = false;
    for (int i = 0; i < seconds; i += 10) a = watch(c, v, 2, 35, 0.5, D, S, t += 10);
    return a;
  };
  expect("20 C for an hour: quiet", !run(20, 3600));
  expect("1.5 C for 290 s: still quiet", !run(1.5, 290));
  expect("1.5 C for 310 s: alarm", run(1.5, 20));
  expect("2.3 C: stays, inside the hysteresis", run(2.3, 60));
  expect("2.6 C: over", !run(2.6, 10));
  expect("40 C for 290 s, 20 C, 40 C for 290 s: quiet", !run(40, 290) && !run(20, 10) && !run(40, 290));
  run(20, 60);
  expect("sensor away 290 s: quiet", !run(NAN, 290));
  expect("sensor away 310 s: alarm", run(NAN, 20));
  expect("sensor back at 20 C: over", !run(20, 10));
  run(1, 400);
  expect("sensor away during an alarm: alarm stays", run(NAN, 10));
  Channel never;
  bool any = false;
  for (uint32_t i = 0; i < 7200; i += 10) any |= watch(never, NAN, 2, 35, 0.5, D, S, i);
  expect("probe never plugged in: quiet", !any);
  expect("dew point of 20 C, 50 % is 9.3 C", std::fabs(dew_point(20, 50) - 9.3f) < 0.1f);
  expect("dew point at 100 % is the air temperature", std::fabs(dew_point(8, 100) - 8.0f) < 0.05f);
  expect("vapour deficit of 25 C, 70 % is 0.95 kPa", std::fabs(vapour_deficit(25, 70) - 0.95f) < 0.01f);
  std::printf("%d failed\n", bad);
  return bad != 0;
}
