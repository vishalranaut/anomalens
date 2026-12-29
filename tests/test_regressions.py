import unittest

from anomalens import PageHinkleyDetector, RobustMADDetector, SeasonalEWMADetector


class SampleTests(unittest.TestCase):
    def test_rejected_values_do_not_advance_the_stream(self):
        for detector in (PageHinkleyDetector, RobustMADDetector, SeasonalEWMADetector):
            actual, reference = detector(), detector()
            for bad in (float("nan"), float("inf"), -float("inf")):
                with self.assertRaises(ValueError):
                    actual.update(bad)
            for value in [1.0] * 80 + [100.0]:
                self.assertEqual(actual.update(value), reference.update(value))

