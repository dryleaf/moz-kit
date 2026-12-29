# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Cryptographic OTP generation and salted SHA-256 challenge verification."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import replace
from datetime import timedelta

from mozkit.core.errors import ConfigurationError
from mozkit.notifications.constants import (
    DEFAULT_MAX_OTP_ATTEMPTS,
    DEFAULT_OTP_LENGTH,
    MAX_OTP_LENGTH,
    MIN_OTP_LENGTH,
    OtpVerificationReason,
)
from mozkit.notifications.models import IssuedOtp, OtpChallenge, OtpVerificationResult
from mozkit.notifications.protocols import OtpGenerator
from mozkit.time.clock import SystemClock
from mozkit.time.protocols import Clock

_DIGIT_BASE = 10
_TOKEN_BYTES = 16

__all__ = ["CryptoOtpGenerator", "HashedOtpVerifier"]


def _hash_code(salt: str, code: str) -> str:
    return hashlib.sha256(f"{salt}:{code}".encode()).hexdigest()


class CryptoOtpGenerator:
    """Generate numeric OTP codes using Python's CSPRNG (``secrets``)."""

    def generate(self, *, length: int = DEFAULT_OTP_LENGTH) -> str:
        """Generate a numeric OTP string with ``MIN_OTP_LENGTH <= length <= MAX_OTP_LENGTH``."""
        if length < MIN_OTP_LENGTH or length > MAX_OTP_LENGTH:
            raise ConfigurationError(
                f"OTP length must be between {MIN_OTP_LENGTH} and {MAX_OTP_LENGTH}.",
                code="invalid_otp_length",
                details={"length": length},
            )
        return "".join(str(secrets.randbelow(_DIGIT_BASE)) for _ in range(length))


class HashedOtpVerifier:
    """Create and verify salted SHA-256 OTP challenges with expiry and attempt limits."""

    def __init__(
        self,
        *,
        generator: OtpGenerator | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._generator: OtpGenerator = generator or CryptoOtpGenerator()
        self._clock: Clock = clock or SystemClock()

    def create_challenge(
        self,
        *,
        recipient: str,
        ttl: timedelta,
        length: int = DEFAULT_OTP_LENGTH,
        max_attempts: int = DEFAULT_MAX_OTP_ATTEMPTS,
    ) -> IssuedOtp:
        """Create a persistable hashed challenge and return the one-time code."""
        if ttl <= timedelta(0):
            raise ConfigurationError(
                "OTP ttl must be strictly positive.",
                code="invalid_otp_ttl",
                details={"ttl_seconds": ttl.total_seconds()},
            )
        code = self._generator.generate(length=length)
        salt = secrets.token_hex(_TOKEN_BYTES)
        challenge = OtpChallenge(
            challenge_id=secrets.token_hex(_TOKEN_BYTES),
            recipient=recipient,
            code_hash=_hash_code(salt, code),
            salt=salt,
            expires_at=self._clock.now_utc() + ttl,
            attempts=0,
            max_attempts=max_attempts,
        )
        return IssuedOtp(code=code, challenge=challenge)

    def verify(
        self,
        challenge: OtpChallenge,
        candidate: str,
    ) -> OtpVerificationResult:
        """Verify ``candidate`` in constant time and return an updated immutable challenge."""
        if challenge.attempts >= challenge.max_attempts:
            return OtpVerificationResult(
                is_valid=False,
                reason=OtpVerificationReason.MAX_ATTEMPTS_EXCEEDED,
                challenge=challenge,
            )
        if self._clock.now_utc() >= challenge.expires_at:
            return OtpVerificationResult(
                is_valid=False,
                reason=OtpVerificationReason.EXPIRED,
                challenge=challenge,
            )
        expected_hash = _hash_code(challenge.salt, candidate)
        if hmac.compare_digest(expected_hash, challenge.code_hash):
            return OtpVerificationResult(
                is_valid=True,
                reason=OtpVerificationReason.OK,
                challenge=challenge,
            )
        updated = replace(challenge, attempts=challenge.attempts + 1)
        return OtpVerificationResult(
            is_valid=False,
            reason=OtpVerificationReason.INVALID_CODE,
            challenge=updated,
        )
