# Architecture Overview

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
