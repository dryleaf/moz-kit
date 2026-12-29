# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Zero dependency utilities and domain contracts for Mozambican software."""

from mozkit.core import (
    MozKitError,
    PluginRegistry,
    ValidationError,
    ValidationIssue,
    ValidationResult,
)

__version__ = "0.1.0"

__all__ = [
    "MozKitError",
    "PluginRegistry",
    "ValidationError",
    "ValidationIssue",
    "ValidationResult",
    "__version__",
]
