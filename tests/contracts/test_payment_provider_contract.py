# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Contract tests executed against InMemoryPaymentProvider."""

from mozkit.payments import InMemoryPaymentProvider
from tests.contracts.payment_provider import assert_payment_provider_contract


async def test_in_memory_payment_provider_satisfies_contract() -> None:
    """InMemoryPaymentProvider passes the shared PaymentProvider contract suite."""
    await assert_payment_provider_contract(InMemoryPaymentProvider())
