# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Mozambican phone number parsing, validation, formatting, masking, and contact links."""

# pylint: disable=duplicate-code

from mozkit.telecom.constants import (
    LANDLINE_AREA_CODES,
    MOBILE_PREFIX_TO_CARRIER,
    MOZ_COUNTRY_CODE,
    Carrier,
    PhoneFormatStyle,
    PhoneKind,
)
from mozkit.telecom.formatters import DisplayFormatter, E164Formatter, LocalFormatter
from mozkit.telecom.links import WhatsAppLinkBuilder
from mozkit.telecom.maskers import DefaultPhoneMasker
from mozkit.telecom.models import MozPhoneNumber
from mozkit.telecom.normalizers import MozPhoneNormalizer
from mozkit.telecom.parsers import MozPhoneParser
from mozkit.telecom.protocols import (
    ContactLinkBuilder,
    PhoneMasker,
    PhoneParser,
    PhoneValidator,
)
from mozkit.telecom.validators import (
    MozLandlineValidator,
    MozMobileValidator,
    MozPhoneValidator,
)

__all__ = [
    "LANDLINE_AREA_CODES",
    "MOBILE_PREFIX_TO_CARRIER",
    "MOZ_COUNTRY_CODE",
    "Carrier",
    "ContactLinkBuilder",
    "DefaultPhoneMasker",
    "DisplayFormatter",
    "E164Formatter",
    "LocalFormatter",
    "MozLandlineValidator",
    "MozMobileValidator",
    "MozPhoneNormalizer",
    "MozPhoneNumber",
    "MozPhoneParser",
    "MozPhoneValidator",
    "PhoneFormatStyle",
    "PhoneKind",
    "PhoneMasker",
    "PhoneParser",
    "PhoneValidator",
    "WhatsAppLinkBuilder",
]
