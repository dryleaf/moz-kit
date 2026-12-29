# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Immutable ISO 3166-2:MZ province dataset and minimal district seed."""

from __future__ import annotations

from mozkit.geo.models import District, Province

PROVINCES: tuple[Province, ...] = (
    Province(code="MZ-A", name="Niassa", slug="niassa", capital="Lichinga"),
    Province(code="MZ-B", name="Manica", slug="manica", capital="Chimoio"),
    Province(code="MZ-G", name="Gaza", slug="gaza", capital="Xai-Xai"),
    Province(code="MZ-I", name="Inhambane", slug="inhambane", capital="Inhambane"),
    Province(code="MZ-L", name="Maputo", slug="maputo", capital="Matola"),
    Province(code="MZ-MPM", name="Maputo Cidade", slug="maputo-cidade", capital="Maputo"),
    Province(code="MZ-N", name="Nampula", slug="nampula", capital="Nampula"),
    Province(code="MZ-P", name="Cabo Delgado", slug="cabo-delgado", capital="Pemba"),
    Province(code="MZ-Q", name="Zambézia", slug="zambezia", capital="Quelimane"),
    Province(code="MZ-S", name="Sofala", slug="sofala", capital="Beira"),
    Province(code="MZ-T", name="Tete", slug="tete", capital="Tete"),
)

# Minimal open-core seed: the 7 municipal districts of Maputo Cidade plus the
# capital district of each remaining province. Replaceable via constructor injection.
DISTRICTS: tuple[District, ...] = (
    District(code="MZ-MPM-01", name="KaMpfumo", slug="kampfumo", province_code="MZ-MPM"),
    District(code="MZ-MPM-02", name="Nlhamankulu", slug="nlhamankulu", province_code="MZ-MPM"),
    District(code="MZ-MPM-03", name="KaMaxakeni", slug="kamaxakeni", province_code="MZ-MPM"),
    District(code="MZ-MPM-04", name="KaMavota", slug="kamavota", province_code="MZ-MPM"),
    District(code="MZ-MPM-05", name="KaMubukwana", slug="kamubukwana", province_code="MZ-MPM"),
    District(code="MZ-MPM-06", name="KaTembe", slug="katembe", province_code="MZ-MPM"),
    District(code="MZ-MPM-07", name="KaNyaka", slug="kanyaka", province_code="MZ-MPM"),
    District(code="MZ-A-01", name="Lichinga", slug="lichinga", province_code="MZ-A"),
    District(code="MZ-B-01", name="Chimoio", slug="chimoio", province_code="MZ-B"),
    District(code="MZ-G-01", name="Xai-Xai", slug="xai-xai", province_code="MZ-G"),
    District(code="MZ-I-01", name="Inhambane", slug="inhambane", province_code="MZ-I"),
    District(code="MZ-L-01", name="Matola", slug="matola", province_code="MZ-L"),
    District(code="MZ-N-01", name="Nampula", slug="nampula", province_code="MZ-N"),
    District(code="MZ-P-01", name="Pemba", slug="pemba", province_code="MZ-P"),
    District(code="MZ-Q-01", name="Quelimane", slug="quelimane", province_code="MZ-Q"),
    District(code="MZ-S-01", name="Beira", slug="beira", province_code="MZ-S"),
    District(code="MZ-T-01", name="Tete", slug="tete", province_code="MZ-T"),
)

__all__ = ["DISTRICTS", "PROVINCES"]
