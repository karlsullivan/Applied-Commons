// SPDX-License-Identifier: GPL-3.0-or-later
// Alarm rules of AC-BP-EM. No ESPHome code in here, so tests/test_alarm.cpp runs them on any computer.
#pragma once
#include <cmath>
#include <cstdint>

struct Channel {
  bool seen = false;         // a reading has come in since power-up
  uint32_t last_ok = 0;      // seconds: last good reading
  uint32_t out_since = 0;    // seconds: first reading outside the limits
  bool out = false;          // outside now (with hysteresis)
  bool alarm = false;
};

inline Channel ch_air, ch_wet, ch_1, ch_2, ch_3;  // air, humidity, probes 1 to 3

// One look at one reading. now: seconds since power-up. delay: seconds outside before the alarm.
// A reading that was there and stays away for `stale` seconds is an alarm too.
inline bool watch(Channel &c, float value, float low, float high, float hyst, uint32_t delay, uint32_t stale, uint32_t now) {
  if (std::isnan(value)) {
    if (c.seen && now - c.last_ok >= stale)
      c.alarm = true;
    return c.alarm;
  }
  bool was_lost = c.seen && now - c.last_ok >= stale;
  c.seen = true;
  c.last_ok = now;
  bool out = c.out ? (value < low + hyst || value > high - hyst) : (value < low || value > high);
  if (out && !c.out)
    c.out_since = now;
  c.out = out;
  if (!out)
    c.alarm = false;
  else if (now - c.out_since >= delay)
    c.alarm = true;
  else if (was_lost)
    c.alarm = false;
  return c.alarm;
}

// Water vapour pressure at saturation, kPa (Tetens). t in degrees C.
inline float saturation(float t) { return 0.6108f * std::exp(17.27f * t / (t + 237.3f)); }

inline float dew_point(float t, float rh) {
  float g = std::log(rh / 100.0f) + 17.27f * t / (t + 237.3f);
  return 237.3f * g / (17.27f - g);
}

inline float vapour_deficit(float t, float rh) { return saturation(t) * (1.0f - rh / 100.0f); }
