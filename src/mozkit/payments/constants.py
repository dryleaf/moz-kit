# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Public constants and enumerations for payment contracts."""

from __future__ import annotations

from enum import StrEnum

IDEMPOTENCY_KEY_MAX_LENGTH = 128


class TransactionStatus(StrEnum):
    """Lifecycle state of a payment collection or disbursement."""

    PENDING = "pending"
    PROCESSING = "processing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REVERSED = "reversed"
    EXPIRED = "expired"


class TransactionDirection(StrEnum):
    """Direction of funds movement relative to the merchant account."""

    COLLECTION = "collection"
    DISBURSEMENT = "disbursement"


__all__ = [
    "IDEMPOTENCY_KEY_MAX_LENGTH",
    "TransactionDirection",
    "TransactionStatus",
]
