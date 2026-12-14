"""Throughput benchmark for AnomaLens online detectors."""
import math
import time

from anomalens import PageHinkleyDetector, SeasonalEWMADetector


def main() -> None:
    n = 100000
    det = SeasonalEWMADetector(period=24)
    ph = PageHinkleyDetector()
    series = [50.0 + 10.0 * math.sin(2 * math.pi * i / 24.0) for i in range(n)]

    t0 = time.perf_counter()
    for v in series:
        det.update(v)
        ph.update(v)
    dt = time.perf_counter() - t0
    print(f"Processed {n} ticks through SeasonalEWMA + PageHinkley in {dt*1000:.2f} ms ({n/dt:.0f} ticks/s)")


if __name__ == "__main__":
    main()
