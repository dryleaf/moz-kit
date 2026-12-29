# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for CryptoOtpGenerator, HashedOtpVerifier, and OTP DTOs."""

from datetime import datetime, timedelta

import pytest

from mozkit.core.errors import ConfigurationError, ValidationError
from mozkit.notifications import (
    MAX_OTP_LENGTH,
    MIN_OTP_LENGTH,
    CryptoOtpGenerator,
    HashedOtpVerifier,
    IssuedOtp,
    OtpChallenge,
    OtpGenerator,
    OtpVerificationReason,
    OtpVerificationResult,
    OtpVerifier,
)
from mozkit.time import UTC_TZ, FixedClock


def test_crypto_otp_generator_length_and_digits() -> None:
    """CryptoOtpGenerator enforces length bounds and generates ASCII digits only."""
    gen: OtpGenerator = CryptoOtpGenerator()
    for length in (MIN_OTP_LENGTH, 6, MAX_OTP_LENGTH):
        code = gen.generate(length=length)
        assert len(code) == length
        assert code.isascii()
        assert code.isdigit()

    for bad_length in (MIN_OTP_LENGTH - 1, MAX_OTP_LENGTH + 1):
        with pytest.raises(ConfigurationError, match="OTP length"):
            gen.generate(length=bad_length)


def test_hashed_otp_verifier_lifecycle() -> None:
    """HashedOtpVerifier never stores plaintext and enforces expiry and max attempts."""
    clock = FixedClock(datetime(2026, 12, 29, 10, 0, tzinfo=UTC_TZ))
    verifier: OtpVerifier = HashedOtpVerifier(clock=clock)

    with pytest.raises(ConfigurationError, match="strictly positive"):
        verifier.create_challenge(recipient="+258841234567", ttl=timedelta(0))

    issued = verifier.create_challenge(
        recipient="+258841234567",
        ttl=timedelta(minutes=5),
        length=6,
        max_attempts=2,
    )
    assert issued.code not in issued.challenge.code_hash
    assert issued.challenge.attempts == 0

    ok_result = verifier.verify(issued.challenge, issued.code)
    assert ok_result.is_valid is True
    assert ok_result.reason is OtpVerificationReason.OK

    bad_1 = verifier.verify(issued.challenge, "000000" if issued.code != "000000" else "111111")
    assert bad_1.is_valid is False
    assert bad_1.reason is OtpVerificationReason.INVALID_CODE
    assert bad_1.challenge.attempts == 1

    bad_2 = verifier.verify(bad_1.challenge, "000000" if issued.code != "000000" else "111111")
    assert bad_2.challenge.attempts == 2

    locked = verifier.verify(bad_2.challenge, issued.code)
    assert locked.is_valid is False
    assert locked.reason is OtpVerificationReason.MAX_ATTEMPTS_EXCEEDED

    clock.advance(timedelta(minutes=5))
    expired = verifier.verify(issued.challenge, issued.code)
    assert expired.is_valid is False
    assert expired.reason is OtpVerificationReason.EXPIRED


def test_otp_dto_invariants() -> None:
    """OtpChallenge, IssuedOtp, and OtpVerificationResult reject invalid states."""
    aware = datetime(2026, 12, 29, 10, 5, tzinfo=UTC_TZ)
    naive = datetime(2026, 12, 29, 10, 5)
    challenge = OtpChallenge(
        challenge_id="ch-1",
        recipient="+258841234567",
        code_hash="abc",
        salt="xyz",
        expires_at=aware,
    )

    with pytest.raises(ValidationError, match="timezone-aware"):
        OtpChallenge("ch-1", "+258841234567", "abc", "xyz", naive)
    with pytest.raises(ValidationError, match="non-negative"):
        OtpChallenge("ch-1", "+258841234567", "abc", "xyz", aware, attempts=-1)
    with pytest.raises(ValidationError, match="at least 1"):
        OtpChallenge("ch-1", "+258841234567", "abc", "xyz", aware, max_attempts=0)
    with pytest.raises(ValidationError, match="must not be blank"):
        IssuedOtp(code="  ", challenge=challenge)
    with pytest.raises(ValidationError, match=r"must use OtpVerificationReason\.OK"):
        OtpVerificationResult(
            is_valid=True,
            reason=OtpVerificationReason.EXPIRED,
            challenge=challenge,
        )
    with pytest.raises(ValidationError, match=r"cannot use OtpVerificationReason\.OK"):
        OtpVerificationResult(
            is_valid=False,
            reason=OtpVerificationReason.OK,
            challenge=challenge,
        )
