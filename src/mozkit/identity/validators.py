# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Format, structural, and checksum validators for Mozambican identifiers.

Important: These validators do NOT query or verify documents against government
registries (DNIC, AT, SENAMI, INATRO) or the Bank of Mozambique.
"""

from __future__ import annotations

import re

from mozkit.core.errors import ValidationError
from mozkit.core.results import ValidationResult
from mozkit.identity.constants import PROVINCE_PLATE_CODES
from mozkit.identity.models import (
    MozBI,
    MozDIRE,
    MozNIB,
    MozNUIT,
    MozPlate,
)

_BI_RE = re.compile(r"^\d{12}[A-Z]$", re.ASCII)
_NUIT_RE = re.compile(r"^\d{9}$", re.ASCII)
_NIB_RE = re.compile(r"^\d{21}$", re.ASCII)
_DEFAULT_DIRE_RE = re.compile(r"^(?=.*[A-Z])(?=.*\d)[A-Z0-9]{8,15}$", re.ASCII)
_PLATE_RE = re.compile(r"^([A-Z]{3})(\d{3})([A-Z]{2})$", re.ASCII)

_BI_SEPARATORS: frozenset[str] = frozenset({"-", "/"})
_NUM_SEPARATORS: frozenset[str] = frozenset({"-", "."})
_DIRE_SEPARATORS: frozenset[str] = frozenset({"-", "/"})
_PLATE_SEPARATORS: frozenset[str] = frozenset({"-", "."})

_NUIT_WEIGHTS: tuple[int, ...] = (8, 9, 4, 5, 6, 7, 8, 9)
_MOD_97 = 97
_MOD_11 = 11

__all__ = [
    "BIValidator",
    "DIREValidator",
    "NIBValidator",
    "NUITValidator",
    "PlateValidator",
    "extract_bank_code",
]


def _strip_separators(raw: str, separators: frozenset[str]) -> str:
    return "".join(ch for ch in raw if not ch.isspace() and ch not in separators)


def _is_valid_nuit_checksum(digits: str) -> bool:
    weighted_sum = sum(
        int(ch) * weight for ch, weight in zip(digits[:8], _NUIT_WEIGHTS, strict=True)
    )
    remainder = weighted_sum % _MOD_11
    expected = 1 if remainder == 10 else remainder
    return int(digits[8]) == expected


def _is_valid_nib_checksum(digits: str) -> bool:
    return int(digits) % _MOD_97 == 1


class BIValidator:
    """Validate Mozambican Bilhete de Identidade format (12 digits + 1 letter)."""

    def validate(self, value: str | MozBI) -> ValidationResult[MozBI]:
        """Normalize and validate ``value`` as a ``MozBI`` (format only)."""
        if isinstance(value, MozBI):
            return ValidationResult.ok(value)

        cleaned = _strip_separators(value, _BI_SEPARATORS).upper()
        if not cleaned:
            return ValidationResult.single_error(
                code="empty_document",
                message="BI number must not be empty.",
                field="bi",
            )
        if not _BI_RE.fullmatch(cleaned) or cleaned[:12] == "0" * 12:
            return ValidationResult.single_error(
                code="invalid_bi_format",
                message="BI must be 12 ASCII digits followed by 1 uppercase letter.",
                field="bi",
            )
        return ValidationResult.ok(MozBI(value=cleaned))


class NUITValidator:
    """Validate Mozambican 9-digit NUIT tax identifier format (optional Mod 11 check)."""

    def __init__(self, *, verify_checksum: bool = False) -> None:
        self._verify_checksum = verify_checksum

    def validate(self, value: str | MozNUIT) -> ValidationResult[MozNUIT]:
        """Normalize and validate ``value`` as a ``MozNUIT`` (format/checksum only)."""
        if isinstance(value, MozNUIT):
            cleaned = value.value
            candidate = value
        else:
            cleaned = _strip_separators(value, _NUM_SEPARATORS)
            if not cleaned:
                return ValidationResult.single_error(
                    code="empty_document",
                    message="NUIT must not be empty.",
                    field="nuit",
                )
            if not _NUIT_RE.fullmatch(cleaned) or cleaned == "0" * 9:
                return ValidationResult.single_error(
                    code="invalid_nuit_format",
                    message="NUIT must be 9 non-zero ASCII digits.",
                    field="nuit",
                )
            candidate = MozNUIT(value=cleaned)

        if self._verify_checksum and not _is_valid_nuit_checksum(cleaned):
            return ValidationResult.single_error(
                code="invalid_nuit_checksum",
                message="NUIT check digit failed Mod 11 verification.",
                field="nuit",
            )
        return ValidationResult.ok(candidate)


class DIREValidator:
    """Validate Mozambican DIRE foreign resident permit format with configurable pattern."""

    def __init__(self, *, pattern: re.Pattern[str] | None = None) -> None:
        self._pattern = pattern or _DEFAULT_DIRE_RE

    def validate(self, value: str | MozDIRE) -> ValidationResult[MozDIRE]:
        """Normalize and validate ``value`` as a ``MozDIRE`` (format only)."""
        if isinstance(value, MozDIRE):
            cleaned = value.value
            candidate = value
        else:
            cleaned = _strip_separators(value, _DIRE_SEPARATORS).upper()
            if not cleaned:
                return ValidationResult.single_error(
                    code="empty_document",
                    message="DIRE number must not be empty.",
                    field="dire",
                )
            if not self._pattern.fullmatch(cleaned):
                return ValidationResult.single_error(
                    code="invalid_dire_format",
                    message="DIRE does not match the required alphanumeric format.",
                    field="dire",
                )
            return ValidationResult.ok(MozDIRE(value=cleaned))

        if not self._pattern.fullmatch(cleaned):
            return ValidationResult.single_error(
                code="invalid_dire_format",
                message="DIRE does not match the required alphanumeric format.",
                field="dire",
            )
        return ValidationResult.ok(candidate)


class NIBValidator:
    """Validate 21-digit Mozambican NIB structure and optional ISO 7064 Mod 97-10 checksum."""

    def __init__(self, *, verify_checksum: bool = True) -> None:
        self._verify_checksum = verify_checksum

    def validate(self, value: str | MozNIB) -> ValidationResult[MozNIB]:
        """Normalize and validate ``value`` as a ``MozNIB`` (format/checksum only)."""
        if isinstance(value, MozNIB):
            cleaned = value.value
            candidate = value
        else:
            cleaned = _strip_separators(value, _NUM_SEPARATORS)
            if not cleaned:
                return ValidationResult.single_error(
                    code="empty_document",
                    message="NIB must not be empty.",
                    field="nib",
                )
            if not _NIB_RE.fullmatch(cleaned) or cleaned == "0" * 21:
                return ValidationResult.single_error(
                    code="invalid_nib_format",
                    message="NIB must be 21 non-zero ASCII digits.",
                    field="nib",
                )
            candidate = MozNIB(value=cleaned)

        if self._verify_checksum and not _is_valid_nib_checksum(cleaned):
            return ValidationResult.single_error(
                code="invalid_nib_checksum",
                message="NIB failed ISO 7064 Mod 97-10 checksum verification.",
                field="nib",
            )
        return ValidationResult.ok(candidate)

    def extract_bank_code(self, raw_or_nib: str | MozNIB) -> str:
        """Validate ``raw_or_nib`` and return its 4-digit institution/bank code."""
        result = self.validate(raw_or_nib)
        if result.is_valid and result.normalized is not None:
            return result.normalized.bank_code
        primary = result.errors[0]
        raise ValidationError(
            primary.message,
            code=primary.code,
            details={"value": raw_or_nib if isinstance(raw_or_nib, str) else raw_or_nib.value},
            issues=result.errors,
        )


def extract_bank_code(raw_or_nib: str | MozNIB, *, verify_checksum: bool = True) -> str:
    """Validate a Mozambican NIB and return its 4-digit institution/bank code."""
    return NIBValidator(verify_checksum=verify_checksum).extract_bank_code(raw_or_nib)


class PlateValidator:
    """Validate Mozambican INATRO vehicle registration plate format and province suffix."""

    def validate(self, value: str | MozPlate) -> ValidationResult[MozPlate]:
        """Normalize and validate ``value`` as a ``MozPlate`` (format only)."""
        if isinstance(value, MozPlate):
            return ValidationResult.ok(value)

        cleaned = _strip_separators(value, _PLATE_SEPARATORS).upper()
        if not cleaned:
            return ValidationResult.single_error(
                code="empty_document",
                message="Vehicle plate must not be empty.",
                field="plate",
            )
        match = _PLATE_RE.fullmatch(cleaned)
        if match is None:
            return ValidationResult.single_error(
                code="invalid_plate_format",
                message="Vehicle plate must match ABC 123 DE format.",
                field="plate",
            )
        letters, digits, province_code = match.groups()
        if province_code not in PROVINCE_PLATE_CODES:
            return ValidationResult.single_error(
                code="invalid_plate_province",
                message=f"Unknown Mozambican plate province code: {province_code!r}.",
                field="plate",
            )
        return ValidationResult.ok(
            MozPlate(letters=letters, digits=digits, province_code=province_code)
        )
