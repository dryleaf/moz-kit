# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Public constants and enumerations for Mozambican financial calculations."""

from __future__ import annotations

from decimal import Decimal
from enum import StrEnum

DEFAULT_CURRENCY = "MZN"
DEFAULT_QUANTUM = Decimal("0.01")
MOZ_STANDARD_VAT_RATE = Decimal("0.16")
MOZ_REDUCED_VAT_RATE = Decimal("0.05")


class MoneyFormatStyle(StrEnum):
    """Supported formatting styles for ``MznDisplayFormatter``."""

    DEFAULT = "default"
    PT = "pt"
    ISO = "iso"


__all__ = [
    "DEFAULT_CURRENCY",
    "DEFAULT_QUANTUM",
    "MOZ_REDUCED_VAT_RATE",
    "MOZ_STANDARD_VAT_RATE",
    "MoneyFormatStyle",
]
