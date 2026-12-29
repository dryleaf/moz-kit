# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Public constants and enumerations for notification and OTP contracts."""

from __future__ import annotations

from enum import StrEnum

MIN_OTP_LENGTH = 4
MAX_OTP_LENGTH = 12
DEFAULT_OTP_LENGTH = 6
DEFAULT_MAX_OTP_ATTEMPTS = 5


class NotificationChannel(StrEnum):
    """Supported notification delivery channels."""

    SMS = "sms"
    WHATSAPP = "whatsapp"
    EMAIL = "email"
    PUSH = "push"


class DeliveryStatus(StrEnum):
    """Delivery state reported by a ``MessageSender``."""

    QUEUED = "queued"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"


class Locale(StrEnum):
    """Supported notification locales (Portuguese and English)."""

    PT = "pt"
    EN = "en"


class OtpVerificationReason(StrEnum):
    """Outcome reason returned by ``OtpVerifier.verify``."""

    OK = "ok"
    INVALID_CODE = "invalid_code"
    EXPIRED = "expired"
    MAX_ATTEMPTS_EXCEEDED = "max_attempts_exceeded"


__all__ = [
    "DEFAULT_MAX_OTP_ATTEMPTS",
    "DEFAULT_OTP_LENGTH",
    "MAX_OTP_LENGTH",
    "MIN_OTP_LENGTH",
    "DeliveryStatus",
    "Locale",
    "NotificationChannel",
    "OtpVerificationReason",
]
