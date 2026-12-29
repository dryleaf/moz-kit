# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""PII masking utilities for Mozambican identity, banking, and vehicle identifiers."""

from __future__ import annotations

from mozkit.core.errors import ConfigurationError
from mozkit.identity.models import MozBI, MozDIRE, MozNIB, MozNUIT, MozPlate

__all__ = ["BIMasker", "DIREMasker", "NIBMasker", "NUITMasker", "PlateMasker"]


class _CharMasker:  # pylint: disable=duplicate-code
    def __init__(self, *, mask_char: str = "*") -> None:
        if len(mask_char) != 1 or mask_char.isspace():
            raise ConfigurationError(
                "mask_char must be a single non-whitespace character.",
                code="invalid_mask_char",
                details={"mask_char": mask_char},
            )
        self._mask_char = mask_char

    @property
    def mask_char(self) -> str:
        """Return the character used to redact sensitive positions."""
        return self._mask_char


class BIMasker(_CharMasker):
    """Mask a Mozambican BI (e.g. ``1101******56B``)."""

    def mask(self, value: MozBI) -> str:
        """Reveal the first 4 and last 3 characters of ``value``."""
        raw = value.value
        return f"{raw[:4]}{self._mask_char * 6}{raw[-3:]}"


class NUITMasker(_CharMasker):
    """Mask a Mozambican NUIT (e.g. ``10*****89``)."""

    def mask(self, value: MozNUIT) -> str:
        """Reveal the first 2 and last 2 digits of ``value``."""
        raw = value.value
        return f"{raw[:2]}{self._mask_char * 5}{raw[-2:]}"


class DIREMasker(_CharMasker):
    """Mask a Mozambican DIRE, revealing at most the first 2 and last 2 characters."""

    def mask(self, value: MozDIRE) -> str:
        """Redact the middle characters of ``value`` without exposing short values."""
        raw = value.value
        length = len(raw)
        if length <= 2:
            return self._mask_char * length
        if length <= 4:
            return f"{raw[0]}{self._mask_char * (length - 2)}{raw[-1]}"
        return f"{raw[:2]}{self._mask_char * (length - 4)}{raw[-2:]}"


class NIBMasker(_CharMasker):
    """Mask branch and account digits of a Mozambican NIB."""

    def mask(self, value: MozNIB) -> str:
        """Preserve the 4-digit bank code and 2 check digits (``0001 **** *********** 42``)."""
        branch_mask = self._mask_char * 4
        account_mask = self._mask_char * 11
        return f"{value.bank_code} {branch_mask} {account_mask} {value.check_digits}"


class PlateMasker(_CharMasker):
    """Mask the 3 numeric digits of a Mozambican vehicle plate (e.g. ``ABM *** MC``)."""

    def mask(self, value: MozPlate) -> str:
        """Preserve the 3-letter series and 2-letter province suffix."""
        return f"{value.letters} {self._mask_char * 3} {value.province_code}"
