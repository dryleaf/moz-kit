# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Immutable geographical value objects for Mozambique."""

from __future__ import annotations

import math
from dataclasses import dataclass

from mozkit.core.errors import ValidationError

_MIN_LAT = -90.0
_MAX_LAT = 90.0
_MIN_LON = -180.0
_MAX_LON = 180.0

__all__ = ["District", "GeoPoint", "MozAddress", "Province"]


def _require_non_blank(value: str, field_name: str) -> None:
    if not value.strip():
        raise ValidationError(
            f"{field_name} must not be blank.",
            code="invalid_geo_field",
            details={"field": field_name},
        )


def _validate_coord(value: object, *, low: float, high: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError(
            f"{name} must be a finite number.",
            code="invalid_coordinates",
            details={"field": name, "value": repr(value)},
        )
    coord = float(value)
    if not math.isfinite(coord) or coord < low or coord > high:
        raise ValidationError(
            f"{name} must be between {low} and {high}.",
            code="invalid_coordinates",
            details={"field": name, "value": coord},
        )
    return coord


@dataclass(frozen=True, slots=True)
class GeoPoint:
    """Immutable WGS84 coordinate pair (decimal degrees)."""

    latitude: float
    longitude: float

    def __post_init__(self) -> None:
        lat = _validate_coord(self.latitude, low=_MIN_LAT, high=_MAX_LAT, name="latitude")
        lon = _validate_coord(self.longitude, low=_MIN_LON, high=_MAX_LON, name="longitude")
        object.__setattr__(self, "latitude", lat)
        object.__setattr__(self, "longitude", lon)


@dataclass(frozen=True, slots=True)
class Province:
    """Official Mozambican province or Maputo City (ISO 3166-2:MZ)."""

    code: str
    name: str
    slug: str
    capital: str

    def __post_init__(self) -> None:
        _require_non_blank(self.code, "code")
        _require_non_blank(self.name, "name")
        _require_non_blank(self.slug, "slug")
        _require_non_blank(self.capital, "capital")


@dataclass(frozen=True, slots=True)
class District:
    """Mozambican district belonging to a ``Province``."""

    code: str
    name: str
    slug: str
    province_code: str

    def __post_init__(self) -> None:
        _require_non_blank(self.code, "code")
        _require_non_blank(self.name, "name")
        _require_non_blank(self.slug, "slug")
        _require_non_blank(self.province_code, "province_code")


@dataclass(frozen=True, slots=True)
class MozAddress:
    """Structured Mozambican address highlighting ``bairro`` and landmark ``reference``."""

    province: Province
    city: str
    bairro: str
    street: str | None = None
    reference: str | None = None
    coordinates: GeoPoint | None = None

    def __post_init__(self) -> None:
        _require_non_blank(self.city, "city")
        _require_non_blank(self.bairro, "bairro")
        if self.street is not None:
            _require_non_blank(self.street, "street")
        if self.reference is not None:
            _require_non_blank(self.reference, "reference")
