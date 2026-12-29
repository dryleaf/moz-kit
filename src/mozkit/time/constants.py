# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Timezone constants for Mozambique (Africa/Maputo, UTC+2, no DST)."""

from __future__ import annotations

from datetime import UTC
from zoneinfo import ZoneInfo

MAPUTO_TZ = ZoneInfo("Africa/Maputo")
UTC_TZ = UTC

__all__ = ["MAPUTO_TZ", "UTC_TZ"]
