# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.telecom parsers, formatters, and maskers."""

import pytest

from mozkit.core.errors import ConfigurationError, ValidationError
from mozkit.telecom import (
    DefaultPhoneMasker,
    DisplayFormatter,
    E164Formatter,
    LocalFormatter,
    MozMobileValidator,
    MozPhoneParser,
    MozPhoneValidator,
)


def test_phone_parser_valid_and_invalid() -> None:
    """MozPhoneParser returns MozPhoneNumber or raises ValidationError with issues."""
    parser = MozPhoneParser()
    mobile = parser.parse("+258 84 123-4567")
    landline = parser.parse("21 123 456")

    assert mobile.e164 == "+258841234567"
    assert landline.e164 == "+25821123456"

    with pytest.raises(ValidationError, match="must not be empty") as exc_info:
        parser.parse("   ")
    assert exc_info.value.code == "empty_phone"
    assert exc_info.value.issues[0].code == "empty_phone"

    mobile_validator_parser = MozPhoneParser(validator=MozMobileValidator())
    with pytest.raises(ValidationError, match="9 national digits") as len_exc:
        mobile_validator_parser.parse(landline.e164)
    assert len_exc.value.code == "invalid_length"

    mobile_only_parser = MozPhoneParser(validator=MozPhoneValidator(allow_landline=False))
    with pytest.raises(ValidationError, match="Landline phone numbers are not allowed") as kind_exc:
        mobile_only_parser.parse(landline.e164)
    assert kind_exc.value.code == "disallowed_phone_kind"


def test_formatters_mobile_and_landline_and_invalid_styles() -> None:
    """All formatters format mobile/landline numbers and reject unknown styles."""
    parser = MozPhoneParser()
    mobile = parser.parse("841234567")
    landline = parser.parse("21123456")

    e164 = E164Formatter()
    assert e164.format(mobile) == "+258841234567"
    assert e164.format(mobile, style="e164") == "+258841234567"
    assert e164.format(landline) == "+25821123456"
    with pytest.raises(ConfigurationError, match="Unsupported format style"):
        e164.format(mobile, style="local")

    local = LocalFormatter()
    assert local.format(mobile) == "841234567"
    assert local.format(mobile, style="local") == "841234567"
    assert local.format(landline) == "21123456"
    with pytest.raises(ConfigurationError, match="Unsupported format style"):
        local.format(mobile, style="e164")

    display = DisplayFormatter()
    assert display.format(mobile) == "+258 84 123 4567"
    assert display.format(mobile, style="international") == "+258 84 123 4567"
    assert display.format(mobile, style="local") == "84 123 4567"
    assert display.format(landline) == "+258 21 123 456"
    assert display.format(landline, style="local") == "21 123 456"
    with pytest.raises(ConfigurationError, match="Unsupported format style"):
        display.format(mobile, style="compact")


def test_default_phone_masker_and_validation() -> None:
    """DefaultPhoneMasker redacts subscriber prefix and validates mask_char."""
    parser = MozPhoneParser()
    mobile = parser.parse("841234567")
    landline = parser.parse("21123456")

    masker = DefaultPhoneMasker()
    assert masker.mask_char == "*"
    assert masker.mask(mobile) == "+258 84 *** 4567"
    assert masker.mask(landline) == "+258 21 *** 456"

    hash_masker = DefaultPhoneMasker(mask_char="#")
    assert hash_masker.mask(mobile) == "+258 84 ### 4567"

    for bad_char in ("", "**", " ", "\t"):
        with pytest.raises(ConfigurationError, match="mask_char"):
            DefaultPhoneMasker(mask_char=bad_char)
