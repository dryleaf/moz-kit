# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.finance.formatters."""

import pytest

from mozkit.core.errors import ConfigurationError
from mozkit.finance import Money, MoneyFormatStyle, MoneyFormatter, MznDisplayFormatter


def test_mzn_display_formatter_pt_and_iso_styles() -> None:
    """MznDisplayFormatter supports MoneyFormatStyle members and plain string values."""
    formatter: MoneyFormatter = MznDisplayFormatter()

    assert formatter.format(Money.mzn("1250")) == "1 250,00 MT"
    assert formatter.format(Money.mzn("1250"), style=MoneyFormatStyle.PT) == "1 250,00 MT"
    assert formatter.format(Money.mzn("1250"), style=MoneyFormatStyle.DEFAULT) == "1 250,00 MT"
    assert formatter.format(Money.mzn("1250"), style="pt") == "1 250,00 MT"
    assert formatter.format(Money.mzn("1250"), style=MoneyFormatStyle.ISO) == "MZN 1,250.00"
    assert formatter.format(Money.mzn("1250"), style="iso") == "MZN 1,250.00"

    assert formatter.format(Money.mzn("0")) == "0,00 MT"
    assert formatter.format(Money.mzn("-0.001")) == "0,00 MT"
    assert formatter.format(Money.mzn("-1250.5")) == "-1 250,50 MT"
    assert formatter.format(Money.mzn("-1250.5"), style=MoneyFormatStyle.ISO) == "-MZN 1,250.50"
    assert formatter.format(Money.mzn("1234567.89")) == "1 234 567,89 MT"

    usd = Money.of("1250", "USD")
    assert formatter.format(usd, style=MoneyFormatStyle.PT) == "1 250,00 USD"
    assert formatter.format(usd, style=MoneyFormatStyle.ISO) == "USD 1,250.00"


def test_mzn_display_formatter_rejects_unknown_style() -> None:
    """Unknown format styles raise ConfigurationError."""
    formatter = MznDisplayFormatter()
    with pytest.raises(ConfigurationError, match="Unsupported format style"):
        formatter.format(Money.mzn("10"), style="compact")
