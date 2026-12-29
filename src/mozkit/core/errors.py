# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Typed exception hierarchy for moz-kit domain and provider errors."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from types import MappingProxyType
from typing import ClassVar

from mozkit.core.results import ValidationIssue

__all__ = [
    "ConfigurationError",
    "DuplicateTransactionError",
    "MozKitError",
    "NormalizationError",
    "ProviderError",
    "ProviderNotFoundError",
    "ValidationError",
]


class MozKitError(Exception):
    """Base exception for all moz-kit domain and provider errors."""

    default_code: ClassVar[str] = "mozkit_error"

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        details: Mapping[str, object] | None = None,
    ) -> None:
        resolved_code = self.default_code if code is None else code
        if not resolved_code.strip():
            raise ValueError("MozKitError.code must not be blank.")
        super().__init__(message)
        self.message: str = message
        self.code: str = resolved_code
        self.details: Mapping[str, object] = MappingProxyType(dict(details) if details else {})

    def to_dict(self) -> dict[str, object]:
        """Serialize the error into a JSON-friendly mapping."""
        return {
            "error": type(self).__name__,
            "code": self.code,
            "message": self.message,
            "details": dict(self.details),
        }

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}("
            f"message={self.message!r}, "
            f"code={self.code!r}, "
            f"details={dict(self.details)!r})"
        )


class ValidationError(MozKitError):
    """Raised when input fails domain format, structural, or invariant validation."""

    default_code: ClassVar[str] = "validation_error"

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        details: Mapping[str, object] | None = None,
        issues: Sequence[ValidationIssue] = (),
    ) -> None:
        super().__init__(message, code=code, details=details)
        self.issues: tuple[ValidationIssue, ...] = tuple(issues)

    def to_dict(self) -> dict[str, object]:
        data = super().to_dict()
        if self.issues:
            data["issues"] = [
                {
                    "code": issue.code,
                    "message": issue.message,
                    "field": issue.field,
                }
                for issue in self.issues
            ]
        return data


class NormalizationError(MozKitError):
    """Raised when raw input cannot be normalized into a canonical form."""

    default_code: ClassVar[str] = "normalization_error"


class ConfigurationError(MozKitError):
    """Raised when a validator, calculator, or plugin registry is misconfigured."""

    default_code: ClassVar[str] = "configuration_error"


class ProviderError(MozKitError):
    """Raised when an external or in-memory service provider operation fails."""

    default_code: ClassVar[str] = "provider_error"

    def __init__(  # pylint: disable=too-many-arguments
        self,
        message: str,
        *,
        code: str | None = None,
        details: Mapping[str, object] | None = None,
        provider: str | None = None,
        retryable: bool = False,
    ) -> None:
        super().__init__(message, code=code, details=details)
        self.provider: str | None = provider
        self.retryable: bool = retryable

    def to_dict(self) -> dict[str, object]:
        data = super().to_dict()
        data["provider"] = self.provider
        data["retryable"] = self.retryable
        return data


class ProviderNotFoundError(ProviderError):
    """Raised when a requested provider cannot be found in a registry."""

    default_code: ClassVar[str] = "provider_not_found"


class DuplicateTransactionError(ProviderError):
    """Raised when an idempotency key is reused with conflicting transaction parameters."""

    default_code: ClassVar[str] = "duplicate_transaction"

    def __init__(  # pylint: disable=too-many-arguments
        self,
        message: str,
        *,
        code: str | None = None,
        details: Mapping[str, object] | None = None,
        provider: str | None = None,
        retryable: bool = False,
        idempotency_key: str | None = None,
    ) -> None:
        super().__init__(
            message,
            code=code,
            details=details,
            provider=provider,
            retryable=retryable,
        )
        self.idempotency_key: str | None = idempotency_key

    def to_dict(self) -> dict[str, object]:
        data = super().to_dict()
        data["idempotency_key"] = self.idempotency_key
        return data
