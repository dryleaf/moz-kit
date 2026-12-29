# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Service port protocols for notifications, OTPs, and localized templates."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import timedelta
from typing import Protocol, runtime_checkable

from mozkit.notifications.constants import (
    DEFAULT_MAX_OTP_ATTEMPTS,
    DEFAULT_OTP_LENGTH,
    Locale,
)
from mozkit.notifications.models import (
    DeliveryReceipt,
    IssuedOtp,
    NotificationMessage,
    OtpChallenge,
    OtpVerificationResult,
)

__all__ = ["MessageSender", "OtpGenerator", "OtpVerifier", "TemplateRenderer"]


@runtime_checkable
class MessageSender(Protocol):
    """Send outbound notifications via SMS, WhatsApp, email, or push."""

    async def send(self, message: NotificationMessage) -> DeliveryReceipt:
        """Deliver ``message`` and return its ``DeliveryReceipt``."""
        ...


@runtime_checkable
class OtpGenerator(Protocol):
    """Generate numeric one-time passcodes."""

    def generate(self, *, length: int = DEFAULT_OTP_LENGTH) -> str:
        """Generate a numeric OTP string of ``length`` digits."""
        ...


@runtime_checkable
class OtpVerifier(Protocol):
    """Create and verify salted/hashed OTP challenges."""

    def create_challenge(
        self,
        *,
        recipient: str,
        ttl: timedelta,
        length: int = DEFAULT_OTP_LENGTH,
        max_attempts: int = DEFAULT_MAX_OTP_ATTEMPTS,
    ) -> IssuedOtp:
        """Create a new OTP challenge and return the one-time code alongside it."""
        ...

    def verify(
        self,
        challenge: OtpChallenge,
        candidate: str,
    ) -> OtpVerificationResult:
        """Verify ``candidate`` against ``challenge`` and return an updated challenge."""
        ...


@runtime_checkable
class TemplateRenderer(Protocol):
    """Render localized notification message templates."""

    def render(
        self,
        template_id: str,
        *,
        locale: str = Locale.PT,
        context: Mapping[str, object] | None = None,
    ) -> str:
        """Render ``template_id`` for ``locale`` using ``context``."""
        ...
