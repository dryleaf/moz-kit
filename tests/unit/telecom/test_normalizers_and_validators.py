# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.telecom models, normalizers, and validators."""

from typing import cast

import pytest

from mozkit.core.errors import ConfigurationError, NormalizationError, ValidationError
from mozkit.telecom import (
    Carrier,
    MozLandlineValidator,
    MozMobileValidator,
    MozPhoneNormalizer,
    MozPhoneNumber,
    MozPhoneValidator,
    PhoneKind,
)


def test_phone_model_properties_and_invariants() -> None:
    """MozPhoneNumber computes national_number/e164 and rejects invalid states."""
    mobile = MozPhoneNumber(
        country_code="258",
        ndc="84",
        subscriber="1234567",
        kind=PhoneKind.MOBILE,
        original_carrier=Carrier.VODACOM,
    )
    assert mobile.national_number == "841234567"
    assert mobile.e164 == "+258841234567"

    with pytest.raises(ValidationError, match="Unsupported country code"):
        MozPhoneNumber("27", "84", "1234567", PhoneKind.MOBILE, Carrier.VODACOM)
    with pytest.raises(ValidationError, match="Unsupported phone kind"):
        MozPhoneNumber("258", "84", "1234567", cast(PhoneKind, "fax"), Carrier.UNKNOWN)
    with pytest.raises(ValidationError, match="Invalid Mozambican mobile prefix"):
        MozPhoneNumber("258", "89", "1234567", PhoneKind.MOBILE, Carrier.VODACOM)
    with pytest.raises(ValidationError, match="Mobile subscriber must be 7"):
        MozPhoneNumber("258", "84", "12345", PhoneKind.MOBILE, Carrier.VODACOM)
    with pytest.raises(ValidationError, match="maps to original carrier"):
        MozPhoneNumber("258", "84", "1234567", PhoneKind.MOBILE, Carrier.MOVITEL)
    with pytest.raises(ValidationError, match="Invalid Mozambican landline area code"):
        MozPhoneNumber("258", "22", "123456", PhoneKind.LANDLINE, Carrier.UNKNOWN)
    with pytest.raises(ValidationError, match="Landline subscriber must be 6"):
        MozPhoneNumber("258", "21", "1234", PhoneKind.LANDLINE, Carrier.UNKNOWN)
    with pytest.raises(ValidationError, match=r"Carrier\.UNKNOWN"):
        MozPhoneNumber("258", "21", "123456", PhoneKind.LANDLINE, Carrier.TMCEL)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("841234567", "841234567"),
        ("+258 84 123-4567", "841234567"),
        ("(+258)\u00a084.123.4567", "841234567"),
        ("00258 83 123 4567", "831234567"),
        ("258861234567", "861234567"),
        ("25821123456", "21123456"),
        ("25812345", "25812345"),  # Manica/Tete NDC 25 landline must not be stripped
        ("25825812345", "25812345"),
        ("+2588412", "8412"),
    ],
)
def test_normalizer_valid_inputs(raw: str, expected: str) -> None:
    """Normalizer strips separators and Mozambican prefixes safely."""
    normalizer = MozPhoneNormalizer()
    assert normalizer.normalize(raw) == expected


@pytest.mark.parametrize(
    ("raw", "expected_code"),
    [
        ("", "empty_phone"),
        ("   - ( ) ", "empty_phone"),
        ("+258", "empty_phone"),
        ("00258", "empty_phone"),
        ("+", "invalid_phone_characters"),
        ("++258841234567", "invalid_phone_characters"),
        ("84+1234567", "invalid_phone_characters"),
        ("84abc4567", "invalid_phone_characters"),
        ("84123456\u0662", "invalid_phone_characters"),
        ("+27821234567", "unsupported_country_code"),
        ("00351912345678", "unsupported_country_code"),
    ],
)
def test_normalizer_rejects_invalid_inputs(raw: str, expected_code: str) -> None:
    """Normalizer raises typed NormalizationError codes on invalid inputs."""
    normalizer = MozPhoneNormalizer()
    with pytest.raises(NormalizationError, match=r".+") as exc_info:
        normalizer.normalize(raw)
    assert exc_info.value.code == expected_code


@pytest.mark.parametrize(
    ("prefix", "expected_carrier"),
    [
        ("82", Carrier.TMCEL),
        ("83", Carrier.TMCEL),
        ("84", Carrier.VODACOM),
        ("85", Carrier.VODACOM),
        ("86", Carrier.MOVITEL),
        ("87", Carrier.MOVITEL),
    ],
)
def test_mobile_validator_accepts_all_official_prefixes(
    prefix: str,
    expected_carrier: Carrier,
) -> None:
    """All official mobile prefixes validate with expected original_carrier."""
    validator = MozMobileValidator()
    result = validator.validate(f"+258 {prefix} 123 4567")
    assert result.is_valid is True
    assert result.normalized is not None
    assert result.normalized.ndc == prefix
    assert result.normalized.kind == "mobile"
    assert result.normalized.original_carrier is expected_carrier
    assert validator.validate(result.normalized).is_valid is True


@pytest.mark.parametrize("area_code", ["21", "23", "24", "25", "26", "27", "28", "29"])
def test_landline_validator_accepts_all_official_area_codes(area_code: str) -> None:
    """All assigned provincial landline area codes validate with Carrier.UNKNOWN."""
    validator = MozLandlineValidator()
    result = validator.validate(f"+258 {area_code} 123 456")
    assert result.is_valid is True
    assert result.normalized is not None
    assert result.normalized.ndc == area_code
    assert result.normalized.kind == "landline"
    assert result.normalized.original_carrier is Carrier.UNKNOWN
    assert validator.validate(result.normalized).is_valid is True


def test_mobile_and_landline_validator_rejections() -> None:
    """Specific validators reject wrong lengths, unknown prefixes, and wrong kinds."""
    mobile_validator = MozMobileValidator()
    landline_validator = MozLandlineValidator()

    mobile = mobile_validator.validate("841234567").normalized
    landline = landline_validator.validate("21123456").normalized
    assert mobile is not None
    assert landline is not None

    assert mobile_validator.validate("").errors[0].code == "empty_phone"
    assert mobile_validator.validate("841234").errors[0].code == "invalid_length"
    assert mobile_validator.validate("891234567").errors[0].code == "unknown_prefix"
    assert mobile_validator.validate(landline).errors[0].code == "disallowed_phone_kind"

    assert landline_validator.validate("").errors[0].code == "empty_phone"
    assert landline_validator.validate("211234567").errors[0].code == "invalid_length"
    assert landline_validator.validate("22123456").errors[0].code == "unknown_prefix"
    assert landline_validator.validate("20123456").errors[0].code == "unknown_prefix"
    assert landline_validator.validate(mobile).errors[0].code == "disallowed_phone_kind"


def test_phone_validator_routing_and_kind_configuration() -> None:
    """MozPhoneValidator routes by length and enforces allow_mobile/allow_landline."""
    with pytest.raises(ConfigurationError, match="At least one"):
        MozPhoneValidator(allow_mobile=False, allow_landline=False)

    both = MozPhoneValidator()
    mobile_only = MozPhoneValidator(allow_landline=False)
    landline_only = MozPhoneValidator(allow_mobile=False)

    mobile_res = both.validate("841234567")
    landline_res = both.validate("25812345")
    assert mobile_res.is_valid is True
    assert mobile_res.normalized is not None
    assert landline_res.is_valid is True
    assert landline_res.normalized is not None
    assert landline_res.normalized.national_number == "25812345"

    assert both.validate("841234").errors[0].code == "invalid_length"
    assert both.validate("bad").errors[0].code == "invalid_phone_characters"
    assert both.validate("991234567").errors[0].code == "unknown_prefix"

    assert mobile_only.validate(mobile_res.normalized).is_valid is True
    assert mobile_only.validate(landline_res.normalized).errors[0].code == "disallowed_phone_kind"
    assert mobile_only.validate("21123456").errors[0].code == "disallowed_phone_kind"

    assert landline_only.validate(landline_res.normalized).is_valid is True
    assert landline_only.validate(mobile_res.normalized).errors[0].code == "disallowed_phone_kind"
    assert landline_only.validate("841234567").errors[0].code == "disallowed_phone_kind"
