# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.core.results."""

from dataclasses import FrozenInstanceError

import pytest

from mozkit.core.results import ValidationIssue, ValidationResult


def test_validation_issue_valid_and_frozen() -> None:
    """ValidationIssue stores fields and rejects mutation."""
    issue = ValidationIssue(code="invalid_length", message="Too short.", field="phone")
    assert issue.code == "invalid_length"
    assert issue.message == "Too short."
    assert issue.field == "phone"

    attr = "code"
    with pytest.raises(FrozenInstanceError):
        setattr(issue, attr, "other")


@pytest.mark.parametrize(
    ("code", "message", "field"),
    [
        ("", "Valid message.", None),
        ("   ", "Valid message.", None),
        ("valid_code", "", None),
        ("valid_code", "   ", None),
        ("valid_code", "Valid message.", ""),
        ("valid_code", "Valid message.", "   "),
    ],
)
def test_validation_issue_rejects_blank_fields(
    code: str,
    message: str,
    field: str | None,
) -> None:
    """Blank code, message, or non-None field values raise ValueError."""
    with pytest.raises(ValueError, match="must not be blank"):
        ValidationIssue(code=code, message=message, field=field)


def test_validation_result_ok_and_none_normalized() -> None:
    """ValidationResult.ok marks result valid with optional normalized value."""
    result = ValidationResult.ok("841234567")
    assert result.is_valid is True
    assert result.normalized == "841234567"
    assert result.errors == ()

    optional_result: ValidationResult[str | None] = ValidationResult.ok(None)
    assert optional_result.is_valid is True
    assert optional_result.normalized is None
    assert optional_result.errors == ()


def test_validation_result_failure_defensively_copies_errors() -> None:
    """Mutating the input sequence after construction does not affect errors."""
    issue = ValidationIssue(code="bad_prefix", message="Unknown prefix.")
    source = [issue]
    result: ValidationResult[str] = ValidationResult.failure(source)
    source.clear()

    assert result.is_valid is False
    assert result.normalized is None
    assert isinstance(result.errors, tuple)
    assert result.errors == (issue,)


def test_validation_result_single_error_and_covariance() -> None:
    """single_error returns a ValidationResult assignable to any target type."""
    result: ValidationResult[int] = ValidationResult.single_error(
        code="invalid_amount",
        message="Amount must be positive.",
        field="amount",
    )
    assert result.is_valid is False
    assert result.normalized is None
    assert result.errors == (
        ValidationIssue(
            code="invalid_amount",
            message="Amount must be positive.",
            field="amount",
        ),
    )


def test_validation_result_rejects_inconsistent_states() -> None:
    """Inconsistent valid/invalid combinations raise ValueError."""
    issue = ValidationIssue(code="err", message="Error.")

    with pytest.raises(ValueError, match="cannot contain errors"):
        ValidationResult(is_valid=True, normalized="ok", errors=(issue,))

    with pytest.raises(ValueError, match="at least one error"):
        ValidationResult(is_valid=False, normalized=None, errors=())

    with pytest.raises(ValueError, match="cannot carry a normalized value"):
        ValidationResult(is_valid=False, normalized="unexpected", errors=(issue,))
