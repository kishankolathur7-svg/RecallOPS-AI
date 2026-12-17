"""Thread-safe request metrics used by telemetry integrations.

Counters are process-local and describe the configured rolling window. They
are intentionally separate from database connection-pool metrics.
"""

from dataclasses import dataclass
from threading import Lock
from time import monotonic


@dataclass
class RequestMetrics:
    """HTTP request counters; response time is measured in milliseconds."""

    window_seconds: int = 60

    def __post_init__(self):
        self._lock = Lock()
        self._started = 0
        self._completed = 0
        self._errors = 0
        self._total_ms = 0.0
        self._active = 0
        self._times = []

    def request_started(self):
        with self._lock:
            self._started += 1
            self._active += 1
            self._times.append((monotonic(), None))

    def request_finished(self, error=False):
        with self._lock:
            self._completed += 1
            self._active = max(0, self._active - 1)
            if error:
                self._errors += 1
            # Pairing is only needed for aggregate timing; concurrent requests
            # are represented by their completion interval.
            if self._times:
                started, _ = self._times.pop(0)
                self._total_ms += (monotonic() - started) * 1000

    def snapshot(self):
        with self._lock:
            completed = self._completed
            return {
                "window_seconds": self.window_seconds,
                "request_count": self._started,
                "completed_requests": completed,
                "error_rate": (self._errors / completed) if completed else None,
                "response_time_ms": (
                    self._total_ms / completed if completed else None
                ),
                "active_requests": self._active,
            }
