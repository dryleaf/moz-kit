# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Configurable VAT (IVA) calculator using exact Decimal arithmetic."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

from mozkit.core.errors import ConfigurationError
from mozkit.finance.constants import DEFAULT_CURRENCY, DEFAULT_QUANTUM, MOZ_STANDARD_VAT_RATE
from mozkit.finance.models import Money, TaxBreakdown

_ZERO = Decimal("0")
_ONE = Decimal("1")

__all__ = ["VatCalculator"]


def _validate_rate(rate: object) -> Decimal:
    if not isinstance(rate, Decimal) or not rate.is_finite() or rate < _ZERO or rate > _ONE:
        raise ConfigurationError(
            "VAT rate must be a finite Decimal between 0 and 1.",
            code="invalid_tax_rate",
            details={"rate": repr(rate)},
        )
    return rate


class VatCalculator:
    """Compute inclusive and exclusive VAT breakdowns for a configurable rate."""

    def __init__(
        self,
        *,
        rate: Decimal = MOZ_STANDARD_VAT_RATE,
        quantum: Decimal = DEFAULT_QUANTUM,
        rounding: str = ROUND_HALF_UP,
    ) -> None:
        validated_rate = _validate_rate(rate)
        Money(amount=_ZERO, currency=DEFAULT_CURRENCY).quantize(quantum, rounding=rounding)
        self._rate = validated_rate
        self._quantum = quantum
        self._rounding = rounding

    @property
    def rate(self) -> Decimal:
        """Return the configured tax rate (e.g. ``Decimal('0.16')``)."""
        return self._rate

    @property
    def quantum(self) -> Decimal:
        """Return the rounding quantum (e.g. ``Decimal('0.01')``)."""
        return self._quantum

    def add_tax(self, net: Money) -> TaxBreakdown:
        """Compute tax and gross total from a tax-exclusive ``net`` amount."""
        net_q = net.quantize(self._quantum, rounding=self._rounding)
        tax_q = net_q.multiply(self._rate, quantum=self._quantum, rounding=self._rounding)
        gross_q = net_q + tax_q
        return TaxBreakdown(net=net_q, tax=tax_q, gross=gross_q, rate=self._rate)

    def extract_tax(self, gross: Money) -> TaxBreakdown:
        """Decompose a tax-inclusive ``gross`` amount into net and tax."""
        gross_q = gross.quantize(self._quantum, rounding=self._rounding)
        net_amount = (gross_q.amount / (_ONE + self._rate)).quantize(
            self._quantum,
            rounding=self._rounding,
        )
        net_q = Money(amount=net_amount, currency=gross_q.currency)
        tax_q = gross_q - net_q
        return TaxBreakdown(net=net_q, tax=tax_q, gross=gross_q, rate=self._rate)
