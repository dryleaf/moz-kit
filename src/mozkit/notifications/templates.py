# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Bilingual dictionary-backed notification template renderer."""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from mozkit.core.errors import ConfigurationError
from mozkit.notifications.constants import Locale

__all__ = ["DictTemplateRenderer"]


class DictTemplateRenderer:
    """Render localized templates from an immutable in-memory mapping."""

    def __init__(
        self,
        templates: Mapping[str, Mapping[Locale, str] | Mapping[str, str]],
        *,
        fallback_locale: str | None = None,
    ) -> None:
        self._templates: Mapping[str, Mapping[str, str]] = MappingProxyType(
            {
                template_id: MappingProxyType({str(loc): body for loc, body in variants.items()})
                for template_id, variants in templates.items()
            }
        )
        self._fallback_locale = fallback_locale

    def render(
        self,
        template_id: str,
        *,
        locale: str = Locale.PT,
        context: Mapping[str, object] | None = None,
    ) -> str:
        """Render ``template_id`` for ``locale``, raising ``ConfigurationError`` if incomplete."""
        variants = self._templates.get(template_id)
        if variants is None:
            raise ConfigurationError(
                f"Unknown notification template: {template_id!r}.",
                code="template_not_found",
                details={"template_id": template_id},
            )

        selected_locale = locale
        template = variants.get(locale)
        if template is None and self._fallback_locale is not None:
            selected_locale = self._fallback_locale
            template = variants.get(self._fallback_locale)
        if template is None:
            raise ConfigurationError(
                f"Template {template_id!r} has no variant for locale {locale!r}.",
                code="template_locale_not_found",
                details={
                    "template_id": template_id,
                    "locale": locale,
                    "available_locales": tuple(sorted(variants)),
                },
            )

        values: Mapping[str, object] = context if context is not None else {}
        try:
            return template.format_map(values)
        except KeyError as exc:
            variable = str(exc.args[0])
            raise ConfigurationError(
                f"Missing template variable {variable!r} for {template_id!r} ({selected_locale}).",
                code="missing_template_variable",
                details={
                    "template_id": template_id,
                    "locale": selected_locale,
                    "variable": variable,
                },
            ) from exc
