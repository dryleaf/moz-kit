# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Reusable contract compliance suite for MessageSender implementations."""

from __future__ import annotations

import pytest

from mozkit.core.errors import ValidationError
from mozkit.notifications import (
    DeliveryStatus,
    Locale,
    MessageSender,
    NotificationChannel,
    NotificationMessage,
)
from mozkit.time import is_aware

__all__ = ["assert_message_sender_contract"]


async def assert_message_sender_contract(sender: MessageSender) -> None:
    """Assert that ``sender`` satisfies the full ``MessageSender`` contract."""
    assert isinstance(sender, MessageSender)

    pt_msg = NotificationMessage(
        recipient="+258841234567",
        body="O seu documento foi encontrado.",
        channel=NotificationChannel.SMS,
        locale=Locale.PT,
    )
    en_msg = NotificationMessage(
        recipient="+258841234567",
        body="Your document has been found.",
        channel=NotificationChannel.SMS,
        locale=Locale.EN,
    )

    pt_receipt = await sender.send(pt_msg)
    en_receipt = await sender.send(en_msg)

    for msg, receipt in ((pt_msg, pt_receipt), (en_msg, en_receipt)):
        assert receipt.message_id.strip()
        assert receipt.provider.strip()
        assert receipt.channel is msg.channel
        assert receipt.recipient == msg.recipient
        assert isinstance(receipt.status, DeliveryStatus)
        assert is_aware(receipt.sent_at)

    assert pt_receipt.message_id != en_receipt.message_id

    with pytest.raises(ValidationError, match="must not be blank"):
        NotificationMessage(recipient="   ", body="Invalid")
    with pytest.raises(ValidationError, match="must not be blank"):
        NotificationMessage(recipient="+258841234567", body="   ")
