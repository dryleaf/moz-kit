# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for Mozambican NIB and vehicle plate identifiers."""

import pytest

from mozkit.core.errors import ValidationError
from mozkit.identity import (
    PROVINCE_PLATE_CODES,
    MozNIB,
    MozPlate,
    NIBMasker,
    NIBValidator,
    PlateMasker,
    PlateValidator,
    extract_bank_code,
)

_VALID_NIB = "000100000012345678940"
_BAD_CHECKSUM_NIB = "000100000012345678941"


def test_nib_model_validator_checksum_and_bank_code() -> None:
    """NIB validates 21 digits, ISO 7064 Mod 97-10 checksum, extraction, and masking."""
    validator = NIBValidator()
    lenient = NIBValidator(verify_checksum=False)

    res = validator.validate("0001-0000 00123456789.40")
    assert res.is_valid is True
    assert res.normalized is not None
    nib = res.normalized
    assert nib.value == _VALID_NIB
    assert nib.bank_code == "0001"
    assert nib.branch_code == "0000"
    assert nib.account_number == "00123456789"
    assert nib.check_digits == "40"
    assert nib.formatted == "0001 0000 00123456789 40"
    assert validator.validate(nib).is_valid is True

    assert validator.validate(_BAD_CHECKSUM_NIB).errors[0].code == "invalid_nib_checksum"
    assert lenient.validate(_BAD_CHECKSUM_NIB).is_valid is True

    assert validator.validate("   ").errors[0].code == "empty_document"
    assert validator.validate("0" * 21).errors[0].code == "invalid_nib_format"
    assert validator.validate("12345").errors[0].code == "invalid_nib_format"
    assert validator.validate("A" + "1" * 20).errors[0].code == "invalid_nib_format"

    with pytest.raises(ValidationError, match="Invalid Mozambican NIB format"):
        MozNIB("0" * 21)

    assert extract_bank_code(_VALID_NIB) == "0001"
    assert extract_bank_code(nib) == "0001"
    assert extract_bank_code(_BAD_CHECKSUM_NIB, verify_checksum=False) == "0001"
    with pytest.raises(ValidationError, match="Mod 97-10"):
        extract_bank_code(_BAD_CHECKSUM_NIB)
    with pytest.raises(ValidationError, match="Mod 97-10"):
        extract_bank_code(MozNIB(_BAD_CHECKSUM_NIB))

    masked = NIBMasker().mask(nib)
    assert masked == "0001 **** *********** 40"
    assert "00123456789" not in masked


@pytest.mark.parametrize("province_code", sorted(PROVINCE_PLATE_CODES))
def test_plate_validator_accepts_all_11_provinces(province_code: str) -> None:
    """All 11 INATRO province suffix codes validate and format consistently."""
    validator = PlateValidator()
    res = validator.validate(f"abm-123.{province_code.lower()}")
    assert res.is_valid is True
    assert res.normalized is not None
    plate = res.normalized
    assert plate.formatted == f"ABM 123 {province_code}"
    assert plate.compact == f"ABM123{province_code}"
    assert validator.validate(plate).is_valid is True


def test_plate_rejections_and_masker() -> None:
    """Plate rejects invalid structure/provinces and masks the 3 numeric digits."""
    validator = PlateValidator()
    assert validator.validate("   ").errors[0].code == "empty_document"
    assert validator.validate("AB123MC").errors[0].code == "invalid_plate_format"
    assert validator.validate("ABM 123 XX").errors[0].code == "invalid_plate_province"

    with pytest.raises(ValidationError, match="3 uppercase ASCII letters"):
        MozPlate("ab1", "123", "MC")
    with pytest.raises(ValidationError, match="3 ASCII digits"):
        MozPlate("ABM", "12A", "MC")
    with pytest.raises(ValidationError, match="Unknown Mozambican plate province code"):
        MozPlate("ABM", "123", "ZZ")

    assert PlateMasker().mask(MozPlate("ABM", "123", "MC")) == "ABM *** MC"
