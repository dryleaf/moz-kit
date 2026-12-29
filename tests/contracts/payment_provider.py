# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Reusable contract compliance suite for PaymentProvider implementations."""

from __future__ import annotations

import pytest

from mozkit.core.errors import DuplicateTransactionError
from mozkit.finance import Money
from mozkit.payments import (
    CollectionRequest,
    DisbursementRequest,
    IdempotencyKey,
    PaymentProvider,
    TransactionDirection,
    TransactionStatus,
)
from mozkit.telecom import MozPhoneParser
from mozkit.time import is_aware

__all__ = ["assert_payment_provider_contract"]


async def assert_payment_provider_contract(provider: PaymentProvider) -> None:
    """Assert that ``provider`` satisfies the full ``PaymentProvider`` contract."""
    assert isinstance(provider, PaymentProvider)
    assert provider.provider_name.strip()

    phone = MozPhoneParser().parse("841234567")

    # Collection creation, receipt integrity, idempotent replay, and conflict detection.
    col_key = IdempotencyKey("contract-col-001")
    col_req = CollectionRequest(col_key, Money.mzn("150.00"), phone, "CONTRACT-COL")
    col_receipt = await provider.collect(col_req)
    assert col_receipt.transaction_id.strip()
    assert col_receipt.direction is TransactionDirection.COLLECTION
    assert isinstance(col_receipt.status, TransactionStatus)
    assert col_receipt.amount == col_req.amount
    assert col_receipt.reference == col_req.reference
    assert col_receipt.idempotency_key == col_key
    assert is_aware(col_receipt.created_at)
    assert is_aware(col_receipt.updated_at)

    col_replay = await provider.collect(col_req)
    assert col_replay.transaction_id == col_receipt.transaction_id

    col_conflict = CollectionRequest(col_key, Money.mzn("200.00"), phone, "CONTRACT-COL")
    with pytest.raises(DuplicateTransactionError, match=r".+"):
        await provider.collect(col_conflict)

    # Disbursement creation, receipt integrity, idempotent replay, and conflict detection.
    disb_key = IdempotencyKey("contract-disb-001")
    disb_req = DisbursementRequest(disb_key, Money.mzn("75.00"), phone, "CONTRACT-DISB")
    disb_receipt = await provider.disburse(disb_req)
    assert disb_receipt.transaction_id.strip()
    assert disb_receipt.transaction_id != col_receipt.transaction_id
    assert disb_receipt.direction is TransactionDirection.DISBURSEMENT
    assert isinstance(disb_receipt.status, TransactionStatus)
    assert disb_receipt.amount == disb_req.amount
    assert disb_receipt.reference == disb_req.reference
    assert disb_receipt.idempotency_key == disb_key
    assert is_aware(disb_receipt.created_at)
    assert is_aware(disb_receipt.updated_at)

    disb_replay = await provider.disburse(disb_req)
    assert disb_replay.transaction_id == disb_receipt.transaction_id

    disb_conflict = DisbursementRequest(disb_key, Money.mzn("90.00"), phone, "CONTRACT-DISB")
    with pytest.raises(DuplicateTransactionError, match=r".+"):
        await provider.disburse(disb_conflict)

    # Query lookups by transaction ID and idempotency key.
    fetched_by_id = await provider.get_transaction(col_receipt.transaction_id)
    assert fetched_by_id is not None
    assert fetched_by_id.transaction_id == col_receipt.transaction_id
    assert await provider.get_transaction("nonexistent-contract-tx-id") is None

    fetched_by_key = await provider.get_by_idempotency_key(disb_key)
    assert fetched_by_key is not None
    assert fetched_by_key.transaction_id == disb_receipt.transaction_id
    assert await provider.get_by_idempotency_key(IdempotencyKey("nonexistent-contract-key")) is None
