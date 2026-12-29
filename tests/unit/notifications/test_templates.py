# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.notifications.templates."""

import pytest

from mozkit.core.errors import ConfigurationError
from mozkit.notifications import DictTemplateRenderer, Locale, TemplateRenderer


def test_dict_template_renderer_bilingual_and_immutable() -> None:
    """Templates render in PT/EN and resist mutation of the caller's mapping."""
    source: dict[str, dict[str, str]] = {
        "otp": {
            Locale.PT: "O seu código é {code}.",
            Locale.EN: "Your code is {code}.",
        },
        "welcome": {
            "pt": "Bem-vindo!",
        },
    }
    renderer: TemplateRenderer = DictTemplateRenderer(source)
    source["otp"][Locale.PT] = "mutated"

    assert renderer.render("otp", context={"code": "123456"}) == "O seu código é 123456."
    assert renderer.render("otp", locale=Locale.EN, context={"code": "123456"}) == (
        "Your code is 123456."
    )
    assert renderer.render("welcome") == "Bem-vindo!"


def test_dict_template_renderer_fallback_and_errors() -> None:
    """Fallback locale resolves missing variants; missing data raises ConfigurationError."""
    templates = {
        "otp": {
            Locale.PT: "Código: {code}",
        }
    }
    with_fallback = DictTemplateRenderer(templates, fallback_locale=Locale.PT)
    assert with_fallback.render("otp", locale=Locale.EN, context={"code": "9999"}) == (
        "Código: 9999"
    )

    strict = DictTemplateRenderer(templates)
    with pytest.raises(ConfigurationError, match="Unknown notification template") as exc_tpl:
        strict.render("missing")
    assert exc_tpl.value.code == "template_not_found"

    with pytest.raises(ConfigurationError, match="no variant for locale") as exc_loc:
        strict.render("otp", locale=Locale.EN, context={"code": "9999"})
    assert exc_loc.value.code == "template_locale_not_found"

    with pytest.raises(ConfigurationError, match="Missing template variable") as exc_var:
        strict.render("otp", locale=Locale.PT, context={})
    assert exc_var.value.code == "missing_template_variable"
