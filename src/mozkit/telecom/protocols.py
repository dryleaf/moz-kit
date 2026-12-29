# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Behavioral protocols for Mozambican phone parsing, validation, masking, and links."""

from __future__ import annotations

from typing import Protocol

from mozkit.core.protocols import Masker, Parser, Validator
from mozkit.core.results import ValidationResult
from mozkit.telecom.models import MozPhoneNumber

__all__ = ["ContactLinkBuilder", "PhoneMasker", "PhoneParser", "PhoneValidator"]


class PhoneParser(Parser[MozPhoneNumber], Protocol):
    """Parse a raw phone string into a validated ``MozPhoneNumber``."""

    def parse(self, raw: str) -> MozPhoneNumber:
        """Parse ``raw`` or raise ``ValidationError`` if invalid."""
        ...


class PhoneValidator(Validator[MozPhoneNumber], Protocol):
    """Validate either a raw phone string or an existing ``MozPhoneNumber``."""

    def validate(self, value: str | MozPhoneNumber) -> ValidationResult[MozPhoneNumber]:
        """Validate ``value`` and return a structured ``ValidationResult``."""
        ...


class PhoneMasker(Masker[MozPhoneNumber], Protocol):
    """Mask sensitive middle digits of a ``MozPhoneNumber`` for public display or logs."""

    def mask(self, value: MozPhoneNumber) -> str:
        """Return a redacted phone number string."""
        ...


class ContactLinkBuilder(Protocol):
    """Build a direct contact URL (e.g. WhatsApp) for a ``MozPhoneNumber``."""

    def build(self, phone: MozPhoneNumber, *, message: str | None = None) -> str:
        """Return a contact URL with optional prefilled message."""
        ...
