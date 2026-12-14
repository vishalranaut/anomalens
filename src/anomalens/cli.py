"""CLI for AnomaLens."""
from __future__ import annotations

import argparse
import json
import math
import sys

from .alerts import AlertDeduplicator
from .detectors import PageHinkleyDetector, SeasonalEWMADetector


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="anomalens")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("health")
    sub.add_parser("demo")
    args = parser.parse_args(argv)
    if args.cmd == "health":
        print(json.dumps({"status": "ok", "service": "anomalens"}))
        return 0
    if args.cmd == "demo":
        det = SeasonalEWMADetector(period=12, z_threshold=3.5)
        ph = PageHinkleyDetector(delta=0.1, threshold=6.0)
        dedup = AlertDeduplicator(cooldown_ticks=5)
        alerts = []
        for i in range(60):
            val = 10.0 + 3.0 * math.sin(2 * math.pi * i / 12.0)
            if i == 40:
                val += 25.0  # point spike
            if i >= 45:
                val += 8.0   # step shift
            ev = det.update(val) or ph.update(val)
            fired = dedup.process("cpu.util", i, ev)
            if fired:
                alerts.append({"tick": i, "detector": fired.event.detector, "score": round(fired.event.score, 2)})
        print(json.dumps({"alerts_fired": alerts}, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
