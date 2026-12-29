# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Exact Decimal value objects for Mozambican financial calculations."""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import ClassVar

from mozkit.core.errors import ConfigurationError, ValidationError
from mozkit.finance.constants import DEFAULT_CURRENCY, DEFAULT_QUANTUM

_CURRENCY_RE = re.compile(r"^[A-Z]{3}$", re.ASCII)
_ZERO = Decimal("0")
_ONE = Decimal("1")

__all__ = [
    "CurrencyMismatchError",
    "FeeTier",
    "Money",
    "TaxBreakdown",
]


class CurrencyMismatchError(ValidationError):
    """Raised when combining or comparing Money values with different currencies."""

    default_code: ClassVar[str] = "currency_mismatch"

    def __init__(self, left_currency: str, right_currency: str) -> None:
        super().__init__(
            f"Currency mismatch: {left_currency} vs {right_currency}.",
            details={"left_currency": left_currency, "right_currency": right_currency},
        )


def _validate_currency(currency: str) -> str:
    normalized = currency.strip().upper()
    if not _CURRENCY_RE.fullmatch(normalized):
        raise ValidationError(
            f"Currency must be a 3-letter ISO 4217 code: {currency!r}.",
            code="invalid_currency",
            details={"currency": currency},
        )
    return normalized


def _parse_decimal(value: object, *, field_name: str = "amount") -> Decimal:
    if isinstance(value, bool):
        raise ValidationError(
            f"{field_name} must be Decimal, int, or str (not bool).",
            code="invalid_money_amount",
            details={"field": field_name, "type": type(value).__name__},
        )
    if isinstance(value, Decimal):
        return value
    if isinstance(value, int):
        return Decimal(value)
    if isinstance(value, str):
        try:
            return Decimal(value.strip())
        except InvalidOperation as exc:
            raise ValidationError(
                f"Invalid decimal string for {field_name}: {value!r}.",
                code="invalid_money_amount",
                details={"field": field_name, "value": value},
            ) from exc
    raise ValidationError(
        f"{field_name} must be Decimal, int, or str (got {type(value).__name__}).",
        code="invalid_money_amount",
        details={"field": field_name, "type": type(value).__name__},
    )


def _is_finite_decimal(value: object) -> bool:
    return isinstance(value, Decimal) and value.is_finite()


def _require_non_negative_decimal(value: object, field_name: str) -> None:
    if not isinstance(value, Decimal) or not value.is_finite() or value < _ZERO:
        raise ConfigurationError(
            f"{field_name} must be a finite non-negative Decimal.",
            code="invalid_fee_tier",
            details={"field": field_name, "value": repr(value)},
        )


def _parse_factor(factor: object) -> Decimal:
    if isinstance(factor, bool) or not isinstance(factor, (Decimal, int)):
        raise ValidationError(
            "factor must be Decimal or int (float and bool are not allowed).",
            code="invalid_money_factor",
            details={"type": type(factor).__name__},
        )
    dec_factor = Decimal(factor) if isinstance(factor, int) else factor
    if not dec_factor.is_finite():
        raise ValidationError(
            "factor must be finite.",
            code="invalid_money_factor",
            details={"factor": repr(factor)},
        )
    return dec_factor


@dataclass(frozen=True, slots=True)
class Money:
    """Immutable monetary amount backed strictly by a finite ``Decimal``."""

    amount: Decimal
    currency: str = DEFAULT_CURRENCY

    def __post_init__(self) -> None:
        if not _is_finite_decimal(self.amount):
            raise ValidationError(
                "Money.amount must be a finite Decimal (float is not allowed).",
                code="invalid_money_amount",
                details={"value": repr(self.amount)},
            )
        object.__setattr__(self, "currency", _validate_currency(self.currency))

    @staticmethod
    def of(amount: Decimal | int | str, currency: str = DEFAULT_CURRENCY) -> Money:
        """Construct ``Money`` from ``Decimal``, ``int``, or ``str`` (never ``float``/``bool``)."""
        return Money(amount=_parse_decimal(amount), currency=currency)

    @staticmethod
    def mzn(amount: Decimal | int | str) -> Money:
        """Construct MZN ``Money`` from ``Decimal``, ``int``, or ``str``."""
        return Money.of(amount, DEFAULT_CURRENCY)

    def _require_same_currency(self, other: Money) -> None:
        if self.currency != other.currency:
            raise CurrencyMismatchError(self.currency, other.currency)

    def __add__(self, other: Money) -> Money:
        self._require_same_currency(other)
        return Money(amount=self.amount + other.amount, currency=self.currency)

    def __sub__(self, other: Money) -> Money:
        self._require_same_currency(other)
        return Money(amount=self.amount - other.amount, currency=self.currency)

    def __neg__(self) -> Money:
        return Money(amount=-self.amount, currency=self.currency)

    def __lt__(self, other: Money) -> bool:
        self._require_same_currency(other)
        return self.amount < other.amount

    def __le__(self, other: Money) -> bool:
        self._require_same_currency(other)
        return self.amount <= other.amount

    def __gt__(self, other: Money) -> bool:
        self._require_same_currency(other)
        return self.amount > other.amount

    def __ge__(self, other: Money) -> bool:
        self._require_same_currency(other)
        return self.amount >= other.amount

    def quantize(
        self,
        quantum: Decimal = DEFAULT_QUANTUM,
        *,
        rounding: str = ROUND_HALF_UP,
    ) -> Money:
        """Return a new ``Money`` rounded to ``quantum``."""
        if not _is_finite_decimal(quantum) or quantum <= _ZERO:
            raise ConfigurationError(
                "quantum must be a finite positive Decimal.",
                code="invalid_quantum",
                details={"quantum": repr(quantum)},
            )
        return Money(
            amount=self.amount.quantize(quantum, rounding=rounding), currency=self.currency
        )

    def multiply(
        self,
        factor: Decimal | int,
        *,
        quantum: Decimal | None = None,
        rounding: str = ROUND_HALF_UP,
    ) -> Money:
        """Multiply by a ``Decimal`` or ``int`` factor (never ``float``/``bool``)."""
        dec_factor = _parse_factor(factor)
        result = Money(amount=self.amount * dec_factor, currency=self.currency)
        if quantum is not None:
            return result.quantize(quantum, rounding=rounding)
        return result


@dataclass(frozen=True, slots=True)
class FeeTier:
    """Inclusive monetary range and fee formula used by ``TieredFeeCalculator``."""

    min_amount: Decimal
    max_amount: Decimal | None
    flat_fee: Decimal = _ZERO
    percentage_rate: Decimal = _ZERO
    min_fee: Decimal | None = None
    max_fee: Decimal | None = None

    def __post_init__(self) -> None:
        _require_non_negative_decimal(self.min_amount, "min_amount")
        _require_non_negative_decimal(self.flat_fee, "flat_fee")
        _require_non_negative_decimal(self.percentage_rate, "percentage_rate")
        if self.max_amount is not None:
            _require_non_negative_decimal(self.max_amount, "max_amount")
            if self.max_amount < self.min_amount:
                raise ConfigurationError(
                    "max_amount must be greater than or equal to min_amount.",
                    code="invalid_fee_tier",
                    details={
                        "min_amount": str(self.min_amount),
                        "max_amount": str(self.max_amount),
                    },
                )
        if self.min_fee is not None:
            _require_non_negative_decimal(self.min_fee, "min_fee")
        if self.max_fee is not None:
            _require_non_negative_decimal(self.max_fee, "max_fee")
            if self.min_fee is not None and self.max_fee < self.min_fee:
                raise ConfigurationError(
                    "max_fee must be greater than or equal to min_fee.",
                    code="invalid_fee_tier",
                    details={"min_fee": str(self.min_fee), "max_fee": str(self.max_fee)},
                )


@dataclass(frozen=True, slots=True)
class TaxBreakdown:
    """Immutable net/tax/gross decomposition guaranteeing ``net + tax == gross``."""

    net: Money
    tax: Money
    gross: Money
    rate: Decimal

    def __post_init__(self) -> None:
        if self.net.currency != self.tax.currency:
            raise CurrencyMismatchError(self.net.currency, self.tax.currency)
        if self.net.currency != self.gross.currency:
            raise CurrencyMismatchError(self.net.currency, self.gross.currency)
        if not _is_finite_decimal(self.rate) or self.rate < _ZERO or self.rate > _ONE:
            raise ConfigurationError(
                "Tax rate must be a finite Decimal between 0 and 1.",
                code="invalid_tax_rate",
                details={"rate": repr(self.rate)},
            )
        if self.net + self.tax != self.gross:
            raise ValidationError(
                "TaxBreakdown invariant violated: net + tax must equal gross.",
                code="invalid_tax_breakdown",
                details={
                    "net": str(self.net.amount),
                    "tax": str(self.tax.amount),
                    "gross": str(self.gross.amount),
                },
            )
