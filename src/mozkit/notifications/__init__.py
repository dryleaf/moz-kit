# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Notification ports, immutable DTOs, hashed OTP utilities, templates, and test double."""

# pylint: disable=duplicate-code

from mozkit.notifications.constants import (
    DEFAULT_MAX_OTP_ATTEMPTS,
    DEFAULT_OTP_LENGTH,
    MAX_OTP_LENGTH,
    MIN_OTP_LENGTH,
    DeliveryStatus,
    Locale,
    NotificationChannel,
    OtpVerificationReason,
)
from mozkit.notifications.models import (
    DeliveryReceipt,
    IssuedOtp,
    NotificationMessage,
    OtpChallenge,
    OtpVerificationResult,
)
from mozkit.notifications.otp import CryptoOtpGenerator, HashedOtpVerifier
from mozkit.notifications.protocols import (
    MessageSender,
    OtpGenerator,
    OtpVerifier,
    TemplateRenderer,
)
from mozkit.notifications.templates import DictTemplateRenderer
from mozkit.notifications.testing import InMemoryMessageSender

__all__ = [
    "DEFAULT_MAX_OTP_ATTEMPTS",
    "DEFAULT_OTP_LENGTH",
    "MAX_OTP_LENGTH",
    "MIN_OTP_LENGTH",
    "CryptoOtpGenerator",
    "DeliveryReceipt",
    "DeliveryStatus",
    "DictTemplateRenderer",
    "HashedOtpVerifier",
    "InMemoryMessageSender",
    "IssuedOtp",
    "Locale",
    "MessageSender",
    "NotificationChannel",
    "NotificationMessage",
    "OtpChallenge",
    "OtpGenerator",
    "OtpVerificationReason",
    "OtpVerificationResult",
    "OtpVerifier",
    "TemplateRenderer",
]
