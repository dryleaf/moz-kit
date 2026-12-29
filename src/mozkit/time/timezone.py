# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Timezone conversion helpers for Africa/Maputo and UTC."""

from __future__ import annotations

from datetime import datetime

from mozkit.core.errors import ValidationError
from mozkit.time.constants import MAPUTO_TZ, UTC_TZ

__all__ = ["is_aware", "to_maputo", "to_utc"]


def is_aware(dt: datetime) -> bool:
    """Return ``True`` when ``dt`` carries both ``tzinfo`` and a non-None UTC offset."""
    return dt.tzinfo is not None and dt.utcoffset() is not None


def _require_aware(dt: datetime) -> datetime:
    if not is_aware(dt):
        raise ValidationError(
            "Datetime must be timezone-aware.",
            code="naive_datetime",
            details={"value": dt.isoformat()},
        )
    return dt


def to_maputo(dt: datetime) -> datetime:
    """Convert an aware ``datetime`` to ``Africa/Maputo`` (UTC+2)."""
    return _require_aware(dt).astimezone(MAPUTO_TZ)


def to_utc(dt: datetime) -> datetime:
    """Convert an aware ``datetime`` to UTC."""
    return _require_aware(dt).astimezone(UTC_TZ)
