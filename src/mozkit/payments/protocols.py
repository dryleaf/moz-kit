# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Service port protocols for payment providers and webhook verification."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Protocol, runtime_checkable

from mozkit.payments.models import (
    CollectionRequest,
    DisbursementRequest,
    IdempotencyKey,
    TransactionReceipt,
    WebhookEvent,
)

__all__ = [
    "CollectionPort",
    "DisbursementPort",
    "PaymentProvider",
    "TransactionQueryPort",
    "WebhookVerifier",
]


@runtime_checkable
class CollectionPort(Protocol):
    """Initiate customer-to-business (C2B) payment collections."""

    async def collect(self, request: CollectionRequest) -> TransactionReceipt:
        """Initiate a collection request and return its receipt."""
        ...


@runtime_checkable
class DisbursementPort(Protocol):
    """Initiate business-to-customer (B2C) payment disbursements."""

    async def disburse(self, request: DisbursementRequest) -> TransactionReceipt:
        """Initiate a disbursement request and return its receipt."""
        ...


@runtime_checkable
class TransactionQueryPort(Protocol):
    """Query recorded payment transactions by ID or idempotency key."""

    async def get_transaction(self, transaction_id: str) -> TransactionReceipt | None:
        """Return the receipt for ``transaction_id``, or ``None`` if not found."""
        ...

    async def get_by_idempotency_key(
        self,
        idempotency_key: IdempotencyKey,
    ) -> TransactionReceipt | None:
        """Return the receipt for ``idempotency_key``, or ``None`` if not found."""
        ...


@runtime_checkable
class PaymentProvider(CollectionPort, DisbursementPort, TransactionQueryPort, Protocol):
    """Composite protocol for a full-featured payment provider adapter."""

    @property
    def provider_name(self) -> str:
        """Return the stable provider identifier (e.g. ``'mpesa'``, ``'in_memory'``)."""
        ...


@runtime_checkable
class WebhookVerifier(Protocol):
    """Authenticate and parse raw inbound webhook payloads from a payment provider."""

    def verify_and_parse(
        self,
        *,
        payload: bytes,
        headers: Mapping[str, str],
    ) -> WebhookEvent:
        """Verify signature headers and parse ``payload`` into a ``WebhookEvent``."""
        ...
