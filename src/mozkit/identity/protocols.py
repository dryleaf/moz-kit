# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Protocols for Mozambican document format validation and external KYC verification."""

from __future__ import annotations

from typing import Protocol, TypeVar, runtime_checkable

from mozkit.core.protocols import Validator
from mozkit.core.results import ValidationResult
from mozkit.identity.models import DocumentVerificationRequest, DocumentVerificationResult

DocT = TypeVar("DocT")

__all__ = ["DocumentValidator", "DocumentVerificationPort"]


class DocumentValidator(Validator[DocT], Protocol[DocT]):
    """Validate a raw document string or existing domain identifier of type ``DocT``.

    Implementations perform format/structure/checksum checks only unless documented
    otherwise.
    """

    def validate(self, value: str | DocT) -> ValidationResult[DocT]:
        """Validate ``value`` and return a structured ``ValidationResult``."""
        ...


@runtime_checkable
class DocumentVerificationPort(Protocol):
    """Async port for external KYC or government registry verification (e.g. ``moz-kit-pro``)."""

    async def verify(self, request: DocumentVerificationRequest) -> DocumentVerificationResult:
        """Verify ``request`` against an external authoritative registry."""
        ...
