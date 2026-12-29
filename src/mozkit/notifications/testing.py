# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Deterministic in-memory MessageSender implementation for local dev and tests."""

# pylint: disable=duplicate-code

from __future__ import annotations

from mozkit.core.errors import ConfigurationError
from mozkit.notifications.constants import DeliveryStatus
from mozkit.notifications.models import DeliveryReceipt, NotificationMessage
from mozkit.time.clock import SystemClock
from mozkit.time.protocols import Clock

__all__ = ["InMemoryMessageSender"]


class InMemoryMessageSender:
    """In-memory ``MessageSender`` test double recording outbound messages and receipts."""

    def __init__(
        self,
        *,
        provider_name: str = "in_memory",
        clock: Clock | None = None,
        default_status: DeliveryStatus = DeliveryStatus.SENT,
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
        self._next_failure: str | None = None
        self._messages: list[NotificationMessage] = []
        self._receipts: list[DeliveryReceipt] = []

    @property
    def provider_name(self) -> str:
        """Return the configured provider identifier."""
        return self._provider_name

    @property
    def sent_messages(self) -> tuple[NotificationMessage, ...]:
        """Return all recorded outbound messages in order."""
        return tuple(self._messages)

    @property
    def receipts(self) -> tuple[DeliveryReceipt, ...]:
        """Return all generated delivery receipts in order."""
        return tuple(self._receipts)

    def fail_next(self, reason: str) -> None:
        """Force the next ``send()`` call to record a ``FAILED`` receipt."""
        if not reason.strip():
            raise ConfigurationError(
                "failure reason must not be blank.",
                code="invalid_failure_reason",
            )
        self._next_failure = reason

    async def send(self, message: NotificationMessage) -> DeliveryReceipt:
        """Record ``message`` and return a deterministic ``DeliveryReceipt``."""
        self._seq += 1
        message_id = f"{self._provider_name}_msg_{self._seq:06d}"

        if self._next_failure is not None:
            status = DeliveryStatus.FAILED
            failure_reason: str | None = self._next_failure
            self._next_failure = None
        else:
            status = self._default_status
            failure_reason = None

        receipt = DeliveryReceipt(
            message_id=message_id,
            provider=self._provider_name,
            channel=message.channel,
            recipient=message.recipient,
            status=status,
            sent_at=self._clock.now_utc(),
            failure_reason=failure_reason,
        )
        self._messages.append(message)
        self._receipts.append(receipt)
        return receipt

    def reset(self) -> None:
        """Clear recorded messages, receipts, counter, and pending failure state."""
        self._seq = 0
        self._next_failure = None
        self._messages.clear()
        self._receipts.clear()
