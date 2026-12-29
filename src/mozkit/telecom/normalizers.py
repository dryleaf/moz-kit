# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Normalization utilities for raw Mozambican phone number strings."""

from __future__ import annotations

from mozkit.core.errors import NormalizationError
from mozkit.telecom.constants import MOZ_COUNTRY_CODE

_SEPARATORS: frozenset[str] = frozenset({"-", "(", ")", "."})
_INTL_EXIT_PREFIX = "00"
_MAX_NATIONAL_LENGTH = 9

__all__ = ["MozPhoneNormalizer"]


def _strip_separators(raw: str) -> str:
    return "".join(ch for ch in raw if not ch.isspace() and ch not in _SEPARATORS)


def _strip_country_code(raw: str, *, has_plus: bool, digits: str) -> str:
    if has_plus:
        if not digits.startswith(MOZ_COUNTRY_CODE):
            raise NormalizationError(
                "Only Mozambican (+258) phone numbers are supported.",
                code="unsupported_country_code",
                details={"raw": raw},
            )
        return digits[len(MOZ_COUNTRY_CODE) :]

    if digits.startswith(_INTL_EXIT_PREFIX):
        intl_moz = f"{_INTL_EXIT_PREFIX}{MOZ_COUNTRY_CODE}"
        if not digits.startswith(intl_moz):
            raise NormalizationError(
                "Only Mozambican (00258) phone numbers are supported.",
                code="unsupported_country_code",
                details={"raw": raw},
            )
        return digits[len(intl_moz) :]

    # Protect 8-digit Manica/Tete landlines beginning with 258 (e.g. 25812345).
    if digits.startswith(MOZ_COUNTRY_CODE) and len(digits) > _MAX_NATIONAL_LENGTH:
        return digits[len(MOZ_COUNTRY_CODE) :]

    return digits


class MozPhoneNormalizer:
    """Normalize raw Mozambican phone inputs into national ASCII digit strings."""

    def normalize(self, value: str) -> str:
        """Strip formatting and optional Mozambican country prefix from ``value``.

        Raises ``NormalizationError`` on empty input, disallowed characters,
        non-ASCII digits, embedded ``+`` signs, or non-Mozambican country prefixes.
        """
        cleaned = _strip_separators(value)
        if not cleaned:
            raise NormalizationError(
                "Phone number must not be empty.",
                code="empty_phone",
                details={"raw": value},
            )

        has_plus = cleaned.startswith("+")
        digits = cleaned[1:] if has_plus else cleaned

        if not digits or not (digits.isascii() and digits.isdigit()):
            raise NormalizationError(
                "Phone number contains invalid characters.",
                code="invalid_phone_characters",
                details={"raw": value},
            )

        national = _strip_country_code(value, has_plus=has_plus, digits=digits)
        if not national:
            raise NormalizationError(
                "Phone number contains no national digits.",
                code="empty_phone",
                details={"raw": value},
            )
        return national
