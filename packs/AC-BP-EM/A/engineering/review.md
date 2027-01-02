# Review record: AC-BP-EM

**Revision A has no independent review yet.** It was written by Claude in a maintainer's Claude Code session. Its own checks (`design/model-report.md`, `engineering/calculations/results.md`, `firmware/test_alarm.cpp`, the pack checker) are not a review.

## Required before release

1. The model checks, the calculations, the firmware's tests and `packs/check_packs.py` pass on the revision being released.
2. An independent review by a reviewer that did not write it. It should cover:
   - firmware: alarm rules, lost sensors, start after a loss of power, passwords;
   - wiring: pins, pull-ups, currents, the drawing against `monitor.yml`;
   - sensors: drift, fakes, the two test points, the shield;
   - whether a builder can follow board, firmware and tests.
3. The maintainer's decision. The writer may not grant it.

## Reviews

None yet.
