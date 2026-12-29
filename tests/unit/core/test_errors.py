# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.core.errors."""

from types import MappingProxyType

import pytest

from mozkit.core.errors import (
    ConfigurationError,
    DuplicateTransactionError,
    MozKitError,
    NormalizationError,
    ProviderError,
    ProviderNotFoundError,
    ValidationError,
)
from mozkit.core.results import ValidationIssue


@pytest.mark.parametrize(
    ("error_cls", "expected_code"),
    [
        (MozKitError, "mozkit_error"),
        (ValidationError, "validation_error"),
        (NormalizationError, "normalization_error"),
        (ConfigurationError, "configuration_error"),
        (ProviderError, "provider_error"),
        (ProviderNotFoundError, "provider_not_found"),
        (DuplicateTransactionError, "duplicate_transaction"),
    ],
)
def test_error_hierarchy_and_default_codes(
    error_cls: type[MozKitError],
    expected_code: str,
) -> None:
    """Each exception inherits from MozKitError and exposes its default code."""
    err = error_cls("Something failed.")
    assert isinstance(err, MozKitError)
    assert err.message == "Something failed."
    assert err.code == expected_code
    assert str(err) == "Something failed."
    assert err.details == {}
    assert isinstance(err.details, MappingProxyType)


def test_provider_subclass_relationships() -> None:
    """Specialized provider errors inherit from ProviderError."""
    assert issubclass(ProviderNotFoundError, ProviderError)
    assert issubclass(DuplicateTransactionError, ProviderError)


def test_custom_code_blank_code_and_repr() -> None:
    """Custom non-blank codes are preserved; blank codes raise ValueError."""
    err = MozKitError("Bad input.", code="custom_code", details={"field": "phone"})
    assert err.code == "custom_code"
    assert repr(err) == (
        "MozKitError(message='Bad input.', code='custom_code', details={'field': 'phone'})"
    )

    with pytest.raises(ValueError, match="must not be blank"):
        _ = MozKitError("Bad.", code="   ")


def test_details_are_defensively_copied_and_immutable() -> None:
    """Mutating caller details or serialized dict does not mutate err.details."""
    source: dict[str, object] = {"attempt": 1}
    err = MozKitError("Boom.", details=source)
    source["attempt"] = 99

    assert err.details == {"attempt": 1}
    assert isinstance(err.details, MappingProxyType)

    payload = err.to_dict()
    assert payload == {
        "error": "MozKitError",
        "code": "mozkit_error",
        "message": "Boom.",
        "details": {"attempt": 1},
    }
    assert isinstance(payload["details"], dict)
    payload["details"]["attempt"] = 2
    assert err.details == {"attempt": 1}


def test_validation_error_issues_and_serialization() -> None:
    """ValidationError defensively copies issues and omits empty issues in to_dict."""
    empty_err = ValidationError("Invalid.")
    assert not empty_err.issues
    assert isinstance(empty_err.issues, tuple)
    assert "issues" not in empty_err.to_dict()

    issue = ValidationIssue(code="invalid_length", message="Expected 9 digits.", field="phone")
    source = [issue]
    err = ValidationError("Invalid phone.", issues=source)
    source.clear()

    assert err.issues == (issue,)
    assert err.to_dict() == {
        "error": "ValidationError",
        "code": "validation_error",
        "message": "Invalid phone.",
        "details": {},
        "issues": [
            {
                "code": "invalid_length",
                "message": "Expected 9 digits.",
                "field": "phone",
            }
        ],
    }


def test_provider_and_duplicate_transaction_errors() -> None:
    """ProviderError and DuplicateTransactionError expose provider metadata in to_dict."""
    provider_err = ProviderError(
        "Timeout.",
        provider="mpesa",
        retryable=True,
        details={"status": 504},
    )
    assert provider_err.provider == "mpesa"
    assert provider_err.retryable is True
    assert provider_err.to_dict() == {
        "error": "ProviderError",
        "code": "provider_error",
        "message": "Timeout.",
        "details": {"status": 504},
        "provider": "mpesa",
        "retryable": True,
    }

    dup_err = DuplicateTransactionError(
        "Conflict.",
        provider="in_memory",
        idempotency_key="idem-001",
    )
    assert dup_err.idempotency_key == "idem-001"
    assert dup_err.retryable is False
    assert dup_err.to_dict() == {
        "error": "DuplicateTransactionError",
        "code": "duplicate_transaction",
        "message": "Conflict.",
        "details": {},
        "provider": "in_memory",
        "retryable": False,
        "idempotency_key": "idem-001",
    }
