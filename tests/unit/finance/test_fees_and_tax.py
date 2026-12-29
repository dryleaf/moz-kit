# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for TieredFeeCalculator and VatCalculator."""

from decimal import Decimal
from typing import cast

import pytest

from mozkit.core.errors import ConfigurationError, ValidationError
from mozkit.finance import (
    MOZ_REDUCED_VAT_RATE,
    MOZ_STANDARD_VAT_RATE,
    CurrencyMismatchError,
    FeeCalculator,
    FeeTier,
    Money,
    TaxCalculator,
    TieredFeeCalculator,
    VatCalculator,
)


def test_tiered_fee_calculator_boundaries_and_clamps() -> None:
    """Fee tiers evaluate exact inclusive boundaries, flat + percent, and min/max clamps."""
    tiers = [
        FeeTier(
            min_amount=Decimal("0"),
            max_amount=Decimal("500"),
            flat_fee=Decimal("5.00"),
        ),
        FeeTier(
            min_amount=Decimal("500.01"),
            max_amount=Decimal("2000"),
            flat_fee=Decimal("10.00"),
            percentage_rate=Decimal("0.02"),
            min_fee=Decimal("25.00"),
            max_fee=Decimal("40.00"),
        ),
        FeeTier(
            min_amount=Decimal("2000.01"),
            max_amount=None,
            percentage_rate=Decimal("0.015"),
        ),
    ]
    calc: FeeCalculator = TieredFeeCalculator(tiers)
    concrete = TieredFeeCalculator(tiers)
    assert concrete.currency == "MZN"
    assert len(concrete.tiers) == 3

    assert calc.calculate(Money.mzn("0")) == Money.mzn("5.00")
    assert calc.calculate(Money.mzn("500")) == Money.mzn("5.00")
    # 10 + 500.01 * 0.02 = 20.0002 -> clamped up to min_fee 25.00
    assert calc.calculate(Money.mzn("500.01")) == Money.mzn("25.00")
    # 10 + 1000 * 0.02 = 30.00
    assert calc.calculate(Money.mzn("1000")) == Money.mzn("30.00")
    # 10 + 2000 * 0.02 = 50.00 -> clamped down to max_fee 40.00
    assert calc.calculate(Money.mzn("2000")) == Money.mzn("40.00")
    # 2500 * 0.015 = 37.50
    assert calc.calculate(Money.mzn("2500")) == Money.mzn("37.50")


def test_tiered_fee_calculator_rejects_invalid_config_and_inputs() -> None:
    """Invalid tier order, overlaps, gaps, negatives, and currency mismatches fail loudly."""
    with pytest.raises(ConfigurationError, match="at least one FeeTier"):
        TieredFeeCalculator(())

    with pytest.raises(ConfigurationError, match="Only the final FeeTier"):
        TieredFeeCalculator(
            (
                FeeTier(min_amount=Decimal("0"), max_amount=None),
                FeeTier(min_amount=Decimal("100"), max_amount=Decimal("200")),
            )
        )

    with pytest.raises(ConfigurationError, match="sorted and non-overlapping"):
        TieredFeeCalculator(
            (
                FeeTier(min_amount=Decimal("0"), max_amount=Decimal("100")),
                FeeTier(min_amount=Decimal("100"), max_amount=Decimal("200")),
            )
        )

    calc = TieredFeeCalculator((FeeTier(min_amount=Decimal("10"), max_amount=Decimal("100")),))
    with pytest.raises(CurrencyMismatchError, match="USD vs MZN"):
        calc.calculate(Money.of("50", "USD"))
    with pytest.raises(ValidationError, match="negative amount"):
        calc.calculate(Money.mzn("-1"))
    with pytest.raises(ValidationError, match="No fee tier covers"):
        calc.calculate(Money.mzn("5"))


def test_vat_calculator_exclusive_inclusive_and_validation() -> None:
    """VatCalculator defaults to 16% MZ IVA and preserves net + tax == gross."""
    vat: TaxCalculator = VatCalculator()
    concrete = VatCalculator()
    assert concrete.rate == MOZ_STANDARD_VAT_RATE
    assert concrete.quantum == Decimal("0.01")

    added = vat.add_tax(Money.mzn("1000.00"))
    assert added.net == Money.mzn("1000.00")
    assert added.tax == Money.mzn("160.00")
    assert added.gross == Money.mzn("1160.00")

    # Repeating decimal 100.00 / 1.16 = 86.206896... -> net 86.21, tax 13.79
    extracted = vat.extract_tax(Money.mzn("100.00"))
    assert extracted.net == Money.mzn("86.21")
    assert extracted.tax == Money.mzn("13.79")
    assert extracted.net + extracted.tax == extracted.gross

    reduced = VatCalculator(rate=MOZ_REDUCED_VAT_RATE)
    assert reduced.add_tax(Money.mzn("200.00")).gross == Money.mzn("210.00")
    assert reduced.extract_tax(Money.mzn("-105.00")).net == Money.mzn("-100.00")

    for bad_rate in (Decimal("-0.01"), Decimal("1.01"), Decimal("NaN"), cast(Decimal, 0.16)):
        with pytest.raises(ConfigurationError, match="between 0 and 1"):
            VatCalculator(rate=bad_rate)
