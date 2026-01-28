from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    poll_ms: int = int(os.getenv("POLL_MS", "1000"))
    error_every_n: int = int(os.getenv("ERROR_EVERY_N", "12"))  # 0 disables errors
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
