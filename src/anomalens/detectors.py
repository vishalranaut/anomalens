"""Online O(1)-per-tick anomaly and change-point detectors."""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class AnomalyEvent:
    index: int
    value: float
    detector: str
    score: float
    message: str


class SeasonalEWMADetector:
    """Online seasonal-bucket EWMA + variance detector in O(1) per tick."""

    def __init__(
        self,
        *,
        period: int = 24,
        alpha: float = 0.2,
        z_threshold: float = 3.5,
        warmup_cycles: int = 2,
        min_std: float = 0.25,
    ) -> None:
        if period < 1 or not (0 < alpha <= 1):
            raise ValueError("Invalid period or alpha")
        self.period = period
        self.alpha = alpha
        self.z_threshold = z_threshold
        self.warmup = period * warmup_cycles
        self.min_std = min_std
        self._means = [0.0] * period
        self._vars = [0.0] * period
        self._counts = [0] * period
        self._n = 0

    def update(self, value: float) -> AnomalyEvent | None:
        if not math.isfinite(value):
            raise ValueError("Sample must be finite")
        idx = self._n
        bucket = idx % self.period
        self._n += 1

        if self._counts[bucket] == 0:
            self._means[bucket] = value
            self._vars[bucket] = 0.0
            self._counts[bucket] = 1
            return None

        mean = self._means[bucket]
        var = self._vars[bucket]
        std = max(math.sqrt(max(var, 0.0)), self.min_std)
        z = abs(value - mean) / std if self._counts[bucket] >= 2 else 0.0

        event: AnomalyEvent | None = None
        if idx >= self.warmup and z > self.z_threshold:
            event = AnomalyEvent(
                index=idx,
                value=value,
                detector="seasonal_ewma",
                score=z,
                message=f"Seasonal residual z={z:.2f} > {self.z_threshold}",
            )

        # Update EWMA mean and variance (only dampened if extreme outlier)
        eff_alpha = self.alpha * 0.1 if event is not None else self.alpha
        diff = value - mean
        new_mean = mean + eff_alpha * diff
        new_var = (1.0 - eff_alpha) * (var + eff_alpha * diff * diff)
        self._means[bucket] = new_mean
        self._vars[bucket] = new_var
        self._counts[bucket] += 1
        return event


class PageHinkleyDetector:
    """Page-Hinkley sequential change-point detector for upward or downward mean shifts."""

    def __init__(self, *, delta: float = 0.05, threshold: float = 5.0, min_samples: int = 10) -> None:
        self.delta = delta
        self.threshold = threshold
        self.min_samples = min_samples
        self._n = 0
        self._mean = 0.0
        self._cum_up = 0.0
        self._min_up = 0.0
        self._cum_down = 0.0
        self._max_down = 0.0

    def reset(self) -> None:
        self._n = 0
        self._mean = 0.0
        self._cum_up = 0.0
        self._min_up = 0.0
        self._cum_down = 0.0
        self._max_down = 0.0

    def update(self, value: float) -> AnomalyEvent | None:
        if not math.isfinite(value):
            raise ValueError("Sample must be finite")
        idx = self._n
        self._n += 1
        self._mean += (value - self._mean) / self._n

        self._cum_up += value - self._mean - self.delta
        self._min_up = min(self._min_up, self._cum_up)
        ph_up = self._cum_up - self._min_up

        self._cum_down += value - self._mean + self.delta
        self._max_down = max(self._max_down, self._cum_down)
        ph_down = self._max_down - self._cum_down

        score = max(ph_up, ph_down)
        if self._n >= self.min_samples and score > self.threshold:
            self.reset()
            return AnomalyEvent(
                index=idx,
                value=value,
                detector="page_hinkley",
                score=score,
                message=f"Regime change-point detected (PH={score:.2f} > {self.threshold})",
            )
        return None


class RobustMADDetector:
    """Sliding-window Median Absolute Deviation (MAD) outlier detector."""

    def __init__(self, *, window_size: int = 30, z_threshold: float = 4.0) -> None:
        if window_size < 5:
            raise ValueError("window_size must be >= 5")
        self.window_size = window_size
        self.z_threshold = z_threshold
        self._win: deque[float] = deque(maxlen=window_size)
        self._n = 0

    def update(self, value: float) -> AnomalyEvent | None:
        if not math.isfinite(value):
            raise ValueError("Sample must be finite")
        idx = self._n
        self._n += 1
        event: AnomalyEvent | None = None

        if len(self._win) >= 5:
            s = sorted(self._win)
            mid = len(s) // 2
            med = s[mid] if len(s) % 2 == 1 else 0.5 * (s[mid - 1] + s[mid])
            devs = sorted(abs(x - med) for x in s)
            mad = devs[mid] if len(devs) % 2 == 1 else 0.5 * (devs[mid - 1] + devs[mid])
            scale = max(1.4826 * mad, 1e-6)
            robust_z = abs(value - med) / scale
            if robust_z > self.z_threshold:
                event = AnomalyEvent(
                    index=idx,
                    value=value,
                    detector="robust_mad",
                    score=robust_z,
                    message=f"Robust MAD z={robust_z:.2f} > {self.z_threshold}",
                )

        self._win.append(value)
        return event
