# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Generic behavioral protocols shared across moz-kit domain modules."""

from __future__ import annotations

from typing import Protocol, TypeVar

from mozkit.core.results import ValidationResult

T = TypeVar("T")
T_co = TypeVar("T_co", covariant=True)
T_contra = TypeVar("T_contra", contravariant=True)

__all__ = ["Formatter", "Masker", "Normalizer", "Parser", "Validator"]


class Validator(Protocol[T]):
    """Validate and optionally normalize a value of type ``T``."""

    def validate(self, value: T) -> ValidationResult[T]:
        """Validate ``value`` and return a structured ``ValidationResult``."""
        ...


class Normalizer(Protocol[T]):
    """Transform a value into its canonical normalized representation."""

    def normalize(self, value: T) -> T:
        """Return the normalized representation of ``value``."""
        ...


class Formatter(Protocol[T_contra]):
    """Format a domain value as a display or wire string."""

    def format(self, value: T_contra, *, style: str = "default") -> str:
        """Format ``value`` according to the requested ``style``."""
        ...


class Masker(Protocol[T_contra]):
    """Mask sensitive segments of a value for safe display or logging."""

    def mask(self, value: T_contra) -> str:
        """Return a redacted representation of ``value``."""
        ...


class Parser(Protocol[T_co]):
    """Parse a raw string into a structured domain value."""

    def parse(self, raw: str) -> T_co:
        """Parse ``raw`` or raise a ``ValidationError`` if invalid."""
        ...
