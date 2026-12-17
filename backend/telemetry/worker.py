"""Standalone one-minute telemetry worker.

Run with ``python -m backend.telemetry.worker``. Keeping this outside Flask
avoids duplicate workers caused by the development reloader.
"""

import logging
import signal
import time

from backend.config import Config
from backend.telemetry.collector import TelemetryCollector
from backend.telemetry.storage import TelemetryStorage


def run(interval=None, retention=None):
    interval = interval or Config.TELEMETRY_INTERVAL_SECONDS
    retention = retention or Config.TELEMETRY_RETENTION_RECORDS
    stop = False

    def shutdown(*_):
        nonlocal stop
        stop = True

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)
    storage = (
        TelemetryStorage(Config.TELEMETRY_DB_PATH)
        if Config.TELEMETRY_DB_PATH
        else TelemetryStorage()
    )
    collector = TelemetryCollector()
    logging.basicConfig(level=logging.INFO)
    while not stop:
        try:
            storage.save(collector.collect())
            storage.prune(retention)
        except Exception:
            logging.exception("Telemetry worker iteration failed")
        for _ in range(max(1, int(interval))):
            if stop:
                break
            time.sleep(1)


if __name__ == "__main__":
    run()
