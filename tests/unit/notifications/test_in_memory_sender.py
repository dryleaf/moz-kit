# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for NotificationMessage, DeliveryReceipt, and InMemoryMessageSender."""

from datetime import datetime

import pytest

from mozkit.core.errors import ConfigurationError, ValidationError
from mozkit.notifications import (
    DeliveryReceipt,
    DeliveryStatus,
    InMemoryMessageSender,
    Locale,
    MessageSender,
    NotificationChannel,
    NotificationMessage,
)
from mozkit.time import UTC_TZ, FixedClock


def test_notification_message_and_receipt_invariants() -> None:
    """NotificationMessage and DeliveryReceipt reject blanks/naive times and copy metadata."""
    meta = {"event": "found_item"}
    msg = NotificationMessage(
        recipient="+258841234567",
        body="O seu BI foi encontrado.",
        channel=NotificationChannel.WHATSAPP,
        subject="Aviso",
        locale=Locale.PT,
        metadata=meta,
    )
    meta["event"] = "mutated"
    assert msg.metadata == {"event": "found_item"}

    default_msg = NotificationMessage(recipient="+258841234567", body="Oi")
    assert not default_msg.metadata

    with pytest.raises(ValidationError, match="must not be blank"):
        NotificationMessage(recipient="   ", body="Hi")
    with pytest.raises(ValidationError, match="must not be blank"):
        NotificationMessage(recipient="+258841234567", body="  ")

    with pytest.raises(ValidationError, match="timezone-aware"):
        DeliveryReceipt(
            message_id="m-1",
            provider="in_memory",
            channel=NotificationChannel.SMS,
            recipient="+258841234567",
            status=DeliveryStatus.SENT,
            sent_at=datetime(2026, 12, 29, 10, 0),
        )


async def test_in_memory_sender_records_fails_next_and_resets() -> None:
    """InMemoryMessageSender records sends deterministically and supports fail_next/reset."""
    with pytest.raises(ConfigurationError, match="provider_name"):
        InMemoryMessageSender(provider_name="   ")

    clock = FixedClock(datetime(2026, 12, 29, 10, 0, tzinfo=UTC_TZ))
    sender = InMemoryMessageSender(provider_name="mock_sms", clock=clock)
    assert isinstance(sender, MessageSender)
    assert sender.provider_name == "mock_sms"

    with pytest.raises(ConfigurationError, match="failure reason"):
        sender.fail_next("   ")

    msg_1 = NotificationMessage(recipient="+258841234567", body="First", locale=Locale.EN)
    receipt_1 = await sender.send(msg_1)
    assert receipt_1.message_id == "mock_sms_msg_000001"
    assert receipt_1.status is DeliveryStatus.SENT
    assert receipt_1.sent_at == clock.now_utc()
    assert receipt_1.failure_reason is None

    sender.fail_next("gateway_timeout")
    msg_2 = NotificationMessage(recipient="+258841234567", body="Second")
    receipt_2 = await sender.send(msg_2)
    assert receipt_2.message_id == "mock_sms_msg_000002"
    assert receipt_2.status is DeliveryStatus.FAILED
    assert receipt_2.failure_reason == "gateway_timeout"

    msg_3 = NotificationMessage(recipient="+258841234567", body="Third")
    receipt_3 = await sender.send(msg_3)
    assert receipt_3.status is DeliveryStatus.SENT
    assert sender.sent_messages == (msg_1, msg_2, msg_3)
    assert sender.receipts == (receipt_1, receipt_2, receipt_3)

    sender.reset()
    _assert_empty(sender)


def _assert_empty(sender: InMemoryMessageSender) -> None:
    assert not sender.sent_messages
    assert not sender.receipts
