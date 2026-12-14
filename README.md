# anomalens

Online time-series anomaly and change-point detection engine with stateful alert deduplication.

## Problem Statement

Static threshold alerting causes alert fatigue on seasonal metrics while missing sustained regime shifts or masking anomalies when outliers poison moving averages.

## Why This Project Exists

`anomalens` provides O(1)-per-tick online detectors (`SeasonalEWMADetector`, `PageHinkleyDetector`, `RobustMADDetector`) paired with a stateful `AlertDeduplicator` so SRE and observability pipelines can detect spikes and step-changes without historical batch scans.

## Key Features

- **Seasonal EWMA**: Per-bucket seasonal baseline with outlier-dampened adaptation (`0.1 * alpha`).
- **Page-Hinkley Change-Point**: Sequential CUSUM-style detector for upward and downward mean shifts.
- **Robust MAD**: Sliding-window Median Absolute Deviation immune to prior extreme spikes.
- **Alert Deduplication**: Per-series cooldown window tracking suppressed alert counts.

## Architecture Diagram

```mermaid
flowchart LR
    Stream[Metric Tick Stream] --> EWMA[SeasonalEWMADetector]
    Stream --> PH[PageHinkleyDetector]
    Stream --> MAD[RobustMADDetector]
    EWMA --> Dedup[AlertDeduplicator + Cooldown]
    PH --> Dedup
    MAD --> Dedup
    Dedup --> Sink[DispatchedAlert]
```

## How It Works Internally

1. `SeasonalEWMADetector` maintains per-phase-bucket EWMA mean and variance, dampening updates when an anomaly fires.
2. `PageHinkleyDetector` tracks cumulative deviations from the running mean and resets upon firing a change-point.
3. `AlertDeduplicator` suppresses repeated alerts within `cooldown_ticks` and reports `suppressed_count` when the window expires.

## Technology Stack

- Python 3.12+ (zero external runtime dependencies)

## Quick Start

```bash
PYTHONPATH=src python -m anomalens.cli demo
```

## Installation

```bash
pip install -e .
```

## Configuration

See [`.env.example`](.env.example).

## Usage Examples

```python
from anomalens import SeasonalEWMADetector, AlertDeduplicator

det = SeasonalEWMADetector(period=24, z_threshold=3.5)
dedup = AlertDeduplicator(cooldown_ticks=10)
alert = dedup.process("api.p99", tick=100, event=det.update(250.0))
```

## API Reference

- `SeasonalEWMADetector(period=24, alpha=0.2, z_threshold=3.5, warmup_cycles=2, min_std=0.25)`
- `PageHinkleyDetector(delta=0.05, threshold=5.0, min_samples=10)`
- `RobustMADDetector(window_size=30, z_threshold=4.0)`
- `AlertDeduplicator(cooldown_ticks=10).process(series_id, tick, event)`

## Testing Instructions

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Performance Benchmarks

Measured locally on Python 3.12 (`benchmarks/bench_anomalens.py`, 100,000 ticks through `SeasonalEWMADetector` + `PageHinkleyDetector`):

- **Throughput**: `100,000` ticks in `193.55 ms` (`516,663 ticks/s`)

## Design Decisions & Engineering Trade-offs

- **Outlier-dampened EWMA + Page-Hinkley** ([ADR 0001](docs/adr/0001-dual-detection.md)): Catches both transient spikes and permanent step shifts.

## Known Limitations

- Univariate per-series detection; multivariate covariance modeling is planned.

## Roadmap

- Prometheus remote-read adapter
- Multivariate Mahalanobis / Isolation scoring

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
