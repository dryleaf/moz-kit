# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Public constants and enumerations for Mozambican telecom utilities."""

from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum
from types import MappingProxyType

MOZ_COUNTRY_CODE = "258"


class Carrier(StrEnum):
    """Original issuing mobile network operator derived from a Mozambican prefix.

    Note: Due to mobile number portability, ``Carrier`` reflects only the operator
    to which a prefix was originally allocated by INCM, not necessarily the subscriber's
    current active network.
    """

    TMCEL = "tmcel"
    VODACOM = "vodacom"
    MOVITEL = "movitel"
    UNKNOWN = "unknown"


class PhoneKind(StrEnum):
    """Classification of a Mozambican phone number."""

    MOBILE = "mobile"
    LANDLINE = "landline"


class PhoneFormatStyle(StrEnum):
    """Supported formatting styles for ``mozkit.telecom`` formatters."""

    DEFAULT = "default"
    E164 = "e164"
    LOCAL = "local"
    INTERNATIONAL = "international"


MOBILE_PREFIX_TO_CARRIER: Mapping[str, Carrier] = MappingProxyType(
    {
        "82": Carrier.TMCEL,
        "83": Carrier.TMCEL,
        "84": Carrier.VODACOM,
        "85": Carrier.VODACOM,
        "86": Carrier.MOVITEL,
        "87": Carrier.MOVITEL,
    }
)

# Official provincial fixed-line NDCs (22 is unassigned under INCM).
LANDLINE_AREA_CODES: frozenset[str] = frozenset({"21", "23", "24", "25", "26", "27", "28", "29"})

__all__ = [
    "LANDLINE_AREA_CODES",
    "MOBILE_PREFIX_TO_CARRIER",
    "MOZ_COUNTRY_CODE",
    "Carrier",
    "PhoneFormatStyle",
    "PhoneKind",
]
