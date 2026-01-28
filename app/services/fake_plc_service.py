from __future__ import annotations

import logging
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal, Optional, TypedDict


PlcQuality = Literal["INIT", "OK", "BAD"]


def _now_iso_seconds() -> str:
    # ISO 8601, seconds precision, UTC "Z"
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


@dataclass
class PlcSnapshot:
    value: int | None
    timestamp: str
    quality: PlcQuality
    error: str | None


class PlcMetrics(TypedDict):
    uptime_seconds: int
    polls_total: int
    errors_total: int
    last_ok_timestamp: str | None
    last_bad_timestamp: str | None
    current_quality: PlcQuality
    last_value: int | None


class FakePlcService:
    """
    Simulatore PLC minimal ma credibile per demo OT/SCADA.
    - Thread interno
    - Snapshot e contatori thread-safe
    - Errori simulati senza crash
    """

    def __init__(self, poll_ms: int = 1000, error_every_n: int = 12) -> None:
        self.logger = logging.getLogger("FAKE_PLC")

        self.poll_ms = max(50, int(poll_ms))
        self.error_every_n = max(0, int(error_every_n))

        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

        # runtime state
        now = _now_iso_seconds()
        self._snapshot = PlcSnapshot(
            value=None,
            timestamp=now,
            quality="INIT",
            error=None,
        )

        self._start_monotonic: float | None = None
        self._polls_total = 0
        self._errors_total = 0
        self._last_ok_timestamp: str | None = None
        self._last_bad_timestamp: str | None = None

        self._cycle = 0
        self._last_good_value: int | None = None

    def start(self) -> None:
        with self._lock:
            if self._thread and self._thread.is_alive():
                return  # already running

            self._stop_event.clear()
            if self._start_monotonic is None:
                self._start_monotonic = time.monotonic()

            self._thread = threading.Thread(target=self._run_loop, name="fake-plc", daemon=True)
            self._thread.start()
            self.logger.info("PLC service STARTED (poll_ms=%s, error_every_n=%s)", self.poll_ms, self.error_every_n)

    def stop(self) -> None:
        with self._lock:
            if not self._thread:
                return
            self._stop_event.set()
            t = self._thread

        # join outside lock
        t.join(timeout=2.0)

        with self._lock:
            self._thread = None
            self.logger.info("PLC service STOPPED")

    def get_snapshot(self) -> PlcSnapshot:
        with self._lock:
            # return a copy (avoid exposing internal reference)
            s = self._snapshot
            return PlcSnapshot(value=s.value, timestamp=s.timestamp, quality=s.quality, error=s.error)

    def reset_error(self) -> None:
        with self._lock:
            # If BAD, clear error and go back to OK only if we have a valid value.
            if self._snapshot.quality == "BAD":
                self._snapshot.error = None
                if self._last_good_value is not None:
                    self._snapshot.quality = "OK"
                    self._snapshot.value = self._last_good_value
                    self._last_ok_timestamp = _now_iso_seconds()
                else:
                    self._snapshot.quality = "INIT"
                self._snapshot.timestamp = _now_iso_seconds()
                self.logger.warning("Reset error requested -> quality=%s", self._snapshot.quality)

    def get_metrics(self) -> PlcMetrics:
        with self._lock:
            uptime = 0
            if self._start_monotonic is not None:
                uptime = int(time.monotonic() - self._start_monotonic)

            return {
                "uptime_seconds": uptime,
                "polls_total": self._polls_total,
                "errors_total": self._errors_total,
                "last_ok_timestamp": self._last_ok_timestamp,
                "last_bad_timestamp": self._last_bad_timestamp,
                "current_quality": self._snapshot.quality,
                "last_value": self._snapshot.value,
            }

    # -------------------------
    # internal loop
    # -------------------------

    def _run_loop(self) -> None:
        poll_s = self.poll_ms / 1000.0
        self.logger.info("PLC loop running...")

        while not self._stop_event.is_set():
            t0 = time.monotonic()
            self._tick()
            elapsed = time.monotonic() - t0
            sleep_for = max(0.0, poll_s - elapsed)
            self._stop_event.wait(timeout=sleep_for)

        self.logger.info("PLC loop exited.")

    def _tick(self) -> None:
        with self._lock:
            self._cycle += 1
            self._polls_total += 1
            now = _now_iso_seconds()

            # Decide if this cycle is an error simulation
            do_error = (self.error_every_n > 0) and (self._cycle % self.error_every_n == 0)

            if do_error:
                self._errors_total += 1
                self._snapshot.quality = "BAD"
                self._snapshot.timestamp = now
                self._snapshot.error = f"Simulated PLC fault on cycle {self._cycle}"
                # keep last valid value (if any)
                self._snapshot.value = self._last_good_value
                self._last_bad_timestamp = now

                self.logger.error("PLC BAD | cycle=%s | last_good_value=%s", self._cycle, self._last_good_value)
                return

            # normal OK tick
            next_value = 0 if self._last_good_value is None else self._last_good_value + 1
            self._last_good_value = next_value

            self._snapshot.value = next_value
            self._snapshot.timestamp = now
            self._snapshot.quality = "OK"
            self._snapshot.error = None
            self._last_ok_timestamp = now

            # log at a lower level to avoid spam
            self.logger.debug("PLC OK | value=%s | cycle=%s", next_value, self._cycle)
