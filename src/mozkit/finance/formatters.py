# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Localized display formatters for Money value objects."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

from mozkit.core.errors import ConfigurationError
from mozkit.finance.constants import DEFAULT_CURRENCY, DEFAULT_QUANTUM, MoneyFormatStyle
from mozkit.finance.models import Money

_ZERO = Decimal("0")

__all__ = ["MznDisplayFormatter"]


class MznDisplayFormatter:
    """Format ``Money`` values in Mozambican Portuguese or ISO style.

    - ``PT`` / ``DEFAULT``: ``'1 250,00 MT'`` (or ``'1 250,00 USD'`` for non-MZN)
    - ``ISO``: ``'MZN 1,250.00'`` (negative: ``'-MZN 1,250.00'``)
    """

    def format(self, value: Money, *, style: str = MoneyFormatStyle.PT) -> str:
        """Format ``value`` using ``PT``, ``DEFAULT``, or ``ISO`` style."""
        quantized = value.amount.quantize(DEFAULT_QUANTUM, rounding=ROUND_HALF_UP)
        sign = "-" if quantized < _ZERO else ""
        iso_grouped = f"{abs(quantized):,.2f}"

        if style in {MoneyFormatStyle.PT, MoneyFormatStyle.DEFAULT}:
            pt_grouped = iso_grouped.replace(",", " ").replace(".", ",")
            symbol = "MT" if value.currency == DEFAULT_CURRENCY else value.currency
            return f"{sign}{pt_grouped} {symbol}"
        if style == MoneyFormatStyle.ISO:
            return f"{sign}{value.currency} {iso_grouped}"
        supported = (MoneyFormatStyle.PT, MoneyFormatStyle.DEFAULT, MoneyFormatStyle.ISO)
        raise ConfigurationError(
            f"Unsupported format style {style!r} for {type(self).__name__}.",
            code="unsupported_format_style",
            details={"style": style, "supported": tuple(option.value for option in supported)},
        )
