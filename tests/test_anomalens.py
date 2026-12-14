"""Tests for AnomaLens seasonal EWMA, Page-Hinkley, Robust MAD, and alert deduplication."""
import math
import random
import unittest

from anomalens import (
    AlertDeduplicator,
    PageHinkleyDetector,
    RobustMADDetector,
    SeasonalEWMADetector,
)


class TestAnomaLens(unittest.TestCase):
    def test_seasonal_ewma_spike_and_no_false_positives(self) -> None:
        rng = random.Random(10)
        det = SeasonalEWMADetector(period=12, alpha=0.25, z_threshold=4.0, warmup_cycles=2)
        false_positives = 0
        for i in range(72):
            v = 20.0 + 5.0 * math.sin(2 * math.pi * i / 12.0) + rng.gauss(0.0, 0.2)
            if det.update(v) is not None:
                false_positives += 1
        self.assertLessEqual(false_positives, 1)

        spike = det.update(55.0)
        self.assertIsNotNone(spike)
        assert spike is not None
        self.assertEqual(spike.detector, "seasonal_ewma")

    def test_page_hinkley_step_shift(self) -> None:
        ph = PageHinkleyDetector(delta=0.1, threshold=5.0, min_samples=10)
        for _ in range(30):
            self.assertIsNone(ph.update(1.0))
        detected_at = None
        for i in range(30, 60):
            ev = ph.update(4.0)
            if ev is not None:
                detected_at = i
                break
        self.assertIsNotNone(detected_at)

    def test_robust_mad_outlier(self) -> None:
        mad = RobustMADDetector(window_size=20, z_threshold=4.0)
        for i in range(20):
            self.assertIsNone(mad.update(10.0 + (i % 3) * 0.2))
        ev = mad.update(30.0)
        self.assertIsNotNone(ev)

    def test_alert_deduplicator_cooldown(self) -> None:
        dedup = AlertDeduplicator(cooldown_ticks=5)
        mad = RobustMADDetector(window_size=10, z_threshold=3.0)
        for _ in range(10):
            mad.update(1.0)
        a1 = dedup.process("s1", 10, mad.update(50.0))
        a2 = dedup.process("s1", 12, mad.update(50.0))
        a3 = dedup.process("s1", 16, mad.update(50.0))
        self.assertIsNotNone(a1)
        self.assertIsNone(a2)
        self.assertIsNotNone(a3)
        assert a3 is not None
        self.assertEqual(a3.suppressed_count, 1)


if __name__ == "__main__":
    unittest.main()
