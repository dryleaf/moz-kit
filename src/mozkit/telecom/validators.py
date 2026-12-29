# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Validators for Mozambican mobile and landline phone numbers."""

from __future__ import annotations

from mozkit.core.errors import ConfigurationError, NormalizationError
from mozkit.core.protocols import Normalizer
from mozkit.core.results import ValidationResult
from mozkit.telecom.constants import (
    LANDLINE_AREA_CODES,
    MOBILE_PREFIX_TO_CARRIER,
    MOZ_COUNTRY_CODE,
    Carrier,
    PhoneKind,
)
from mozkit.telecom.models import MozPhoneNumber
from mozkit.telecom.normalizers import MozPhoneNormalizer

_MOBILE_NATIONAL_LENGTH = 9
_LANDLINE_NATIONAL_LENGTH = 8
_NDC_LENGTH = 2
_FIELD = "phone"

__all__ = ["MozLandlineValidator", "MozMobileValidator", "MozPhoneValidator"]


def _normalize_or_error(
    raw: str,
    normalizer: Normalizer[str],
) -> str | ValidationResult[MozPhoneNumber]:
    try:
        return normalizer.normalize(raw)
    except NormalizationError as exc:
        return ValidationResult.single_error(
            code=exc.code,
            message=exc.message,
            field=_FIELD,
        )


def _validate_mobile_national(national: str) -> ValidationResult[MozPhoneNumber]:
    if len(national) != _MOBILE_NATIONAL_LENGTH:
        return ValidationResult.single_error(
            code="invalid_length",
            message=(
                f"Mozambican mobile numbers must have {_MOBILE_NATIONAL_LENGTH} national digits."
            ),
            field=_FIELD,
        )
    ndc = national[:_NDC_LENGTH]
    carrier = MOBILE_PREFIX_TO_CARRIER.get(ndc)
    if carrier is None:
        return ValidationResult.single_error(
            code="unknown_prefix",
            message=f"Unknown Mozambican mobile prefix: {ndc!r}.",
            field=_FIELD,
        )
    return ValidationResult.ok(
        MozPhoneNumber(
            country_code=MOZ_COUNTRY_CODE,
            ndc=ndc,
            subscriber=national[_NDC_LENGTH:],
            kind=PhoneKind.MOBILE,
            original_carrier=carrier,
        )
    )


def _validate_landline_national(national: str) -> ValidationResult[MozPhoneNumber]:
    if len(national) != _LANDLINE_NATIONAL_LENGTH:
        return ValidationResult.single_error(
            code="invalid_length",
            message=(
                f"Mozambican landline numbers must have {_LANDLINE_NATIONAL_LENGTH}"
                " national digits."
            ),
            field=_FIELD,
        )
    ndc = national[:_NDC_LENGTH]
    if ndc not in LANDLINE_AREA_CODES:
        return ValidationResult.single_error(
            code="unknown_prefix",
            message=f"Unknown Mozambican landline area code: {ndc!r}.",
            field=_FIELD,
        )
    return ValidationResult.ok(
        MozPhoneNumber(
            country_code=MOZ_COUNTRY_CODE,
            ndc=ndc,
            subscriber=national[_NDC_LENGTH:],
            kind=PhoneKind.LANDLINE,
            original_carrier=Carrier.UNKNOWN,
        )
    )


class MozMobileValidator:
    """Validate Mozambican 9-digit mobile numbers (prefixes 82-87)."""

    def __init__(self, *, normalizer: Normalizer[str] | None = None) -> None:
        self._normalizer = normalizer or MozPhoneNormalizer()

    def validate(self, value: str | MozPhoneNumber) -> ValidationResult[MozPhoneNumber]:
        """Validate ``value`` as a Mozambican mobile phone number."""
        if isinstance(value, MozPhoneNumber):
            if value.kind != PhoneKind.MOBILE:
                return ValidationResult.single_error(
                    code="disallowed_phone_kind",
                    message="Expected a mobile phone number.",
                    field=_FIELD,
                )
            return ValidationResult.ok(value)

        normalized = _normalize_or_error(value, self._normalizer)
        if isinstance(normalized, ValidationResult):
            return normalized
        return _validate_mobile_national(normalized)


class MozLandlineValidator:
    """Validate Mozambican 8-digit provincial landline numbers."""

    def __init__(self, *, normalizer: Normalizer[str] | None = None) -> None:
        self._normalizer = normalizer or MozPhoneNormalizer()

    def validate(self, value: str | MozPhoneNumber) -> ValidationResult[MozPhoneNumber]:
        """Validate ``value`` as a Mozambican landline phone number."""
        if isinstance(value, MozPhoneNumber):
            if value.kind != PhoneKind.LANDLINE:
                return ValidationResult.single_error(
                    code="disallowed_phone_kind",
                    message="Expected a landline phone number.",
                    field=_FIELD,
                )
            return ValidationResult.ok(value)

        normalized = _normalize_or_error(value, self._normalizer)
        if isinstance(normalized, ValidationResult):
            return normalized
        return _validate_landline_national(normalized)


class MozPhoneValidator:
    """Validate Mozambican mobile and/or landline phone numbers."""

    def __init__(
        self,
        *,
        allow_mobile: bool = True,
        allow_landline: bool = True,
        normalizer: Normalizer[str] | None = None,
    ) -> None:
        if not allow_mobile and not allow_landline:
            raise ConfigurationError(
                "At least one of allow_mobile or allow_landline must be True.",
                code="invalid_validator_config",
            )
        self._allow_mobile = allow_mobile
        self._allow_landline = allow_landline
        self._normalizer = normalizer or MozPhoneNormalizer()

    def _enforce_kind(self, phone: MozPhoneNumber) -> ValidationResult[MozPhoneNumber]:
        if phone.kind == PhoneKind.MOBILE and not self._allow_mobile:
            return ValidationResult.single_error(
                code="disallowed_phone_kind",
                message="Mobile phone numbers are not allowed.",
                field=_FIELD,
            )
        if phone.kind == PhoneKind.LANDLINE and not self._allow_landline:
            return ValidationResult.single_error(
                code="disallowed_phone_kind",
                message="Landline phone numbers are not allowed.",
                field=_FIELD,
            )
        return ValidationResult.ok(phone)

    def validate(self, value: str | MozPhoneNumber) -> ValidationResult[MozPhoneNumber]:
        """Validate ``value`` against the configured allowed phone kinds."""
        if isinstance(value, MozPhoneNumber):
            return self._enforce_kind(value)

        normalized = _normalize_or_error(value, self._normalizer)
        if isinstance(normalized, ValidationResult):
            return normalized

        if len(normalized) == _MOBILE_NATIONAL_LENGTH:
            result = _validate_mobile_national(normalized)
        elif len(normalized) == _LANDLINE_NATIONAL_LENGTH:
            result = _validate_landline_national(normalized)
        else:
            return ValidationResult.single_error(
                code="invalid_length",
                message=(
                    f"Mozambican phone numbers must have {_LANDLINE_NATIONAL_LENGTH} (landline) "
                    f"or {_MOBILE_NATIONAL_LENGTH} (mobile) national digits."
                ),
                field=_FIELD,
            )

        if result.is_valid and result.normalized is not None:
            return self._enforce_kind(result.normalized)
        return result
