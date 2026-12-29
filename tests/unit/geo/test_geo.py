# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.geo models, dataset, and repository."""

from dataclasses import FrozenInstanceError
from typing import cast

import pytest

from mozkit.core.errors import ConfigurationError, ValidationError
from mozkit.geo import (
    DISTRICTS,
    PROVINCES,
    District,
    GeoPoint,
    InMemoryLocationRepository,
    LocationRepository,
    MozAddress,
    Province,
)


def test_geopoint_validation() -> None:
    """GeoPoint accepts finite WGS84 coordinates and rejects out-of-range/invalid values."""
    point = GeoPoint(latitude=-25.9692, longitude=32.5732)
    assert point.latitude == -25.9692
    assert point.longitude == 32.5732

    int_point = GeoPoint(latitude=0, longitude=35)
    assert isinstance(int_point.latitude, float)

    for bad_lat, bad_lon in (
        (-90.1, 0.0),
        (90.1, 0.0),
        (0.0, -180.1),
        (0.0, 180.1),
        (float("nan"), 0.0),
        (0.0, float("inf")),
    ):
        with pytest.raises(ValidationError, match="between"):
            GeoPoint(latitude=bad_lat, longitude=bad_lon)

    with pytest.raises(ValidationError, match="finite number"):
        GeoPoint(latitude=cast(float, True), longitude=0.0)
    with pytest.raises(ValidationError, match="finite number"):
        GeoPoint(latitude=0.0, longitude=cast(float, "32.5"))


def test_models_and_address_immutability() -> None:
    """Province, District, and MozAddress reject blanks and remain immutable."""
    province = Province(code="MZ-MPM", name="Maputo Cidade", slug="maputo-cidade", capital="Maputo")
    address = MozAddress(
        province=province,
        city="Maputo",
        bairro="Polana Cimento",
        street="Av. Julius Nyerere",
        reference="Perto da Praça da OMM",
        coordinates=GeoPoint(-25.9667, 32.5833),
    )
    assert address.bairro == "Polana Cimento"

    attr = "city"
    with pytest.raises(FrozenInstanceError):
        setattr(address, attr, "Matola")

    with pytest.raises(ValidationError, match="must not be blank"):
        Province(code=" ", name="X", slug="x", capital="Y")
    with pytest.raises(ValidationError, match="must not be blank"):
        District(code="D1", name=" ", slug="d1", province_code="MZ-MPM")
    with pytest.raises(ValidationError, match="must not be blank"):
        MozAddress(province=province, city="Maputo", bairro="Polana", street="  ")
    with pytest.raises(ValidationError, match="must not be blank"):
        MozAddress(province=province, city="Maputo", bairro="Polana", reference="  ")


def test_in_memory_repository_provinces_and_districts() -> None:
    """Repository serves all 11 provinces with accent- and case-insensitive lookups."""
    repo = InMemoryLocationRepository()
    assert isinstance(repo, LocationRepository)
    assert len(PROVINCES) == 11
    assert len(repo.list_provinces()) == 11
    assert len(DISTRICTS) == 17

    maputo_city = repo.get_province_by_code("mz-mpm")
    maputo_prov = repo.get_province_by_code("MZ-L")
    assert maputo_city is not None
    assert maputo_prov is not None
    assert maputo_city.capital == "Maputo"
    assert maputo_prov.capital == "Matola"

    zambezia = repo.get_province_by_slug("Zambézia")
    cabo = repo.get_province_by_slug("Cabo Delgado")
    assert zambezia is not None
    assert zambezia.code == "MZ-Q"
    assert cabo is not None
    assert cabo.code == "MZ-P"
    assert repo.get_province_by_code("MZ-XX") is None
    assert repo.get_province_by_slug("unknown") is None

    mpm_districts = repo.list_districts("mz-mpm")
    assert len(mpm_districts) == 7
    assert not repo.list_districts("MZ-XX")

    kampfumo = repo.get_district_by_slug("KaMpfumo")
    assert kampfumo is not None
    assert kampfumo.province_code == "MZ-MPM"
    assert repo.get_district_by_slug("kampfumo", province_code="MZ-MPM") == kampfumo
    assert repo.get_district_by_slug("kampfumo", province_code="MZ-L") is None
    assert repo.get_district_by_slug("nonexistent") is None


def test_in_memory_repository_rejects_invalid_datasets() -> None:
    """Repository fails loudly on duplicate codes/slugs or dangling province refs."""
    p1 = Province(code="MZ-A", name="Niassa", slug="niassa", capital="Lichinga")
    p2_dup_code = Province(code="mz-a", name="Other", slug="other", capital="X")
    p2_dup_slug = Province(code="MZ-B", name="Niassa", slug="NIASSA", capital="Y")

    with pytest.raises(ConfigurationError, match="Duplicate province code"):
        InMemoryLocationRepository(provinces=(p1, p2_dup_code), districts=())
    with pytest.raises(ConfigurationError, match="Duplicate province slug"):
        InMemoryLocationRepository(provinces=(p1, p2_dup_slug), districts=())

    bad_district = District(code="D-1", name="Orphan", slug="orphan", province_code="MZ-ZZ")
    with pytest.raises(ConfigurationError, match="unknown province"):
        InMemoryLocationRepository(provinces=(p1,), districts=(bad_district,))

    d1 = District(code="D-1", name="One", slug="one", province_code="MZ-A")
    d2 = District(code="d-1", name="Two", slug="two", province_code="MZ-A")
    with pytest.raises(ConfigurationError, match="Duplicate district code"):
        InMemoryLocationRepository(provinces=(p1,), districts=(d1, d2))
