# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Behavioral protocols for fee calculation, tax calculation, and money formatting."""

from __future__ import annotations

from typing import Protocol

from mozkit.core.protocols import Formatter
from mozkit.finance.constants import MoneyFormatStyle
from mozkit.finance.models import Money, TaxBreakdown

__all__ = ["FeeCalculator", "MoneyFormatter", "TaxCalculator"]


class FeeCalculator(Protocol):
    """Calculate a transaction fee for a monetary amount."""

    def calculate(self, amount: Money) -> Money:
        """Return the fee ``Money`` for ``amount``."""
        ...


class TaxCalculator(Protocol):
    """Compute tax-exclusive and tax-inclusive breakdowns."""

    def add_tax(self, net: Money) -> TaxBreakdown:
        """Compute tax and gross total from a tax-exclusive ``net`` amount."""
        ...

    def extract_tax(self, gross: Money) -> TaxBreakdown:
        """Decompose a tax-inclusive ``gross`` amount into net and tax."""
        ...


class MoneyFormatter(Formatter[Money], Protocol):
    """Format a ``Money`` value as a localized display string."""

    def format(self, value: Money, *, style: str = MoneyFormatStyle.PT) -> str:
        """Format ``value`` according to ``style``."""
        ...
