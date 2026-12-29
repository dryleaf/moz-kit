# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Deterministic in-memory PaymentProvider implementation for local dev and tests."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace

from mozkit.core.errors import ConfigurationError, DuplicateTransactionError, ProviderError
from mozkit.finance.models import Money
from mozkit.payments.constants import TransactionDirection, TransactionStatus
from mozkit.payments.models import (
    CollectionRequest,
    DisbursementRequest,
    IdempotencyKey,
    TransactionReceipt,
)
from mozkit.telecom.models import MozPhoneNumber
from mozkit.time.clock import SystemClock
from mozkit.time.protocols import Clock

_Fingerprint = tuple[TransactionDirection, Money, MozPhoneNumber, str]

__all__ = ["InMemoryPaymentProvider"]


class InMemoryPaymentProvider:
    """In-memory ``PaymentProvider`` test double with idempotency enforcement."""

    def __init__(
        self,
        *,
        provider_name: str = "in_memory",
        clock: Clock | None = None,
        default_status: TransactionStatus = TransactionStatus.SUCCEEDED,
    ) -> None:
        if not provider_name.strip():
            raise ConfigurationError(
                "provider_name must not be blank.",
                code="invalid_provider_name",
                details={"provider": provider_name},
            )
        self._provider_name = provider_name
        self._clock: Clock = clock or SystemClock()
        self._default_status = default_status
        self._seq = 0
        self._by_id: dict[str, TransactionReceipt] = {}
        self._by_key: dict[str, str] = {}
        self._fingerprints: dict[str, _Fingerprint] = {}

    @property
    def provider_name(self) -> str:
        """Return the configured provider identifier."""
        return self._provider_name

    def _record(  # pylint: disable=too-many-arguments
        self,
        *,
        direction: TransactionDirection,
        idempotency_key: IdempotencyKey,
        amount: Money,
        phone: MozPhoneNumber,
        reference: str,
        metadata: Mapping[str, str],
    ) -> TransactionReceipt:
        fingerprint: _Fingerprint = (direction, amount, phone, reference)
        existing_id = self._by_key.get(idempotency_key.value)
        if existing_id is not None:
            if self._fingerprints[idempotency_key.value] != fingerprint:
                raise DuplicateTransactionError(
                    f"Idempotency key {idempotency_key.value!r} reused with different parameters.",
                    provider=self._provider_name,
                    idempotency_key=idempotency_key.value,
                    details={"existing_transaction_id": existing_id},
                )
            return self._by_id[existing_id]

        self._seq += 1
        tx_id = f"{self._provider_name}_tx_{self._seq:06d}"
        now = self._clock.now_utc()
        receipt = TransactionReceipt(
            transaction_id=tx_id,
            provider=self._provider_name,
            direction=direction,
            status=self._default_status,
            amount=amount,
            reference=reference,
            idempotency_key=idempotency_key,
            created_at=now,
            updated_at=now,
            provider_reference=tx_id,
            metadata=metadata,
        )
        self._by_id[tx_id] = receipt
        self._by_key[idempotency_key.value] = tx_id
        self._fingerprints[idempotency_key.value] = fingerprint
        return receipt

    async def collect(self, request: CollectionRequest) -> TransactionReceipt:
        """Record or idempotently replay a C2B collection request."""
        return self._record(
            direction=TransactionDirection.COLLECTION,
            idempotency_key=request.idempotency_key,
            amount=request.amount,
            phone=request.payer_phone,
            reference=request.reference,
            metadata=request.metadata,
        )

    async def disburse(self, request: DisbursementRequest) -> TransactionReceipt:
        """Record or idempotently replay a B2C disbursement request."""
        return self._record(
            direction=TransactionDirection.DISBURSEMENT,
            idempotency_key=request.idempotency_key,
            amount=request.amount,
            phone=request.recipient_phone,
            reference=request.reference,
            metadata=request.metadata,
        )

    async def get_transaction(self, transaction_id: str) -> TransactionReceipt | None:
        """Look up a recorded transaction by ID."""
        return self._by_id.get(transaction_id)

    async def get_by_idempotency_key(
        self,
        idempotency_key: IdempotencyKey,
    ) -> TransactionReceipt | None:
        """Look up a recorded transaction by idempotency key."""
        tx_id = self._by_key.get(idempotency_key.value)
        if tx_id is None:
            return None
        return self._by_id[tx_id]

    def transition_status(
        self,
        transaction_id: str,
        status: TransactionStatus,
        *,
        failure_code: str | None = None,
        failure_reason: str | None = None,
    ) -> TransactionReceipt:
        """Update a stored transaction's lifecycle status using the injected clock."""
        existing = self._by_id.get(transaction_id)
        if existing is None:
            raise ProviderError(
                f"Transaction {transaction_id!r} not found.",
                code="transaction_not_found",
                provider=self._provider_name,
                details={"transaction_id": transaction_id},
            )
        updated = replace(
            existing,
            status=status,
            updated_at=self._clock.now_utc(),
            failure_code=failure_code,
            failure_reason=failure_reason,
        )
        self._by_id[transaction_id] = updated
        return updated

    def list_transactions(self) -> tuple[TransactionReceipt, ...]:
        """Return all recorded transaction receipts in insertion order."""
        return tuple(self._by_id.values())

    def reset(self) -> None:
        """Clear all stored transactions and reset the sequence counter."""
        self._seq = 0
        self._by_id.clear()
        self._by_key.clear()
        self._fingerprints.clear()
