# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.payments DTOs and InMemoryPaymentProvider."""

from datetime import datetime, timedelta

import pytest

from mozkit.core.errors import (
    ConfigurationError,
    DuplicateTransactionError,
    ProviderError,
    ValidationError,
)
from mozkit.finance import Money
from mozkit.payments import (
    IDEMPOTENCY_KEY_MAX_LENGTH,
    CollectionRequest,
    DisbursementRequest,
    IdempotencyKey,
    InMemoryPaymentProvider,
    PaymentProvider,
    TransactionDirection,
    TransactionReceipt,
    TransactionStatus,
    WebhookEvent,
)
from mozkit.telecom import MozPhoneParser
from mozkit.time import UTC_TZ, FixedClock


def test_payment_dto_invariants() -> None:
    """Payment DTOs enforce ASCII idempotency keys, positive amounts, and aware times."""
    phone = MozPhoneParser().parse("841234567")
    key = IdempotencyKey("idem-001")
    aware = datetime(2026, 12, 29, 10, 0, tzinfo=UTC_TZ)
    naive = datetime(2026, 12, 29, 10, 0)

    for bad_key in ("", " spaced", "clé-não-ascii", "x" * (IDEMPOTENCY_KEY_MAX_LENGTH + 1)):
        with pytest.raises(ValidationError, match="IdempotencyKey"):
            IdempotencyKey(bad_key)

    with pytest.raises(ValidationError, match="strictly positive"):
        CollectionRequest(key, Money.mzn("0"), phone, "REF-1")
    with pytest.raises(ValidationError, match="must not be blank"):
        CollectionRequest(key, Money.mzn("10"), phone, "   ")
    with pytest.raises(ValidationError, match="strictly positive"):
        DisbursementRequest(key, Money.mzn("-5"), phone, "REF-2")
    with pytest.raises(ValidationError, match="timezone-aware"):
        TransactionReceipt(
            transaction_id="tx-1",
            provider="in_memory",
            direction=TransactionDirection.COLLECTION,
            status=TransactionStatus.PENDING,
            amount=Money.mzn("10"),
            reference="REF-1",
            idempotency_key=key,
            created_at=naive,
            updated_at=aware,
        )

    payload: dict[str, object] = {"k": "v"}
    event = WebhookEvent(
        event_id="ev-1",
        provider="in_memory",
        event_type="payment.succeeded",
        occurred_at=aware,
        transaction_id="tx-1",
        status=TransactionStatus.SUCCEEDED,
        payload=payload,
    )
    payload["k"] = "mutated"
    assert event.payload == {"k": "v"}

    with pytest.raises(ValidationError, match="timezone-aware"):
        WebhookEvent(event_id="ev-2", provider="in_memory", event_type="x", occurred_at=naive)


async def test_in_memory_provider_flow_idempotency_and_transitions() -> None:
    """InMemoryPaymentProvider enforces idempotency, transitions status, and resets cleanly."""
    with pytest.raises(ConfigurationError, match="provider_name"):
        InMemoryPaymentProvider(provider_name="   ")

    clock = FixedClock(datetime(2026, 12, 29, 10, 0, tzinfo=UTC_TZ))
    provider = InMemoryPaymentProvider(
        provider_name="mock_mpesa",
        clock=clock,
        default_status=TransactionStatus.PENDING,
    )
    assert isinstance(provider, PaymentProvider)
    assert provider.provider_name == "mock_mpesa"

    phone = MozPhoneParser().parse("841234567")
    col_key = IdempotencyKey("col-1")
    col_req = CollectionRequest(col_key, Money.mzn("250.00"), phone, "ORDER-1")

    first = await provider.collect(col_req)
    replay = await provider.collect(col_req)
    assert first.transaction_id == "mock_mpesa_tx_000001"
    assert replay == first
    assert first.direction is TransactionDirection.COLLECTION
    assert first.status is TransactionStatus.PENDING

    conflict = CollectionRequest(col_key, Money.mzn("300.00"), phone, "ORDER-1")
    with pytest.raises(DuplicateTransactionError, match="reused with different") as exc_info:
        await provider.collect(conflict)
    assert exc_info.value.idempotency_key == "col-1"

    disb_req = DisbursementRequest(IdempotencyKey("disb-1"), Money.mzn("100.00"), phone, "PAY-1")
    disb = await provider.disburse(disb_req)
    assert disb.direction is TransactionDirection.DISBURSEMENT
    assert disb.transaction_id == "mock_mpesa_tx_000002"

    assert await provider.get_transaction(first.transaction_id) == first
    assert await provider.get_transaction("missing") is None
    assert await provider.get_by_idempotency_key(col_key) == first
    assert await provider.get_by_idempotency_key(IdempotencyKey("unknown")) is None

    clock.advance(timedelta(minutes=5))
    updated = provider.transition_status(
        first.transaction_id,
        TransactionStatus.FAILED,
        failure_code="insufficient_funds",
        failure_reason="Balance too low.",
    )
    assert updated.status is TransactionStatus.FAILED
    assert updated.failure_code == "insufficient_funds"
    assert updated.updated_at > updated.created_at
    assert len(provider.list_transactions()) == 2

    with pytest.raises(ProviderError, match="not found"):
        provider.transition_status("missing", TransactionStatus.SUCCEEDED)

    provider.reset()
    assert not provider.list_transactions()
    assert await provider.get_transaction(first.transaction_id) is None
