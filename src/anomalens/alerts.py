"""Stateful alert deduplication and cooldown suppression."""
from __future__ import annotations

from dataclasses import dataclass

from .detectors import AnomalyEvent


@dataclass(frozen=True)
class DispatchedAlert:
    series_id: str
    event: AnomalyEvent
    suppressed_count: int


class AlertDeduplicator:
    """Suppresses repeated anomaly alerts within a configurable cooldown window."""

    def __init__(self, *, cooldown_ticks: int = 10) -> None:
        self.cooldown_ticks = cooldown_ticks
        self._last_fired: dict[str, int] = {}
        self._suppressed: dict[str, int] = {}

    def process(self, series_id: str, tick: int, event: AnomalyEvent | None) -> DispatchedAlert | None:
        if event is None:
            return None
        last = self._last_fired.get(series_id)
        if last is not None and (tick - last) < self.cooldown_ticks:
            self._suppressed[series_id] = self._suppressed.get(series_id, 0) + 1
            return None
        suppressed = self._suppressed.pop(series_id, 0)
        self._last_fired[series_id] = tick
        return DispatchedAlert(series_id=series_id, event=event, suppressed_count=suppressed)
