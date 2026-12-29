# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Read-only repository protocol for Mozambican administrative divisions."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol, runtime_checkable

from mozkit.geo.models import District, Province

__all__ = ["LocationRepository"]


@runtime_checkable
class LocationRepository(Protocol):
    """Read-only lookup interface for Mozambican provinces and districts."""

    def list_provinces(self) -> Sequence[Province]:
        """Return all available provinces/subdivisions."""
        ...

    def get_province_by_code(self, code: str) -> Province | None:
        """Look up a province by ISO 3166-2:MZ code (case-insensitive)."""
        ...

    def get_province_by_slug(self, slug: str) -> Province | None:
        """Look up a province by slug (accent- and case-insensitive)."""
        ...

    def list_districts(self, province_code: str) -> Sequence[District]:
        """Return all districts belonging to ``province_code``."""
        ...

    def get_district_by_slug(
        self,
        slug: str,
        *,
        province_code: str | None = None,
    ) -> District | None:
        """Look up a district by slug, optionally scoped to ``province_code``."""
        ...
