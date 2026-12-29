# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Immutable DTOs for notification delivery and hashed OTP challenges."""

# pylint: disable=duplicate-code

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType

from mozkit.core.errors import ValidationError
from mozkit.notifications.constants import (
    DEFAULT_MAX_OTP_ATTEMPTS,
    DeliveryStatus,
    Locale,
    NotificationChannel,
    OtpVerificationReason,
)
from mozkit.time.timezone import is_aware

_EMPTY_STR_MAP: Mapping[str, str] = MappingProxyType({})

__all__ = [
    "DeliveryReceipt",
    "IssuedOtp",
    "NotificationMessage",
    "OtpChallenge",
    "OtpVerificationResult",
]


def _default_str_map() -> Mapping[str, str]:
    return _EMPTY_STR_MAP


def _require_non_blank(value: str, field_name: str) -> None:
    if not value.strip():
        raise ValidationError(
            f"{field_name} must not be blank.",
            code="invalid_notification_field",
            details={"field": field_name},
        )


def _require_aware(dt: datetime, field_name: str) -> None:
    if not is_aware(dt):
        raise ValidationError(
            f"{field_name} must be a timezone-aware datetime.",
            code="naive_datetime",
            details={"field": field_name},
        )


@dataclass(frozen=True, slots=True)
class NotificationMessage:
    """Outbound notification message payload."""

    recipient: str
    body: str
    channel: NotificationChannel = NotificationChannel.SMS
    subject: str | None = None
    locale: Locale = Locale.PT
    metadata: Mapping[str, str] = field(default_factory=_default_str_map)

    def __post_init__(self) -> None:
        _require_non_blank(self.recipient, "recipient")
        _require_non_blank(self.body, "body")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class DeliveryReceipt:
    """Immutable receipt returned by a ``MessageSender``."""

    message_id: str
    provider: str
    channel: NotificationChannel
    recipient: str
    status: DeliveryStatus
    sent_at: datetime
    failure_reason: str | None = None

    def __post_init__(self) -> None:
        _require_non_blank(self.message_id, "message_id")
        _require_non_blank(self.provider, "provider")
        _require_non_blank(self.recipient, "recipient")
        _require_aware(self.sent_at, "sent_at")


@dataclass(frozen=True, slots=True)
class OtpChallenge:
    """Persistable OTP challenge storing only a salted SHA-256 digest (never plaintext)."""

    challenge_id: str
    recipient: str
    code_hash: str
    salt: str
    expires_at: datetime
    attempts: int = 0
    max_attempts: int = DEFAULT_MAX_OTP_ATTEMPTS

    def __post_init__(self) -> None:
        _require_non_blank(self.challenge_id, "challenge_id")
        _require_non_blank(self.recipient, "recipient")
        _require_non_blank(self.code_hash, "code_hash")
        _require_non_blank(self.salt, "salt")
        _require_aware(self.expires_at, "expires_at")
        if self.attempts < 0:
            raise ValidationError(
                "attempts must be non-negative.",
                code="invalid_otp_attempts",
                details={"attempts": self.attempts},
            )
        if self.max_attempts < 1:
            raise ValidationError(
                "max_attempts must be at least 1.",
                code="invalid_otp_max_attempts",
                details={"max_attempts": self.max_attempts},
            )


@dataclass(frozen=True, slots=True)
class IssuedOtp:
    """One-time result of creating an OTP challenge (plaintext code + safe challenge)."""

    code: str
    challenge: OtpChallenge

    def __post_init__(self) -> None:
        _require_non_blank(self.code, "code")


@dataclass(frozen=True, slots=True)
class OtpVerificationResult:
    """Outcome of verifying a candidate OTP against an ``OtpChallenge``."""

    is_valid: bool
    reason: OtpVerificationReason
    challenge: OtpChallenge

    def __post_init__(self) -> None:
        if self.is_valid and self.reason != OtpVerificationReason.OK:
            raise ValidationError(
                "Valid OtpVerificationResult must use OtpVerificationReason.OK.",
                code="invalid_otp_result",
                details={"reason": self.reason.value},
            )
        if not self.is_valid and self.reason == OtpVerificationReason.OK:
            raise ValidationError(
                "Invalid OtpVerificationResult cannot use OtpVerificationReason.OK.",
                code="invalid_otp_result",
                details={"reason": self.reason.value},
            )
