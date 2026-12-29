# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Parser turning raw phone strings into validated MozPhoneNumber objects."""

from __future__ import annotations

from mozkit.core.errors import ValidationError
from mozkit.telecom.models import MozPhoneNumber
from mozkit.telecom.protocols import PhoneValidator
from mozkit.telecom.validators import MozPhoneValidator

__all__ = ["MozPhoneParser"]


class MozPhoneParser:
    """Parse raw Mozambican phone strings into ``MozPhoneNumber`` value objects."""

    def __init__(self, *, validator: PhoneValidator | None = None) -> None:
        self._validator: PhoneValidator = validator or MozPhoneValidator()

    def parse(self, raw: str) -> MozPhoneNumber:
        """Parse ``raw`` or raise ``ValidationError`` containing validation issues."""
        result = self._validator.validate(raw)
        if result.is_valid and result.normalized is not None:
            return result.normalized

        primary = result.errors[0] if result.errors else None
        code = primary.code if primary is not None else "validation_error"
        message = primary.message if primary is not None else "Invalid Mozambican phone number."
        raise ValidationError(
            message,
            code=code,
            details={"raw": raw},
            issues=result.errors,
        )
