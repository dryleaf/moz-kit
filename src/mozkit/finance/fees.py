# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Configurable tiered fee calculator using exact Decimal arithmetic."""

from __future__ import annotations

from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal

from mozkit.core.errors import ConfigurationError, ValidationError
from mozkit.finance.constants import DEFAULT_CURRENCY, DEFAULT_QUANTUM
from mozkit.finance.models import CurrencyMismatchError, FeeTier, Money

_ZERO = Decimal("0")

__all__ = ["TieredFeeCalculator"]


def _validate_tiers(tiers: tuple[FeeTier, ...]) -> None:
    if not tiers:
        raise ConfigurationError(
            "TieredFeeCalculator requires at least one FeeTier.",
            code="invalid_fee_tier",
        )
    for idx in range(1, len(tiers)):
        prev = tiers[idx - 1]
        curr = tiers[idx]
        if prev.max_amount is None:
            raise ConfigurationError(
                "Only the final FeeTier may have an unbounded max_amount.",
                code="invalid_fee_tier",
                details={"index": idx - 1, "min_amount": str(prev.min_amount)},
            )
        if curr.min_amount <= prev.max_amount:
            raise ConfigurationError(
                "Fee tiers must be sorted and non-overlapping.",
                code="invalid_fee_tier",
                details={
                    "previous_max": str(prev.max_amount),
                    "current_min": str(curr.min_amount),
                },
            )


class TieredFeeCalculator:
    """Calculate fees across sorted, non-overlapping inclusive ``FeeTier`` ranges."""

    def __init__(
        self,
        tiers: Sequence[FeeTier],
        *,
        currency: str = DEFAULT_CURRENCY,
        quantum: Decimal = DEFAULT_QUANTUM,
        rounding: str = ROUND_HALF_UP,
    ) -> None:
        tiers_tuple = tuple(tiers)
        _validate_tiers(tiers_tuple)
        zero_money = Money(amount=_ZERO, currency=currency).quantize(quantum, rounding=rounding)
        self._tiers = tiers_tuple
        self._currency = zero_money.currency
        self._quantum = quantum
        self._rounding = rounding

    @property
    def tiers(self) -> tuple[FeeTier, ...]:
        """Return the immutable tuple of configured fee tiers."""
        return self._tiers

    @property
    def currency(self) -> str:
        """Return the normalized 3-letter ISO currency code."""
        return self._currency

    def _find_tier(self, amount: Decimal) -> FeeTier:
        for tier in self._tiers:
            if tier.min_amount <= amount and (tier.max_amount is None or amount <= tier.max_amount):
                return tier
        raise ValidationError(
            f"No fee tier covers amount {amount} {self._currency}.",
            code="fee_tier_not_found",
            details={"amount": str(amount), "currency": self._currency},
        )

    def calculate(self, amount: Money) -> Money:
        """Calculate the rounded fee for ``amount``."""
        if amount.currency != self._currency:
            raise CurrencyMismatchError(amount.currency, self._currency)
        if amount.amount < _ZERO:
            raise ValidationError(
                "Fee cannot be calculated for a negative amount.",
                code="negative_amount",
                details={"amount": str(amount.amount), "currency": amount.currency},
            )
        tier = self._find_tier(amount.amount)
        raw = tier.flat_fee + (amount.amount * tier.percentage_rate)
        if tier.min_fee is not None:
            raw = max(raw, tier.min_fee)
        if tier.max_fee is not None:
            raw = min(raw, tier.max_fee)
        return Money(amount=raw, currency=self._currency).quantize(
            self._quantum,
            rounding=self._rounding,
        )
