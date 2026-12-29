# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Payment ports, immutable DTOs, and deterministic in-memory test double.

No real HTTP clients or vendor SDKs live in ``mozkit``; live adapters belong in
external plugin packages (e.g. ``moz-kit-pro``).
"""

# pylint: disable=duplicate-code

from mozkit.payments.constants import (
    IDEMPOTENCY_KEY_MAX_LENGTH,
    TransactionDirection,
    TransactionStatus,
)
from mozkit.payments.models import (
    CollectionRequest,
    DisbursementRequest,
    IdempotencyKey,
    TransactionReceipt,
    WebhookEvent,
)
from mozkit.payments.protocols import (
    CollectionPort,
    DisbursementPort,
    PaymentProvider,
    TransactionQueryPort,
    WebhookVerifier,
)
from mozkit.payments.testing import InMemoryPaymentProvider

__all__ = [
    "IDEMPOTENCY_KEY_MAX_LENGTH",
    "CollectionPort",
    "CollectionRequest",
    "DisbursementPort",
    "DisbursementRequest",
    "IdempotencyKey",
    "InMemoryPaymentProvider",
    "PaymentProvider",
    "TransactionDirection",
    "TransactionQueryPort",
    "TransactionReceipt",
    "TransactionStatus",
    "WebhookEvent",
    "WebhookVerifier",
]
