# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Mozambican provinces, districts, addresses, and location repository contracts."""

from mozkit.geo.data import DISTRICTS, PROVINCES
from mozkit.geo.models import District, GeoPoint, MozAddress, Province
from mozkit.geo.protocols import LocationRepository
from mozkit.geo.repository import InMemoryLocationRepository

__all__ = [
    "DISTRICTS",
    "PROVINCES",
    "District",
    "GeoPoint",
    "InMemoryLocationRepository",
    "LocationRepository",
    "MozAddress",
    "Province",
]
