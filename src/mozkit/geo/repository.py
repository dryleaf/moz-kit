# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""In-memory implementation of LocationRepository."""

from __future__ import annotations

import unicodedata
from collections.abc import Sequence

from mozkit.core.errors import ConfigurationError
from mozkit.geo.data import DISTRICTS, PROVINCES
from mozkit.geo.models import District, Province

__all__ = ["InMemoryLocationRepository"]


def _normalize_code(code: str) -> str:
    return code.strip().upper()


def _normalize_slug(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.strip().lower())
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return "-".join(without_accents.split())


class InMemoryLocationRepository:
    """Read-only in-memory repository for Mozambican provinces and districts."""

    def __init__(
        self,
        *,
        provinces: Sequence[Province] = PROVINCES,
        districts: Sequence[District] = DISTRICTS,
    ) -> None:
        self._provinces: tuple[Province, ...] = tuple(provinces)
        self._provinces_by_code: dict[str, Province] = {}
        self._provinces_by_slug: dict[str, Province] = {}

        for province in self._provinces:
            code_key = _normalize_code(province.code)
            slug_key = _normalize_slug(province.slug)
            if code_key in self._provinces_by_code:
                raise ConfigurationError(
                    f"Duplicate province code: {province.code!r}.",
                    code="duplicate_province_code",
                    details={"code": province.code},
                )
            if slug_key in self._provinces_by_slug:
                raise ConfigurationError(
                    f"Duplicate province slug: {province.slug!r}.",
                    code="duplicate_province_slug",
                    details={"slug": province.slug},
                )
            self._provinces_by_code[code_key] = province
            self._provinces_by_slug[slug_key] = province

        grouped: dict[str, list[District]] = {}
        seen_district_codes: set[str] = set()
        for district in districts:
            province_key = _normalize_code(district.province_code)
            if province_key not in self._provinces_by_code:
                raise ConfigurationError(
                    f"District {district.code!r} references unknown province "
                    f"{district.province_code!r}.",
                    code="unknown_province_reference",
                    details={"district": district.code, "province_code": district.province_code},
                )
            district_code_key = _normalize_code(district.code)
            if district_code_key in seen_district_codes:
                raise ConfigurationError(
                    f"Duplicate district code: {district.code!r}.",
                    code="duplicate_district_code",
                    details={"code": district.code},
                )
            seen_district_codes.add(district_code_key)
            grouped.setdefault(province_key, []).append(district)

        self._districts_by_province: dict[str, tuple[District, ...]] = {
            key: tuple(items) for key, items in grouped.items()
        }
        self._all_districts: tuple[District, ...] = tuple(districts)

    def list_provinces(self) -> Sequence[Province]:
        """Return all provinces in dataset order."""
        return self._provinces

    def get_province_by_code(self, code: str) -> Province | None:
        """Look up a province by ISO 3166-2:MZ code (case-insensitive)."""
        return self._provinces_by_code.get(_normalize_code(code))

    def get_province_by_slug(self, slug: str) -> Province | None:
        """Look up a province by slug or name (accent- and case-insensitive)."""
        return self._provinces_by_slug.get(_normalize_slug(slug))

    def list_districts(self, province_code: str) -> Sequence[District]:
        """Return all districts belonging to ``province_code`` (empty tuple if unknown)."""
        return self._districts_by_province.get(_normalize_code(province_code), ())

    def get_district_by_slug(
        self,
        slug: str,
        *,
        province_code: str | None = None,
    ) -> District | None:
        """Look up a district by slug, optionally scoped to ``province_code``."""
        target = _normalize_slug(slug)
        candidates: Sequence[District] = (
            self.list_districts(province_code) if province_code is not None else self._all_districts
        )
        for district in candidates:
            if _normalize_slug(district.slug) == target:
                return district
        return None
