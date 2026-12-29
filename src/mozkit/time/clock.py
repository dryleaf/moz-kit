# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""System and deterministic fixed Clock implementations."""

from __future__ import annotations

from datetime import datetime, timedelta

from mozkit.time.constants import MAPUTO_TZ, UTC_TZ
from mozkit.time.timezone import to_maputo, to_utc

__all__ = ["FixedClock", "SystemClock"]


class SystemClock:
    """Production clock reading real system time in UTC and Africa/Maputo."""

    def now_utc(self) -> datetime:
        """Return the current timezone-aware UTC datetime."""
        return datetime.now(UTC_TZ)

    def now_local(self) -> datetime:
        """Return the current timezone-aware Africa/Maputo datetime."""
        return datetime.now(MAPUTO_TZ)


class FixedClock:
    """Deterministic mutable test double for ``Clock``."""

    def __init__(self, initial: datetime) -> None:
        self._current_utc: datetime = to_utc(initial)

    def now_utc(self) -> datetime:
        """Return the frozen UTC datetime."""
        return self._current_utc

    def now_local(self) -> datetime:
        """Return the frozen datetime converted to Africa/Maputo (UTC+2)."""
        return to_maputo(self._current_utc)

    def advance(self, delta: timedelta) -> None:
        """Advance the clock forward (or backward) by ``delta``."""
        self._current_utc = self._current_utc + delta

    def set_now(self, dt: datetime) -> None:
        """Reset the clock to another timezone-aware ``datetime``."""
        self._current_utc = to_utc(dt)
