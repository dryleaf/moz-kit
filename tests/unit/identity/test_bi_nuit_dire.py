# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for BI, NUIT, DIRE, and KYC verification DTOs."""

import re
from datetime import UTC, datetime

import pytest

from mozkit.core.errors import ConfigurationError, ValidationError
from mozkit.core.protocols import Validator
from mozkit.identity import (
    BIMasker,
    BIValidator,
    DIREMasker,
    DIREValidator,
    DocumentKind,
    DocumentValidator,
    DocumentVerificationRequest,
    DocumentVerificationResult,
    MozBI,
    MozDIRE,
    MozNUIT,
    NUITMasker,
    NUITValidator,
    VerificationStatus,
)


def test_bi_model_validator_and_masker() -> None:
    """BI validates 12 ASCII digits + 1 letter, normalizes, and masks middle digits."""
    validator: DocumentValidator[MozBI] = BIValidator()
    core_validator: Validator[MozBI] = BIValidator()

    result = validator.validate(" 1101-0012 / 3456b ")
    assert result.is_valid is True
    assert result.normalized is not None
    bi = result.normalized
    assert bi.value == "110100123456B"
    assert bi.digits == "110100123456"
    assert bi.check_letter == "B"
    assert core_validator.validate(bi).is_valid is True
    assert validator.validate(bi).is_valid is True

    assert validator.validate("   ").errors[0].code == "empty_document"
    assert validator.validate("000000000000A").errors[0].code == "invalid_bi_format"
    assert validator.validate("12345A").errors[0].code == "invalid_bi_format"
    assert validator.validate("1101001234561").errors[0].code == "invalid_bi_format"

    with pytest.raises(ValidationError, match="Invalid Mozambican BI format"):
        MozBI("invalid")

    masker = BIMasker()
    assert masker.mask_char == "*"
    assert masker.mask(bi) == "1101******56B"
    assert "001234" not in masker.mask(bi)
    with pytest.raises(ConfigurationError, match="mask_char"):
        BIMasker(mask_char="##")


def test_nuit_model_validator_checksum_and_masker() -> None:
    """NUIT validates 9 digits by default with opt-in Mod 11 checksum verification."""
    default_validator = NUITValidator()
    strict_validator = NUITValidator(verify_checksum=True)

    # Structurally valid 9 digits pass default mode even if Mod 11 fails.
    res = default_validator.validate("100-123.459")
    assert res.is_valid is True
    assert res.normalized is not None
    assert res.normalized.prefix_digit == "1"
    assert default_validator.validate(res.normalized).is_valid is True

    # Strict mode rejects bad checksum and accepts valid Mod 11 (including r == 10 -> 1).
    assert strict_validator.validate(res.normalized).errors[0].code == "invalid_nuit_checksum"
    assert strict_validator.validate("100123452").is_valid is True
    assert strict_validator.validate("100000131").is_valid is True

    assert default_validator.validate("").errors[0].code == "empty_document"
    assert default_validator.validate("000000000").errors[0].code == "invalid_nuit_format"
    assert default_validator.validate("12345678").errors[0].code == "invalid_nuit_format"
    assert default_validator.validate("12345678A").errors[0].code == "invalid_nuit_format"

    with pytest.raises(ValidationError, match="Invalid Mozambican NUIT format"):
        MozNUIT("000000000")

    assert NUITMasker().mask(MozNUIT("100123452")) == "10*****52"


def test_dire_model_validator_custom_pattern_and_masker() -> None:
    """DIRE supports default and custom patterns plus safe masking of short values."""
    validator = DIREValidator()
    res = validator.validate("ab-1234 / 5678")
    assert res.is_valid is True
    assert res.normalized is not None
    dire = res.normalized
    assert dire.value == "AB12345678"
    assert validator.validate(dire).is_valid is True

    assert validator.validate("   ").errors[0].code == "empty_document"
    assert validator.validate("12345678").errors[0].code == "invalid_dire_format"
    assert validator.validate("ABCDEFGH").errors[0].code == "invalid_dire_format"
    assert validator.validate("A1").errors[0].code == "invalid_dire_format"

    strict = DIREValidator(pattern=re.compile(r"^MZ\d{8}$", re.ASCII))
    assert strict.validate("mz12345678").is_valid is True
    assert strict.validate(dire).errors[0].code == "invalid_dire_format"

    with pytest.raises(ValidationError, match="Invalid Mozambican DIRE format"):
        MozDIRE("bad-chars!")

    masker = DIREMasker()
    assert masker.mask(dire) == "AB******78"
    assert masker.mask(MozDIRE("AB")) == "**"
    assert masker.mask(MozDIRE("AB12")) == "A**2"


def test_kyc_request_and_result_dtos() -> None:
    """KYC DTOs enforce non-blank fields, timezone awareness, and immutable maps."""
    meta = {"source": "perdi"}
    request = DocumentVerificationRequest(
        document_kind=DocumentKind.BI,
        document_number="110100123456B",
        holder_name="Ana",
        metadata=meta,
    )
    meta["source"] = "mutated"
    assert request.metadata == {"source": "perdi"}

    with pytest.raises(ValidationError, match="must not be blank"):
        DocumentVerificationRequest(document_kind=DocumentKind.BI, document_number="   ")

    details: dict[str, object] = {"matched": True}
    result = DocumentVerificationResult(
        status=VerificationStatus.VERIFIED,
        provider="kyc_pro",
        verified_at=datetime(2026, 12, 29, 10, 0, tzinfo=UTC),
        reference_id="ref-1",
        details=details,
    )
    details["matched"] = False
    assert result.details == {"matched": True}

    with pytest.raises(ValidationError, match="must not be blank"):
        DocumentVerificationResult(
            status=VerificationStatus.ERROR,
            provider=" ",
            verified_at=datetime(2026, 12, 29, 10, 0, tzinfo=UTC),
        )
    with pytest.raises(ValidationError, match="timezone-aware"):
        DocumentVerificationResult(
            status=VerificationStatus.VERIFIED,
            provider="kyc_pro",
            verified_at=datetime(2026, 12, 29, 10, 0),
        )
