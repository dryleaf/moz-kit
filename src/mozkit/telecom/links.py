# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Contact link builders for MozPhoneNumber value objects."""

from __future__ import annotations

import urllib.parse

from mozkit.core.errors import ValidationError
from mozkit.telecom.constants import PhoneKind
from mozkit.telecom.models import MozPhoneNumber

_WHATSAPP_BASE_URL = "https://wa.me"

__all__ = ["WhatsAppLinkBuilder"]


class WhatsAppLinkBuilder:
    """Build ``https://wa.me`` deep links for Mozambican phone numbers."""

    def __init__(self, *, mobile_only: bool = False) -> None:
        self._mobile_only = mobile_only

    def build(self, phone: MozPhoneNumber, *, message: str | None = None) -> str:
        """Return a WhatsApp URL for ``phone`` with optional URL-encoded ``message``."""
        if self._mobile_only and phone.kind != PhoneKind.MOBILE:
            raise ValidationError(
                "WhatsApp links require a mobile phone number when mobile_only=True.",
                code="disallowed_phone_kind",
                details={"kind": phone.kind},
            )
        base = f"{_WHATSAPP_BASE_URL}/{phone.country_code}{phone.national_number}"
        if message:
            encoded = urllib.parse.quote(message, safe="")
            return f"{base}?text={encoded}"
        return base
