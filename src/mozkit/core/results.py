# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Immutable validation issue and result value objects."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Generic, Never, TypeVar

T = TypeVar("T")
T_co = TypeVar("T_co", covariant=True)

__all__ = ["ValidationIssue", "ValidationResult"]


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    """Single structured validation error entry."""

    code: str
    message: str
    field: str | None = None

    def __post_init__(self) -> None:
        if not self.code.strip():
            raise ValueError("ValidationIssue.code must not be blank.")
        if not self.message.strip():
            raise ValueError("ValidationIssue.message must not be blank.")
        if self.field is not None and not self.field.strip():
            raise ValueError("ValidationIssue.field must not be blank when provided.")


@dataclass(frozen=True, slots=True)
class ValidationResult(Generic[T_co]):
    """Outcome of validating a value, carrying either a normalized result or errors."""

    is_valid: bool
    normalized: T_co | None = None
    errors: Sequence[ValidationIssue] = ()

    def __post_init__(self) -> None:
        errors_tuple = tuple(self.errors)
        object.__setattr__(self, "errors", errors_tuple)

        if self.is_valid and errors_tuple:
            raise ValueError("Valid ValidationResult cannot contain errors.")
        if not self.is_valid and not errors_tuple:
            raise ValueError("Invalid ValidationResult must contain at least one error.")
        if not self.is_valid and self.normalized is not None:
            raise ValueError("Invalid ValidationResult cannot carry a normalized value.")

    @staticmethod
    def ok(normalized: T) -> ValidationResult[T]:
        """Create a valid result carrying the normalized value."""
        return ValidationResult(is_valid=True, normalized=normalized)

    @staticmethod
    def failure(errors: Sequence[ValidationIssue]) -> ValidationResult[Never]:
        """Create an invalid result from one or more validation issues."""
        return ValidationResult[Never](is_valid=False, normalized=None, errors=errors)

    @staticmethod
    def single_error(
        *,
        code: str,
        message: str,
        field: str | None = None,
    ) -> ValidationResult[Never]:
        """Create an invalid result containing a single validation issue."""
        issue = ValidationIssue(code=code, message=message, field=field)
        return ValidationResult[Never](is_valid=False, normalized=None, errors=(issue,))
