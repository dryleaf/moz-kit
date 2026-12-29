# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Exact Decimal money, fee tiers, VAT (IVA), and formatting utilities for Mozambique."""

# pylint: disable=duplicate-code

from mozkit.finance.constants import (
    DEFAULT_CURRENCY,
    DEFAULT_QUANTUM,
    MOZ_REDUCED_VAT_RATE,
    MOZ_STANDARD_VAT_RATE,
    MoneyFormatStyle,
)
from mozkit.finance.fees import TieredFeeCalculator
from mozkit.finance.formatters import MznDisplayFormatter
from mozkit.finance.models import CurrencyMismatchError, FeeTier, Money, TaxBreakdown
from mozkit.finance.protocols import FeeCalculator, MoneyFormatter, TaxCalculator
from mozkit.finance.tax import VatCalculator

__all__ = [
    "DEFAULT_CURRENCY",
    "DEFAULT_QUANTUM",
    "MOZ_REDUCED_VAT_RATE",
    "MOZ_STANDARD_VAT_RATE",
    "CurrencyMismatchError",
    "FeeCalculator",
    "FeeTier",
    "Money",
    "MoneyFormatStyle",
    "MoneyFormatter",
    "MznDisplayFormatter",
    "TaxBreakdown",
    "TaxCalculator",
    "TieredFeeCalculator",
    "VatCalculator",
]
