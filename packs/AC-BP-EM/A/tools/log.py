#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write the readings of a monitor (AC-BP-EM) to a CSV file that any spreadsheet opens.

    python3 tools/log.py http://192.168.4.1 PAGE_PASSWORD readings.csv [MINUTES]

Runs on any computer with Python 3 that is in the box's Wi-Fi; one line every MINUTES (10). Ctrl+C stops it.
"""
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

NAMES = ("Air", "Humidity", "Dew point", "Vapour deficit", "Probe 1", "Probe 2", "Probe 3")


def reader(base, password):
    keys = urllib.request.HTTPPasswordMgrWithDefaultRealm()
    keys.add_password(None, base, "grower", password)
    return urllib.request.build_opener(urllib.request.HTTPDigestAuthHandler(keys))


def read(web, base, kind, name):
    """The value, or an empty cell when there is none."""
    try:
        with web.open("%s/%s/%s" % (base, kind, urllib.parse.quote(name)), timeout=10) as r:
            v = json.loads(r.read().decode("utf-8")).get("value")
    except (OSError, ValueError) as e:
        if isinstance(e, urllib.error.HTTPError) and e.code == 401:
            raise SystemExit("wrong password")
        return ""
    return round(v, 2) if isinstance(v, (int, float)) and v == v else v if isinstance(v, str) and v != "NA" else ""


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    base, path, pause = argv[1].rstrip("/"), argv[3], 60 * float(argv[4]) if len(argv) > 4 else 600
    web, new = reader(base, argv[2]), not os.path.exists(argv[3])
    with open(path, "a", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        if new:
            out.writerow(["time"] + list(NAMES) + ["Alarm"])
        while True:
            row = [time.strftime("%Y-%m-%d %H:%M:%S")] + [read(web, base, "sensor", n) for n in NAMES] + [read(web, base, "text_sensor", "Alarm")]
            out.writerow(row)
            f.flush()
            print(*row, sep="  ")
            time.sleep(pause)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except KeyboardInterrupt:
        pass
