# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Clock protocol for deterministic and production time retrieval."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol, runtime_checkable

__all__ = ["Clock"]


@runtime_checkable
class Clock(Protocol):
    """Injectable clock returning timezone-aware UTC and Africa/Maputo datetimes."""

    def now_utc(self) -> datetime:
        """Return the current timezone-aware UTC datetime."""
        ...

    def now_local(self) -> datetime:
        """Return the current timezone-aware Africa/Maputo datetime."""
        ...
