# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.telecom.links."""

import urllib.parse

import pytest

from mozkit.core.errors import ValidationError
from mozkit.telecom import MozPhoneParser, WhatsAppLinkBuilder


def test_whatsapp_link_without_or_empty_message() -> None:
    """Empty or omitted messages produce a clean wa.me URL without query string."""
    parser = MozPhoneParser()
    mobile = parser.parse("841234567")
    builder = WhatsAppLinkBuilder()

    assert builder.build(mobile) == "https://wa.me/258841234567"
    assert builder.build(mobile, message=None) == "https://wa.me/258841234567"
    assert builder.build(mobile, message="") == "https://wa.me/258841234567"


def test_whatsapp_link_encodes_portuguese_message() -> None:
    """Spaces, punctuation, and Portuguese diacritics are fully percent-encoded."""
    parser = MozPhoneParser()
    mobile = parser.parse("+258 84 123 4567")
    builder = WhatsAppLinkBuilder()

    message = "Olá, encontrei o seu BI! #42"
    url = builder.build(mobile, message=message)
    assert url == f"https://wa.me/258841234567?text={urllib.parse.quote(message, safe='')}"
    assert "%20" in url
    assert "%C3%A1" in url


def test_whatsapp_link_mobile_only_flag() -> None:
    """Landlines work by default and raise ValidationError when mobile_only=True."""
    parser = MozPhoneParser()
    landline = parser.parse("21123456")
    mobile = parser.parse("841234567")

    assert WhatsAppLinkBuilder().build(landline) == "https://wa.me/25821123456"

    mobile_only = WhatsAppLinkBuilder(mobile_only=True)
    assert mobile_only.build(mobile) == "https://wa.me/258841234567"
    with pytest.raises(ValidationError, match="mobile phone number") as exc_info:
        mobile_only.build(landline)
    assert exc_info.value.code == "disallowed_phone_kind"
