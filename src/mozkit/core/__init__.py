# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Core errors, validation result models, generic protocols, and plugin registry."""

from mozkit.core.constants import DEFAULT_PROVIDER_GROUP
from mozkit.core.errors import (
    ConfigurationError,
    DuplicateTransactionError,
    MozKitError,
    NormalizationError,
    ProviderError,
    ProviderNotFoundError,
    ValidationError,
)
from mozkit.core.protocols import Formatter, Masker, Normalizer, Parser, Validator
from mozkit.core.registry import EntryPointLike, PluginRegistry
from mozkit.core.results import ValidationIssue, ValidationResult

__all__ = [
    "DEFAULT_PROVIDER_GROUP",
    "ConfigurationError",
    "DuplicateTransactionError",
    "EntryPointLike",
    "Formatter",
    "Masker",
    "MozKitError",
    "NormalizationError",
    "Normalizer",
    "Parser",
    "PluginRegistry",
    "ProviderError",
    "ProviderNotFoundError",
    "ValidationError",
    "ValidationIssue",
    "ValidationResult",
    "Validator",
]
