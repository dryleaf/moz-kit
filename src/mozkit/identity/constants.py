# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Public constants and enumerations for Mozambican identity identifiers."""

from __future__ import annotations

from enum import StrEnum

PROVINCE_PLATE_CODES: frozenset[str] = frozenset(
    {"CA", "GZ", "IB", "MC", "MP", "MN", "NP", "NS", "SF", "TT", "ZB"}
)


class DocumentKind(StrEnum):
    """Supported Mozambican identifier kinds."""

    BI = "bi"
    NUIT = "nuit"
    DIRE = "dire"
    NIB = "nib"
    PLATE = "plate"


class VerificationStatus(StrEnum):
    """Status returned by an external KYC ``DocumentVerificationPort``."""

    VERIFIED = "verified"
    NOT_FOUND = "not_found"
    MISMATCH = "mismatch"
    UNAVAILABLE = "unavailable"
    ERROR = "error"


__all__ = [
    "PROVINCE_PLATE_CODES",
    "DocumentKind",
    "VerificationStatus",
]
