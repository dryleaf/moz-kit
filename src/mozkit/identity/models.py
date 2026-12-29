# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Immutable value objects and KYC port DTOs for Mozambican identifiers.

Important: Value objects and validators in ``mozkit.identity`` perform format,
structural, and mathematical checksum checks only. They do NOT verify document
existence, ownership, or status against government registries (DNIC, AT, SENAMI,
INATRO) or the Bank of Mozambique.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType

from mozkit.core.errors import ValidationError
from mozkit.identity.constants import PROVINCE_PLATE_CODES, DocumentKind, VerificationStatus

_BI_RE = re.compile(r"^\d{12}[A-Z]$", re.ASCII)
_NUIT_RE = re.compile(r"^\d{9}$", re.ASCII)
_NIB_RE = re.compile(r"^\d{21}$", re.ASCII)
_DIRE_BASE_RE = re.compile(r"^[A-Z0-9]+$", re.ASCII)
_PLATE_LETTERS_RE = re.compile(r"^[A-Z]{3}$", re.ASCII)
_PLATE_DIGITS_RE = re.compile(r"^\d{3}$", re.ASCII)

_EMPTY_STR_MAP: Mapping[str, str] = MappingProxyType({})
_EMPTY_OBJ_MAP: Mapping[str, object] = MappingProxyType({})


def _default_str_map() -> Mapping[str, str]:
    return _EMPTY_STR_MAP


def _default_obj_map() -> Mapping[str, object]:
    return _EMPTY_OBJ_MAP


__all__ = [
    "DocumentVerificationRequest",
    "DocumentVerificationResult",
    "MozBI",
    "MozDIRE",
    "MozNIB",
    "MozNUIT",
    "MozPlate",
]


@dataclass(frozen=True, slots=True)
class MozBI:
    """Canonical Mozambican Bilhete de Identidade (12 ASCII digits + 1 uppercase letter)."""

    value: str

    def __post_init__(self) -> None:
        if not _BI_RE.fullmatch(self.value) or self.value[:12] == "0" * 12:
            raise ValidationError(
                f"Invalid Mozambican BI format: {self.value!r}.",
                code="invalid_bi_format",
                details={"value": self.value},
            )

    @property
    def digits(self) -> str:
        """Return the 12-digit numeric body."""
        return self.value[:12]

    @property
    def check_letter(self) -> str:
        """Return the trailing uppercase letter."""
        return self.value[12]


@dataclass(frozen=True, slots=True)
class MozNUIT:
    """Canonical Mozambican NUIT tax identifier (9 ASCII digits)."""

    value: str

    def __post_init__(self) -> None:
        if not _NUIT_RE.fullmatch(self.value) or self.value == "0" * 9:
            raise ValidationError(
                f"Invalid Mozambican NUIT format: {self.value!r}.",
                code="invalid_nuit_format",
                details={"value": self.value},
            )

    @property
    def prefix_digit(self) -> str:
        """Return the leading taxpayer category digit."""
        return self.value[0]


@dataclass(frozen=True, slots=True)
class MozDIRE:
    """Canonical Mozambican foreign resident permit (DIRE) identifier.

    Specific issuance-era length/character rules are enforced by ``DIREValidator``.
    """

    value: str

    def __post_init__(self) -> None:
        if not _DIRE_BASE_RE.fullmatch(self.value):
            raise ValidationError(
                f"Invalid Mozambican DIRE format: {self.value!r}.",
                code="invalid_dire_format",
                details={"value": self.value},
            )


@dataclass(frozen=True, slots=True)
class MozNIB:
    """Canonical 21-digit Mozambican NIB bank account identifier (SIMO layout)."""

    value: str

    def __post_init__(self) -> None:
        if not _NIB_RE.fullmatch(self.value) or self.value == "0" * 21:
            raise ValidationError(
                f"Invalid Mozambican NIB format: {self.value!r}.",
                code="invalid_nib_format",
                details={"value": self.value},
            )

    @property
    def bank_code(self) -> str:
        """Return the 4-digit institution/bank code."""
        return self.value[0:4]

    @property
    def branch_code(self) -> str:
        """Return the 4-digit branch code."""
        return self.value[4:8]

    @property
    def account_number(self) -> str:
        """Return the 11-digit account number."""
        return self.value[8:19]

    @property
    def check_digits(self) -> str:
        """Return the 2-digit ISO 7064 Mod 97-10 control digits."""
        return self.value[19:21]

    @property
    def formatted(self) -> str:
        """Return human-readable grouped NIB (``BBBB RRRR AAAAAAAAAAA CC``)."""
        return f"{self.bank_code} {self.branch_code} {self.account_number} {self.check_digits}"


@dataclass(frozen=True, slots=True)
class MozPlate:
    """Canonical Mozambican vehicle registration plate (INATRO layout)."""

    letters: str
    digits: str
    province_code: str

    def __post_init__(self) -> None:
        if not _PLATE_LETTERS_RE.fullmatch(self.letters):
            raise ValidationError(
                f"Plate letters must be 3 uppercase ASCII letters: {self.letters!r}.",
                code="invalid_plate_format",
                details={"letters": self.letters},
            )
        if not _PLATE_DIGITS_RE.fullmatch(self.digits):
            raise ValidationError(
                f"Plate digits must be 3 ASCII digits: {self.digits!r}.",
                code="invalid_plate_format",
                details={"digits": self.digits},
            )
        if self.province_code not in PROVINCE_PLATE_CODES:
            raise ValidationError(
                f"Unknown Mozambican plate province code: {self.province_code!r}.",
                code="invalid_plate_province",
                details={"province_code": self.province_code},
            )

    @property
    def formatted(self) -> str:
        """Return spaced plate representation (e.g. ``'ABM 123 MC'``)."""
        return f"{self.letters} {self.digits} {self.province_code}"

    @property
    def compact(self) -> str:
        """Return compact plate representation (e.g. ``'ABM123MC'``)."""
        return f"{self.letters}{self.digits}{self.province_code}"


@dataclass(frozen=True, slots=True)
class DocumentVerificationRequest:
    """Request payload for an external KYC ``DocumentVerificationPort``."""

    document_kind: DocumentKind
    document_number: str
    holder_name: str | None = None
    metadata: Mapping[str, str] = field(default_factory=_default_str_map)

    def __post_init__(self) -> None:
        if not self.document_number.strip():
            raise ValidationError(
                "document_number must not be blank.",
                code="empty_document",
                details={"document_kind": self.document_kind},
            )
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class DocumentVerificationResult:
    """Outcome returned by an external KYC ``DocumentVerificationPort``."""

    status: VerificationStatus
    provider: str
    verified_at: datetime
    reference_id: str | None = None
    details: Mapping[str, object] = field(default_factory=_default_obj_map)

    def __post_init__(self) -> None:
        if not self.provider.strip():
            raise ValidationError(
                "provider must not be blank.",
                code="invalid_provider_name",
                details={"provider": self.provider},
            )
        if self.verified_at.tzinfo is None or self.verified_at.utcoffset() is None:
            raise ValidationError(
                "verified_at must be a timezone-aware datetime.",
                code="naive_datetime",
                details={"provider": self.provider},
            )
        object.__setattr__(self, "details", MappingProxyType(dict(self.details)))
