# ADR 0001: Outlier-Dampened EWMA + Page-Hinkley Dual Detection

## Status
Accepted

## Context
A single point spike can poison a naive moving average, hiding subsequent anomalies, while seasonal EWMA adapts slowly to permanent step shifts.

## Decision
Dampen EWMA adaptation (`0.1 * alpha`) on anomalous ticks and pair `SeasonalEWMADetector` with `PageHinkleyDetector` for regime shifts.

## Consequences
Catches both transient spikes on periodic metrics and sustained mean shifts without threshold tuning.
