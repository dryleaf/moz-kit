# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Immutable value objects for Mozambican phone numbers."""

from __future__ import annotations

from dataclasses import dataclass

from mozkit.core.errors import ValidationError
from mozkit.telecom.constants import (
    LANDLINE_AREA_CODES,
    MOBILE_PREFIX_TO_CARRIER,
    MOZ_COUNTRY_CODE,
    Carrier,
    PhoneKind,
)

_MOBILE_SUBSCRIBER_LENGTH = 7
_LANDLINE_SUBSCRIBER_LENGTH = 6

__all__ = ["MozPhoneNumber"]


def _is_ascii_digits(value: str) -> bool:
    return value.isascii() and value.isdigit()


@dataclass(frozen=True, slots=True)
class MozPhoneNumber:
    """Validated, immutable Mozambican mobile or landline phone number.

    ``original_carrier`` records the issuing operator for the prefix only (it does not
    guarantee the current network after number portability). Landlines always use
    ``Carrier.UNKNOWN``.
    """

    country_code: str
    ndc: str
    subscriber: str
    kind: PhoneKind
    original_carrier: Carrier

    def __post_init__(self) -> None:
        if self.country_code != MOZ_COUNTRY_CODE:
            raise ValidationError(
                f"Unsupported country code: {self.country_code!r}.",
                code="unsupported_country_code",
                details={"country_code": self.country_code},
            )
        if self.kind == PhoneKind.MOBILE:
            self._validate_mobile()
        elif self.kind == PhoneKind.LANDLINE:
            self._validate_landline()
        else:
            raise ValidationError(
                f"Unsupported phone kind: {self.kind!r}.",
                code="invalid_phone_kind",
                details={"kind": self.kind},
            )

    def _validate_mobile(self) -> None:
        expected_carrier = MOBILE_PREFIX_TO_CARRIER.get(self.ndc)
        if expected_carrier is None:
            raise ValidationError(
                f"Invalid Mozambican mobile prefix: {self.ndc!r}.",
                code="unknown_prefix",
                details={"ndc": self.ndc, "kind": self.kind},
            )
        if len(self.subscriber) != _MOBILE_SUBSCRIBER_LENGTH or not _is_ascii_digits(
            self.subscriber
        ):
            raise ValidationError(
                f"Mobile subscriber must be {_MOBILE_SUBSCRIBER_LENGTH} ASCII digits.",
                code="invalid_length",
                details={"subscriber": self.subscriber, "kind": self.kind},
            )
        if self.original_carrier != expected_carrier:
            raise ValidationError(
                f"Prefix {self.ndc!r} maps to original carrier {expected_carrier.value!r}.",
                code="invalid_carrier",
                details={
                    "ndc": self.ndc,
                    "original_carrier": self.original_carrier.value,
                    "expected_carrier": expected_carrier.value,
                },
            )

    def _validate_landline(self) -> None:
        if self.ndc not in LANDLINE_AREA_CODES:
            raise ValidationError(
                f"Invalid Mozambican landline area code: {self.ndc!r}.",
                code="unknown_prefix",
                details={"ndc": self.ndc, "kind": self.kind},
            )
        if len(self.subscriber) != _LANDLINE_SUBSCRIBER_LENGTH or not _is_ascii_digits(
            self.subscriber
        ):
            raise ValidationError(
                f"Landline subscriber must be {_LANDLINE_SUBSCRIBER_LENGTH} ASCII digits.",
                code="invalid_length",
                details={"subscriber": self.subscriber, "kind": self.kind},
            )
        if self.original_carrier != Carrier.UNKNOWN:
            raise ValidationError(
                "Landline numbers must use Carrier.UNKNOWN as original_carrier.",
                code="invalid_carrier",
                details={"original_carrier": self.original_carrier.value, "kind": self.kind},
            )

    @property
    def national_number(self) -> str:
        """Return national digits without country code (e.g. ``'841234567'``)."""
        return f"{self.ndc}{self.subscriber}"

    @property
    def e164(self) -> str:
        """Return E.164 formatted number (e.g. ``'+258841234567'``)."""
        return f"+{self.country_code}{self.ndc}{self.subscriber}"
