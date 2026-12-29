# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Immutable DTOs for payment collection, disbursement, receipts, and webhooks."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from types import MappingProxyType

from mozkit.core.errors import ValidationError
from mozkit.finance.models import Money
from mozkit.payments.constants import (
    IDEMPOTENCY_KEY_MAX_LENGTH,
    TransactionDirection,
    TransactionStatus,
)
from mozkit.telecom.models import MozPhoneNumber
from mozkit.time.timezone import is_aware

_ZERO = Decimal("0")
_EMPTY_STR_MAP: Mapping[str, str] = MappingProxyType({})
_EMPTY_OBJ_MAP: Mapping[str, object] = MappingProxyType({})

__all__ = [
    "CollectionRequest",
    "DisbursementRequest",
    "IdempotencyKey",
    "TransactionReceipt",
    "WebhookEvent",
]


def _default_str_map() -> Mapping[str, str]:
    return _EMPTY_STR_MAP


def _default_obj_map() -> Mapping[str, object]:
    return _EMPTY_OBJ_MAP


def _require_non_blank(value: str, field_name: str) -> None:
    if not value.strip():
        raise ValidationError(
            f"{field_name} must not be blank.",
            code="invalid_payment_field",
            details={"field": field_name},
        )


def _require_positive(amount: Money) -> None:
    if amount.amount <= _ZERO:
        raise ValidationError(
            "Payment amount must be strictly positive.",
            code="invalid_amount",
            details={"amount": str(amount.amount), "currency": amount.currency},
        )


def _require_aware(dt: datetime, field_name: str) -> None:
    if not is_aware(dt):
        raise ValidationError(
            f"{field_name} must be a timezone-aware datetime.",
            code="naive_datetime",
            details={"field": field_name},
        )


@dataclass(frozen=True, slots=True)
class IdempotencyKey:
    """Client-supplied idempotency key (stripped ASCII, 1-128 chars)."""

    value: str

    def __post_init__(self) -> None:
        if (
            not self.value
            or self.value != self.value.strip()
            or not self.value.isascii()
            or len(self.value) > IDEMPOTENCY_KEY_MAX_LENGTH
        ):
            raise ValidationError(
                f"IdempotencyKey must be stripped ASCII, 1-{IDEMPOTENCY_KEY_MAX_LENGTH} chars.",
                code="invalid_idempotency_key",
                details={"value": self.value},
            )


@dataclass(frozen=True, slots=True)
class CollectionRequest:
    """Request to collect funds from a payer mobile/phone number (C2B)."""

    idempotency_key: IdempotencyKey
    amount: Money
    payer_phone: MozPhoneNumber
    reference: str
    description: str = ""
    metadata: Mapping[str, str] = field(default_factory=_default_str_map)

    def __post_init__(self) -> None:
        _require_positive(self.amount)
        _require_non_blank(self.reference, "reference")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class DisbursementRequest:
    """Request to disburse funds to a recipient mobile/phone number (B2C)."""

    idempotency_key: IdempotencyKey
    amount: Money
    recipient_phone: MozPhoneNumber
    reference: str
    description: str = ""
    metadata: Mapping[str, str] = field(default_factory=_default_str_map)

    def __post_init__(self) -> None:
        _require_positive(self.amount)
        _require_non_blank(self.reference, "reference")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class TransactionReceipt:  # pylint: disable=too-many-instance-attributes
    """Immutable receipt representing a recorded payment transaction."""

    transaction_id: str
    provider: str
    direction: TransactionDirection
    status: TransactionStatus
    amount: Money
    reference: str
    idempotency_key: IdempotencyKey
    created_at: datetime
    updated_at: datetime
    provider_reference: str | None = None
    failure_code: str | None = None
    failure_reason: str | None = None
    metadata: Mapping[str, str] = field(default_factory=_default_str_map)

    def __post_init__(self) -> None:
        _require_non_blank(self.transaction_id, "transaction_id")
        _require_non_blank(self.provider, "provider")
        _require_positive(self.amount)
        _require_non_blank(self.reference, "reference")
        _require_aware(self.created_at, "created_at")
        _require_aware(self.updated_at, "updated_at")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class WebhookEvent:
    """Normalized webhook notification parsed from a payment provider callback."""

    event_id: str
    provider: str
    event_type: str
    occurred_at: datetime
    transaction_id: str | None = None
    status: TransactionStatus | None = None
    payload: Mapping[str, object] = field(default_factory=_default_obj_map)

    def __post_init__(self) -> None:
        _require_non_blank(self.event_id, "event_id")
        _require_non_blank(self.provider, "provider")
        _require_non_blank(self.event_type, "event_type")
        _require_aware(self.occurred_at, "occurred_at")
        object.__setattr__(self, "payload", MappingProxyType(dict(self.payload)))
