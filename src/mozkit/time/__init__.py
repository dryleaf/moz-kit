# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Clock abstractions and Africa/Maputo timezone utilities."""

from mozkit.time.clock import FixedClock, SystemClock
from mozkit.time.constants import MAPUTO_TZ, UTC_TZ
from mozkit.time.protocols import Clock
from mozkit.time.timezone import is_aware, to_maputo, to_utc

__all__ = [
    "MAPUTO_TZ",
    "UTC_TZ",
    "Clock",
    "FixedClock",
    "SystemClock",
    "is_aware",
    "to_maputo",
    "to_utc",
]
