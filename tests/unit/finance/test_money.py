# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.finance.models."""

from decimal import Decimal
from typing import cast

import pytest

from mozkit.core.errors import ConfigurationError, ValidationError
from mozkit.finance import CurrencyMismatchError, FeeTier, Money, TaxBreakdown


def test_money_construction_and_currency_normalization() -> None:
    """Money accepts Decimal, int, and numeric strings and normalizes currency."""
    assert Money.mzn(100) == Money(amount=Decimal("100"), currency="MZN")
    assert Money.mzn(" 125.50 ") == Money(amount=Decimal("125.50"), currency="MZN")
    assert Money.of(Decimal("10.25"), " usd ").currency == "USD"


def test_money_rejects_float_bool_non_finite_and_bad_currency() -> None:
    """Money strictly rejects float, bool, NaN, Infinity, invalid strings, and bad codes."""
    with pytest.raises(ValidationError, match="finite Decimal"):
        Money(amount=cast(Decimal, 1.5))
    with pytest.raises(ValidationError, match="finite Decimal"):
        Money(amount=Decimal("NaN"))
    with pytest.raises(ValidationError, match="finite Decimal"):
        Money(amount=Decimal("Infinity"))
    with pytest.raises(ValidationError, match="not bool"):
        Money.mzn(True)
    with pytest.raises(ValidationError, match="Invalid decimal string"):
        Money.mzn("abc")
    with pytest.raises(ValidationError, match="got float"):
        Money.of(cast(Decimal, 1.5))
    with pytest.raises(ValidationError, match="3-letter ISO 4217"):
        Money.of(10, "MZ")


def test_money_arithmetic_comparisons_and_currency_guards() -> None:
    """Arithmetic and ordering enforce matching currencies with exact Decimal math."""
    ten = Money.mzn("10.10")
    twenty = Money.mzn("20.20")
    usd = Money.of("10.10", "USD")

    assert ten + twenty == Money.mzn("30.30")
    assert twenty - ten == Money.mzn("10.10")
    assert -ten == Money.mzn("-10.10")
    assert ten.multiply(3) == Money.mzn("30.30")
    assert ten.multiply(Decimal("0.155"), quantum=Decimal("0.01")) == Money.mzn("1.57")
    assert Money.mzn("10.005").quantize(Decimal("0.01")) == Money.mzn("10.01")

    assert ten < twenty
    assert ten <= Money.mzn("10.10")
    assert twenty > ten
    assert twenty >= Money.mzn("20.20")

    for op_fn in (
        lambda: ten + usd,
        lambda: ten - usd,
        lambda: ten < usd,
        lambda: ten <= usd,
        lambda: ten > usd,
        lambda: ten >= usd,
    ):
        with pytest.raises(CurrencyMismatchError, match="MZN vs USD"):
            op_fn()

    with pytest.raises(ConfigurationError, match="finite positive Decimal"):
        ten.quantize(Decimal("0"))
    with pytest.raises(ValidationError, match="float and bool are not allowed"):
        ten.multiply(cast(Decimal, 1.5))
    with pytest.raises(ValidationError, match="float and bool are not allowed"):
        ten.multiply(True)
    with pytest.raises(ValidationError, match="must be finite"):
        ten.multiply(Decimal("Infinity"))


def test_fee_tier_invariants() -> None:
    """FeeTier enforces finite non-negative bounds and coherent min/max ranges."""
    tier = FeeTier(
        min_amount=Decimal("0"),
        max_amount=Decimal("1000"),
        flat_fee=Decimal("5"),
        percentage_rate=Decimal("0.02"),
        min_fee=Decimal("5"),
        max_fee=Decimal("50"),
    )
    assert tier.flat_fee == Decimal("5")

    with pytest.raises(ConfigurationError, match="min_amount"):
        FeeTier(min_amount=Decimal("-1"), max_amount=Decimal("10"))
    with pytest.raises(ConfigurationError, match="max_amount must be greater"):
        FeeTier(min_amount=Decimal("100"), max_amount=Decimal("50"))
    with pytest.raises(ConfigurationError, match="max_fee must be greater"):
        FeeTier(
            min_amount=Decimal("0"),
            max_amount=None,
            min_fee=Decimal("20"),
            max_fee=Decimal("10"),
        )


def test_tax_breakdown_invariants() -> None:
    """TaxBreakdown enforces matching currencies, valid rate, and net + tax == gross."""
    net = Money.mzn("100.00")
    tax = Money.mzn("16.00")
    gross = Money.mzn("116.00")
    breakdown = TaxBreakdown(net=net, tax=tax, gross=gross, rate=Decimal("0.16"))
    assert breakdown.gross == gross

    with pytest.raises(CurrencyMismatchError, match="MZN vs USD"):
        TaxBreakdown(net=net, tax=Money.of("16.00", "USD"), gross=gross, rate=Decimal("0.16"))
    with pytest.raises(CurrencyMismatchError, match="MZN vs USD"):
        TaxBreakdown(net=net, tax=tax, gross=Money.of("116.00", "USD"), rate=Decimal("0.16"))
    with pytest.raises(ConfigurationError, match="between 0 and 1"):
        TaxBreakdown(net=net, tax=tax, gross=gross, rate=Decimal("1.5"))
    with pytest.raises(ValidationError, match=r"net \+ tax must equal gross"):
        TaxBreakdown(net=net, tax=tax, gross=Money.mzn("117.00"), rate=Decimal("0.16"))
