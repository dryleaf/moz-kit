# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Formatters for MozPhoneNumber value objects."""

from __future__ import annotations

from mozkit.core.errors import ConfigurationError
from mozkit.telecom.constants import PhoneFormatStyle
from mozkit.telecom.models import MozPhoneNumber

__all__ = ["DisplayFormatter", "E164Formatter", "LocalFormatter"]


def _reject_style(
    formatter_name: str,
    style: str,
    supported: tuple[PhoneFormatStyle, ...],
) -> ConfigurationError:
    return ConfigurationError(
        f"Unsupported format style {style!r} for {formatter_name}.",
        code="unsupported_format_style",
        details={
            "formatter": formatter_name,
            "style": style,
            "supported": tuple(option.value for option in supported),
        },
    )


class E164Formatter:
    """Format Mozambican numbers in strict E.164 wire format (e.g. ``+258841234567``)."""

    def format(self, value: MozPhoneNumber, *, style: str = PhoneFormatStyle.DEFAULT) -> str:
        """Format ``value`` using ``DEFAULT`` or ``E164`` style."""
        supported = (PhoneFormatStyle.DEFAULT, PhoneFormatStyle.E164)
        if style not in supported:
            raise _reject_style(type(self).__name__, style, supported)
        return value.e164


class LocalFormatter:
    """Format Mozambican numbers as compact national digits (e.g. ``841234567``)."""

    def format(self, value: MozPhoneNumber, *, style: str = PhoneFormatStyle.DEFAULT) -> str:
        """Format ``value`` using ``DEFAULT`` or ``LOCAL`` style."""
        supported = (PhoneFormatStyle.DEFAULT, PhoneFormatStyle.LOCAL)
        if style not in supported:
            raise _reject_style(type(self).__name__, style, supported)
        return value.national_number


class DisplayFormatter:
    """Format Mozambican numbers for human-readable UI display.

    - ``DEFAULT`` / ``INTERNATIONAL``: ``'+258 84 123 4567'`` or ``'+258 21 123 456'``
    - ``LOCAL``: ``'84 123 4567'`` or ``'21 123 456'``
    """

    def format(self, value: MozPhoneNumber, *, style: str = PhoneFormatStyle.DEFAULT) -> str:
        """Format ``value`` using ``DEFAULT``, ``INTERNATIONAL``, or ``LOCAL`` style."""
        grouped_subscriber = f"{value.subscriber[:3]} {value.subscriber[3:]}"
        if style in {PhoneFormatStyle.DEFAULT, PhoneFormatStyle.INTERNATIONAL}:
            return f"+{value.country_code} {value.ndc} {grouped_subscriber}"
        if style == PhoneFormatStyle.LOCAL:
            return f"{value.ndc} {grouped_subscriber}"
        raise _reject_style(
            type(self).__name__,
            style,
            (PhoneFormatStyle.DEFAULT, PhoneFormatStyle.INTERNATIONAL, PhoneFormatStyle.LOCAL),
        )
