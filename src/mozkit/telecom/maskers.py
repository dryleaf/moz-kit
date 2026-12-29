# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""PII masking utilities for MozPhoneNumber value objects."""

from __future__ import annotations

from mozkit.core.errors import ConfigurationError
from mozkit.telecom.models import MozPhoneNumber

_MASKED_SUBSCRIBER_PREFIX_LENGTH = 3

__all__ = ["DefaultPhoneMasker"]


class DefaultPhoneMasker:
    """Mask the leading subscriber digits of a Mozambican phone number.

    - Mobile: ``+258 84 *** 4567`` (reveals country code, NDC, and last 4 digits)
    - Landline: ``+258 21 *** 456`` (reveals country code, area code, and last 3 digits)
    """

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
        """Return the character used to redact sensitive digits."""
        return self._mask_char

    def mask(self, value: MozPhoneNumber) -> str:
        """Return a redacted display string for ``value``."""
        masked = self._mask_char * _MASKED_SUBSCRIBER_PREFIX_LENGTH
        visible_tail = value.subscriber[_MASKED_SUBSCRIBER_PREFIX_LENGTH:]
        return f"+{value.country_code} {value.ndc} {masked} {visible_tail}"
